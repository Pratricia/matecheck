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
import re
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


def _scan_json(text: str, start: int) -> int:
    """从 start 处的 `{` 开始，返回配对 `}` 之后的位置（跳过字符串内的括号）。"""
    depth = 0
    i = start
    in_str = False
    escaped = False
    n = len(text)
    while i < n:
        ch = text[i]
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
        else:
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return i + 1
        i += 1
    raise ValueError("未闭合的 JSON 记录")


_REC_START = re.compile(r'\{\s*"type"\s*:\s*"')


def iter_text_records(text: str, errors: list[int] | None = None) -> Iterator[RawRecord]:
    """按记录边界扫描，而不是按行。

    云工程日志会把两条记录写在同一行（`}{"type":...`），按行切会丢掉后一条；
    不同工具写出的 JSON 有没有空格也不一致，所以起点用正则匹配。
    某条记录坏掉时跳过它并重新对齐到下一条，`errors` 收集出错位置。
    """
    i = 0
    n = len(text)
    while True:
        m = _REC_START.search(text, i)
        if not m:
            return
        j = m.start()
        try:
            end = _scan_json(text, j)
            head = json.loads(text[j:end])
        except (ValueError, json.JSONDecodeError):
            if errors is not None:
                errors.append(j)
            i = j + 1
            continue
        k = end
        body = None
        if text.startswith("||", k):
            k += 2
            if k < n and text[k] == "{":
                try:
                    e = _scan_json(text, k)
                    body = json.loads(text[k:e])
                    k = e
                except (ValueError, json.JSONDecodeError):
                    if errors is not None:
                        errors.append(k)
                    i = j + 1
                    continue
        while k < n and text[k] == "|":
            k += 1
        rid = head.get("id")
        yield RawRecord(
            type=str(head.get("type", "")),
            id="" if rid is None else str(rid),
            body=body,
        )
        i = k


def parse_documents(path: str | Path, strict: bool = False) -> list[Document]:
    """解析一个 esch2 文件，回放成若干存活文档。

    记录按 **JSON 花括号边界** 扫描（云日志会把两条记录写在同一行）。
    `strict=False`（默认）时跳过无法解析的记录并累加 `bad_lines`。
    """
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    docs: list[Document] = []
    by_uuid: dict[str, Document] = {}
    cur: Document | None = None

    records: list[RawRecord] = []
    errors: list[int] = []
    for rec in iter_text_records(text, errors):
        records.append(rec)
    bad = len(errors)
    if bad and strict:
        raise ValueError(f"有 {bad} 条记录无法解析（文件可能被截断）")

    for rec in records:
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

    if bad:
        if docs:
            docs[-1].bad_lines += bad
        else:
            d = Document(uuid="__bad__", doc_type="", bad_lines=bad)
            docs.append(d)
    return docs
