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


def build_specs(project: Project, sheet_paths: list[Path] | None = None) -> tuple[list[ConnectorSpec], list[str]]:
    paths = list(sheet_paths) if sheet_paths is not None else project.sheet_files()
    parsed: list[Document] = []
    for path in paths:
        parsed.extend(parse_documents(path))
    pages = [d for d in parsed if d.doc_type == "SCH_PAGE"]

    issues: list[str] = []
    specs: list[ConnectorSpec] = []
    symbol_by_uuid = {d.uuid: d for d in parsed if d.doc_type == "SYMBOL"}
    device_names = {d.uuid: d.title for d in parsed if d.doc_type == "DEVICE" and d.title}
    footprint_names = {d.uuid: d.title for d in parsed if d.doc_type == "FOOTPRINT" and d.title}
    symbol_by_name = {d.title: d for d in parsed if d.doc_type == "SYMBOL" and d.title}

    # 跨页收集：同一连接器的多单元可能分布在不同图纸，最后统一按位号合并
    groups: dict[str, list[tuple[object, list]]] = {}

    for page in pages:
        from .analyze import build_components, is_mechanical  # 局部导入避免环

        comps = build_components(page, device_names, footprint_names)
        device_of = {c.element_id: c.device for c in comps}
        pin_map, pin_issues = resolve_pins(page, symbol_by_uuid, symbol_by_name, device_of)

        mechanical = {c.designator for c in comps if c.designator and is_mechanical(c)}
        issues.extend(
            i for i in pin_issues
            if not any(i.startswith(f"{d}:") for d in mechanical)
        )

        for comp in comps:
            if not comp.designator or not is_connector(comp):
                continue
            groups.setdefault(comp.designator, []).append((comp, pin_map.get(comp.element_id, [])))

    for designator, entries in groups.items():
        merged: dict[str, object] = {}
        order: list[str] = []
        for _, entry_pins in entries:
            for p in entry_pins:
                key = p.number or f"@{p.x},{p.y}"
                if key not in merged:
                    order.append(key)
                    merged[key] = p
                elif merged[key].net is None and p.net:
                    merged[key] = p
        if not merged:
            continue
        base = entries[0][0]
        pins = [merged[k] for k in order]
        resolved = sum(1 for p in pins if p.net)
        landed = sum(1 for p in pins if p.landed)
        specs.append(
            ConnectorSpec(
                designator=designator,
                device=base.device,
                footprint=base.footprint,
                pins=sorted(pins, key=lambda p: _pin_key(p.number)),
                resolved=resolved,
                landed=landed,
                total=len(pins),
            )
        )
    return specs, issues


def net_index(project: Project) -> dict[str, list[tuple[str, str]]]:
    """网络名 → [(位号, 器件名)]，用于判断一条轨由哪块板产生。"""
    from .analyze import build_components  # 局部导入避免环

    paths = project.sheet_files()
    parsed: list[Document] = []
    for path in paths:
        parsed.extend(parse_documents(path))
    pages = [d for d in parsed if d.doc_type == "SCH_PAGE"]
    symbol_by_uuid = {d.uuid: d for d in parsed if d.doc_type == "SYMBOL"}
    device_names = {d.uuid: d.title for d in parsed if d.doc_type == "DEVICE" and d.title}
    footprint_names = {d.uuid: d.title for d in parsed if d.doc_type == "FOOTPRINT" and d.title}
    symbol_by_name = {d.title: d for d in parsed if d.doc_type == "SYMBOL" and d.title}

    index: dict[str, list[tuple[str, str]]] = {}
    for page in pages:
        comps = build_components(page, device_names, footprint_names)
        device_of = {c.element_id: c.device for c in comps}
        pin_map, _ = resolve_pins(page, symbol_by_uuid, symbol_by_name, device_of)
        for comp in comps:
            if not comp.designator:
                continue
            for pin in pin_map.get(comp.element_id, []):
                if pin.net:
                    index.setdefault(pin.net, []).append((comp.designator, comp.device or ""))
    return index


def _pin_key(number: str) -> tuple[int, str]:
    try:
        return (int(number), "")
    except (TypeError, ValueError):
        return (10**6, str(number))


def render_markdown(specs: list[ConnectorSpec], issues: list[str]) -> str:
    issues = list(dict.fromkeys(issues))
    out: list[str] = ["# 接口规格书", ""]
    out.append("> 怎么用：对接前逐针核对；把这份表发给做对板的人，作为接口定义。")
    out.append("> 表中「网络」是设计意图，「引脚名」是器件符号上的名字，两者不一致时以网络为准。")
    out.append("")
    if specs:
        usable = [s for s in specs if s.resolved >= 2]
        out.append(
            f"共 **{len(specs)}** 个连接器、{sum(s.total for s in specs)} 针；"
            f"其中 **{len(usable)}** 个可用于对接检查（≥2 针有网名）。"
        )
        out.append("")
        short = [s for s in specs if s.resolved < s.total]
        if short:
            detail = "、".join(f"{s.designator} {s.resolved}/{s.total}" for s in short[:8])
            out.append(f"针数未全部解析：{detail}（这些针在对接检查里按「未命名」处理，不会被当成通过）")
            out.append("")
        if len(specs) > 1:
            best = max(specs, key=lambda s: (s.resolved, -s.total))
            out.append(f"先看 **{best.designator}**：它有 {best.resolved} 针有网名，是这份工程里最完整的接口。")
            out.append("")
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
