"""跨页连接器合并：同一连接器的多单元分散在不同图纸时，只能算一个。"""

from __future__ import annotations

import json
from pathlib import Path

from matecheck.spec import build_specs
from matecheck.project import load


def _rec(t: str, rid: str, body: dict | None) -> str:
    head = json.dumps({"type": t, "ticket": 1, "id": rid}, ensure_ascii=False)
    payload = json.dumps(body, ensure_ascii=False) if body is not None else ""
    return f"{head}||{payload}|"


def _page(uuid: str, title: str, pins: list[tuple[str, str]]) -> list[str]:
    lines = [
        _rec("DOCHEAD", "x", {"uuid": uuid, "docType": "SCH_PAGE"}),
        _rec("META", "m", {"title": title}),
        _rec("COMPONENT", "c1", {"x": 0, "y": 0, "rotation": 0, "isMirror": False}),
        _rec("ATTR", "a1", {"key": "Designator", "value": "J1", "parentId": "c1"}),
        _rec("ATTR", "a2", {"key": "Symbol", "value": "sym1", "parentId": "c1"}),
        _rec("ATTR", "a3", {"key": "Type", "value": "排针", "parentId": "c1"}),
    ]
    for i, (num, net) in enumerate(pins):
        x = i * 20 - 20
        lines += [
            _rec("WIRE", f"w{i}", {"zIndex": 1}),
            _rec("ATTR", f"wn{i}", {"key": "NET", "value": net, "parentId": f"w{i}"}),
            _rec("LINE", f"l{i}", {"startX": x, "startY": 0, "endX": x, "endY": 10, "lineGroup": f"w{i}"}),
        ]
    return lines


def test_same_designator_across_pages_merges(tmp_path: Path) -> None:
    root = tmp_path / "multi"
    (root / "sch" / "A").mkdir(parents=True)
    (root / "sch" / "B").mkdir(parents=True)

    symbol = [
        _rec("DOCHEAD", "s", {"uuid": "sym1", "docType": "SYMBOL"}),
        _rec("META", "m", {"title": "HDR"}),
        _rec("PIN", "p1", {"x": -20, "y": 0, "length": 0, "rotation": 0}),
        _rec("ATTR", "n1", {"key": "Pin Number", "value": "1", "parentId": "p1"}),
        _rec("PIN", "p2", {"x": 20, "y": 0, "length": 0, "rotation": 0}),
        _rec("ATTR", "n2", {"key": "Pin Number", "value": "2", "parentId": "p2"}),
    ]

    page_a = symbol + _page("pgA", "P1", [("1", "+5V"), ("2", "GND")])
    page_b = symbol + _page("pgB", "P2", [("1", "+5V"), ("2", "GND")])
    (root / "sch" / "A" / "P1.esch2").write_text("\n".join(page_a), encoding="utf-8")
    (root / "sch" / "B" / "P2.esch2").write_text("\n".join(page_b), encoding="utf-8")

    manifest = {
        "name": "multi",
        "format": "folder",
        "profile": {
            "schematics": {"sA": {"uuid": "sA", "name": "A"}, "sB": {"uuid": "sB", "name": "B"}},
            "sheets": {
                "p1": {"uuid": "p1", "title": "P1", "schematic_uuid": "sA"},
                "p2": {"uuid": "p2", "title": "P2", "schematic_uuid": "sB"},
            },
        },
    }
    (root / "multi.eprj3").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

    specs, _ = build_specs(load(root))
    assert [s.designator for s in specs] == ["J1"]
    assert specs[0].total == 2
