"""同工程多板：清单分板与按板取图纸。"""

from __future__ import annotations

import json
from pathlib import Path

from matecheck import spec
from matecheck.project import load


def _page(title: str) -> str:
    return "\n".join(
        [
            '{"type":"DOCHEAD","ticket":1,"id":"x"}||{"uuid":"page_%s","docType":"SCH_PAGE"}|' % title,
            '{"type":"META","ticket":1,"id":"META"}||{"title":"%s"}|' % title,
        ]
    )


def test_boards_split_sheets(tmp_path: Path) -> None:
    root = tmp_path / "multi"
    (root / "sch" / "SchA").mkdir(parents=True)
    (root / "sch" / "SchB").mkdir(parents=True)
    (root / "sch" / "SchA" / "P1.esch2").write_text(_page("A"), encoding="utf-8")
    (root / "sch" / "SchB" / "P1.esch2").write_text(_page("B"), encoding="utf-8")

    manifest = {
        "name": "multi",
        "format": "folder",
        "profile": {
            "boards": {"b1": {"uuid": "b1", "title": "主板"}, "b2": {"uuid": "b2", "title": "底板"}},
            "schematics": {
                "s1": {"uuid": "s1", "name": "SchA", "board": "b1"},
                "s2": {"uuid": "s2", "name": "SchB", "board": "b2"},
            },
            "sheets": {
                "p1": {"uuid": "p1", "title": "P1", "schematic_uuid": "s1"},
                "p2": {"uuid": "p2", "title": "P1", "schematic_uuid": "s2"},
            },
        },
    }
    (root / "multi.eprj3").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")

    proj = load(root)
    boards = proj.boards()
    assert [b.title for b in boards] == ["主板", "底板"]
    assert boards[0].sheets == [root / "sch" / "SchA" / "P1.esch2"]
    assert boards[1].sheets == [root / "sch" / "SchB" / "P1.esch2"]

    # 按板取图纸时，只解析该板的页面
    specs, _ = spec.build_specs(proj, boards[0].sheets)
    assert specs == []


def test_boards_empty_when_manifest_has_none(tmp_path: Path) -> None:
    root = tmp_path / "single"
    root.mkdir()
    (root / "single.eprj3").write_text(
        json.dumps({"name": "single", "profile": {"sheets": {}, "schematics": {}}}), encoding="utf-8"
    )
    assert load(root).boards() == []
