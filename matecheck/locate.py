"""故障分区（locate）：人只负责测，工具负责指哪测、读数说明什么。

和 `measure` 的区别：
  measure  给出"每针应该是多少"，判断仍由人做
  locate   收实测值，输出"哪块板、哪一针、什么故障、共几处"，并给出依据

判定不靠猜：
  1. 设计层就不一致的针（mate 已报）先列出来，不让用户去测一个本来就不该通的东西；
  2. 电源/地针电压不对 → 先断电、断开对板，量该针对同侧 GND 的电阻，把责任分到某一侧；
  3. 两侧都不短路 → 再单独给每侧上电，看谁该出电压却没出（结合板上的稳压器证据）；
  4. 两针之间电阻过低 → 连锡/短路，按"只接哪一侧"分区；
  5. 证据不足就明确说"还要测哪个"，不硬下结论。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .mate import MateReport, is_ground, voltage_of

SHORT_OHM = 10.0
GROUND_OPEN_OHM = 100.0
VOLT_TOL = 0.25

CONDITIONS = {
    "both": "两块板接上（量电阻时断电）",
    "left": "只接主板（量电阻时断电）",
    "right": "只接对板（量电阻时断电）",
}
KINDS = {"V": "电压 V", "R": "电阻 Ω", "I": "电流 A"}

# 板上"谁在产生这条轨"的证据
_REGULATOR = re.compile(
    r"AMS1117|LM1117|LM317|MP1584|MP2\d{3}|TPS\d|SY8\d|RT\d{3}|XL70|SGM\d|MT3\d|"
    r"AP2112|ME6211|SPX3819|78L\d|7805|LDO|DCDC|DC-?DC|BUCK|BOOST",
    re.IGNORECASE,
)
_POWER_IN = re.compile(r"TYPE-?C|USB|DC-?005|BAT|电池|电源座|POWER\s*JACK", re.IGNORECASE)


@dataclass(slots=True)
class Reading:
    pins: tuple[str, ...]
    condition: str
    kind: str
    value: float


@dataclass(slots=True)
class Probe:
    pins: tuple[str, ...]
    condition: str
    kind: str
    why: str
    expected: str = ""


@dataclass(slots=True)
class Fault:
    board: str
    pins: list[str]
    net: str | None
    kind: str
    confidence: str
    evidence: list[str] = field(default_factory=list)
    suspects: list[str] = field(default_factory=list)
    source: str | None = None


@dataclass(slots=True)
class Diagnosis:
    faults: list[Fault] = field(default_factory=list)
    design: list[str] = field(default_factory=list)
    next_probes: list[Probe] = field(default_factory=list)
    unresolved: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def verdict(self) -> str:
        if self.faults:
            boards = {f.board for f in self.faults}
            head = (
                f"定位到 1 处故障（{next(iter(boards))}）"
                if len(self.faults) == 1
                else f"定位到 {len(self.faults)} 处故障（{'、'.join(sorted(boards))}）"
            )
            if self.next_probes:
                head += f"；还有 {len(self.next_probes)} 项待测"
            return head
        if self.next_probes:
            return "还不能下结论：需要补测"
        if self.unresolved:
            return "读数不足以分区"
        return "未发现异常"


def _key(pins, condition: str, kind: str) -> tuple[tuple[str, ...], str, str]:
    return (tuple(sorted(pins)), condition, kind)


def parse_readings(text: str) -> list[Reading]:
    """CSV：pins,condition,kind,value（pins 写成 `1` 或 `3+4`）。"""
    out: list[Reading] = []
    text = text.lstrip("\ufeff")
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip().lstrip("\ufeff")
        if not line or line.startswith("#"):
            continue
        cols = [c.strip() for c in line.split(",")]
        if cols[0].lower() in ("pins", "针") or (len(cols) > 1 and cols[1].lower() == "condition"):
            continue
        if len(cols) < 4:
            raise ValueError(f"第 {n} 行格式不对：需要 pins,condition,kind,value")
        pins = tuple(p for p in re.split(r"[+\s]+", cols[0]) if p)
        if not pins:
            raise ValueError(f"第 {n} 行没有针号")
        cond, kind = cols[1].lower(), cols[2].upper()
        if cond not in CONDITIONS:
            raise ValueError(f"第 {n} 行 condition 只能是 {' / '.join(CONDITIONS)}")
        if kind not in KINDS:
            raise ValueError(f"第 {n} 行 kind 只能是 {' / '.join(KINDS)}")
        if pins in (("I",), ("i",)) and kind == "I":
            pins = ()
        try:
            value = float(cols[3])
        except ValueError:
            raise ValueError(f"第 {n} 行读数不是数字：{cols[3]}") from None
        out.append(Reading(pins, cond, kind, value))
    return out


def _expected(lnet: str | None, rnet: str | None) -> float | None:
    a, b = voltage_of(lnet), voltage_of(rnet)
    if a is not None and b is not None:
        return a if abs(a - b) <= 0.05 else None
    if a is not None:
        return a
    if b is not None:
        return b
    if is_ground(lnet) or is_ground(rnet):
        return 0.0
    return None


expected_voltage = _expected


def _rail_pins(report: MateReport, design_pins: set[str]):
    for pin, lnet, rnet in report.pins:
        if pin in design_pins:
            continue
        exp = _expected(lnet, rnet)
        if exp is None:
            continue
        yield pin, lnet, rnet, exp


def _side_nets(report: MateReport) -> dict[tuple[str, str], str | None]:
    out: dict[tuple[str, str], str | None] = {}
    for pin, lnet, rnet in report.pins:
        out[("left", pin)] = lnet
        out[("right", pin)] = rnet
    return out


def _r_to_ground(
    idx: dict,
    report: MateReport,
    pin: str,
    side: str,
) -> float | None:
    """任意一根同侧地针都可以当参考，不要求用户必须量工具指定的那一根。"""
    nets = _side_nets(report)
    for (pins, cond, kind), value in idx.items():
        if kind != "R" or cond != side or len(pins) != 2 or pin not in pins:
            continue
        other = pins[0] if pins[1] == pin else pins[1]
        if other.upper() == "GND" or is_ground(nets.get((side, other))):
            return value
    return None


def _gnd_pin(report: MateReport, side: str, exclude: str) -> str | None:
    for pin, lnet, rnet in report.pins:
        if pin == exclude:
            continue
        net = lnet if side == "left" else rnet
        if is_ground(net):
            return pin
    return None


def _voltage_ok(v: float, exp: float) -> bool:
    return abs(v - exp) <= max(VOLT_TOL, exp * 0.05)


def _regulator_voltage(device: str) -> float | None:
    """从型号里读稳压器输出电压：AMS1117-3.3 → 3.3、TP5108-18 → 1.8。"""
    m = re.search(r"(?:-|_)(\d)V(\d)\b", device, re.IGNORECASE)
    if m:
        return float(f"{m.group(1)}.{m.group(2)}")
    m = re.search(r"-(\d+(?:\.\d+)?)\b", device)
    if m:
        v = float(m.group(1))
        if 10 <= v < 100:
            v /= 10
        return v
    return None


def _source_side(
    net: str | None,
    left_nets: dict[str, list[tuple[str, str]]] | None,
    right_nets: dict[str, list[tuple[str, str]]] | None,
    connector: str,
) -> tuple[str | None, str, bool, str | None, str | None]:
    """看这条网络由哪块板产生：稳压器 > 外部电源输入。

    第三个返回值表示证据是否确定：
    - 稳压器型号里的电压和网络电压对得上 → 确定
    - 型号看不出电压（如 MP1584）→ 可能
    - 型号电压对不上（AMS1117-3.3 挂在 5V 上）→ 它是负载，不算源
    """
    if not net:
        return None, "", False, None, None
    vnet = voltage_of(net)
    for side, table, label in (("left", left_nets, "主板"), ("right", right_nets, "对板")):
        if not table:
            continue
        for designator, device in table.get(net, []):
            if designator.upper() == connector.upper():
                continue
            if not _REGULATOR.search(device or ""):
                continue
            dv = _regulator_voltage(device)
            if dv is not None and vnet is not None and abs(dv - vnet) > 0.2:
                continue  # 挂在线上但输出的是别的电压，是负载不是源
            certain = dv is not None and vnet is not None and abs(dv - vnet) <= 0.2
            return side, f"{label}上的 {designator}（{device}）输出这条网络", certain, designator, device
    for side, table, label in (("left", left_nets, "主板"), ("right", right_nets, "对板")):
        if not table:
            continue
        for designator, device in table.get(net, []):
            if designator.upper() == connector.upper():
                continue
            if _POWER_IN.search(device or ""):
                return (
                    "external",
                    f"{label}上的 {designator}（{device}）是这条网络的外部输入",
                    False,
                    designator,
                    device,
                )
    return None, "", False, None, None


def design_notes(report: MateReport) -> list[str]:
    """设计层就不一致的针：先报出来，不让用户去测。"""
    return [
        f"{report.connector} 第 {f.pin} 针：{f.message}（{f.rule}）"
        for f in report.findings
        if f.severity == "BLOCK"
    ]


def plan(report: MateReport) -> list[Probe]:
    """第一轮：只测电源/地针电压和总电流，不动烙铁、不拆板。"""
    design_pins = {f.pin for f in report.findings if f.severity == "BLOCK"}
    counts: dict[str, int] = {}
    for _pin, lnet, rnet, _exp in _rail_pins(report, design_pins):
        net = lnet or rnet or ""
        counts[net] = counts.get(net, 0) + 1

    probes: list[Probe] = []
    seen: set[str] = set()
    gnd_asked = 0
    for pin, lnet, rnet, exp in _rail_pins(report, design_pins):
        net = lnet or rnet or ""
        if exp == 0.0:
            # 地针逐根量：单根断地只有量到那一根才看得出来；最多问 8 根
            if gnd_asked >= 8:
                continue
            gnd_asked += 1
            probes.append(
                Probe((pin,), "both", "V", "确认这根地针确实是 0 V（地针逐根量，单根断地才能看出来）", "0 V")
            )
            continue
        if net in seen:
            continue
        seen.add(net)
        extra = f"（该网络共 {counts[net]} 针，测任意一针即可）" if counts[net] > 1 else ""
        probes.append(Probe((pin,), "both", "V", f"确认这一针有没有电、电压对不对{extra}", f"{exp:g} V"))
    probes.append(Probe((), "both", "I", "整板总电流，明显偏大说明有短路", "不超过设计值"))
    return probes


def diagnose(
    report: MateReport,
    readings: list[Reading],
    left_nets: dict[str, list[tuple[str, str]]] | None = None,
    right_nets: dict[str, list[tuple[str, str]]] | None = None,
) -> Diagnosis:
    diag = Diagnosis()
    idx = {_key(r.pins, r.condition, r.kind): r.value for r in readings}
    left, right = report.left, report.right

    # 1. 设计层问题：先报，别让用户去测
    design_pins: set[str] = set()
    for f in report.findings:
        if f.severity != "BLOCK":
            continue
        design_pins.add(f.pin)
    diag.design = design_notes(report)

    faults: dict[tuple[str, str, str], Fault] = {}

    def add_fault(
        board: str,
        pins,
        net: str | None,
        kind: str,
        confidence: str,
        evidence: str,
        source: str | None = None,
    ) -> None:
        pin_list = [pins] if isinstance(pins, str) else list(pins)
        key = (board, net or f"pin:{pin_list[0]}", kind)
        table = left_nets if board == left else right_nets
        found: list[str] = []
        if source:
            found.append(source)  # 源器件排最前，最该先查
        if net and table:
            for designator, device in table.get(net, []):
                if designator.upper() == report.connector.upper():
                    continue  # 连接器本身不算"板上器件"
                label = f"{designator}（{device}）" if device else designator
                if label in found:
                    continue
                found.append(label)
                if len(found) >= 8:
                    break
        hit = faults.get(key)
        if hit is None:
            faults[key] = Fault(board, pin_list, net, kind, confidence, [evidence], found, source)
        else:
            for p in pin_list:
                if p not in hit.pins:
                    hit.pins.append(p)
            hit.evidence.append(evidence)
            if confidence == "确定":
                hit.confidence = "确定"

    handled: set[str] = set()

    for pin, lnet, rnet, exp in _rail_pins(report, design_pins):
        net = lnet or rnet or f"pin:{pin}"
        if net in handled and exp != 0.0:
            continue  # 同一条电源轨的多根针读数相同，只分析一次；地针要逐针看（可能单针断地）
        handled.add(net)
        v = idx.get(_key((pin,), "both", "V"))
        if v is None:
            if exp == 0.0:
                continue  # 地针是抽样量的：没量到的地针不追问，也不当故障
            diag.next_probes.append(
                Probe((pin,), "both", "V", "这一针还没测，先确认实际电压", f"{exp:g} V")
            )
            continue
        if _voltage_ok(v, exp):
            continue

        if exp == 0.0:
            _diagnose_ground(diag, idx, report, pin, v, left, right, add_fault)
            continue

        # 电源针电压不对：先分区
        gl = _gnd_pin(report, "left", pin)
        gr = _gnd_pin(report, "right", pin)
        rl = _r_to_ground(idx, report, pin, "left")
        rr = _r_to_ground(idx, report, pin, "right")

        if rl is None or rr is None:
            missing = []
            if rl is None:
                ref = gl or "GND"
                hint = "" if gl else "（该连接器没有地针，用板上 GND 测试点）"
                missing.append(Probe((pin, ref), "left", "R",
                                     f"断电、只接 {left}，量该针对 {left} GND 的电阻{hint}，判断是不是这边短路",
                                     "远大于 10 Ω"))
            if rr is None:
                ref = gr or "GND"
                hint = "" if gr else "（该连接器没有地针，用板上 GND 测试点）"
                missing.append(Probe((pin, ref), "right", "R",
                                     f"断电、只接 {right}，量该针对 {right} GND 的电阻{hint}，判断是不是这边短路",
                                     "远大于 10 Ω"))
            diag.next_probes.extend(missing)
            continue

        if rl < SHORT_OHM:
            add_fault(left, pin, net, "SHORT", "确定",
                      f"接上时 {v:g} V（期望 {exp:g} V）；断电只接 {left}，该针对地 {rl:g} Ω（{right} 侧 {rr:g} Ω）")
            continue
        if rr < SHORT_OHM:
            add_fault(right, pin, net, "SHORT", "确定",
                      f"接上时 {v:g} V（期望 {exp:g} V）；断电只接 {right}，该针对地 {rr:g} Ω（{left} 侧 {rl:g} Ω）")
            continue

        # 两侧都不短路：看谁该出电压却没出
        vl = idx.get(_key((pin,), "left", "V"))
        vr = idx.get(_key((pin,), "right", "V"))
        if vl is None or vr is None:
            missing = []
            if vl is None:
                missing.append(Probe((pin,), "left", "V",
                                     f"只给 {left} 上电，量该针电压，看{left}这边自己能不能出 {exp:g} V",
                                     f"{exp:g} V"))
            if vr is None:
                missing.append(Probe((pin,), "right", "V",
                                     f"只给 {right} 上电，量该针电压，看{right}这边自己能不能出 {exp:g} V",
                                     f"{exp:g} V"))
            diag.next_probes.extend(missing)
            continue

        src, why, certain, src_designator, src_device = _source_side(
            net, left_nets, right_nets, report.connector
        )
        source_label = (
            f"{src_designator}（{src_device}）" if src_designator else None
        )
        if src == "external":
            diag.unresolved.append(
                f"J1 第 {pin} 针（{net}）只有 {v:g} V，期望 {exp:g} V；{why}，"
                "先确认外部供电（线缆/电源适配器）是否正常"
            )
            continue

        if src == "left":
            if vl < exp * 0.5:
                add_fault(left, pin, net, "NO_OUTPUT", "确定" if certain else "可能",
                          f"接上时 {v:g} V；只给 {left} 上电 {vl:g} V（期望 {exp:g} V）；{why}", source_label)
            elif vr > exp * 0.5:
                add_fault(right, pin, net, "OVERLOAD", "可能",
                          f"接上时 {v:g} V；单独上电两侧都有电压（{left} {vl:g} V / {right} {vr:g} V），"
                          f"对板侧不短路但接上就掉压")
            else:
                add_fault(right, pin, net, "OVERLOAD", "可能",
                          f"接上时 {v:g} V；{left}单独上电 {vl:g} V 正常，接上{right}就掉压，"
                          f"而{right}侧对地不短路")
            continue
        if src == "right":
            if vr < exp * 0.5:
                add_fault(right, pin, net, "NO_OUTPUT", "确定" if certain else "可能",
                          f"接上时 {v:g} V；只给 {right} 上电 {vr:g} V（期望 {exp:g} V）；{why}", source_label)
            else:
                add_fault(left, pin, net, "OVERLOAD", "可能",
                          f"接上时 {v:g} V；{right}单独上电 {vr:g} V 正常，接上{left}就掉压，"
                          f"而{left}侧对地不短路")
            continue

        # 没有器件证据：用"单独上电谁有电压"反推
        if vl >= exp * 0.9 and vr < exp * 0.5:
            add_fault(right, pin, net, "OVERLOAD", "可能",
                      f"接上时 {v:g} V；{left}单独上电 {vl:g} V 正常，接上{right}掉到 {v:g} V，"
                      f"而{right}侧对地 {rr:g} Ω 不短路")
        elif vr >= exp * 0.9 and vl < exp * 0.5:
            add_fault(left, pin, net, "OVERLOAD", "可能",
                      f"接上时 {v:g} V；{right}单独上电 {vr:g} V 正常，接上{left}掉到 {v:g} V，"
                      f"而{left}侧对地 {rl:g} Ω 不短路")
        elif vl < exp * 0.5 and vr < exp * 0.5:
            diag.unresolved.append(
                f"J1 第 {pin} 针（{net}）两侧单独上电都没有 {exp:g} V（{left} {vl:g} V / {right} {vr:g} V）："
                "这条轨没有源，或源没有使能；需要确认它由哪块板产生"
            )
        else:
            diag.unresolved.append(
                f"J1 第 {pin} 针（{net}）接上 {v:g} V，但两侧单独上电都正常（{left} {vl:g} V / {right} {vr:g} V）："
                "疑似两块板都在供这条轨、互相顶住，或连接器接触不良"
            )

    _diagnose_bridges(diag, idx, report, left, right, add_fault)

    current = idx.get(((), "both", "I"))
    if current is not None:
        diag.notes.append(
            f"总电流实测 {current:g} A。工具不预设额定电流；和同板空载值对比，明显偏大时优先处理短路项。"
        )

    diag.faults = list(faults.values())
    return diag


def _diagnose_ground(
    diag: Diagnosis,
    idx: dict,
    report: MateReport,
    pin: str,
    v: float,
    left: str,
    right: str,
    add_fault,
) -> None:
    gl = _gnd_pin(report, "left", pin)
    gr = _gnd_pin(report, "right", pin)
    if not gl and not gr:
        diag.unresolved.append(
            f"J1 第 {pin} 针是地，但实测 {v:g} V；两侧都没有第二根地针可参考，"
            "请用各板 GND 测试点量通断"
        )
        return
    rl = _r_to_ground(idx, report, pin, "left") if gl else None
    rr = _r_to_ground(idx, report, pin, "right") if gr else None
    if (gl and rl is None) or (gr and rr is None):
        if gl and rl is None:
            diag.next_probes.append(
                Probe((pin, gl), "left", "R", f"断电、只接 {left}，量两根地针之间通不通", "接近 0 Ω")
            )
        if gr and rr is None:
            diag.next_probes.append(
                Probe((pin, gr), "right", "R", f"断电、只接 {right}，量两根地针之间通不通", "接近 0 Ω")
            )
        return
    bad = []
    if rl is not None and rl > GROUND_OPEN_OHM:
        bad.append((left, rl))
    if rr is not None and rr > GROUND_OPEN_OHM:
        bad.append((right, rr))
    if len(bad) == 1:
        board, ohm = bad[0]
        add_fault(board, pin, "GND", "GROUND_OPEN", "确定",
                  f"地针实测 {v:g} V（期望 0 V）；断电只接 {board}，两根地针之间 {ohm:g} Ω，地不通")
    elif len(bad) == 2:
        diag.unresolved.append(f"J1 第 {pin} 针地电位 {v:g} V，且两侧地都不通：先查两块板的地回路")
    else:
        diag.unresolved.append(
            f"J1 第 {pin} 针地电位 {v:g} V，但两侧地都通：检查万用表参考点是否接在真正的 GND 上"
        )


def _diagnose_bridges(diag, idx, report, left, right, add_fault) -> None:
    gnd_pins = {
        pin for pin, lnet, rnet in report.pins if is_ground(lnet) or is_ground(rnet)
    }
    rail_pins = {
        pin for pin, lnet, rnet in report.pins
        if voltage_of(lnet) is not None or voltage_of(rnet) is not None
    }
    seen: set[tuple[str, ...]] = set()
    for key, value in idx.items():
        pins, cond, kind = key
        if kind != "R" or len(pins) != 2 or value >= SHORT_OHM:
            continue
        if pins in seen:
            continue
        # 电源对地已经在分区里用过；这里处理"两针之间"的短路，以及信号对地
        has_ref = any(p.upper() == "GND" for p in pins)
        gnd_count = sum(1 for p in pins if p in gnd_pins)
        has_rail = any(p in rail_pins for p in pins)
        if has_ref:
            other = next(p for p in pins if p.upper() != "GND")
            if other in rail_pins or other in gnd_pins:
                continue  # 电源/地对 GND 测试点：前者已在分区里用过，后者是地通断判据
            fault_kind, what = "SHORT_GND", "信号对地短路"
        elif gnd_count == 2 or (gnd_count == 1 and has_rail):
            continue  # 地-地是通断判据；电源-地已在分区里用过
        elif gnd_count == 1:
            fault_kind, what = "SHORT_GND", "信号对地短路"
        else:
            fault_kind, what = "BRIDGE", "两针连锡"
        seen.add(pins)
        if cond in ("left", "right"):
            board = left if cond == "left" else right
            add_fault(board, list(pins), None, fault_kind, "确定",
                      f"断电、只接 {board}，J1 第 {pins[0]} 与 {pins[1]} 针之间 {value:g} Ω，{what}")
        else:
            diag.next_probes.append(
                Probe(pins, "left", "R", f"断电、只接主板，复量这两针，判断{what}在哪块板", "远大于 10 Ω")
            )
            diag.next_probes.append(
                Probe(pins, "right", "R", f"断电、只接对板，复量这两针，判断{what}在哪块板", "远大于 10 Ω")
            )


def _fix_hint(kind: str) -> str:
    return {
        "SHORT": "断电，沿这条网络找最近的滤波电容/二极管/稳压器输出脚，逐个断开量对地电阻，阻值恢复的就是短路件",
        "NO_OUTPUT": "查该稳压器的输入电压、使能脚是否拉高、反馈电阻是否虚焊；先确认输入有电，再看输出",
        "OVERLOAD": "先断开对板，确认源侧能空载输出；再接上量总电流，电流异常的那一路就是负载问题",
        "GROUND_OPEN": "查地针焊盘、过孔、共地螺丝；断电用通断档从该针追到板上的 GND 铜皮",
        "BRIDGE": "清理两针之间的连锡；清理后断电复量，阻值应回到兆欧级",
        "SHORT_GND": "查这条信号线上的 ESD 管、滤波电容是否击穿；断电逐个断开量对地电阻",
    }.get(kind, "按上面的依据人工确认")


def probe_text(probe: Probe, connector: str) -> str:
    if not probe.pins:
        return f"{connector} 总电流（A）"
    target = f"{connector} 第 {'、'.join(probe.pins)} 针"
    cond = {"both": "两块板接上", "left": "只接主板", "right": "只接对板"}[probe.condition]
    unit = {"V": "电压（V）", "R": "电阻（Ω）", "I": "电流（A）"}[probe.kind]
    return f"{cond}，{target} 的{unit}，期望 {probe.expected or '—'}"


def interact(
    report: MateReport,
    left_nets: dict[str, list[tuple[str, str]]] | None = None,
    right_nets: dict[str, list[tuple[str, str]]] | None = None,
    ask=input,
    say=print,
) -> Diagnosis:
    """一问一答：工具要哪一项，人测哪一项；测完就给结论，不够就继续要。"""
    readings: list[Reading] = []
    probes = plan(report)
    diag = Diagnosis()
    for _round in range(4):
        added = 0
        for p in probes:
            raw = ask(probe_text(p, report.connector) + "：")
            raw = (raw or "").strip()
            if not raw:
                continue
            try:
                value = float(raw)
            except ValueError:
                say("  不是数字，跳过这一项")
                continue
            readings.append(Reading(p.pins, p.condition, p.kind, value))
            added += 1
        diag = diagnose(report, readings, left_nets, right_nets)
        if not diag.next_probes or added == 0:
            return diag
        say("")
        say(f"还需要补测 {len(diag.next_probes)} 项：")
        probes = diag.next_probes
    return diag


def render(diag: Diagnosis, left: str, right: str, connector: str) -> str:
    out = [f"# 故障分区：{left} ↔ {right}（{connector}）", ""]
    out.append(f"## 结论：{diag.verdict}")
    out.append("")

    if diag.faults:
        for i, f in enumerate(diag.faults, 1):
            net = f"（{f.net}）" if f.net else ""
            out.append(f"{i}. **{f.board}** · {_pins_label(f.pins)}{net} · {_kind_label(f.kind)}（{f.confidence}）")
        out.append("")
        out.append("## 依据")
        for i, f in enumerate(diag.faults, 1):
            out.append("")
            out.append(f"### {i}. {f.board} · {_kind_label(f.kind)}")
            for e in f.evidence:
                out.append(f"- {e}")
            if f.suspects:
                out.append(f"- 这条网络上的器件：{'、'.join(f.suspects)}（从这些开始查，不代表就是它们）")
            out.append(f"- 怎么修：{_fix_hint(f.kind)}")

    if diag.next_probes:
        out.append("")
        out.append("## 还需要测这些（测完把读数加进文件再跑一次）")
        out.append("")
        out.append("| 针 | 怎么接 | 测什么 | 期望 | 为什么测 |")
        out.append("|---|---|---|---|---|")
        for p in diag.next_probes:
            pins = "+".join(p.pins) if p.pins else "总电流"
            out.append(
                f"| {pins} | {CONDITIONS[p.condition]} | {KINDS[p.kind]} | {p.expected or '—'} | {p.why} |"
            )

    if diag.unresolved:
        out.append("")
        out.append("## 还不能定的事")
        out.append("")
        for u in diag.unresolved:
            out.append(f"- {u}")

    if diag.design:
        out.append("")
        out.append("## 设计层问题（先改设计，不用测）")
        out.append("")
        for d in diag.design:
            out.append(f"- {d}")

    if diag.notes:
        out.append("")
        out.append("## 备注")
        out.append("")
        for n in diag.notes:
            out.append(f"- {n}")

    out.append("")
    out.append("## 怎么测")
    out.append("")
    out.append("- 电压：黑表笔接同一侧的 GND 针，红表笔接被测针，直流档。")
    out.append("- 电阻：**必须断电**，并把两块板分开；量的是被测针对同侧 GND 针的电阻。")
    out.append("- 电流：限流电源串在整板供电上，读稳定后的值。")
    out.append("- 读数写进 CSV（`pins,condition,kind,value`），再跑一次 `matecheck locate`。")
    return "\n".join(out)


def render_plan(report: MateReport, probes: list[Probe], design: list[str]) -> str:
    out = [f"# 故障分区：{report.left} ↔ {report.right}（{report.connector}）", ""]
    out.append("## 第一步：只测电压和总电流")
    out.append("")
    out.append("板子接好、上电，按下面这张表逐针量。量完把读数写进 CSV，再跑一次 `matecheck locate --values`。")
    out.append("")
    out.append("| 针 | 怎么接 | 测什么 | 期望 | 为什么测 |")
    out.append("|---|---|---|---|---|")
    for p in probes:
        pins = "+".join(p.pins) if p.pins else "总电流"
        out.append(
            f"| {pins} | {CONDITIONS[p.condition]} | {KINDS[p.kind]} | {p.expected or '—'} | {p.why} |"
        )
    out.append("")
    out.append("读数文件长这样：")
    out.append("")
    out.append("```csv")
    out.append("pins,condition,kind,value")
    for p in probes:
        if not p.pins:
            out.append("I,both,I,0.00")
            continue
        out.append(f"{'+'.join(p.pins)},both,{p.kind},0.00")
    out.append("```")
    if design:
        out.append("")
        out.append("## 先注意：设计层已经不一致")
        out.append("")
        for d in design:
            out.append(f"- {d}")
        out.append("")
        out.append("这些针不用测：先按 `matecheck mate` 的建议改设计。")
    out.append("")
    out.append("## 电压不对时会发生什么")
    out.append("")
    out.append("工具会先让你**断电、只接一侧**量对地电阻，把责任分到某一块板；")
    out.append("再让你**单独给每侧上电**，看谁该出电压却没出。每一步都会说明为什么测这一项。")
    return "\n".join(out)


def _kind_label(kind: str) -> str:
    return {
        "SHORT": "对地短路",
        "NO_OUTPUT": "该轨没有输出",
        "OVERLOAD": "接上后被拉低（负载过重/软短路）",
        "GROUND_OPEN": "地不通",
        "BRIDGE": "两针短路/连锡",
        "SHORT_GND": "信号对地短路",
    }.get(kind, kind)


def _pins_label(pins: list[str]) -> str:
    if len(pins) == 1:
        return f"第 {pins[0]} 针"
    if all(p.isdigit() for p in pins):
        return "第 " + "、".join(pins) + " 针"
    return "、".join(f"{p} 针" for p in pins)
