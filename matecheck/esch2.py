"""esch2 文档解析：嘉立创EDA专业版原理图页 / 符号库文档。

文件是一份**追加日志**，不是快照：
  - 每行一条记录，形如 ``{"type":"WIRE","ticket":1,"id":"x"}||{"...":...}|``
  - 记录体为空 == 删除该 id（墓碑）
  - 一个文件里可以有多个 DOCHEAD，各自是一份独立文档（页面或器件符号）
  - 同一 id 后出现新体 == 更新

因此必须按文件顺序回放，才能得到"某时刻的存活元素"。
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator


@dataclass(slots=True)
class RawRecord:
    type: str
    id: str
    body: dict[str, Any] | None  # None == 空体（墓碑）


@dataclass(slots=True)
class Document:
    """一个 DOCHEAD 块及其后续记录。"""

    uuid: str
    doc_type: str
    title: str = ""
    bad_lines: int = 0
    """解析失败被跳过的行数（截断文件、跨行字符串等）。"""
    """按文件顺序回放后的存活元素：id -> (type, body)。"""
    elements: dict[str, tuple[str, dict[str, Any]]] = field(default_factory=dict)
    order: list[str] = field(default_factory=list)

    def by_type(self, type_name: str) -> Iterator[tuple[str, dict[str, Any]]]:
        for eid in self.order:
            t, body = self.elements[eid]
            if t == type_name:
                yield eid, body

    def attrs_of(self, parent_id: str) -> Iterator[tuple[str, dict[str, Any]]]:
        """某元素上挂的全部 ATTR。"""
        for eid in self.order:
            t, body = self.elements[eid]
            if t == "ATTR" and body.get("parentId") == parent_id:
                yield eid, body

    def attr_value(self, parent_id: str, key: str) -> Any:
        for _, body in self.attrs_of(parent_id):
            if body.get("key") == key:
                return body.get("value")
        return None


def _split_line(line: str) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """把一行拆成 head / body。容忍尾部多余的竖线。"""
    idx = line.find("||")
    head_raw = line if idx < 0 else line[:idx]
    body_raw = "" if idx < 0 else line[idx + 2 :].rstrip("|")
    head = json.loads(head_raw)
    body = json.loads(body_raw) if body_raw.strip() else None
    return head, body


def iter_records(text: str) -> Iterator[RawRecord]:
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            head, body = _split_line(line)
        except json.JSONDecodeError as exc:  # 坏行不吞掉，带上行号
            raise ValueError(f"第 {lineno} 行不是合法记录: {exc}") from exc
        rid = head.get("id")
        yield RawRecord(
            type=str(head.get("type", "")),
            id="" if rid is None else str(rid),
            body=body,
        )


def parse_documents(path: str | Path, strict: bool = False) -> list[Document]:
    """解析一个 esch2 文件，回放成若干存活文档。

    `strict=False`（默认）时跳过无法解析的行并累加 `bad_lines`——
    真实工程里存在被截断或含跨行字符串的文件，不能因为一行就整体失败。
    """
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    docs: list[Document] = []
    by_uuid: dict[str, Document] = {}
    cur: Document | None = None

    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            head, body = _split_line(line)
        except json.JSONDecodeError as exc:
            if strict:
                raise ValueError(f"第 {lineno} 行不是合法记录: {exc}") from exc
            if cur is not None:
                cur.bad_lines += 1
            continue

        rec = RawRecord(
            type=str(head.get("type", "")),
            id="" if head.get("id") is None else str(head.get("id")),
            body=body,
        )

        if rec.type == "DOCHEAD":
            b = rec.body or {}
            uuid = str(b.get("uuid", f"doc{len(docs)}"))
            # 云工程日志会用多个 DOCHEAD 续写同一文档：按 uuid 合并，不能各算一份
            cur = by_uuid.get(uuid)
            if cur is None:
                cur = Document(uuid=uuid, doc_type=str(b.get("docType", "")))
                by_uuid[uuid] = cur
                docs.append(cur)
            elif not cur.doc_type:
                cur.doc_type = str(b.get("docType", ""))
            continue
        if cur is None:
            continue

        if rec.type == "META" and rec.body and not cur.title:
            cur.title = str(rec.body.get("title", ""))

        if rec.body is None:  # 墓碑
            if rec.id in cur.elements:
                del cur.elements[rec.id]
                cur.order.remove(rec.id)
            continue

        if rec.id not in cur.elements:
            cur.order.append(rec.id)
        cur.elements[rec.id] = (rec.type, rec.body)

    return docs
