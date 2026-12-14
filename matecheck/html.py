"""单文件 HTML 报告：给 locate / fix 用，离线可开、可直接打印。

不依赖任何 CDN、字体或脚本；样式内联，打印时自动去掉按钮和背景。
"""

from __future__ import annotations

from html import escape
from pathlib import Path

from .fix import Plan
from .locate import CONDITIONS, KINDS, Diagnosis, Probe, _fix_hint
from .mate import MateReport, is_ground, voltage_of
from .spec import classify

KIND_LABEL = {
    "SHORT": "对地短路",
    "NO_OUTPUT": "该轨没有输出",
    "OVERLOAD": "接上被拉低",
    "GROUND_OPEN": "地不通",
    "BRIDGE": "两针连锡",
    "SHORT_GND": "信号对地短路",
}

CSS = """
:root{--ink:#16202b;--muted:#5b6b7c;--line:#dde5ee;--bg:#f3f6fa;--card:#fff;
--blue:#0b67d0;--red:#c62828;--amber:#a86200;--green:#18794a;--chip:#eef3f9}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
font:15px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif}
.wrap{max-width:1060px;margin:0 auto;padding:30px 20px 64px}
header{margin-bottom:22px}
h1{font-size:25px;margin:0 0 6px}
.sub{color:var(--muted);font-size:14px}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:13px;font-weight:600}
.b-red{background:#fdecec;color:var(--red)}
.b-amber{background:#fff4e2;color:var(--amber)}
.b-green{background:#e8f6ee;color:var(--green)}
.b-blue{background:#e8f1fd;color:var(--blue)}
.b-grey{background:#eef1f5;color:var(--muted)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:18px 0 24px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.stat b{display:block;font-size:24px;line-height:1.2}
.stat span{color:var(--muted);font-size:13px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:14px 0}
.card h2{font-size:17px;margin:0 0 12px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.card h3{font-size:15px;margin:16px 0 6px}
.kv{color:var(--muted);font-size:13px;margin:-4px 0 10px}
ul{margin:6px 0 6px 18px;padding:0}
li{margin:3px 0}
table{width:100%;border-collapse:collapse;margin:8px 0 4px;font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:#f7fafd;color:var(--muted);font-weight:600;font-size:13px}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.chip{display:inline-block;background:var(--chip);border-radius:7px;padding:2px 8px;margin:2px 4px 2px 0;font-size:13px}
.pins{display:grid;grid-template-columns:repeat(auto-fill,minmax(74px,1fr));gap:8px;margin-top:10px}
.pin{border:1px solid var(--line);border-radius:10px;padding:8px;background:#fbfdff;font-size:12px;min-height:58px}
.pin b{display:block;font-size:15px}
.pin span{display:block;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pin.power{background:#fff6e8;border-color:#f0d3a2}
.pin.gnd{background:#eef4ef;border-color:#c9ddce}
.pin.signal{background:#eef4fd;border-color:#cadcf2}
.pin.none{background:#f6f7f9;border-color:#e3e6ea}
.pin.fault{outline:2px solid var(--red);outline-offset:1px}
.pin.fault b{color:var(--red)}
.note{color:var(--muted);font-size:13px}
.footer{margin-top:30px;color:var(--muted);font-size:12px;border-top:1px solid var(--line);padding-top:12px}
.btn{display:inline-block;background:var(--blue);color:#fff;border:0;border-radius:8px;padding:8px 14px;font-size:14px;cursor:pointer;text-decoration:none}
.btn.ghost{background:#fff;color:var(--blue);border:1px solid #b9cfea}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
@media print{body{background:#fff}.wrap{max-width:none;padding:0}.no-print{display:none}
.card{break-inside:avoid;border-color:#cfd8e3}th{background:#f2f5f8}}
"""


