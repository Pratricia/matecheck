"""本地网页工作台：把两块工程交给它，一步步走到修好。

    matecheck ui

启动一个只监听 127.0.0.1 的本地服务，用浏览器打开。流程：
  1. 选工程      输入或浏览选择主板、对板工程目录
  2. 接口规格书  两侧连接器逐针对照
  3. 对接检查    能不能直接插；有问题给出改法
  4. 测量定位    工具一次问一项，人测一项、填一项
  5. 分步修复    一步一个读数，通过进下一步，最后复验
  6. 完成

只用标准库，不联网、不落盘上传；工程文件只在本机读取。
"""

from __future__ import annotations

import json
import sys
import threading
import webbrowser
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import fix as fix_mod
from . import locate as locate_mod
from . import mate as mate_mod
from . import spec as spec_mod
from .project import load

KIND_TEXT = {
    "SHORT": "对地短路",
    "NO_OUTPUT": "该轨没有输出",
    "OVERLOAD": "接上被拉低",
    "GROUND_OPEN": "地不通",
    "BRIDGE": "两针连锡",
    "SHORT_GND": "信号对地短路",
}
RULE_TEXT = {
    "POWER_CONFLICT": "电源冲突",
    "POWER_TO_GROUND": "电源对地",
    "POWER_TO_SIGNAL": "电源接信号",
    "DIRECTION": "方向未交叉",
    "DIFF_POLARITY": "差分接反",
    "OPEN_PIN": "单边悬空",
    "PIN_COUNT": "针数不符",
}


def _findings_json(report) -> list[dict]:
    """把同一对差分线的两条发现合成一条，给人看的版本。"""
    out: list[dict] = []
    used: set[int] = set()
    found = report.findings
    for i, f in enumerate(found):
        if i in used:
            continue
        if f.rule == "DIFF_POLARITY":
            partner = next(
                (
                    j
                    for j, g in enumerate(found)
                    if j != i and j not in used and g.rule == "DIFF_POLARITY"
                    and g.left == f.right and g.right == f.left
                ),
                None,
            )
            if partner is not None:
                used.update({i, partner})
                g = found[partner]
                out.append(
                    {
                        "pin": f"{f.pin}、{g.pin}",
                        "rule": f.rule,
                        "label": RULE_TEXT.get(f.rule, f.rule),
                        "severity": f.severity,
                        "left": f.left,
                        "right": f.right,
                        "message": f"差分对正负接反（第 {f.pin}、{g.pin} 针）",
                        "suggestion": "把这两针互换（成对交换，只改一端无效）",
                    }
                )
                continue
        out.append(
            {
                "pin": f.pin,
                "rule": f.rule,
                "label": RULE_TEXT.get(f.rule, f.rule),
                "severity": f.severity,
                "left": f.left,
                "right": f.right,
                "message": f.message,
                "suggestion": f.suggestion,
            }
        )
    return out


