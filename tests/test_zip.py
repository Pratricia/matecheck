"""ZIP 形态工程的加载：清单可能是 .eprj3，也可能是 project.json。"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from matecheck.project import load
from matecheck.spec import build_specs


def _sheet() -> str:
    return "\n".join(
        [
            '{"type":"DOCHEAD","ticket":1,"id":"x"}||{"uuid":"page1","docType":"SCH_PAGE"}|',
            '{"type":"META","ticket":1,"id":"META"}||{"title":"P1"}|',
        ]
    )


def test_zip_with_project_json(tmp_path: Path) -> None:
    archive = tmp_path / "packed.eprj3"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("project.json", json.dumps({"name": "packed", "format": "folder"}))
        z.writestr("sch/sheet1.esch2", _sheet())

    proj = load(archive)
    assert proj.name == "packed"
    assert len(proj.sheet_files()) == 1
    build_specs(proj)  # 不抛异常即可


def test_zip_with_eprj3_manifest(tmp_path: Path) -> None:
    archive = tmp_path / "packed2.eprj3"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("inner.eprj3", json.dumps({"name": "inner", "format": "folder"}))
        z.writestr("sch/S/P1.esch2", _sheet())
    proj = load(archive)
    assert proj.name == "inner"
    assert len(proj.sheet_files()) == 1
