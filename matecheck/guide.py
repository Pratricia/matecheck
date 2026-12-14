"""上手指引：把"这个工程该怎么查、怎么测"写成能照着做的步骤。

不是报告，是操作单：每一步给命令、给"看什么"、给"怎么算过"。
命令里的位号、针数、板名都从工程里取，不写占位符。
"""

from __future__ import annotations

from pathlib import Path

from .spec import ConnectorSpec, classify


def _pick(specs: list[ConnectorSpec]) -> ConnectorSpec | None:
    usable = [s for s in specs if s.resolved >= 2]
    if not usable:
        return None
    return max(usable, key=lambda s: (s.resolved, -s.total))


def _counts(spec: ConnectorSpec) -> str:
    kinds: dict[str, int] = {}
    for p in spec.pins:
        k = classify(p.net)
        if k == "输入":
            k = "信号"
        kinds[k] = kinds.get(k, 0) + 1
    order = ["电源", "地", "信号", "未连接"]
    parts = [f"{k} {kinds[k]}" for k in order if kinds.get(k)]
    return "、".join(parts)


def render(
    path: str | Path,
    specs: list[ConnectorSpec],
    issues: list[str],
    right: str | Path | None = None,
    connector: str | None = None,
) -> str:
    issues = list(dict.fromkeys(issues))
    left_arg = str(path)
    right_arg = str(right) if right else "<对板工程目录>"
    out: list[str] = ["# 上手指引", ""]
    out.append(f"工程：`{left_arg}`")
    if right:
        out.append(f"对板：`{right_arg}`")
    out.append("")

    picked = _pick(specs)
    if picked is None:
        out.append("## 这个工程没有可用的连接器")
        out.append("")
        out.append("工具不会给出对接结论。先对号入座：")
        out.append("")
        if specs:
            listed = "、".join(f"{s.designator}({s.total} 针)" for s in specs[:8])
            landed = sum(s.landed for s in specs)
            resolved = sum(s.resolved for s in specs)
            out.append(f"- 读到的连接器：{listed}")
            out.append(f"- 这些针里有 {landed} 针接到了导线，但只有 {resolved} 针有网络名")
            out.append("")
            if landed and not resolved:
                out.append("**原因：针已经连到导线，但导线上没有网络名**，所以无法判断每针是什么信号。")
                out.append("")
                out.append("怎么补：给这些导线加网络标签（或改连到已有名字的网络），再跑一次 `matecheck guide`。")
            elif not landed:
                out.append("**原因：连接器的引脚没有落在任何导线上**，多半是符号没连线，或坐标变换对不上。")
                out.append("")
                out.append("怎么补：在原理图里确认符号引脚确实接了线；若是金手指/焊盘（不是器件符号），本工具不适用。")
            else:
                out.append("**原因：只有部分针有网络名**，不足以做逐针对拍。")
                out.append("")
                out.append("怎么补：优先补全电源、地、以及准备对接的那些针的网络名。")
        else:
            out.append("没读到连接器符号。常见原因：")
            out.append("")
            out.append("- 标准版工程（本工具只支持专业版 `.eprj3` 文件夹工程）")
            out.append("- 连接器画成了焊盘/金手指，没有器件符号")
            out.append("- 原理图页缺失（先跑 `doctor` 看页是否 MISSING）")
        out.append("")
        out.append("先跑一次自检确认：")
        out.append("")
        out.append(f"```\nmatecheck doctor {left_arg}\n```")
        if issues:
            out += ["", "本次解析提示："] + [f"- {x}" for x in issues[:10]]
        return "\n".join(out)

    conn = connector or picked.designator
    out.append("## 这个工程里有什么")
    out.append("")
    out.append("| 连接器 | 器件 | 针数 | 有网络 | 内容 |")
    out.append("|---|---|---:|---:|---|")
    for s in specs:
        if s.resolved < 2:
            continue
        out.append(
            f"| {s.designator} | {s.device or '—'} | {s.total} | {s.resolved}/{s.total} | {_counts(s)} |"
        )
    out.append("")
    out.append(f"下面以 **{conn}** 为例，命令里的位号可以直接替换成别的连接器。")
    out.append("")

    out.append("## 第 1 步：先确认工具读对了")
    out.append("")
    out.append(f"```\nmatecheck doctor {left_arg}\n```")
    out.append("")
    out.append(f"- 怎么算过：连接器候选 ≥ 1，存活元素 > 0，**{conn} 的针数和你手上实物一致**。")
    out.append("- 针数不一致就先别往下走，说明符号/封装跟实物对不上，先修工程。")
    out.append("")

    out.append("## 第 2 步：导出接口规格书，跟画板的人对一遍")
    out.append("")
    out.append(f"```\nmatecheck spec {left_arg} -c {conn} -o spec-{conn}.md\n```")
    out.append("")
    out.append("- 看什么：电源针、地针在第几针；哪些针标了「未连接」。")
    out.append("- 「未连接」要逐个确认是真空着，还是漏画网络——漏画会让后面的对接检查漏报。")
    out.append("- 把这份表发给做对板的人，双方按同一份针号定义接线，再往下走。")
    out.append("")

    out.append("## 第 3 步：两块板对拍")
    out.append("")
    out.append(f"```\nmatecheck mate {left_arg} {right_arg} -c {conn} -o mate-{conn}.md\n```")
    out.append("")
    out.append("- 怎么算过：结论是「通过」。")
    out.append("- 不通过时，报告第一条就是「先断电、改第几针、怎么改、改完怎么验」，照着做即可，不需要自己分析规则。")
    out.append("- 只有提示项（OPEN_PIN）时结论是「可以对接，但有风险」，可以先上电再补。")
    out.append("")

    out.append("## 第 4 步：上电前实测，不用拆板")
    out.append("")
    out.append(f"```\nmatecheck measure {left_arg} {right_arg} -c {conn} -o measure-{conn}.md\n```")
    out.append("")
    out.append("- 顺序：**先电源针 → 再地针 → 最后信号针**（表里已按这个顺序排好，并标了建议先测哪几针）。")
    out.append("- 怎么算过：每针实测值与「期望值」一致；不一致先挪一下探针位置，再查供电路径。")
    out.append("- 信号针只给电平性质，具体波形/频率要示波器或逻辑分析仪看。")
    out.append("")

    out.append("## 现场注意")
    out.append("")
    out.append("- 改线、插拔一律先断电；第一次上电用限流电源，限到预计电流的 1.2 倍左右。")
    out.append("- 量电压用直流档，量通断必须断电，否则读数没意义。")
    out.append("- 两块板共地之后再接信号线，避免通过信号线走大电流。")
    out.append("")

    out.append("## 结果不对怎么反馈")
    out.append("")
    out.append(f"把 `spec-{conn}.md` 和 `mate-{conn}.md` 一起发出去。")
    out.append("每条结论都带针号和规则名（如 `POWER_CONFLICT`），别人能按同样的命令复现，不用口头描述现象。")
    if issues:
        out += ["", "## 解析提示", ""] + [f"- {x}" for x in issues[:10]]
    return "\n".join(out)
