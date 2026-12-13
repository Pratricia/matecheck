"""接口规格书：把连接器逐针信息整理成可读表。"""

from __future__ import annotations

from dataclasses import dataclass

from .analyze import Component, is_connector
from .esch2 import Document, parse_documents
from .pins import ResolvedPin, resolve_pins
from .project import Project

# 网络名 → 粗略分类，用于规格书里给人看
_POWER_HINTS = ("VCC", "VDD", "5V", "3V3", "3.3V", "1V8", "VBUS", "VBAT", "VIN", "PWR", "+")
_GROUND_HINTS = ("GND", "AGND", "DGND", "EARTH")
_INPUT_HINTS = ("IN", "RX", "SDA", "MISO", "INT", "ADC")


@dataclass(slots=True)
class ConnectorSpec:
    designator: str
    device: str
    footprint: str
    pins: list[ResolvedPin]
    resolved: int
    landed: int
    total: int


def classify(net: str | None) -> str:
    if not net:
        return "未连接"
    up = net.upper()
    if any(h in up for h in _GROUND_HINTS):
        return "地"
    if any(h in up for h in _POWER_HINTS):
        return "电源"
    if any(h in up for h in _INPUT_HINTS):
        return "输入"
    return "信号"


def build_specs(project: Project) -> tuple[list[ConnectorSpec], list[str]]:
    pages: list[Document] = []
    for sheet in project.sheets():
        if sheet.path is not None:
            pages.extend(d for d in parse_documents(sheet.path) if d.doc_type == "SCH_PAGE")

    issues: list[str] = []
    specs: list[ConnectorSpec] = []

    for page in pages:
        symbol_by_uuid = {}
        for sheet in project.sheets():
            if sheet.path is not None:
                for d in parse_documents(sheet.path):
                    if d.doc_type == "SYMBOL":
                        symbol_by_uuid[d.uuid] = d

        pin_map, pin_issues = resolve_pins(page, symbol_by_uuid)

        from .analyze import build_components, is_mechanical  # 局部导入避免环

        comps = build_components(page)
        mechanical = {c.designator for c in comps if c.designator and is_mechanical(c)}
        issues.extend(
            i for i in pin_issues
            if not any(i.startswith(f"{d}:") for d in mechanical)
        )

        for comp in comps:
            if not comp.designator or not is_connector(comp):
                continue
            pins = pin_map.get(comp.element_id, [])
            resolved = sum(1 for p in pins if p.net)
            landed = sum(1 for p in pins if p.landed)
            specs.append(
                ConnectorSpec(
                    designator=comp.designator,
                    device=comp.device,
                    footprint=comp.footprint,
                    pins=sorted(pins, key=lambda p: _pin_key(p.number)),
                    resolved=resolved,
                    landed=landed,
                    total=len(pins),
                )
            )
    return specs, issues


def _pin_key(number: str) -> tuple[int, str]:
    try:
        return (int(number), "")
    except (TypeError, ValueError):
        return (10**6, str(number))


def render_markdown(specs: list[ConnectorSpec], issues: list[str]) -> str:
    out: list[str] = ["# 接口规格书", ""]
    for spec in specs:
        out.append(f"## {spec.designator} · {spec.device or '未知器件'}")
        if spec.footprint:
            out.append(f"封装：`{spec.footprint}`")
        out.append(f"解析：{spec.resolved}/{spec.total} 针有网名（{spec.landed}/{spec.total} 针已连到导线）")
        out.append("")
        out.append("| 针 | 网络 | 分类 | 引脚名 |")
        out.append("|---:|---|---|---|")
        for p in spec.pins:
            out.append(f"| {p.number or '-'} | {p.net or '—'} | {classify(p.net)} | {p.name or '-'} |")
        out.append("")
    if issues:
        out.append("## 待确认")
        for i in issues:
            out.append(f"- {i}")
    return "\n".join(out)
