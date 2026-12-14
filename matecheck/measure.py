"""接插件在位测量表。

回答"插着板子、不拆，每一针该是多少"，而不是"哪块板坏了"。
期望值只从**网络名**推导（5V/3V3/GND/信号），不做供电路径分析；
无法确定的针明确写"需示波器/无法判定"，不猜。
"""

from __future__ import annotations

from dataclasses import dataclass

from .mate import is_ground, voltage_of
from .spec import ConnectorSpec, build_specs
from .project import Project


@dataclass(slots=True)
class MeasureRow:
    pin: str
    left_net: str | None
    right_net: str | None
    expected: str
    method: str


@dataclass(slots=True)
class MeasureTable:
    connector: str
    left: str
    right: str
    rows: list[MeasureRow]
    notes: list[str]


def _expected(net: str | None) -> tuple[str, str]:
    if not net:
        return "未连接", "无需测量"
    if is_ground(net):
        return "0 V", "万用表 · 通断/直流"
    v = voltage_of(net)
    if v is not None:
        return f"{v:.2f} V ±5%", "万用表 · 直流电压"
    return "逻辑电平（高/低）", "示波器或逻辑分析仪"


def build_table(left: Project, right: Project, connector: str | None = None) -> MeasureTable:
    ls, li = build_specs(left)
    rs, ri = build_specs(right)
    notes = [f"{left.name}: {x}" for x in li] + [f"{right.name}: {x}" for x in ri]

    if connector:
        ls = [s for s in ls if s.designator.upper() == connector.upper()]
        rs = [s for s in rs if s.designator.upper() == connector.upper()]
    if not ls or not rs:
        raise ValueError("两侧都要找得到连接器，用 --connector 指定位号")
    if len(ls) > 1 or len(rs) > 1:
        raise ValueError("连接器不唯一，用 --connector 指定位号")

    lspec: ConnectorSpec = ls[0]
    rspec: ConnectorSpec = rs[0]
    rmap = {p.number: p for p in rspec.pins}

    rows: list[MeasureRow] = []
    for lp in lspec.pins:
        rp = rmap.get(lp.number)
        rnet = rp.net if rp else None
        # 以"有网名的一侧"为准推导期望值；两侧都有名时取电源侧
        primary = lp.net or rnet
        if lp.net and rnet and voltage_of(lp.net) is None and voltage_of(rnet) is not None:
            primary = rnet
        expected, method = _expected(primary)
        rows.append(MeasureRow(lp.number, lp.net, rnet, expected, method))

    if any(r.expected == "逻辑电平（高/低）" for r in rows):
        notes.append("信号针只给电平性质，具体波形/频率需查器件手册，本工具不做时序判定")
    if any(r.right_net is None for r in rows):
        notes.append("存在单边悬空针：若为设计意图，测量时忽略；否则先补连接")

    return MeasureTable(connector=lspec.designator, left=left.name, right=right.name, rows=rows, notes=notes)


def render(table: MeasureTable) -> str:
    out = [f"# 接插件在位测量表：{table.connector}", ""]
    out.append(f"板卡：{table.left} ↔ {table.right}")
    out.append("")
    out.append("> 怎么用：插着板子量，不用拆。**先测电源针**（确认 5V/3.3V 到没到），再测地，最后测信号。")
    out.append("")

    order = {"电源": 0, "地": 1, "信号": 2, "未连接": 3}
    from .spec import classify

    ranked = sorted(table.rows, key=lambda r: order.get(classify(r.left_net or r.right_net), 9))
    first = [r.pin for r in ranked if classify(r.left_net or r.right_net) in ("电源", "地")][:3]
    if first:
        out.append(f"**建议先测这几针**：{'、'.join('第 ' + p + ' 针' for p in first)}")
        out.append("")

    out.append("| 针 | 左 | 右 | 期望值 | 测量方法 |")
    out.append("|---:|---|---|---|---|")
    for r in table.rows:
        out.append(f"| {r.pin} | {r.left_net or '—'} | {r.right_net or '—'} | {r.expected} | {r.method} |")
    out.append("")
    out.append("> 期望值由网络名推导，未做供电路径分析。实测与期望不符时，先确认探针位置，再查供电路径。")
    out.append("")
    out.append("## 读数不对怎么办")
    out.append("")
    out.append("| 现象 | 先查什么 |")
    out.append("|---|---|")
    out.append("| 电源针 0 V | 上一级是否供电、保险丝/磁珠是否断开、使能脚是否拉高 |")
    out.append("| 电源针偏低或偏高 | 负载是否短路、限流是否触发、稳压器是否工作 |")
    out.append("| 地针不通（断电测） | 连接器接触、焊盘、共地螺丝 |")
    out.append("| 信号针一直是同一个电平 | 上拉/下拉、使能、对端器件是否上电 |")
    out.append("| 差分两针电压明显不对称 | 是否接反极性、终端电阻是否装 |")
    out.append("")
    out.append("量到异常先别反复插拔：记下针号与读数，回到 `mate` 报告里查这一针的判定，再决定改线还是改板。")
    if table.notes:
        out += ["", "## 备注"] + [f"- {n}" for n in table.notes]
    return "\n".join(out)