def _page(title: str, subtitle: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><style>{CSS}</style></head>
<body><div class="wrap">
<header><h1>{escape(title)}</h1><div class="sub">{subtitle}</div></header>
{body}
<div class="footer">由 MateCheck 生成 · 纯离线单文件 · 不需要联网或客户端</div>
</div></body></html>"""


def _pin_class(net: str | None) -> str:
    kind = classify(net)
    return {"电源": "power", "地": "gnd", "信号": "signal", "输入": "signal"}.get(kind, "none")


def _pin_map(report: MateReport, fault_pins: set[str]) -> str:
    cells = []
    for pin, lnet, rnet in report.pins:
        net = lnet if lnet == rnet else f"{lnet or '—'} / {rnet or '—'}"
        cls = _pin_class(lnet or rnet)
        if pin in fault_pins:
            cls += " fault"
        cells.append(
            f'<div class="pin {cls}" title="{escape(str(net))}"><b>{escape(pin)}</b>'
            f"<span>{escape(str(net))}</span></div>"
        )
    return '<div class="pins">' + "".join(cells) + "</div>"


def _verdict_badge(diag: Diagnosis) -> str:
    if diag.faults:
        blocking = any(f.kind != "OPEN_PIN" for f in diag.faults)
        cls = "b-red" if blocking else "b-amber"
        return f'<span class="badge {cls}">{escape(diag.verdict)}</span>'
    if diag.next_probes:
        return f'<span class="badge b-amber">{escape(diag.verdict)}</span>'
    return f'<span class="badge b-green">{escape(diag.verdict)}</span>'


def _probe_table(probes: list[Probe], connector: str, blank: bool = False) -> str:
    if not probes:
        return '<p class="note">没有待测项。</p>'
    head = (
        "<tr><th>针</th><th>怎么接</th><th>测什么</th><th>期望</th><th>为什么测</th>"
        + ("<th>实测</th>" if blank else "")
        + "</tr>"
    )
    rows = []
    for p in probes:
        pins = "+".join(p.pins) if p.pins else "总电流"
        cells = (
            f"<td>{escape(pins)}</td><td>{escape(CONDITIONS[p.condition])}</td>"
            f"<td>{escape(KINDS[p.kind])}</td><td>{escape(p.expected or '—')}</td>"
            f"<td>{escape(p.why)}</td>"
        )
        if blank:
            cells += '<td style="min-width:80px"></td>'
        rows.append(f"<tr>{cells}</tr>")
    return f"<table>{head}{''.join(rows)}</table>"


def render_plan(
    report: MateReport,
    probes: list[Probe],
    design: list[str],
    left: str,
    right: str,
) -> str:
    fault_pins: set[str] = set()
    body = [
        f'<div class="sub">连接器 {escape(report.connector)} · 本轮 {len(probes)} 个测点</div>',
        '<div class="cards">',
        f'<div class="stat"><b>{len(probes)}</b><span>本轮测点</span></div>',
        f'<div class="stat"><b>{report.pins_compared}</b><span>比对针数</span></div>',
        f'<div class="stat"><b>{len(design)}</b><span>设计层问题</span></div>',
        "</div>",
        '<div class="card"><h2>第一步：接上两块板，量电压和总电流</h2>',
        '<p class="note">按表逐项测；量完把读数写进 CSV，再跑一次 <code>matecheck locate --values</code>。'
        "测电阻时一定断电、把两块板分开。</p>",
        _probe_table(probes, report.connector, blank=True),
        '<p class="row no-print"><a class="btn" href="javascript:window.print()">打印这张测点表</a></p>',
        "</div>",
        '<div class="card"><h2>引脚分布</h2>',
        '<p class="note">颜色：电源 / 地 / 信号 / 未命名。红框是已知设计问题针。</p>',
        _pin_map(report, fault_pins),
        "</div>",
    ]
    if design:
        body.append('<div class="card"><h2>设计层已经不一致</h2><ul>')
        body += [f"<li>{escape(x)}</li>" for x in design]
        body.append("</ul><p class=\"note\">这些针先改设计，不要急着测。</p></div>")
    return _page("故障分区 · 测点表", f"{escape(left)} ↔ {escape(right)}", "".join(body))


def render_diagnosis(
    diag: Diagnosis,
    report: MateReport,
    readings,
    left: str,
    right: str,
) -> str:
    fault_pins = {p for f in diag.faults for p in f.pins}
    blocking = [f for f in diag.faults if f.confidence == "确定"]
    body = [
        f'<div class="sub">连接器 {escape(report.connector)} · 读数 {len(readings)} 条</div>',
        f'<p style="margin:14px 0 6px">{_verdict_badge(diag)}</p>',
        '<div class="cards">',
        f'<div class="stat"><b>{len(diag.faults)}</b><span>定位到的故障</span></div>',
        f'<div class="stat"><b>{len(blocking)}</b><span>证据确定</span></div>',
        f'<div class="stat"><b>{len(diag.next_probes)}</b><span>待补测</span></div>',
        f'<div class="stat"><b>{len(diag.design)}</b><span>设计层问题</span></div>',
        "</div>",
    ]

    if diag.faults:
        body.append('<div class="card"><h2>结论与依据</h2>')
        for i, f in enumerate(diag.faults, 1):
            pins = "、".join(f"第 {p} 针" for p in f.pins)
            net = f"（{f.net}）" if f.net else ""
            body.append(
                f'<h3>{i}. <span class="badge b-red">{escape(f.board)}</span> '
                f"{escape(pins)}{escape(net)} · {escape(KIND_LABEL.get(f.kind, f.kind))}"
                f' <span class="badge b-grey">{escape(f.confidence)}</span></h3>'
            )
            body.append("<ul>")
            body += [f"<li>{escape(e)}</li>" for e in f.evidence]
            body.append("</ul>")
            if f.suspects:
                chips = "".join(f'<span class="chip">{escape(s)}</span>' for s in f.suspects)
                body.append(f'<div class="kv">这条网络上的器件（从这些开始查，不代表就是它们）</div><div>{chips}</div>')
            body.append(f'<div class="kv">怎么修：{escape(_fix_hint(f.kind))}</div>')
        body.append("</div>")

    if diag.next_probes:
        body.append('<div class="card"><h2>还需要补测</h2>')
        body.append(_probe_table(diag.next_probes, report.connector, blank=True))
        body.append('<p class="note">测完把读数补进 CSV 再跑一次，工具会重新分区。</p></div>')

    if diag.unresolved:
        body.append('<div class="card"><h2>还不能定的事</h2><ul>')
        body += [f"<li>{escape(u)}</li>" for u in diag.unresolved]
        body.append("</ul></div>")

    if diag.design:
        body.append('<div class="card"><h2>设计层问题（先改设计）</h2><ul>')
        body += [f"<li>{escape(d)}</li>" for d in diag.design]
        body.append("</ul></div>")

    if diag.notes:
        body.append('<div class="card"><h2>备注</h2><ul>')
        body += [f"<li>{escape(n)}</li>" for n in diag.notes]
        body.append("</ul></div>")

    # 读数明细
    if readings:
        body.append('<div class="card"><h2>读数明细</h2><table>'
                    "<tr><th>针</th><th>接法</th><th>类型</th><th class=\"num\">数值</th></tr>")
        for r in readings:
            pins = "+".join(r.pins) if r.pins else "总电流"
            body.append(
                f"<tr><td>{escape(pins)}</td><td>{escape(CONDITIONS.get(r.condition, r.condition))}</td>"
                f"<td>{escape(KINDS.get(r.kind, r.kind))}</td>"
                f'<td class="num">{r.value:g}</td></tr>'
            )
        body.append("</table></div>")

    body.append('<div class="card"><h2>引脚分布</h2>')
    body.append('<p class="note">红框是定位到的故障针。</p>')
    body.append(_pin_map(report, fault_pins))
    body.append("</div>")
    return _page("故障分区 · 报告", f"{escape(left)} ↔ {escape(right)}", "".join(body))


def render_fix(plans: list[Plan], left: str, right: str, connector: str) -> str:
    body = [
        f'<div class="sub">连接器 {escape(connector)} · {len(plans)} 处</div>',
        '<div class="card"><h2>怎么用这份流程</h2>'
        '<p class="note">一处一处来，每步只测一个读数。读数满足「通过」就进下一步；'
        "不满足就按「不通过」的提示换下一个候选。每处最后都要回到原针复验。</p>"
        '<p class="row no-print"><a class="btn" href="javascript:window.print()">打印修复流程</a></p></div>',
    ]
    for idx, plan in enumerate(plans, 1):
        f = plan.fault
        pins = "、".join(f"第 {p} 针" for p in f.pins)
        target = f"{plan.expected:g} V" if plan.expected is not None else "设计值"
        body.append(
            f'<div class="card"><h2>{idx}. <span class="badge b-red">{escape(f.board)}</span> '
            f"{escape(pins)}（{escape(f.net or '—')}）</h2>"
            f'<div class="kv">修好的标准：复验时 {escape(connector)} {escape(pins)}的电压回到 {target}</div>'
        )
        if plan.note:
            body.append(f'<p class="note">{escape(plan.note)}</p>')
        for n, step in enumerate(plan.steps, 1):
            body.append(f"<h3>{n}. {escape(step.action)}</h3>")
            body.append(f'<div class="kv">测：{escape(step.measure)}</div>')
            if step.op:
                body.append(
                    f'<div><span class="badge b-green">通过</span> {escape(step.on_pass)}</div>'
                    f'<div style="margin-top:4px"><span class="badge b-amber">不通过</span> '
                    f"{escape(step.on_fail)}</div>"
                )
            else:
                body.append(f'<div class="note">{escape(step.on_pass)}</div>')
        body.append("</div>")
    body.append(
        '<div class="card"><h2>全部修完</h2><p>重新跑一次 <code>matecheck locate</code> 用新读数复验；'
        "判定「未发现异常」再上电。</p></div>"
    )
    return _page("分步修复", f"{escape(left)} ↔ {escape(right)}", "".join(body))
