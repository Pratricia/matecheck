"""esch2 回放语义的测试：空体=删除、后写覆盖、多文档块隔离。

这些用例不依赖任何真实工程文件，是解析器的最小契约。
"""

from __future__ import annotations

import json
from pathlib import Path

from matecheck.esch2 import parse_documents


def _line(rec_type: str, rid: str, body: dict | None) -> str:
    head = json.dumps({"type": rec_type, "ticket": 1, "id": rid}, ensure_ascii=False)
    payload = json.dumps(body, ensure_ascii=False) if body is not None else ""
    return f"{head}||{payload}|"


def _dochead(uuid: str, doc_type: str = "SCH_PAGE") -> str:
    return _line("DOCHEAD", "x", {"uuid": uuid, "docType": doc_type, "editVersion": "4.1.117"})


def _write(tmp_path: Path, lines: list[str]) -> Path:
    p = tmp_path / "P1.esch2"
    p.write_text("\n".join(lines), encoding="utf-8")
    return p


def test_tombstone_removes_element(tmp_path: Path) -> None:
    path = _write(
        tmp_path,
        [
            _dochead("u1"),
            _line("COMPONENT", "c1", {"x": 0, "y": 0}),
            _line("COMPONENT", "c1", None),  # 空体 = 删除
        ],
    )
    docs = parse_documents(path)
    assert len(docs) == 1
    assert "c1" not in docs[0].elements


def test_later_body_overwrites(tmp_path: Path) -> None:
    path = _write(
        tmp_path,
        [
            _dochead("u1"),
            _line("COMPONENT", "c1", {"x": 1}),
            _line("COMPONENT", "c1", {"x": 2}),
        ],
    )
    docs = parse_documents(path)
    assert docs[0].elements["c1"][1]["x"] == 2
    assert docs[0].order.count("c1") == 1


def test_documents_are_isolated(tmp_path: Path) -> None:
    """同名 id 在不同 DOCHEAD 里必须互不影响。"""
    path = _write(
        tmp_path,
        [
            _dochead("u1"),
            _line("PIN", "e1", {"partId": "A"}),
            _dochead("u2"),
            _line("PIN", "e1", {"partId": "B"}),
        ],
    )
    docs = parse_documents(path)
    assert len(docs) == 2
    assert docs[0].elements["e1"][1]["partId"] == "A"
    assert docs[1].elements["e1"][1]["partId"] == "B"


def test_bad_line_is_skipped_and_counted(tmp_path: Path) -> None:
    """截断/跨行记录只丢那一行，不让整页失败；strict 模式仍报错。"""
    path = _write(
        tmp_path,
        [
            _dochead("u1"),
            _line("COMPONENT", "c1", {"x": 1}),
            '{"type":"PIN","ticket":1,"id":"p1"}||{"x": 0, "y": 0',  # 截断
            _line("COMPONENT", "c2", {"x": 2}),
        ],
    )
    docs = parse_documents(path)
    assert docs[0].bad_lines == 1
    assert "c1" in docs[0].elements and "c2" in docs[0].elements

    import pytest

    with pytest.raises(ValueError):
        parse_documents(path, strict=True)


def test_attr_lookup_compatible_with_empty_body_marker(tmp_path: Path) -> None:
    """行尾多余竖线、空体 ATTR 都不应抛错。"""
    path = _write(
        tmp_path,
        [
            _dochead("u1"),
            _line("ATTR", "a1", {"key": "Designator", "value": "J1", "parentId": "c1"}),
            _line("ATTR", "a2", None),
        ],
    )
    doc = parse_documents(path)[0]
    assert doc.attr_value("c1", "Designator") == "J1"
    assert doc.attr_value("c1", "Missing") is None
