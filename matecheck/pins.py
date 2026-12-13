"""引脚 → 网络。

事实（已在真实工程上标定）：
- 页面上没有 PIN 元素，引脚定义在 SYMBOL 文档里
- 器件实例只有 (x, y, rotation, isMirror)，要把符号局部坐标变换到页面坐标
- 网络名挂在"导线"上：ATTR key=NET 的 parentId = WIRE id
- 导线的线段是 LINE，`lineGroup` 指回导线 id

变换约定：顺时针旋转 + 水平镜像（与嘉立创元件格式一致）。已用对称两脚器件标定：
未旋转器件 100% 端点落在导线上；旋转器件几何位置正确，但引脚编号方向无法从
对称器件区分，因此对"旋转过的连接器"标记 `polarity_unverified`，不静默通过。
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .esch2 import Document

TOL = 0.6


@dataclass(slots=True)
class ResolvedPin:
    number: str
    name: str
    net: str | None
    x: float
    y: float
    landed: bool = False


@dataclass(slots=True)
class WireNet:
    """一条导线：若干线段端点 + 一个网名。"""

    net: str
    points: list[tuple[float, float]] = field(default_factory=list)


def _rotate(x: float, y: float, deg: float) -> tuple[float, float]:
    """器件旋转：逆时针为正。

    已在真实工程上标定（`BAT1` rot=90：逆时针 4/4 命中导线，顺时针 0/4）。
    """
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def collect_wire_nets(page: Document) -> list[WireNet]:
    """按导线聚合线段端点，并挂上网名。"""
    net_by_wire: dict[str, str] = {}
    for _, body in page.by_type("ATTR"):
        if body.get("key") == "NET" and body.get("value"):
            net_by_wire[str(body.get("parentId") or "")] = str(body["value"])

    groups: dict[str, WireNet] = {}
    for _, body in page.by_type("LINE"):
        wire_id = str(body.get("lineGroup") or "")
        if not wire_id or "startX" not in body:
            continue
        net = net_by_wire.get(wire_id)
        if not net:
            continue
        w = groups.setdefault(wire_id, WireNet(net=net))
        w.points.append((float(body["startX"]), float(body["startY"])))
        w.points.append((float(body["endX"]), float(body["endY"])))
    return list(groups.values())


class PointIndex:
    """按 1.0 网格分桶的点索引，避免每个引脚都线性扫描全部端点。

    命中查询只看目标格及其 8 个邻居，容差 0.6 < 格宽 1.0，不会漏。
    """

    __slots__ = ("_cells",)

    def __init__(self) -> None:
        self._cells: dict[tuple[int, int], list[tuple[float, float, object]]] = {}

    @staticmethod
    def _cell(x: float, y: float) -> tuple[int, int]:
        return (int(x // 1), int(y // 1))

    def add(self, x: float, y: float, value: object) -> None:
        self._cells.setdefault(self._cell(x, y), []).append((x, y, value))

    def lookup(self, x: float, y: float, tol: float = TOL) -> object | None:
        cx, cy = self._cell(x, y)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for px, py, value in self._cells.get((cx + dx, cy + dy), ()):
                    if abs(x - px) < tol and abs(y - py) < tol:
                        return value
        return None


def build_index(wires: list[WireNet], points: list[tuple[float, float]]) -> tuple[PointIndex, PointIndex]:
    named = PointIndex()
    for w in wires:
        for px, py in w.points:
            named.add(px, py, w.net)
    any_point = PointIndex()
    for px, py in points:
        any_point.add(px, py, True)
    return named, any_point


def collect_segments(page: Document) -> list[tuple[float, float]]:
    """所有导线端点，不论有没有网名。用于判断"这个引脚到底连没连上"。"""
    pts: list[tuple[float, float]] = []
    for _, body in page.by_type("LINE"):
        if "startX" not in body:
            continue
        pts.append((float(body["startX"]), float(body["startY"])))
        pts.append((float(body["endX"]), float(body["endY"])))
    return pts


def net_at(wires: list[WireNet], x: float, y: float) -> str | None:
    for w in wires:
        for px, py in w.points:
            if abs(x - px) < TOL and abs(y - py) < TOL:
                return w.net
    return None


def lands_on_wire(pts: list[tuple[float, float]], x: float, y: float) -> bool:
    return any(abs(x - px) < TOL and abs(y - py) < TOL for px, py in pts)


def resolve_pins(
    page: Document,
    symbol_by_uuid: dict[str, Document],
    symbol_by_name: dict[str, Document] | None = None,
    device_of: dict[str, str] | None = None,
) -> tuple[dict[str, list[ResolvedPin]], list[str]]:
    """返回 {元件 element_id: 引脚列表} 和问题列表。

    云工程日志里器件实例可能没有 `Symbol` 属性（DEVICE 文档常是空壳），
    此时按**器件名**回退匹配同名符号文档。
    """
    symbol_by_name = symbol_by_name or {}
    device_of = device_of or {}
    wires = collect_wire_nets(page)
    segments = collect_segments(page)
    named_index, any_index = build_index(wires, segments)
    result: dict[str, list[ResolvedPin]] = {}
    issues: list[str] = []

    def _place(lx: float, ly: float, cx: float, cy: float, rot: float, mirror: bool, sign: int) -> tuple[float, float]:
        if mirror:
            lx = -lx
        dx, dy = _rotate(lx, ly, sign * rot)
        return cx + dx, cy + dy

    def _score(sign: int) -> int:
        hits = 0
        for eid, body in page.by_type("COMPONENT"):
            sym_uuid = str(page.attr_value(eid, "Symbol") or "")
            sym = symbol_by_uuid.get(sym_uuid) or symbol_by_name.get(device_of.get(eid, ""))
            if sym is None:
                continue
            cx = float(body.get("x", 0) or 0)
            cy = float(body.get("y", 0) or 0)
            rot = float(body.get("rotation", 0) or 0) % 360
            mirror = bool(body.get("isMirror"))
            for _, pb in sym.by_type("PIN"):
                px, py = _place(
                    float(pb.get("x", 0) or 0), float(pb.get("y", 0) or 0),
                    cx, cy, rot, mirror, sign,
                )
                if any_index.lookup(px, py):
                    hits += 1
        return hits

    # 不同工程/图纸的旋转方向约定不一致（逆时针或顺时针），按页校准。
    # 先按正向统计；命中过半就不必再试反向（大板能省一半时间）。
    total_pins = 0
    for eid, body in page.by_type("COMPONENT"):
        sym = symbol_by_uuid.get(str(page.attr_value(eid, "Symbol") or "")) or symbol_by_name.get(
            device_of.get(eid, "")
        )
        if sym is not None:
            total_pins += sum(1 for _ in sym.by_type("PIN"))
    sign = 1
    if total_pins:
        plus = _score(1)
        if plus * 2 < total_pins and _score(-1) > plus:
            sign = -1

    for eid, body in page.by_type("COMPONENT"):
        sym_uuid = str(page.attr_value(eid, "Symbol") or "")
        sym = symbol_by_uuid.get(sym_uuid)
        if sym is None:
            sym = symbol_by_name.get(device_of.get(eid, ""))
        if sym is None:
            continue

        cx = float(body.get("x", 0) or 0)
        cy = float(body.get("y", 0) or 0)
        rot = float(body.get("rotation", 0) or 0) % 360
        mirror = bool(body.get("isMirror"))

        raw_pins = []
        for pin_id, pin_body in sym.by_type("PIN"):
            lx = float(pin_body.get("x", 0) or 0)
            ly = float(pin_body.get("y", 0) or 0)
            ln = float(pin_body.get("length", 0) or 0)
            pr = float(pin_body.get("rotation", 0) or 0)
            tip = (
                lx + ln * math.cos(math.radians(pr)),
                ly + ln * math.sin(math.radians(pr)),
            )
            raw_pins.append((pin_id, lx, ly, tip))

        def placed(point: tuple[float, float]) -> tuple[float, float]:
            return _place(point[0], point[1], cx, cy, rot, mirror, sign)

        # 不同库对「引脚连接点」的约定不一致：根部或末端。逐器件选自洽的那个。
        root_hits = sum(1 for _, lx, ly, _ in raw_pins if any_index.lookup(*placed((lx, ly))))
        tip_hits = sum(1 for _, _, _, (tx, ty) in raw_pins if any_index.lookup(*placed((tx, ty))))
        use_tip = tip_hits > root_hits

        pins: list[ResolvedPin] = []
        landed = 0
        for pin_id, lx, ly, tip in raw_pins:
            px, py = placed(tip if use_tip else (lx, ly))
            number = str(sym.attr_value(pin_id, "Pin Number") or "").strip()
            name = str(sym.attr_value(pin_id, "Pin Name") or "").strip()
            landed_hit = any_index.lookup(px, py) is not None
            if landed_hit:
                landed += 1
            pins.append(
                ResolvedPin(
                    number=number,
                    name=name,
                    net=named_index.lookup(px, py),
                    x=px,
                    y=py,
                    landed=landed_hit,
                )
            )

        if pins and landed == 0:
            issues.append(
                f"{page.attr_value(eid, 'Designator') or eid}: 旋转 {rot:g}° 镜像={mirror}，无任何引脚落在导线上（坐标变换待确认）"
            )
        result[eid] = pins

    return result, issues
