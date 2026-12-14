"""对接检查：两块板的连接器逐针对拍。

判定全部基于网络名与针位，不做猜测。规则：
  POWER_CONFLICT   两侧都是电源但电压不同
  POWER_TO_GROUND  电源对地
  POWER_TO_SIGNAL  电源/地对信号
  DIRECTION        同名方向的定向信号未交叉（TX↔TX）
  DIFF_POLARITY    差分对极性反（D+↔D-）
  OPEN_PIN         一侧有网络、另一侧悬空
  PIN_COUNT        针数不一致
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .spec import ConnectorSpec, build_specs
from .project import Project

_VOLT_RE = re.compile(r"(\d+)[Vv](\d+)?")
_ALIAS = {"VBUS": 5.0, "VIN": None, "VBAT": None}
_GROUND = ("GND", "AGND", "DGND", "EARTH")
_TX = ("TX", "TXD", "TXO", "DO", "MOSI", "SCL", "SCK", "SCLK", "SWCLK", "BCLK", "MCLK", "CLK", "CS", "SS", "SDO", "PWM", "LED")
_RX = ("RX", "RXD", "DI", "MISO", "SDA", "INT", "ADC", "SWDIO")
_WORD = re.compile(r"[A-Z]+")


@dataclass(slots=True)
class Finding:
    pin: str
    rule: str
    severity: str  # BLOCK / WARN
    left: str | None
    right: str | None
    message: str
    suggestion: str = ""


@dataclass(slots=True)
class MateReport:
    left: str
    right: str
    connector: str
    pins_compared: int
    findings: list[Finding] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    pins: list[tuple[str, str | None, str | None]] = field(default_factory=list)
    """全部比对过的针：(针号, 左网络, 右网络)。给解释层当事实用。"""

    @property
    def verdict(self) -> str:
        if any(f.severity == "BLOCK" for f in self.findings):
            return "不可直接对接"
        if self.findings:
            return "可以对接，但有风险"
        return "通过"


def voltage_of(net: str | None) -> float | None:
    if not net:
        return None
    up = net.upper()
    if up in _ALIAS:
        return _ALIAS[up]
    m = _VOLT_RE.search(up)
    if not m:
        return None
    whole, frac = m.group(1), m.group(2)
    return float(f"{whole}.{frac}") if frac else float(whole)


def is_ground(net: str | None) -> bool:
    if not net:
        return False
    up = net.upper()
    return any(h in up for h in _GROUND)


def direction(net: str | None) -> str | None:
    """从网络名判断方向。按大写单词切分，`UART1_TX`、`SWCLK`、`I2S_BCLK` 都能认。"""
    if not net:
        return None
    for token in _WORD.findall(net.upper()):
        if token in _TX:
            return "out"
        if token in _RX:
            return "in"
    return None


_SEG = re.compile(r"[_\-. ]+")


def counterpart(net: str, sign: str) -> str:
    """把网络名的极性记号翻过来：D+↔D-、DP↔DM、D0P↔D0N、+↔-。"""
    raw = net.strip()
    seg = _SEG.split(raw)[-1]
    up = seg.upper()
    if up.endswith("D+"):
        new = seg[:-2] + "D-"
    elif up.endswith("D-"):
        new = seg[:-2] + "D+"
    elif up in ("DP", "DM"):
        new = "DM" if up == "DP" else "DP"
    elif up.endswith("+"):
        new = seg[:-1] + "-"
    elif up.endswith("-"):
        new = seg[:-1] + "+"
    elif up in ("P", "N"):
        new = "N" if up == "P" else "P"
    else:
        new = seg[:-1] + ("N" if up.endswith("P") else "P")
    return (raw[: len(raw) - len(seg)] + new).upper()


def diff_sign(net: str | None, peers: frozenset[str] | set[str] | None = None) -> str | None:
    """判断差分极性。

    只认网络名的**最后一段**，避免 `MIPI_DPHY`（DP 在中间）、`LED+`（D+ 是子串）误判。
    `P/N`、`+/-` 这类弱记号还要求同一条连接器上存在反向网络，才当差分对。
    """
    if not net:
        return None
    seg = _SEG.split(net.strip())[-1].upper()
    if not seg:
        return None
    strict = False
    if seg in ("D+", "D-"):
        sign, strict = ("+" if seg == "D+" else "-"), True
    elif seg in ("DP", "DM"):
        sign, strict = ("+" if seg == "DP" else "-"), True
    elif seg.endswith("+") or seg.endswith("-"):
        sign = "+" if seg.endswith("+") else "-"
    elif re.fullmatch(r"[A-Z]*\d*[PN]", seg) or seg in ("P", "N"):
        sign = "+" if seg.endswith("P") else "-"
    else:
        return None
    if strict:
        return sign
    if not peers:
        return None
    return sign if counterpart(net, sign) in peers else None


def compare_pin(
    pin: str,
    a: str | None,
    b: str | None,
    peers: frozenset[str] | set[str] | None = None,
) -> list[Finding]:
    out: list[Finding] = []

    if not a and not b:
        return out
    if not a or not b:
        out.append(
            Finding(pin, "OPEN_PIN", "WARN", a, b,
                    f"针 {pin}：{'左' if a else '右'}侧接了 {'' if not a else a}，另一侧悬空",
                    "确认是否漏接，或在对侧补上对应网络")
        )
        return out
    if a == b and not is_ground(a):
        return out

    va, vb = voltage_of(a), voltage_of(b)
    ga, gb = is_ground(a), is_ground(b)

    if ga and gb:
        return out
    if (va is not None and gb) or (vb is not None and ga):
        out.append(
            Finding(pin, "POWER_TO_GROUND", "BLOCK", a, b,
                    f"针 {pin}：电源 {a if va is not None else b} 直接对地，上电即短路",
                    "调换该针，或改为独立的地针")
        )
        return out
    if va is not None and vb is not None and abs(va - vb) > 0.05:
        out.append(
            Finding(pin, "POWER_CONFLICT", "BLOCK", a, b,
                    f"针 {pin}：{va:g}V 与 {vb:g}V 直连，会反灌/烧器件",
                    "断开或改接，两侧电压域必须独立")
        )
        return out
    power_side = va is not None or ga
    other_side = vb is not None or gb
    if power_side != other_side:
        out.append(
            Finding(pin, "POWER_TO_SIGNAL", "BLOCK", a, b,
                    f"针 {pin}：电源/地 {a or b} 与信号 {b or a} 直连",
                    "调换针位，或在信号侧加隔离")
        )
        return out

    # 差分对先判：同一对差分线天然同方向，不能按 TX/RX 未交叉处理
    sa, sb = diff_sign(a, peers), diff_sign(b, peers)
    if sa or sb:
        if sa != sb:
            out.append(
                Finding(pin, "DIFF_POLARITY", "BLOCK", a, b,
                        f"针 {pin}：极性对不上（{a} 对 {b}），差分对接反或接错线",
                        "换成该差分对的另一针（D+↔D- / P↔N），两侧成对交换")
            )
        return out

    da, db = direction(a), direction(b)
    if da and db and da == db:
        out.append(
            Finding(pin, "DIRECTION", "BLOCK", a, b,
                    f"针 {pin}：{a} 与 {b} 同为{'输出' if da == 'out' else '输入'}，未交叉",
                    "交换两条数据针（TX↔RX）")
        )
        return out
    return out


def mate(left: Project, right: Project, connector: str | None = None) -> MateReport:
    ls, li = build_specs(left)
    rs, ri = build_specs(right)
    notes = [f"{left.name}: {x}" for x in li] + [f"{right.name}: {x}" for x in ri]
    return mate_specs(ls, rs, connector, left.name, right.name, notes)


def mate_specs(
    ls: list[ConnectorSpec],
    rs: list[ConnectorSpec],
    connector: str | None = None,
    left_name: str = "left",
    right_name: str = "right",
    notes: list[str] | None = None,
) -> MateReport:
    """对两份连接器清单做逐针对拍（同工程多板与两工程共用）。"""
    notes = list(notes or [])

    if connector:
        ls = [s for s in ls if s.designator.upper() == connector.upper()]
        rs = [s for s in rs if s.designator.upper() == connector.upper()]
    if not ls or not rs:
        raise ValueError("两侧都要找得到连接器，用 --connector 指定位号")
    if len(ls) > 1 or len(rs) > 1:
        raise ValueError("连接器不唯一，用 --connector 指定位号")

    lspec, rspec = ls[0], rs[0]
    report = MateReport(
        left=left_name, right=right_name, connector=lspec.designator,
        pins_compared=min(len(lspec.pins), len(rspec.pins)), notes=notes,
    )

    if len(lspec.pins) != len(rspec.pins):
        report.findings.append(
            Finding("-", "PIN_COUNT", "BLOCK", str(len(lspec.pins)), str(len(rspec.pins)),
                    f"针数不一致：{len(lspec.pins)} vs {len(rspec.pins)}",
                    "确认连接器型号是否选错")
        )

    rmap = {p.number: p for p in rspec.pins}
    peers = {
        p.net.strip().upper()
        for s in (lspec, rspec)
        for p in s.pins
        if p.net and p.net.strip()
    }
    unnamed = 0
    for lp in lspec.pins:
        rp = rmap.get(lp.number)
        if rp is None:
            continue
        report.pins.append((lp.number, lp.net, rp.net))
        if not lp.net and not rp.net:
            unnamed += 1
        report.findings.extend(compare_pin(lp.number, lp.net, rp.net, peers))
    if unnamed:
        report.notes.append(f"{unnamed} 针两侧都没有网名，未参与比对（需人工确认）")
    return report


_SEVERITY_ORDER = {
    "POWER_TO_GROUND": 0,
    "POWER_CONFLICT": 1,
    "POWER_TO_SIGNAL": 2,
    "PIN_COUNT": 3,
    "DIRECTION": 4,
    "DIFF_POLARITY": 5,
    "OPEN_PIN": 6,
}


def _ordered(report: MateReport) -> list[Finding]:
    return sorted(report.findings, key=lambda f: (_SEVERITY_ORDER.get(f.rule, 9), f.pin))


def _pin_label(pin: str) -> str:
    return f"第 {pin} 针" if pin.isdigit() else f"{pin} 针"


def _pins_label(pins: list[str]) -> str:
    if len(pins) == 1:
        return _pin_label(pins[0])
    if all(p.isdigit() for p in pins):
        return "第 " + "、".join(pins) + " 针"
    return "、".join(f"{p} 针" for p in pins)


def _group(findings: list[Finding]) -> list[list[Finding]]:
    """把同一对差分线的两条结论合成一条，避免同一件事报两遍。"""
    groups: list[list[Finding]] = []
    used: set[int] = set()
    for i, f in enumerate(findings):
        if i in used:
            continue
        if f.rule == "DIFF_POLARITY":
            partner = None
            for j, g in enumerate(findings):
                if j == i or j in used or g.rule != "DIFF_POLARITY":
                    continue
                if g.left == f.right and g.right == f.left:
                    partner = j
                    break
            if partner is not None:
                used.update({i, partner})
                groups.append([f, findings[partner]])
                continue
        groups.append([f])
    return groups


def render_guide(report: MateReport) -> str:
    """面向人的排查指引：先结论，再第一步，再按顺序处理。"""
    findings = _ordered(report)
    groups = _group(findings)
    blocking = [g for g in groups if g[0].severity == "BLOCK"]
    warnings = [g for g in groups if g[0].severity != "BLOCK"]
    paired = sum(1 for g in groups if len(g) > 1)

    out = [f"# 对接检查：{report.left} ↔ {report.right}", ""]
    out.append(f"连接器 **{report.connector}**，共比对 {report.pins_compared} 针。")
    out.append("")
    out.append(f"## 结论：{report.verdict}")
    if findings:
        parts = []
        if blocking:
            parts.append(f"**{len(blocking)} 处会在上电时出问题**，必须先处理")
        if warnings:
            parts.append(f"{len(warnings)} 处属于提示项，可稍后处理")
        out.append("")
        line = "；".join(parts) + "。"
        if paired:
            line += f"（其中 {paired} 处是差分对成对问题，按一条算）"
        out.append(line)
    out.append("")

    if not findings:
        out.append("未发现冲突，可以按这份针表接线。")
        out.append("")
        out.append("上电前建议再跑一次 `matecheck measure`，先量电源和地，确认电压到了再插信号。")
        if report.notes:
            out += ["", "备注："] + [f"- {n}" for n in report.notes]
        return "\n".join(out)

    out.append("## 第一步做什么")
    out.append("")
    first = blocking[0] if blocking else warnings[0]
    first_pins = [f.pin for f in first]
    if first[0].severity == "BLOCK":
        out.append("**先断电**，再动手改线——带电改针可能直接烧器件。")
        out.append("")
    out.append(f"处理 **{report.connector} 的{_pins_label(first_pins)}**：{first[0].message}")
    out.append("")
    out.append(f"- 怎么改：{first[0].suggestion}")
    out.append(f"- 改完怎么验：重新跑一次对接检查，{_pins_label(first_pins)}不再出现在问题列表里")
    out.append("")

    out.append("## 按顺序处理")
    for idx, group in enumerate(groups, 1):
        f = group[0]
        pins = [x.pin for x in group]
        tag = "会烧/短路" if f.rule in ("POWER_TO_GROUND", "POWER_CONFLICT", "POWER_TO_SIGNAL") else (
            "不通" if f.rule in ("DIRECTION", "DIFF_POLARITY", "PIN_COUNT") else "提示"
        )
        out.append("")
        out.append(f"### {idx}. {_pins_label(pins)} · {tag}（{f.rule}）")
        if len(group) == 1:
            out.append(f"- 现状：左侧 `{f.left or '—'}` ↔ 右侧 `{f.right or '—'}`")
        else:
            for x in group:
                out.append(f"- 现状（{_pin_label(x.pin)}）：左侧 `{x.left or '—'}` ↔ 右侧 `{x.right or '—'}`")
        consequence = f.message.split("：", 1)[-1]
        if len(group) > 1:
            consequence = "差分对正负接反，链路不通"
        out.append(f"- 后果：{consequence}")
        suggestion = f.suggestion
        if len(group) > 1:
            suggestion = f"把{_pins_label(pins)}互换（成对交换，只改一端无效）"
        out.append(f"- 怎么改：{suggestion}")
        out.append(f"- 怎么验：复跑后{_pins_label(pins)}都不再报 {f.rule}" if len(group) > 1
                   else f"- 怎么验：复跑后{_pins_label(pins)}不再报 {f.rule}")

    out.append("")
    out.append("## 处理完之后")
    out.append("")
    out.append("1. 再跑一次 `matecheck mate`，确认判定变为「通过」")
    out.append("2. 用 `matecheck measure` 生成在位测量表，逐针核对实际电压")
    out.append("3. 上电时先用限流电源，观察空载电流是否异常")

    if report.notes:
        out += ["", "## 解析备注", ""] + [f"- {n}" for n in report.notes]
    return "\n".join(out)


def render(report: MateReport) -> str:
    out = [f"# 对接检查：{report.left} ↔ {report.right}", ""]
    out.append(f"连接器：{report.connector}  比对针数：{report.pins_compared}")
    out.append(f"判定：**{report.verdict}**")
    out.append("")
    if not report.findings:
        out.append("未发现问题。")
    else:
        out.append("| 针 | 规则 | 左 | 右 | 说明 | 建议 |")
        out.append("|---|---|---|---|---|---|")
        for f in report.findings:
            out.append(f"| {f.pin} | {f.rule} | {f.left or '—'} | {f.right or '—'} | {f.message} | {f.suggestion} |")
    if report.notes:
        out += ["", "## 解析备注"] + [f"- {n}" for n in report.notes]
    return "\n".join(out)
