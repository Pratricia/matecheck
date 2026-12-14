"""分步修复：把"哪块板、哪一针"变成"照着做、每步能验证"的流程。

和 locate 的分工：
  locate  给结论与依据
  fix     给动作：先做什么、量哪里、读数说明什么、修没修好、没修好下一步试什么

原则：
- 每一步只要求一个可观测的读数，不用"感觉好了"来判断；
- 通过就进下一步或收工，不通过就给下一个候选，不让人自己猜；
- 最后一定回到原针复验，读数对上了才算修好。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .locate import Diagnosis, Fault, expected_voltage
from .mate import MateReport


@dataclass(slots=True)
class Step:
    action: str
    measure: str
    op: str  # ">" / "<" / ""（无判据，只记录）
    threshold: float
    unit: str
    on_pass: str
    on_fail: str
    final: bool = False


@dataclass(slots=True)
class Plan:
    fault: Fault
    steps: list[Step] = field(default_factory=list)
    pin: str = ""
    expected: float | None = None
    note: str = ""


def _designator(label: str) -> str:
    return label.split("（", 1)[0]


def _suspect_order(labels: list[str]) -> list[str]:
    """先拆最容易拆、最常见坏件的：电容 → 电阻 → 二极管 → 电感 → 芯片 → 连接器最后。"""
    def key(label: str) -> tuple[int, str]:
        d = _designator(label).upper()
        if d.startswith("C"):
            rank = 0
        elif d.startswith("R"):
            rank = 1
        elif d.startswith("D"):
            rank = 2
        elif d.startswith("L"):
            rank = 3
        elif d.startswith("U"):
            rank = 4
        elif d.startswith(("F", "J", "CN", "CON")):
            rank = 8
        else:
            rank = 6
        return rank, d

    return sorted(labels, key=key)


def _short_steps(fault: Fault, connector: str) -> list[Step]:
    pin = fault.pins[0]
    measure = f"{connector} 第 {pin} 针对同侧 GND 的电阻（Ω）"
    steps = [
        Step(
            action=f"断电、拆开两块板，先看 {fault.board} 上这条网络（{fault.net or '该网络'}）的焊点有没有连锡/异物",
            measure=measure,
            op=">",
            threshold=100,
            unit="Ω",
            on_pass="已经不短路了：连锡/异物就是原因，清理后进复验",
            on_fail="仍短路：按下面的候选器件逐个断开",
            final=True,
        )
    ]
    suspects = _suspect_order(fault.suspects)
    if not suspects:
        steps.append(
            Step(
                action="该网络上没有可拆的候选器件 → 查 PCB 内部走线、过孔、连接器焊盘（必要时割线分段定位）",
                measure=measure,
                op=">",
                threshold=100,
                unit="Ω",
                on_pass="短路已消失：记录处理位置，飞线恢复后进复验",
                on_fail="仍未解决：短路在板内或连接器，换板/换连接器",
                final=True,
            )
        )
        return steps
    for i, label in enumerate(suspects, 1):
        steps.append(
            Step(
                action=f"拆下 {label}（候选 {i}/{len(suspects)}）",
                measure=measure,
                op=">",
                threshold=100,
                unit="Ω",
                on_pass=f"短路件就是 {label}：换新后装回，进复验",
                on_fail=f"装回 {label}，拆下一个候选",
                final=True,
            )
        )
    steps.append(
        Step(
            action="候选器件都拆过仍短路 → 查 PCB 内部走线、过孔、连接器焊盘（必要时割线分段）",
            measure=measure,
            op=">",
            threshold=100,
            unit="Ω",
            on_pass="短路已消失：记录割线/处理位置，飞线恢复",
            on_fail="仍未解决：短路在板内或连接器，换板/换连接器",
            final=True,
        )
    )
    return steps


def _bridge_steps(fault: Fault, connector: str) -> list[Step]:
    a, b = fault.pins[0], fault.pins[1] if len(fault.pins) > 1 else ""
    target = f"{connector} 第 {a} 与 {b} 针之间"
    return [
        Step(
            action=f"断电，清理 {fault.board} 上 {target} 的连锡/异物",
            measure=f"{target}的电阻（Ω）",
            op=">",
            threshold=1e6,
            unit="Ω",
            on_pass="连锡已清除：进复验",
            on_fail="仍导通：查相邻针、连接器内部，必要时拆连接器",
            final=True,
        )
    ]


def _ground_steps(fault: Fault, connector: str) -> list[Step]:
    pin = fault.pins[0]
    return [
        Step(
            action=f"断电，量 {fault.board} 上 {connector} 第 {pin} 针到同侧另一根地针",
            measure=f"{connector} 第 {pin} 针到同侧另一地针的电阻（Ω）",
            op="<",
            threshold=1,
            unit="Ω",
            on_pass="地已通：进复验",
            on_fail="地不通：补焊地针，或飞线到板上 GND 铜皮，然后复量",
            final=True,
        )
    ]


def _no_output_steps(fault: Fault, connector: str, exp: float | None) -> list[Step]:
    src = fault.source or "该稳压器"
    vexp = exp or 3.3
    return [
        Step(
            action=f"量 {src} 的输入脚电压（对 GND）",
            measure="输入脚电压（V）",
            op=">",
            threshold=0.5,
            unit="V",
            on_pass="输入有电：继续查使能",
            on_fail="输入没电：先修上游（保险、二极管、上级电源）",
            final=False,
        ),
        Step(
            action=f"量 {src} 的使能脚（EN）电压（对 GND）",
            measure="EN 脚电压（V）",
            op=">",
            threshold=1.0,
            unit="V",
            on_pass=f"使能已拉高：换 {src}",
            on_fail="使能没拉高：查使能上拉/分压/控制脚",
            final=False,
        ),
        Step(
            action=f"更换 {src} 后复量输出",
            measure=f"{connector} 第 {fault.pins[0]} 针电压（V）",
            op=">",
            threshold=vexp * 0.9,
            unit="V",
            on_pass="输出正常：进复验",
            on_fail="换件后仍无输出：查反馈电阻、电感、负载是否短路",
            final=True,
        ),
    ]


def _overload_steps(fault: Fault, connector: str, exp: float | None) -> list[Step]:
    vexp = exp or 5.0
    return [
        Step(
            action=f"断开对板，只给 {fault.board} 上电，量 {connector} 第 {fault.pins[0]} 针",
            measure="该针电压（V）",
            op=">",
            threshold=vexp * 0.9,
            unit="V",
            on_pass="源侧空载正常：问题在对板负载",
            on_fail="源侧空载也不够：先按「无输出」处理源侧",
            final=False,
        ),
        Step(
            action="接上对板，量总电流，并与空载电流对比",
            measure="总电流（A）",
            op="",
            threshold=0,
            unit="A",
            on_pass="电流增量集中的那一路就是负载问题：查该路的滤波电容/芯片",
            on_fail="",
            final=True,
        ),
    ]


def build_plans(
    diag: Diagnosis,
    report: MateReport,
    left_nets: dict[str, list[tuple[str, str]]] | None = None,
    right_nets: dict[str, list[tuple[str, str]]] | None = None,
) -> list[Plan]:
    expected = {
        pin: expected_voltage(lnet, rnet) for pin, lnet, rnet in report.pins
    }
    plans: list[Plan] = []
    for fault in diag.faults:
        pin = fault.pins[0]
        exp = expected.get(pin)
        if fault.kind in ("SHORT", "SHORT_GND"):
            steps = _short_steps(fault, report.connector)
        elif fault.kind == "BRIDGE":
            steps = _bridge_steps(fault, report.connector)
        elif fault.kind == "GROUND_OPEN":
            steps = _ground_steps(fault, report.connector)
            exp = 0.0
        elif fault.kind == "NO_OUTPUT":
            steps = _no_output_steps(fault, report.connector, exp)
        else:
            steps = _overload_steps(fault, report.connector, exp)
        plans.append(
            Plan(
                fault=fault,
                steps=steps,
                pin=pin,
                expected=exp,
                note="具体引脚以器件手册为准；本流程按典型接法给顺序" if fault.kind == "NO_OUTPUT" else "",
            )
        )
    return plans


def render_plans(plans: list[Plan], left: str, right: str, connector: str) -> str:
    out = [f"# 修复流程：{left} ↔ {right}（{connector}）", ""]
    if not plans:
        out.append("没有需要修的故障。")
        return "\n".join(out)
    out.append(f"共 {len(plans)} 处，一处一处来；每步只测一个读数，读数对了才进下一步。")
    for idx, plan in enumerate(plans, 1):
        f = plan.fault
        pins = "、".join(f"第 {p} 针" for p in f.pins)
        out.append("")
        out.append(f"## 第 {idx} 处：{f.board} · {pins}（{f.net or '—'}）")
        out.append("")
        target = f"{plan.expected:g} V" if plan.expected is not None else "设计值"
        out.append(f"**修好的标准**：复验时 {connector} {pins}的电压回到 {target}。")
        if plan.note:
            out.append(f"> {plan.note}")
        out.append("")
        for n, step in enumerate(plan.steps, 1):
            out.append(f"### {n}. {step.action}")
            out.append(f"- 测：{step.measure}")
            if step.op:
                out.append(f"- 通过：{step.on_pass}")
                out.append(f"- 不通过：{step.on_fail}")
            else:
                out.append(f"- 记录读数后：{step.on_pass}")
            out.append("")
    out.append("## 全部修完")
    out.append("")
    out.append("重新跑一次 `matecheck locate`，用新读数复验；判定「未发现异常」再上电。")
    return "\n".join(out)


def _check(step: Step, value: float) -> bool:
    if not step.op:
        return True
    return value > step.threshold if step.op == ">" else value < step.threshold


def walk(
    plans: list[Plan],
    connector: str,
    ask=input,
    say=print,
) -> str:
    """一步一步带着修：每步要一个读数，通过就前进，不通过就下一候选。"""
    if not plans:
        say("没有需要修的故障。")
        return "无需修复"

    fixed: list[int] = []
    for idx, plan in enumerate(plans, 1):
        f = plan.fault
        pins = "、".join(f"第 {p} 针" for p in f.pins)
        say("")
        say(f"=== 第 {idx}/{len(plans)} 处：{f.board} · {pins}（{f.net or '—'}） ===")
        solved = False
        for n, step in enumerate(plan.steps, 1):
            say("")
            say(f"第 {n} 步：{step.action}")
            say(f"  测：{step.measure}")
            raw = ask("  读数（回车跳过）：")
            raw = (raw or "").strip()
            if not raw:
                say("  已跳过")
                continue
            try:
                value = float(raw)
            except ValueError:
                say("  不是数字，跳过")
                continue
            ok = _check(step, value)
            if ok:
                say(f"  {step.on_pass}")
                if step.final:
                    solved = True
                    break
            else:
                say(f"  {step.on_fail}")
                if not step.final:
                    break
        if solved:
            fixed.append(idx)

        # 最后回到原针复验；没有电压判据的（信号连锡）以步骤读数为准
        if plan.expected is None:
            say("")
            say("这处没有电压判据：以最后一步的电阻读数为准。")
            if solved:
                say("  这处已修复。")
            else:
                say("  还没确认修好：回到第 1 步，或换下一个候选。")
            continue

        say("")
        target = f"{plan.expected:g} V"
        say(f"复验：量 {connector} {pins}的电压（V），应回到 {target}")
        raw = ask("  读数（回车跳过）：")
        raw = (raw or "").strip()
        if raw:
            try:
                value = float(raw)
                good = abs(value - plan.expected) <= max(0.25, plan.expected * 0.05)
                if good:
                    if solved:
                        say("  这处已修复。")
                    else:
                        say("  复验电压正常，但上面几步没有确认到具体器件：可能是间歇/接触问题，建议再测一次。")
                    if idx not in fixed:
                        fixed.append(idx)
                else:
                    say(f"  还没修好（{value:g} V）：回到第 1 步，或换下一个候选器件。")
            except ValueError:
                say("  不是数字，跳过复验")

    say("")
    say(f"完成 {len(fixed)}/{len(plans)} 处。")
    if len(fixed) == len(plans):
        say("全部处理完：再跑一次 `matecheck locate` 做一次完整复验，判定「未发现异常」再上电。")
        return "已修复"
    say("还有未修复项：保留读数，回到 `matecheck locate` 重新分区。")
    return "未完成"
