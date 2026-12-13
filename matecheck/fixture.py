"""最小工程生成器。

用来造测试夹具：给定连接器的针表，生成一个能被我方解析器读取的
`.eprj3` 目录工程（清单 + 一个 SYMBOL 文档 + 一个 SCH_PAGE）。

生成的文件结构刻意与真实工程一致：
- SYMBOL 文档：PART + 每个引脚一个 PIN + Pin Number/Pin Name 属性
- SCH_PAGE 文档：COMPONENT 实例 + 每个引脚一根导线（WIRE + LINE + NET）
"""

from __future__ import annotations

import json
import math
from pathlib import Path

PIN_PITCH = 20.0


def _rec(rec_type: str, rid: str, body: dict | None) -> str:
    head = json.dumps({"type": rec_type, "ticket": 1, "id": rid}, ensure_ascii=False)
    payload = json.dumps(body, ensure_ascii=False) if body is not None else ""
    return f"{head}||{payload}|"


def build_project(
    root: Path,
    name: str,
    designator: str,
    pins: list[tuple[str, str, str]],
    device: str = "HX PZ2.54-1x4P ZZ",
    rotation: float = 0.0,
) -> Path:
    """pins: [(针号, 网络名, 引脚名)]。返回工程目录。"""
    root.mkdir(parents=True, exist_ok=True)
    sch_dir = root / "sch" / "Main"
    sch_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "name": name,
        "format": "folder",
        "profile": {
            "schematics": {"sch1": {"uuid": "sch1", "name": "Main"}},
            "sheets": {
                "sheet1": {"uuid": "sheet1", "title": "P1", "schematic_uuid": "sch1", "zIndex": 1}
            },
            "pcbs": {},
        },
    }
    (root / f"{name}.eprj3").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lines: list[str] = []

    # ---- SYMBOL 文档 ----
    lines += [
        _rec("DOCHEAD", "x", {"uuid": "sym1", "docType": "SYMBOL", "editVersion": "4.1.117"}),
        _rec("META", "META", {"title": device, "docType": 2}),
        _rec("PART", "part1", {"title": part_title(device), "BBOX": [-40, -10, 40, 10]}),
    ]
    for i, (number, _net, pin_name) in enumerate(pins):
        x = (i - (len(pins) - 1) / 2) * PIN_PITCH
        pid = f"p{i + 1}"
        lines.append(_rec("PIN", pid, {"x": x, "y": 0, "length": 10, "rotation": 90, "display": True}))
        lines.append(_rec("ATTR", f"{pid}n", {"key": "Pin Number", "value": number, "parentId": pid}))
        lines.append(_rec("ATTR", f"{pid}m", {"key": "Pin Name", "value": pin_name, "parentId": pid}))

    # ---- SCH_PAGE 文档 ----
    lines += [
        _rec("DOCHEAD", "y", {"uuid": "page1", "docType": "SCH_PAGE", "editVersion": "4.1.117"}),
        _rec("META", "META", {"title": "P1", "docType": 20}),
        _rec("COMPONENT", "c1", {"x": 0, "y": 0, "rotation": rotation, "isMirror": False}),
        _rec("ATTR", "c1d", {"key": "Designator", "value": designator, "parentId": "c1"}),
        _rec("ATTR", "c1s", {"key": "Symbol", "value": "sym1", "parentId": "c1"}),
        _rec("ATTR", "c1p", {"key": "Type", "value": "排针", "parentId": "c1"}),
    ]
    a = math.radians(rotation)
    ca, sa = math.cos(a), math.sin(a)
    for i, (number, net, pin_name) in enumerate(pins):
        x0 = (i - (len(pins) - 1) / 2) * PIN_PITCH
        x = x0 * ca
        y = x0 * sa
        wid = f"w{i + 1}"
        lines += [
            _rec("WIRE", wid, {"zIndex": 5 + i}),
            _rec("ATTR", f"{wid}n", {"key": "NET", "value": net, "parentId": wid}),
            _rec("LINE", f"l{i + 1}", {
                "startX": x, "startY": y, "endX": x, "endY": y + 20,
                "lineGroup": wid, "yAxisDirection": "up",
            }),
        ]

    (sch_dir / "P1.esch2").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return root


def part_title(device: str) -> str:
    return f"{device}.1"


if __name__ == "__main__":  # 手动生成参考夹具
    base = Path(__file__).resolve().parent.parent / "fixtures"
    build_project(
        base / "good_main", "good_main", "J1",
        [("1", "+5V", "VBUS"), ("2", "GND", "GND"), ("3", "UART1_TX", "PA9"), ("4", "UART1_RX", "PA10")],
    )
    build_project(
        base / "good_base", "good_base", "J1",
        [("1", "+5V", "VIN"), ("2", "GND", "GND"), ("3", "UART1_RX", "PB10"), ("4", "UART1_TX", "PB11")],
    )
    build_project(
        base / "bad_power_main", "bad_power_main", "J1",
        [("1", "+5V", "VBUS"), ("2", "GND", "GND"), ("3", "UART1_TX", "PA9"), ("4", "UART1_RX", "PA10")],
    )
    build_project(
        base / "bad_power_base", "bad_power_base", "J1",
        [("1", "+3V3", "VIN"), ("2", "GND", "GND"), ("3", "UART1_RX", "PB10"), ("4", "UART1_TX", "PB11")],
    )
    print("fixtures written:", base)
