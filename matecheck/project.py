"""`.eprj3` 工程容器。

实测结构（format: "folder"）：

    <工程>.eprj3              # JSON 清单（profile 里有 schematics / sheets / pcbs 映射）
    sch/<原理图名>/<页>.esch2  # 原理图页
    pcb/<板名>.epcb2           # PCB 文档
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class Sheet:
    uuid: str
    title: str
    schematic_uuid: str
    path: Path | None = None


@dataclass(slots=True)
class Project:
    root: Path
    manifest_path: Path
    manifest: dict[str, Any]

    @property
    def name(self) -> str:
        return str(self.manifest.get("name", self.root.stem))

    def sheets(self) -> list[Sheet]:
        profile = self.manifest.get("profile") or {}
        raw_sheets = profile.get("sheets") or {}
        schematics = profile.get("schematics") or {}

        out: list[Sheet] = []
        for uuid, info in raw_sheets.items():
            sch_uuid = str(info.get("schematic_uuid", ""))
            sch_name = str((schematics.get(sch_uuid) or {}).get("name", ""))
            title = str(info.get("title", ""))
            candidate = self.root / "sch" / sch_name / f"{title}.esch2" if sch_name and title else None
            out.append(
                Sheet(
                    uuid=str(uuid),
                    title=title,
                    schematic_uuid=sch_uuid,
                    path=candidate if candidate and candidate.is_file() else None,
                )
            )
        return out

    def pcb_files(self) -> list[Path]:
        return sorted((self.root / "pcb").glob("*.epcb2")) if (self.root / "pcb").is_dir() else []


def load(path: str | Path) -> Project:
    """接受工程目录，或目录里的 .eprj3 清单文件。"""
    p = Path(path)
    if p.is_dir():
        candidates = sorted(p.glob("*.eprj3"))
        if not candidates:
            raise FileNotFoundError(f"{p} 下没有 .eprj3 清单")
        manifest_path = candidates[0]
        root = p
    else:
        manifest_path = p
        root = p.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    return Project(root=root, manifest_path=manifest_path, manifest=manifest)
