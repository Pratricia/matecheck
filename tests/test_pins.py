"""引脚→网络：坐标变换与导线匹配的单元测试（不依赖真实工程）。"""

from __future__ import annotations

import json
from pathlib import Path

from matecheck.esch2 import parse_documents
from matecheck.pins import collect_wire_nets, net_at, resolve_pins


def _line(rec_type: str, rid: str, body: dict | None) -> str:
    head = json.dumps({"type": rec_type, "ticket": 1, "id": rid}, ensure_ascii=False)
    payload = json.dumps(body, ensure_ascii=False) if body is not None else ""
    return f"{head}||{payload}|"


def _doc(uuid: str, doc_type: str) -> str:
    return _line("DOCHEAD", "x", {"uuid": uuid, "docType": doc_type})


def _build(tmp_path: Path) -> tuple:
    lines = [
        _doc("sym1", "SYMBOL"),
        _line("META", "m", {"title": "R"}),
        _line("PIN", "p1", {"x": -20, "y": 0, "length": 10, "rotation": 0}),
        _line("ATTR", "a1", {"key": "Pin Number", "value": "1", "parentId": "p1"}),
        _line("PIN", "p2", {"x": 20, "y": 0, "length": 10, "rotation": 180}),
        _line("ATTR", "a2", {"key": "Pin Number", "value": "2", "parentId": "p2"}),
        _doc("page1", "SCH_PAGE"),
        _line("COMPONENT", "c1", {"x": 100, "y": 100, "rotation": 0, "isMirror": False}),
        _line("ATTR", "a3", {"key": "Symbol", "value": "sym1", "parentId": "c1"}),
        _line("ATTR", "a4", {"key": "Designator", "value": "J1", "parentId": "c1"}),
        _line("WIRE", "w1", {"zIndex": 1}),
        _line("ATTR", "a5", {"key": "NET", "value": "VBUS", "parentId": "w1"}),
        _line("LINE", "l1", {"startX": 80, "startY": 100, "endX": 60, "endY": 100, "lineGroup": "w1"}),
    ]
    path = tmp_path / "P1.esch2"
    path.write_text("\n".join(lines), encoding="utf-8")
    docs = parse_documents(path)
    page = next(d for d in docs if d.doc_type == "SCH_PAGE")
    sym = next(d for d in docs if d.doc_type == "SYMBOL")
    return page, {sym.uuid: sym}


def test_wire_net_collected(tmp_path: Path) -> None:
    page, _ = _build(tmp_path)
    wires = collect_wire_nets(page)
    assert len(wires) == 1
    assert wires[0].net == "VBUS"
    assert (80.0, 100.0) in wires[0].points


def test_pin_on_wire_endpoint_gets_net(tmp_path: Path) -> None:
    page, syms = _build(tmp_path)
    pins, issues = resolve_pins(page, syms)
    resolved = pins["c1"]
    by_number = {p.number: p for p in resolved}
    # 器件放在 (100,100)，左侧引脚在 (80,100)，正好是导线端点
    assert by_number["1"].net == "VBUS"
    assert by_number["1"].landed is True
    # 右侧引脚没有导线
    assert by_number["2"].net is None
    assert by_number["2"].landed is False
    assert issues == []


def test_rotated_component_pins_resolve(tmp_path: Path) -> None:
    """旋转 90° 的器件，引脚仍要落到导线上（真实工程 BAT1 回归）。"""
    from matecheck.fixture import build_project
    from matecheck.project import load

    root = build_project(
        tmp_path / "rot", "rot", "J1",
        [("1", "+5V", "A"), ("2", "GND", "B")],
        rotation=90.0,
    )
    proj = load(root)
    from matecheck.spec import build_specs

    specs, _ = build_specs(proj)
    assert len(specs) == 1
    spec = specs[0]
    assert spec.total == 2
    assert spec.resolved == 2, f"旋转器件引脚未解析: {[p.net for p in spec.pins]}"
    assert spec.landed == 2


def test_point_index_matches_linear_search() -> None:
    """网格索引必须与线性扫描给出相同结果（含容差边界）。"""
    from matecheck.pins import PointIndex, WireNet

    wires = [
        WireNet(net="A", points=[(1.0, 2.0), (10.0, 20.0)]),
        WireNet(net="B", points=[(3.0, 3.0)]),
    ]
    idx = PointIndex()
    for w in wires:
        for px, py in w.points:
            idx.add(px, py, w.net)

    probes = [(1.0, 2.0), (1.4, 2.3), (10.5, 20.0), (3.0, 3.6), (5.0, 5.0), (-1.0, -1.0)]
    for x, y in probes:
        assert idx.lookup(x, y) == net_at(wires, x, y), (x, y)


def test_net_lookup_tolerance() -> None:
    from matecheck.pins import WireNet

    wires = [WireNet(net="GND", points=[(10.0, 10.0)])]
    assert net_at(wires, 10.3, 10.2) == "GND"
    assert net_at(wires, 12.0, 10.0) is None
