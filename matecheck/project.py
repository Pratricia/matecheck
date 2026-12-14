"""`.eprj3` 工程容器。

实测结构（format: "folder"）：

    <工程>.eprj3              # JSON 清单（profile 里有 schematics / sheets / pcbs 映射）
    sch/<原理图名>/<页>.esch2  # 原理图页
    pcb/<板名>.epcb2           # PCB 文档
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class Sheet:
    uuid: str
    title: str
    schematic_uuid: str
    path: Path | None = None


@dataclass(slots=True)
class Board:
    uuid: str
    title: str
    sheets: list[Path] = field(default_factory=list)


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

    def boards(self) -> list[Board]:
        """按清单里的 `profile.boards` 分板，每块板带上它自己的原理图页。

        清单结构：`boards{uuid,title}` → `schematics{uuid,name,board}` → `sheets{schematic_uuid}`。
        没有 `boards` 的工程返回空列表，调用方退回单板处理。
        """
        profile = self.manifest.get("profile") or {}
        schematics = profile.get("schematics") or {}
        raw_boards = profile.get("boards") or {}

        by_board: dict[str, list[Path]] = {}
        for sheet in self.sheets():
            if sheet.path is None:
                continue
            board_uuid = str((schematics.get(sheet.schematic_uuid) or {}).get("board") or "")
            by_board.setdefault(board_uuid, []).append(sheet.path)

        out: list[Board] = []
        for uuid, info in raw_boards.items():
            out.append(Board(uuid=str(uuid), title=str(info.get("title", "")), sheets=by_board.get(str(uuid), [])))

        # 清单没登记但确实有图纸的 board（少数工程），补上以免丢数据
        known = {b.uuid for b in out}
        for board_uuid, sheets in by_board.items():
            if board_uuid and board_uuid not in known:
                out.append(Board(uuid=board_uuid, title=board_uuid, sheets=sheets))
        return out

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


def load(path: str | Path, _depth: int = 0) -> Project:
    """接受工程目录、目录里的 .eprj3 清单，或**打包成 ZIP 的 .eprj3**。"""
    p = Path(path)
    if p.is_dir():
        candidates = sorted(p.glob("*.eprj3"))
        if not candidates:
            raise FileNotFoundError(f"{p} 下没有 .eprj3 清单")
        manifest_path = candidates[0]
        root = p
    else:
        raw = p.read_bytes()
        if raw[:2] == b"PK" and _depth < 2:
            # 打包成 ZIP 的工程：解到临时目录再按目录工程处理（不改动原文件）
            import io
            import tempfile
            import zipfile

            tmp = Path(tempfile.mkdtemp(prefix="matecheck_zip_"))
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                z.extractall(tmp)
            inner = sorted(tmp.rglob("*.eprj3"))
            if not inner:
                # 有些打包工程用 project.json 当清单
                inner = sorted(tmp.rglob("project.json")) or sorted(tmp.rglob("*.json"))
            if not inner:
                raise ValueError(f"{p.name} 是 ZIP，但里面没有清单文件")
            return load(inner[0], _depth + 1)
        manifest_path = p
        root = p.parent
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError:
        # 少数工程清单是 GBK 编码
        try:
            manifest = json.loads(manifest_path.read_text(encoding="gbk"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"{manifest_path.name} 编码无法识别: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{manifest_path.name} 不是有效的 .eprj3 清单（可能是旧版 epro/epro2 或指针文件）: {exc}"
        ) from exc
    if not isinstance(manifest, dict):
        raise ValueError(f"{manifest_path.name} 顶层不是 JSON 对象，无法按 folder 格式解析")
    return Project(root=root, manifest_path=manifest_path, manifest=manifest)
