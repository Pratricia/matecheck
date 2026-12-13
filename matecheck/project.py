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

    def sheet_files(self) -> list[Path]:
        """所有可解析的原理图页。

        优先按清单映射（`profile.sheets` → `sch/<图名>/<页名>.esch2`）；
        映射不成立时退化为 **glob `sch/**/*.esch2`**——真实工程里确实存在
        清单与文件不严格对应的写法，缺了兜底会整体解析不到。
        """
        out = [s.path for s in self.sheets() if s.path is not None]
        if not out and (self.root / "sch").is_dir():
            out = sorted((self.root / "sch").rglob("*.esch2"))
        return out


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
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{manifest_path.name} 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: {exc}"
        ) from exc
    if not isinstance(manifest, dict):
        raise ValueError(f"{manifest_path.name} 顶层不是 JSON 对象，无法按 folder 格式解析")
    return Project(root=root, manifest_path=manifest_path, manifest=manifest)
