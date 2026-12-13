"""从存活元素里还原"器件 / 引脚 / 网络"。

这一层只做事实还原，不做判断。所有统计都返回值，方便 CLI 打印、也方便测试断言。
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from .esch2 import Document
from .project import Project


@dataclass(slots=True)
class Pin:
    number: str
    name: str
    net: str | None = None


@dataclass(slots=True)
class Component:
    designator: str
    device: str
    footprint: str
    doc_uuid: str
    element_id: str
    pins: list[Pin] = field(default_factory=list)
    attrs: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class DoctorReport:
    docs: int
    live_elements: int
    components: int
    components_with_designator: int
    distinct_nets: int
    net_parent_kinds: dict[str, int]
    connector_candidates: int
    notes: list[str] = field(default_factory=list)
    bad_lines: int = 0


_DEVICE_ATTR = ("Device", "Name")
_CONNECTOR_HINTS = ("PZ", "PH", "XH", "ZH", "HDR", "HEADER", "CONN", "TYPE-C", "USB", "FPC", "排针", "排母", "座")
_UUID_RE = re.compile(r"^[0-9a-f]{16}$")


def _json_field(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    if value.strip() in ("", "None", "null", "[]", "{}"):
        return ""
    try:
        parsed = json.loads(value)
        if isinstance(parsed, dict):
            return str(parsed.get("name") or "")
    except json.JSONDecodeError:
        return value
    return ""


def _json_obj(value: Any) -> dict[str, Any]:
    if not isinstance(value, str) or value.strip() in ("", "None", "null"):
        return {}
    try:
        parsed = json.loads(value)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        return {}
    return {}


def _device_name(attrs: dict[str, str], device_names: dict[str, str]) -> str:
    """器件名：DeviceName.uuid / Device 属性 uuid → DEVICE 文档标题；再退到型号与品类。"""
    for key in ("DeviceName",):
        uuid = str(_json_obj(attrs.get(key)).get("uuid") or "")
        if uuid and uuid in device_names:
            return device_names[uuid]
    device_uuid = str(attrs.get("Device") or "").strip()
    if device_uuid and device_uuid in device_names:
        return device_names[device_uuid]
    named = _json_field(attrs.get("DeviceName")) or _json_field(attrs.get("Name"))
    if named and not named.startswith("="):
        return named
    return str(attrs.get("Manufacturer Part") or attrs.get("LCSC Part Name") or attrs.get("Type") or device_uuid)


def build_components(doc: Document, device_names: dict[str, str] | None = None,
                     footprint_names: dict[str, str] | None = None) -> list[Component]:
    """页面文档里的元件实例：COMPONENT + 挂在它身上的 ATTR。"""
    device_names = device_names or {}
    footprint_names = footprint_names or {}
    out: list[Component] = []
    for eid, body in doc.by_type("COMPONENT"):
        body_attrs = {str(k): ("" if v is None else str(v)) for k, v in (body.get("attrs") or {}).items()}
        page_attrs = {
            str(k): ("" if v is None else str(v))
            for k, v in ((b.get("key"), b.get("value")) for _, b in doc.attrs_of(eid))
            if k
        }
        attrs = {**body_attrs, **page_attrs}
        designator = str(attrs.get("Designator") or "").strip()
        device = _device_name(attrs, device_names)
        fp_uuid = str(_json_obj(attrs.get("FootprintName")).get("uuid") or "")
        footprint = footprint_names.get(fp_uuid, "") or _json_field(attrs.get("FootprintName")) or str(
            attrs.get("Supplier Footprint") or attrs.get("Footprint") or ""
        )
        out.append(
            Component(
                designator=designator,
                device=device,
                footprint=footprint,
                doc_uuid=doc.uuid,
                element_id=eid,
                attrs=attrs,
            )
        )
    return out


def net_labels(doc: Document) -> list[tuple[str, str]]:
    """(挂载点 id, 网络名)。挂载点可能是引脚、导线或网络标签。"""
    out: list[tuple[str, str]] = []
    for eid, body in doc.by_type("ATTR"):
        if body.get("key") != "NET":
            continue
        value = str(body.get("value") or "").strip()
        if value:
            out.append((str(body.get("parentId") or ""), value))
    return out


def attach_pins(doc: Document, components: list[Component]) -> None:
    """把 Pin Name / Pin Number 挂到元件上；NET 直挂引脚的尝试也在这里。"""
    by_element = {c.element_id: c for c in components}
    for eid, body in doc.by_type("ATTR"):
        parent = str(body.get("parentId") or "")
        key = body.get("key")
        if key not in ("Pin Name", "Pin Number", "NET"):
            continue
        owner = by_element.get(parent)
        if owner is None:
            continue
        # parent 指向引脚（简化路径）：同 id 的 PIN 元素
        pin_el = doc.elements.get(str(body.get("id") or ""))
        if pin_el is None:
            continue
        pin_type, pin_body = pin_el
        if pin_type != "PIN":
            continue
        idx = len(owner.pins)
        if idx >= 0:
            owner.pins.append(Pin(number="", name="", net=None))


def is_mechanical(component: Component) -> bool:
    """螺丝/安装孔/定位柱这类没有电气连接的器件。"""
    hay = f"{component.device} {component.footprint} {component.attrs.get('Type', '')}"
    markers = ("SCREW", "HOLE", "MOUNT", "NUT", "STANDOFF", "螺丝", "螺母", "定位柱", "安装孔")
    return any(m.upper() in hay.upper() for m in markers)


_CONN_STRONG = re.compile(
    r"DIMM|SODIMM|HEADER|HDR|RJ45|SATA|PCIE|HDMI|TYPE-?C|FPC|WAFER|"
    r"(XH|PH|ZH|GH|SH|MX|PZ)\d+\.\d+|"  # XH2.54 / GH1.25 这类系列名（带间距）
    r"排针|排母|端子|插座|接线座",
    re.I,
)
_CONN_WEAK = re.compile(
    r"USB|MICRO-?USB|CONN|PZ|PH\d|XH\d|ZH\d|\d\.\d{1,2}\s*MM",
    re.I,
)
_CONN_DESIG = re.compile(
    r"^(J|CN|CON|X|DIMM|PCIE|SATA|HDMI|LAN|RJ45|AUDIO|FAN|ATX|DEBUG|DC|SIM|TF|SD)(?=\d|_)",
    re.I,
)
# IC / 模块的位号前缀：名字里带 USB 也不能当连接器
_IC_DESIG = re.compile(r"^(U|Q|IC|D|L|Y)\d", re.I)


def is_connector(component: Component) -> bool:
    """三条独立证据，满足其一即可：

    1. 属性路径：`Type` / `LCSC Part Name` 明确是连接器类
    2. 结构路径：连接器位号（J/CN/DIMM/HDMI…）+ 名称含结构词
    3. 名称路径：名称是强结构词（HEADER / DIMM / RJ45 / 排针…），且位号不是 IC

    真实工程里写法很杂：`USB_C`、`HDR_2P`、`2.54mm 1*2P`、`DDR4_1`、`HEADER 2X5 2.54MM`。
    """
    kind = f"{component.attrs.get('Type', '')} {component.attrs.get('LCSC Part Name', '')}".upper()
    if any(h in kind for h in ("排针", "排母", "连接器", "简牛", "端子", "插座", "FPC", "TYPE-C", "USB-C")):
        return True

    name = f"{component.device} {component.footprint}"
    designator = component.designator or ""
    # 名字本身就是强结构词（SODIMM / HEADER / RJ45…）：位号是什么都认
    if _CONN_STRONG.search(name):
        return True
    # 弱线索（USB / PZ / 2.54mm）：要求连接器位号，且不能是 IC 位号
    if _CONN_WEAK.search(name) and _CONN_DESIG.match(designator):
        return True
    if _CONN_WEAK.search(name) and not _IC_DESIG.match(designator):
        return True
    return False


def doctor(project: Project) -> DoctorReport:
    docs_all: list[Document] = []
    from .esch2 import parse_documents  # 延迟导入，避免循环

    for path in project.sheet_files():
        docs_all.extend(parse_documents(path))

    components: list[Component] = []
    net_owner_kind: dict[str, int] = {}
    nets: set[str] = set()

    device_names = {d.uuid: d.title for d in docs_all if d.doc_type == "DEVICE" and d.title}
    footprint_names = {d.uuid: d.title for d in docs_all if d.doc_type == "FOOTPRINT" and d.title}

    for doc in docs_all:
        components.extend(build_components(doc, device_names, footprint_names))
        for parent_id, value in net_labels(doc):
            nets.add(value)
            kind = doc.elements.get(parent_id, ("(missing)", {}))[0]
            net_owner_kind[kind] = net_owner_kind.get(kind, 0) + 1

    page_components = [c for c in components if c.designator]
    connectors = [c for c in page_components if is_connector(c)]

    notes = []
    if not docs_all:
        notes.append("没有解析到任何原理图页，检查 profile.sheets 与 sch/ 目录是否对应")
    if page_components and not nets:
        notes.append("元件已还原但没有网络名，说明网络挂在几何元素上，需要几何连通解算")
    bad_lines = sum(d.bad_lines for d in docs_all)
    if bad_lines:
        notes.append(f"跳过 {bad_lines} 行无法解析的记录（文件可能被截断或含跨行字符串）")

    return DoctorReport(
        docs=len(docs_all),
        live_elements=sum(len(d.elements) for d in docs_all),
        components=len(components),
        components_with_designator=len(page_components),
        distinct_nets=len(nets),
        net_parent_kinds=dict(sorted(net_owner_kind.items(), key=lambda kv: -kv[1])),
        connector_candidates=len(connectors),
        notes=notes,
        bad_lines=bad_lines,
    )