@dataclass
class Session:
    left_path: str = ""
    right_path: str = ""
    left: object = None
    right: object = None
    left_nets: dict = field(default_factory=dict)
    right_nets: dict = field(default_factory=dict)
    report: object = None
    diag: object = None
    readings: list = field(default_factory=list)
    probes: list = field(default_factory=list)
    plans: list = field(default_factory=list)
    fix_state: dict = field(default_factory=dict)

    # ---------- 1~3 分析 ----------
    def analyze(self, left: str, right: str, connector: str | None = None) -> dict:
        lp, rp = Path(left), Path(right)
        if not lp.exists():
            raise ValueError(f"找不到主板工程：{left}")
        if not rp.exists():
            raise ValueError(f"找不到对板工程：{right}")
        self.left_path, self.right_path = str(lp), str(rp)
        self.left, self.right = load(lp), load(rp)
        ls, li = spec_mod.build_specs(self.left)
        rs, ri = spec_mod.build_specs(self.right)
        lmap = {s.designator.upper(): s for s in ls if s.resolved >= 2}
        rmap = {s.designator.upper(): s for s in rs if s.resolved >= 2}
        common = sorted(set(lmap) & set(rmap))
        if not common:
            raise ValueError(
                "两块板里没有共同的可用连接器（要求至少 2 针有网名、且两侧位号相同）。"
                f"主板读到：{', '.join(lmap) or '无'}；对板读到：{', '.join(rmap) or '无'}"
            )
        pick = (connector or common[0]).upper()
        if pick not in common:
            pick = common[0]
        lspec, rspec = lmap[pick], rmap[pick]
        self.report = mate_mod.mate_specs([lspec], [rspec], lspec.designator, self.left.name, self.right.name, li + ri)
        self.left_nets = spec_mod.net_index(self.left)
        self.right_nets = spec_mod.net_index(self.right)
        self.diag = None
        self.readings = []
        self.plans = []
        self.fix_state = {}

        rep = self.report
        return {
            "left": {"name": self.left.name, "path": str(lp)},
            "right": {"name": self.right.name, "path": str(rp)},
            "connectors": [
                {"designator": lmap[k].designator, "device": lmap[k].device, "pins": lmap[k].total}
                for k in common
            ],
            "connector": rep.connector,
            "spec": [
                {
                    "pin": pin,
                    "left": lnet,
                    "right": rnet,
                    "left_kind": spec_mod.classify(lnet),
                    "right_kind": spec_mod.classify(rnet),
                }
                for pin, lnet, rnet in rep.pins
            ],
            "report": {
                "verdict": rep.verdict,
                "pins_compared": rep.pins_compared,
                "findings": _findings_json(rep),
                "findings_count": len(rep.findings),
                "notes": rep.notes,
            },
        }

    # ---------- 4 测量定位 ----------
    def measure_plan(self) -> dict:
        if self.report is None:
            raise ValueError("先完成工程分析")
        self.probes = locate_mod.plan(self.report)
        return {
            "probes": [_probe_json(p, self.report.connector) for p in self.probes],
            "design": locate_mod.design_notes(self.report),
        }

    def submit_readings(self, readings: list[dict]) -> dict:
        if self.report is None:
            raise ValueError("先完成工程分析")
        new = []
        for r in readings:
            pins = tuple(str(p) for p in r.get("pins", []))
            cond = str(r.get("condition", "both")).lower()
            kind = str(r.get("kind", "V")).upper()
            value = float(r["value"])
            new.append(locate_mod.Reading(pins, cond, kind, value))
        self.readings = new
        self.diag = locate_mod.diagnose(self.report, self.readings, self.left_nets, self.right_nets)
        return self.diag_json()

    def diag_json(self) -> dict:
        d = self.diag
        if d is None:
            return {"verdict": "", "faults": [], "next_probes": [], "unresolved": [], "design": [], "notes": []}
        return {
            "verdict": d.verdict,
            "faults": [
                {
                    "board": f.board,
                    "pins": f.pins,
                    "net": f.net,
                    "kind": f.kind,
                    "label": KIND_TEXT.get(f.kind, f.kind),
                    "confidence": f.confidence,
                    "evidence": f.evidence,
                    "suspects": f.suspects,
                    "hint": locate_mod._fix_hint(f.kind),
                }
                for f in d.faults
            ],
            "next_probes": [_probe_json(p, self.report.connector) for p in d.next_probes],
            "unresolved": d.unresolved,
            "design": d.design,
            "notes": d.notes,
        }

    # ---------- 5 修复 ----------
    def fix_start(self) -> dict:
        if self.diag is None:
            raise ValueError("先完成测量定位")
        self.plans = fix_mod.build_plans(self.diag, self.report, self.left_nets, self.right_nets)
        self.fix_state = {"idx": 0, "step": 0, "stage": "step", "steps_ok": False}
        return self.fix_prompt()

    def _fault_json(self, idx: int) -> dict:
        plan = self.plans[idx]
        f = plan.fault
        return {
            "board": f.board,
            "pins": f.pins,
            "net": f.net,
            "label": KIND_TEXT.get(f.kind, f.kind),
            "confidence": f.confidence,
            "evidence": f.evidence,
            "suspects": f.suspects,
            "hint": locate_mod._fix_hint(f.kind),
            "index": idx,
            "total": len(self.plans),
        }

    def fix_prompt(self, message: str = "") -> dict:
        if not self.plans:
            return {"done": True, "message": "没有需要修的故障。", "summary": "0 处", "prompt": None}
        st = self.fix_state
        if st["idx"] >= len(self.plans):
            n = len(self.plans)
            return {
                "done": True,
                "message": f"全部 {n} 处都已复验通过，再跑一次测量确认即可。",
                "summary": f"已修复 {n}/{n} 处",
                "prompt": None,
            }
        plan = self.plans[st["idx"]]
        fleet = self._fault_json(st["idx"])
        if st["stage"] == "step":
            step = plan.steps[st["step"]]
            return {
                "done": False,
                "stage": "step",
                "message": message,
                "fault": fleet,
                "title": step.action,
                "measure": step.measure,
                "unit": step.unit,
                "progress": {"step": st["step"] + 1, "total": len(plan.steps)},
                "input": "number",
            }
        target = f"{plan.expected:g} V" if plan.expected is not None else "设计值"
        pins = "、".join(f"第 {p} 针" for p in plan.fault.pins)
        return {
            "done": False,
            "stage": "verify",
            "message": message,
            "fault": fleet,
            "title": f"复验：量 {self.report.connector} {pins}的电压",
            "measure": f"应回到 {target}",
            "unit": "V",
            "progress": {"step": len(plan.steps), "total": len(plan.steps)},
            "input": "number",
        }

    def fix_answer(self, value: float) -> dict:
        if not self.plans:
            return self.fix_prompt()
        st = self.fix_state
        plan = self.plans[st["idx"]]
        if st["stage"] == "step":
            step = plan.steps[st["step"]]
            ok = fix_mod._check(step, value)
            if ok:
                msg = f"通过：{step.on_pass}"
                if step.final:
                    st["steps_ok"] = True
                    st["stage"] = "verify"
                else:
                    st["step"] += 1
            else:
                msg = f"不通过：{step.on_fail}"
                if not step.final:
                    st["stage"] = "verify"
                else:
                    st["step"] += 1
                    if st["step"] >= len(plan.steps):
                        st["stage"] = "verify"
            return self.fix_prompt(msg)

        # verify
        exp = plan.expected
        if exp is None:
            good = st["steps_ok"]
        else:
            good = abs(value - exp) <= max(0.25, exp * 0.05)
        if good:
            msg = "这处已修复。"
            st["idx"] += 1
            st["step"] = 0
            st["stage"] = "step"
            st["steps_ok"] = False
            return self.fix_prompt(msg)
        st["step"] = 0
        st["stage"] = "step"
        st["steps_ok"] = False
        return self.fix_prompt(f"还没修好（{value:g} V）：回到第 1 步，或换下一个候选器件。")


