"""工程容器的鲁棒性测试：清单映射失效时用 glob 兜底、坏清单给明确报错。"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from matecheck import analyze, project


def _write_manifest(root: Path, name: str, payload: dict) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{name}.eprj3"
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return path


def test_fallback_glob_when_profile_mapping_broken(tmp_path: Path) -> None:
    """清单里的图名与磁盘目录不一致时，仍应找到并解析页面。"""
    root = tmp_path / "proj"
    _write_manifest(
        root,
        "proj",
        {
            "name": "proj",
            "format": "folder",
            "profile": {
                "schematics": {"s1": {"uuid": "s1", "name": "不存在的图名"}},
                "sheets": {"p1": {"uuid": "p1", "title": "不存在的页名", "schematic_uuid": "s1"}},
            },
        },
    )
    # 磁盘上真实存在的页面，与清单不一致
    real = root / "sch" / "Actual" / "Sheet1.esch2"
    real.parent.mkdir(parents=True, exist_ok=True)
    real.write_text(
        "\n".join(
            [
                '{"type":"DOCHEAD","ticket":1,"id":"x"}||{"uuid":"page1","docType":"SCH_PAGE"}|',
                '{"type":"META","ticket":1,"id":"META"}||{"title":"Sheet1"}|',
            ]
        ),
        encoding="utf-8",
    )

    proj = project.load(root)
    assert proj.sheet_files() == [real]
    rep = analyze.doctor(proj)
    assert rep.docs == 1


def test_bad_manifest_raises_clear_error(tmp_path: Path) -> None:
    root = tmp_path / "bad"
    root.mkdir()
    (root / "bad.eprj3").write_text('{"a":1}||{"b":2}', encoding="utf-8")
    with pytest.raises(ValueError) as exc:
        project.load(root)
    assert "不是有效的 .eprj3 清单" in str(exc.value)


def test_missing_manifest_raises(tmp_path: Path) -> None:
    root = tmp_path / "empty"
    root.mkdir()
    with pytest.raises(FileNotFoundError):
        project.load(root)
