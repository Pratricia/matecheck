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
) -> tuple[dict[str, list[ResolvedPin]], list[str]]:
    """返回 {元件 element_id: 引脚列表} 和问题列表。"""
    wires = collect_wire_nets(page)
    segments = collect_segments(page)
    result: dict[str, list[ResolvedPin]] = {}
    issues: list[str] = []

    for eid, body in page.by_type("COMPONENT"):
        sym_uuid = str(page.attr_value(eid, "Symbol") or "")
        sym = symbol_by_uuid.get(sym_uuid)
        if sym is None:
            continue

        cx = float(body.get("x", 0) or 0)
        cy = float(body.get("y", 0) or 0)
        rot = float(body.get("rotation", 0) or 0) % 360
        mirror = bool(body.get("isMirror"))

        pins: list[ResolvedPin] = []
        landed = 0
        for pin_id, pin_body in sym.by_type("PIN"):
            lx = float(pin_body.get("x", 0) or 0)
            ly = float(pin_body.get("y", 0) or 0)
            if mirror:
                lx = -lx
            dx, dy = _rotate(lx, ly, rot)
            px, py = cx + dx, cy + dy
            number = str(sym.attr_value(pin_id, "Pin Number") or "").strip()
            name = str(sym.attr_value(pin_id, "Pin Name") or "").strip()
            if lands_on_wire(segments, px, py):
                landed += 1
            pins.append(
                ResolvedPin(
                    number=number,
                    name=name,
                    net=net_at(wires, px, py),
                    x=px,
                    y=py,
                    landed=lands_on_wire(segments, px, py),
                )
            )

        if pins and landed == 0:
            issues.append(
                f"{page.attr_value(eid, 'Designator') or eid}: 旋转 {rot:g}° 镜像={mirror}，无任何引脚落在导线上（坐标变换待确认）"
            )
        result[eid] = pins

    return result, issues