def _pins_human(pins) -> str:
    names = ["板上 GND 测试点" if x.upper() == "GND" else f"第 {x} 针" for x in pins]
    return "、".join(names)


def _probe_json(p, connector: str) -> dict:
    pins = list(p.pins)
    names = _pins_human(pins) if pins else "整板"
    cond = {"both": "两块板接上", "left": "只接主板", "right": "只接对板"}[p.condition]
    if p.kind == "V":
        title = f"{cond}，量{names}的电压（V）" if pins else f"{cond}，量整板总电流（A）"
    elif p.kind == "R":
        title = f"断电、{cond}，量{names}之间的电阻（Ω）"
    else:
        title = f"{cond}，量整板总电流（A）"
    return {
        "pins": pins,
        "condition": p.condition,
        "kind": p.kind,
        "text": names,
        "title": title,
        "label": cond,
        "unit": locate_mod.KINDS[p.kind],
        "expected": p.expected,
        "why": p.why,
    }


APP_HTML = r"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MateCheck 工作台</title>
<style>
:root{--ink:#16202b;--muted:#5b6b7c;--line:#dde5ee;--bg:#f2f6fb;--card:#fff;--blue:#0b67d0;
--red:#c62828;--amber:#a86200;--green:#18794a;--soft:#eef3f9}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:26px 18px 70px}
header{display:flex;align-items:baseline;gap:12px;margin-bottom:18px}
header h1{font-size:22px;margin:0}
header span{color:var(--muted);font-size:13px}
.steps{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin-bottom:18px}
.step{background:#fff;border:1px solid var(--line);border-radius:10px;padding:8px 10px;color:var(--muted);font-size:12px;min-width:0}
.step b{display:block;font-size:11px;opacity:.7;font-weight:500}
.step.on{border-color:var(--blue);color:var(--blue);background:#eef5fe;font-weight:600}
.step.done{color:var(--green);border-color:#bfe0cc;background:#f1faf4}
@media (max-width:760px){.steps{grid-template-columns:repeat(3,minmax(0,1fr))}}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:20px 22px;margin:14px 0}
.card h2{font-size:18px;margin:0 0 10px}
.card h3{font-size:15px;margin:16px 0 6px}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
label{font-size:13px;color:var(--muted);display:block;margin:10px 0 4px}
input[type=text],input[type=number],select{width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:9px;font-size:15px;background:#fbfdff}
input[type=number]{max-width:220px}
button{border:0;border-radius:9px;padding:10px 16px;font-size:14px;cursor:pointer;background:var(--blue);color:#fff;font-weight:600}
button.ghost{background:#fff;color:var(--blue);border:1px solid #b9cfea}
button:disabled{opacity:.45;cursor:default}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left}
th{background:#f7fafd;color:var(--muted);font-size:13px;font-weight:600}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:13px;font-weight:600}
.b-red{background:#fdecec;color:var(--red)}.b-amber{background:#fff4e2;color:var(--amber)}
.b-green{background:#e8f6ee;color:var(--green)}.b-blue{background:#e8f1fd;color:var(--blue)}
.b-grey{background:#eef1f5;color:var(--muted)}
.big{font-size:22px;font-weight:700;margin:8px 0}
.muted{color:var(--muted);font-size:13px}
.msg{padding:10px 14px;border-radius:9px;margin:10px 0;font-size:14px}
.msg.ok{background:#e9f7ef;color:var(--green)}
.msg.bad{background:#fdeeee;color:var(--red)}
.msg.info{background:#eef4fd;color:var(--blue)}
.pin{display:inline-block;padding:2px 8px;border-radius:7px;background:var(--soft);margin:2px 4px 2px 0;font-size:13px}
.gauge{border:1px solid var(--line);border-radius:12px;padding:16px;background:#fbfdff;margin:12px 0}
.gauge .title{font-size:17px;font-weight:600;margin-bottom:4px}
.gauge .measure{color:var(--muted);margin-bottom:10px}
.toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%);background:#1b2430;color:#fff;padding:10px 18px;border-radius:9px;display:none;font-size:14px;max-width:80%;z-index:9}
.hidden{display:none}
.foot{margin-top:22px;color:var(--muted);font-size:12px}
code{background:var(--soft);padding:1px 5px;border-radius:4px}
@media print{body{background:#fff}.steps,button,.toast{display:none}.card{break-inside:avoid}}
</style></head>
<body><div class="wrap">
<header><h1>MateCheck</h1><span>板对板对接检查 · 一步步找到并修好坏的那块板</span></header>
<div class="steps" id="steps">
  <div class="step" data-s="1"><b>第 1 步</b>选两份工程</div>
  <div class="step" data-s="2"><b>第 2 步</b>接口规格书</div>
  <div class="step" data-s="3"><b>第 3 步</b>能不能对接</div>
  <div class="step" data-s="4"><b>第 4 步</b>按提示实测</div>
  <div class="step" data-s="5"><b>第 5 步</b>分步修复</div>
  <div class="step" data-s="6"><b>第 6 步</b>完成</div>
</div>

<section id="s1">
  <div class="card">
    <h2>把两块板的工程文件夹交给它</h2>
    <p class="muted">支持嘉立创EDA专业版 <code>.eprj3</code> 文件夹工程（或指向清单文件的目录）。只在本机读取，不上传。</p>
    <label>主板工程</label>
    <div class="row">
      <input type="text" id="leftPath" placeholder="例如 D:\boards\main">
      <button class="ghost" onclick="pick('left')">选择文件夹…</button>
    </div>
    <label>对板工程</label>
    <div class="row">
      <input type="text" id="rightPath" placeholder="例如 D:\boards\base">
      <button class="ghost" onclick="pick('right')">选择文件夹…</button>
    </div>
    <div class="row" style="margin-top:16px">
      <button id="analyzeBtn" onclick="analyze()">开始分析</button>
      <button class="ghost" onclick="loadExample()">没有工程？用示例试试</button>
    </div>
  </div>
</section>

<section id="s2" class="hidden">
  <div class="card">
    <h2>两侧接口逐针对照</h2>
    <div class="row" style="margin-bottom:6px">
      <span class="muted">连接器</span>
      <select id="connectorSel" onchange="reanalyze()" style="width:auto;min-width:220px"></select>
    </div>
    <div id="specMeta" class="muted"></div>
    <div id="specTable"></div>
    <div class="row" style="margin-top:14px">
      <button onclick="gotoStep(3)">下一步：检查两块板能不能直接对接</button>
      <button class="ghost" onclick="window.print()">打印这张针表</button>
      <button class="ghost" onclick="restart()">重新选工程</button>
    </div>
  </div>
</section>

<section id="s3" class="hidden">
  <div id="mateResult"></div>
  <div class="row">
    <button onclick="startMeasure()">板子已经做好了 → 按提示实测</button>
    <button class="ghost" onclick="gotoStep(1)">返回改工程</button>
  </div>
</section>

<section id="s4" class="hidden">
  <div class="card">
    <h2>按提示测，把读数填回来</h2>
    <p class="muted">一次只问一项。拿不准可以跳过；全部答完后工具会判断：要么继续问，要么直接告诉你是哪块板、哪一针。</p>
    <div id="measureBox"></div>
  </div>
  <div id="diagBox"></div>
  <div class="row"><button class="ghost" onclick="restart()">重新选工程</button></div>
</section>

<section id="s5" class="hidden">
  <div id="fixBox"></div>
  <div class="row"><button class="ghost" onclick="restart()">重新选工程</button></div>
</section>

<section id="s6" class="hidden">
  <div class="card">
    <h2>完成</h2>
    <div id="doneBox" class="big"></div>
    <p class="muted">建议再跑一次测量做整体复验；判定「未发现异常」再上电。</p>
    <div class="row">
      <button onclick="restart()">重新开始</button>
    </div>
  </div>
</section>

<div class="foot">MateCheck · 本地离线工作台 · 所有分析都在本机完成</div>
<div class="toast" id="toast"></div>
</div>
<script>
let STATE = {connector: null, probes: [], probeIdx: 0, readings: [], diag: null, fixing: false};

function toast(text){
  const t = document.getElementById('toast'); t.textContent = text; t.style.display = 'block';
  clearTimeout(window._tt); window._tt = setTimeout(()=>t.style.display='none', 3600);
}
async function api(path, body){
  const res = await fetch(path, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body||{})});
  const data = await res.json();
  if(!res.ok || data.error) throw new Error(data.error || ('HTTP ' + res.status));
  return data;
}
function stepEl(n){ return document.querySelector('.step[data-s="'+n+'"]'); }
function setStep(n){
  for(let i=1;i<=6;i++){
    const el = stepEl(i); el.classList.remove('on','done');
    if(i < n) el.classList.add('done');
    if(i === n) el.classList.add('on');
  }
  for(let i=1;i<=6;i++) document.getElementById('s'+i).classList.toggle('hidden', i !== n);
  window.scrollTo({top:0, behavior:'smooth'});
}
function gotoStep(n){ setStep(n); }

function esc(s){ return String(s==null?'':s).replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }

async function pick(which){
  try{
    const r = await api('/api/pick', {which});
    if(r.path){ document.getElementById(which+'Path').value = r.path; }
  }catch(e){ toast(e.message); }
}
async function loadExample(){
  try{
    const r = await api('/api/example', {});
    document.getElementById('leftPath').value = r.left;
    document.getElementById('rightPath').value = r.right;
    toast('已填入示例工程，点「开始分析」');
  }catch(e){ toast(e.message); }
}
async function analyze(){
  const left = document.getElementById('leftPath').value.trim();
  const right = document.getElementById('rightPath').value.trim();
  if(!left || !right){ toast('先把两个工程路径填上'); return; }
  const btn = document.getElementById('analyzeBtn'); btn.disabled = true; btn.textContent = '分析中…';
  try{
    const data = await api('/api/analyze', {left, right, connector: STATE.connector});
    STATE.analyzeData = data;
    STATE.connector = data.connector;
    renderSpec(data);
    renderMate(data);
    setStep(2);
  }catch(e){ toast(e.message); }
  finally{ btn.disabled = false; btn.textContent = '开始分析'; }
}
async function reanalyze(){
  STATE.connector = document.getElementById('connectorSel').value;
  await analyze();
}
function renderSpec(data){
  const sel = document.getElementById('connectorSel');
  sel.innerHTML = data.connectors.map(c => '<option value="'+esc(c.designator)+'"'+(c.designator===data.connector?' selected':'')+'>'+esc(c.designator)+' · '+esc(c.device||'连接器')+'（'+c.pins+' 针）</option>').join('');
  document.getElementById('specMeta').textContent = data.left.name + ' ↔ ' + data.right.name + ' · 连接器 ' + data.connector + ' · 共 ' + data.spec.length + ' 针';
  let rows = data.spec.map(r => '<tr><td>'+esc(r.pin)+'</td><td>'+esc(r.left||'—')+'</td><td>'+esc(r.right||'—')+'</td><td>'+esc(r.left_kind)+'</td><td>'+esc(r.right_kind)+'</td></tr>').join('');
  document.getElementById('specTable').innerHTML = '<table><tr><th>针</th><th>主板网络</th><th>对板网络</th><th>主板分类</th><th>对板分类</th></tr>'+rows+'</table>';
}
function renderMate(data){
  const r = data.report;
  const blocking = r.findings.filter(f=>f.severity==='BLOCK').length;
  const cls = r.verdict === '通过' ? 'b-green' : (blocking ? 'b-red' : 'b-amber');
  let html = '<div class="card"><h2>对接检查</h2><div class="big"><span class="badge '+cls+'">'+esc(r.verdict)+'</span></div>';
  if(blocking){ html += '<div class="msg info">有 '+blocking+' 处阻断：如果还没做板，先按下面的「怎么改」改设计；板子已经做回来了，就继续往下实测。</div>'; }
  if(!r.findings.length){ html += '<p class="muted">两侧针位与网络一致，没有发现冲突，可以直接按这份针表接线。</p>'; }
  else{
    html += '<p class="muted">共 '+r.findings.length+' 条发现。每条都给了「怎么改」，照着改完再复跑一次。</p>';
    for(const f of r.findings){
      html += '<div class="gauge"><div class="title">第 '+esc(f.pin)+' 针 · '+esc(f.label||f.rule)+(f.severity==='BLOCK'?' <span class="badge b-red">阻断</span>':' <span class="badge b-amber">提示</span>')+' <span class="muted">'+esc(f.rule)+'</span></div>'
        + '<div class="measure">左：'+esc(f.left||'—')+' ↔ 右：'+esc(f.right||'—')+'</div>'
        + '<div>'+esc(f.message)+'</div><div class="muted">怎么改：'+esc(f.suggestion)+'</div></div>';
    }
  }
  if(r.notes && r.notes.length){ html += '<div class="muted" style="margin-top:10px">备注：'+r.notes.map(esc).join('；')+'</div>'; }
  html += '</div>';
  document.getElementById('mateResult').innerHTML = html;
}

async function startMeasure(){
  try{
    const data = await api('/api/measure/plan', {});
    STATE.probes = data.probes; STATE.probeIdx = 0; STATE.readings = []; STATE.diag = null;
    STATE.designNotes = data.design || [];
    document.getElementById('diagBox').innerHTML = '';
    const card = document.getElementById('measureBox').closest('.card');
    if(card) card.classList.remove('hidden');
    setStep(4);
    renderProbe();
  }catch(e){ toast(e.message); }
}
function renderProbe(){
  const box = document.getElementById('measureBox');
  const card = box.closest('.card');
  if(card) card.classList.remove('hidden');
  if(!STATE.probes || STATE.probeIdx >= STATE.probes.length){
    box.innerHTML = '<div class="msg info">这一轮测完了，正在分析…</div>';
    submitReadings();
    return;
  }
  const p = STATE.probes[STATE.probeIdx];
  const n = STATE.probeIdx + 1, total = STATE.probes.length;
  let top = '';
  if(STATE.designNotes && STATE.designNotes.length){
    top = '<div class="msg info">设计层还有 '+STATE.designNotes.length+' 个问题（已跳过这些针）：'+STATE.designNotes.map(esc).join('；')+'</div>';
  }
  box.innerHTML = top + '<div class="muted">第 '+n+' / '+total+' 项</div>'
    + '<div class="gauge"><div class="title">'+esc(p.title)+'</div>'
    + '<div class="measure">期望：'+esc(p.expected||'—')+' · '+esc(p.why)+'</div>'
    + '<div class="row"><input type="number" step="any" id="readingInput" placeholder="填实测值" onkeydown="if(event.key===\'Enter\') submitReading()">'
    + '<button onclick="submitReading()">提交这一项</button>'
    + '<button class="ghost" onclick="skipProbe()">跳过</button></div></div>';
  setTimeout(()=>{ const el=document.getElementById('readingInput'); if(el) el.focus(); }, 50);
}
function submitReading(){
  const el = document.getElementById('readingInput');
  if(!el) return;
  const v = el.value.trim();
  if(v === ''){ toast('先填一个数字'); return; }
  const val = Number(v);
  if(!isFinite(val)){ toast('请输入数字'); return; }
  const p = STATE.probes[STATE.probeIdx];
  STATE.readings.push({pins: p.pins, condition: p.condition, kind: p.kind, value: val});
  STATE.probeIdx += 1;
  renderProbe();
}
function skipProbe(){ STATE.probeIdx += 1; renderProbe(); }
async function submitReadings(){
  try{
    const data = await api('/api/locate/answer', {readings: STATE.readings});
    STATE.diag = data;
    if(data.next_probes && data.next_probes.length && data.faults.length === 0){
      STATE.probes = data.next_probes; STATE.probeIdx = 0;
      document.getElementById('diagBox').innerHTML = '<div class="msg info">还需要补测 '+data.next_probes.length+' 项：</div>';
      renderProbe();
      return;
    }
    renderDiagnosis(data);
  }catch(e){ toast(e.message); }
}
function renderDiagnosis(data){
  const card = document.getElementById('measureBox').closest('.card');
  if(card) card.classList.add('hidden');
  let html = '<div class="card"><h2>测量结论</h2><div class="big">'+esc(data.verdict)+'</div>';
  if(data.faults.length){
    for(const f of data.faults){
      html += '<div class="gauge"><div class="title">'+esc(f.board)+' · 第 '+f.pins.map(esc).join('、')+' 针'+(f.net?'（'+esc(f.net)+'）':'')+' · '+esc(f.label)+' <span class="badge b-grey">'+esc(f.confidence)+'</span></div>';
      html += '<ul>'+f.evidence.map(e=>'<li>'+esc(e)+'</li>').join('')+'</ul>';
      if(f.suspects && f.suspects.length){ html += '<div class="muted">这条网络上的器件：'+f.suspects.map(esc).join('、')+'</div>'; }
      html += '<div class="muted">怎么修：'+esc(f.hint)+'</div></div>';
    }
    html += '<div class="row"><button onclick="startFix()">开始带我一处一处修</button></div>';
  }else{
    html += '<p class="muted">没有定位到故障。可以按设计上电；第一次上电建议用限流电源，观察空载电流。</p>'
      + '<div class="row"><button class="ghost" onclick="restart()">重新选工程</button></div>';
  }
  if(data.unresolved && data.unresolved.length){ html += '<div class="muted">还不能定：'+data.unresolved.map(esc).join('；')+'</div>'; }
  if(data.notes && data.notes.length){ html += '<div class="muted">备注：'+data.notes.map(esc).join('；')+'</div>'; }
  html += '</div>';
  document.getElementById('diagBox').innerHTML = html;
}

async function startFix(){
  try{
    const data = await api('/api/fix/start', {});
    STATE.fixing = true;
    setStep(5);
    renderFix(data);
  }catch(e){ toast(e.message); }
}
function renderFix(data){
  const box = document.getElementById('fixBox');
  if(data.done){
    document.getElementById('doneBox').textContent = data.summary || '已修复';
    setStep(6);
    return;
  }
  const f = data.fault;
  let html = '<div class="card"><h2>第 '+esc(f.board)+' · 第 '+f.pins.map(esc).join('、')+' 针 · '+esc(f.label)+' <span class="badge b-blue">'+esc(f.index+1)+' / '+esc(f.total)+' 处</span></h2>';
  if(data.message){ html += '<div class="msg '+(data.message.startsWith('通过')||data.message.includes('已修复')?'ok':(data.message.startsWith('不通过')||data.message.includes('还没修好')?'bad':'info'))+'">'+esc(data.message)+'</div>'; }
  html += '<div class="gauge"><div class="muted">步骤 '+data.progress.step+' / '+data.progress.total+'</div>'
    + '<div class="title">'+esc(data.title)+'</div>'
    + '<div class="measure">测：'+esc(data.measure)+'</div>'
    + '<div class="row"><input type="number" step="any" id="fixInput" placeholder="填读数" onkeydown="if(event.key===\'Enter\') submitFix()">'
    + '<button onclick="submitFix()">提交读数</button></div>'
    + '<div class="muted" style="margin-top:8px">测完把读数填进来；通过就进下一步，不通过按提示换下一个候选。</div></div>';
  html += '</div>';
  box.innerHTML = html;
  setTimeout(()=>{ const el=document.getElementById('fixInput'); if(el) el.focus(); }, 50);
}
async function submitFix(){
  const el = document.getElementById('fixInput');
  if(!el) return;
  const v = el.value.trim();
  if(v === ''){ toast('先填一个数字'); return; }
  const val = Number(v);
  if(!isFinite(val)){ toast('请输入数字'); return; }
  try{
    const data = await api('/api/fix/answer', {value: val});
    renderFix(data);
  }catch(e){ toast(e.message); }
}

function restart(){
  STATE = {connector: null, probes: [], probeIdx: 0, readings: [], diag: null, fixing: false};
  document.getElementById('leftPath').value = '';
  document.getElementById('rightPath').value = '';
  document.getElementById('diagBox').innerHTML = '';
  document.getElementById('fixBox').innerHTML = '';
  setStep(1);
}
setStep(1);
</script></body></html>"""


class _Handler(BaseHTTPRequestHandler):
    session: Session = Session()

    def log_message(self, fmt, *args):  # noqa: A003
        pass

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj: dict) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):  # noqa: N802
        if self.path in ("/", "/index.html"):
            self._send(200, APP_HTML.encode("utf-8"), "text/html; charset=utf-8")
            return
        self._send(404, b"not found", "text/plain")

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length", "0") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            body = {}
        try:
            if self.path == "/api/pick":
                path = _pick_folder()
                self._json(200, {"path": path or ""})
            elif self.path == "/api/example":
                base = Path(__file__).resolve().parent.parent / "fixtures"
                self._json(200, {"left": str(base / "bench_main"), "right": str(base / "bench_base")})
            elif self.path == "/api/analyze":
                self._json(200, self.session.analyze(body.get("left", ""), body.get("right", ""), body.get("connector")))
            elif self.path == "/api/measure/plan":
                self._json(200, self.session.measure_plan())
            elif self.path == "/api/locate/answer":
                self._json(200, self.session.submit_readings(body.get("readings", [])))
            elif self.path == "/api/fix/start":
                self._json(200, self.session.fix_start())
            elif self.path == "/api/fix/answer":
                self._json(200, self.session.fix_answer(float(body.get("value", 0))))
            else:
                self._json(404, {"error": "未知接口"})
        except Exception as exc:
            self._json(400, {"error": f"{type(exc).__name__}: {exc}"})


def _pick_folder() -> str:
    """用系统文件夹选择框；失败就返回空串，让用户手填路径。"""
    import subprocess

    code = (
        "import tkinter as tk\n"
        "from tkinter import filedialog\n"
        "r=tk.Tk(); r.withdraw(); r.attributes('-topmost', True)\n"
        "p=filedialog.askdirectory(title='选择工程文件夹')\n"
        "print(p or '')\n"
    )
    try:
        proc = subprocess.run(
            [sys.executable, "-c", code], capture_output=True, text=True, timeout=600
        )
        return (proc.stdout or "").strip().splitlines()[-1] if proc.stdout.strip() else ""
    except Exception:
        return ""


def serve(port: int = 8765, open_browser: bool = True) -> None:
    session = Session()
    handler = type("Handler", (_Handler,), {"session": session})
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"MateCheck 工作台已启动：{url}")
    print("在浏览器里打开上面的地址；关闭本窗口或 Ctrl+C 退出。")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
