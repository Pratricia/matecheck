"""盲测：给真实工程随机注入故障，只把读数交给工具，检查它能不能自己找出来。

规则（关键）：
- 出题器（本文件）知道答案；被测工具只拿到 `report + readings + 设计网络表`，拿不到答案。
- 读数由**独立的物理模型**生成，不调用 locate 的判断逻辑。
- 每题随机选工程、随机选板、随机选针，单故障与多故障都测。

用法：
  python tools/blind.py --trials=60 --seed=1            # 单故障
  python tools/blind.py --trials=20 --seed=2 --faults=2 # 同一块板/两块板各一处
产出：docs/BLIND.md、corpus/blind.json
"""

from __future__ import annotations

import dataclasses
import json
import random
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck import locate as locate_mod  # noqa: E402
from matecheck import mate as mate_mod  # noqa: E402
from matecheck.mate import is_ground, voltage_of  # noqa: E402
from matecheck.project import load  # noqa: E402
from matecheck.spec import build_specs, net_index  # noqa: E402

CORPUS = ROOT / "corpus" / "oshwhub"
OUT_MD = ROOT / "docs" / "BLIND.md"
OUT_JSON = ROOT / "corpus" / "blind.json"

REG = re.compile(
    r"AMS1117|LM1117|LM317|MP1584|MP2\d{3}|TPS\d|SY8\d|RT\d{3}|XL70|SGM\d|"
    r"MT3\d|AP2112|ME6211|SPX3819|78L\d|7805|LDO|DCDC|DC-?DC|BUCK|BOOST",
    re.IGNORECASE,
)
GND_REF = "GND"


@dataclass
class Truth:
    kind: str
    side: str
    pins: list[str]
    net: str | None = None
    culprit: str | None = None
    board: str = ""


@dataclass
class Trial:
    index: int
    project: str
    connector: str
    truths: list[Truth]
    conclusion: list[dict] = field(default_factory=list)
    matched: int = 0
    extra_faults: int = 0
    fix_has_culprit: bool | None = None
    fix_rank: int | None = None
    fix_total: int = 0
    fix_found: int = 0
    readings: int = 0

    @property
    def locate_ok(self) -> bool:
        return self.matched == len(self.truths)


def _rk(a: str, b: str) -> tuple[str, str]:
    return tuple(sorted((a, b)))


def nominal(lnet: str | None, rnet: str | None) -> float | None:
    """设计上的期望电压（只读网络名，不看故障）。"""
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


def _reg_voltage(device: str) -> float | None:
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


def _sources(net: str | None, connector: str, table: dict[str, list[tuple[str, str]]]) -> set[str]:
    """哪些板在产生这条轨（独立实现，不调用 locate）。

    型号电压和网络电压对不上（3.3V LDO 挂在 5V 上）算负载，不算源。
    """
    out: set[str] = set()
    if not net:
        return out
    vnet = voltage_of(net)
    for designator, device in table.get(net, []):
        if designator.upper() == connector.upper():
            continue
        if not REG.search(device or ""):
            continue
        dv = _reg_voltage(device)
        if dv is not None and vnet is not None and abs(dv - vnet) > 0.2:
            continue
        out.add("left")
    return out


def _signal_pins(report) -> list[tuple[str, str]]:
    out = []
    for pin, lnet, rnet in report.pins:
        if nominal(lnet, rnet) is None and not is_ground(lnet) and not is_ground(rnet):
            if lnet and rnet:
                out.append((pin, lnet))
    return out


def _gnd_lists(report) -> dict[str, list[str]]:
    return {
        "left": [p for p, l, r in report.pins if is_ground(l)],
        "right": [p for p, l, r in report.pins if is_ground(r)],
    }


def baseline(report, nets, rng: random.Random) -> dict[tuple, float]:
    """无故障时的读数：设计值 + 噪声。"""
    out: dict[tuple, float] = {}
    gl = _gnd_lists(report)
    for pin, lnet, rnet in report.pins:
        exp = nominal(lnet, rnet)
        if exp is None:
            continue
        net = lnet or rnet
        sources = _sources(net, report.connector, nets) or {"left"}
        for cond in ("both", "left", "right"):
            v = exp if cond == "both" or cond in sources else 0.0
            out[(pin,), cond, "V"] = round(v * rng.uniform(0.995, 1.005), 3)
        for side in ("left", "right"):
            ref = next((p for p in gl[side] if p != pin), GND_REF)
            ohm = 0.2 if exp == 0.0 else 12000
            out[_rk(pin, ref), side, "R"] = round(ohm * rng.uniform(0.9, 1.1), 3)
    # 少量无关信号针读数，检查误报
    sig = _signal_pins(report)
    for i in range(len(sig) - 1):
        if rng.random() < 0.12:
            a, b = sig[i][0], sig[i + 1][0]
            for side in ("left", "right"):
                out[_rk(a, b), side, "R"] = round(12000 * rng.uniform(0.9, 1.1), 3)
    return out


def apply_fault(readings: dict[tuple, float], report, truth: Truth, nets, rng: random.Random) -> None:
    """把一个故障的物理现象叠加到读数上。"""
    gl = _gnd_lists(report)
    sources = _sources(truth.net, report.connector, nets) or {"left"}

    if truth.kind in ("SHORT", "NO_OUTPUT"):
        for pin, lnet, rnet in report.pins:
            exp = nominal(lnet, rnet)
            if exp is None or (lnet or rnet) != truth.net:
                continue
            readings[(pin,), "both", "V"] = round(
                (0.4 if truth.kind == "SHORT" else 0.2) * rng.uniform(0.98, 1.02), 3
            )
            for side in ("left", "right"):
                if side == truth.side:
                    v = 0.0
                else:
                    v = exp if side in sources else 0.0
                readings[(pin,), side, "V"] = round(v * rng.uniform(0.99, 1.01), 3)
                ref = next((p for p in gl[side] if p != pin), GND_REF)
                ohm = 0.2 if (truth.kind == "SHORT" and side == truth.side) else 12000
                readings[_rk(pin, ref), side, "R"] = round(ohm * rng.uniform(0.9, 1.1), 3)
        return

    if truth.kind == "GROUND_OPEN":
        pin = truth.pins[0]
        readings[(pin,), "both", "V"] = 1.2
        for side in ("left", "right"):
            ref = next((p for p in gl[side] if p != pin), GND_REF)
            if ref == GND_REF:
                continue
            ohm = 5000 if side == truth.side else 0.2
            readings[_rk(pin, ref), side, "R"] = round(ohm * rng.uniform(0.9, 1.1), 3)
        return

    if truth.kind in ("BRIDGE", "SHORT_GND"):
        a, b = truth.pins[0], truth.pins[1]
        for side in ("left", "right"):
            ohm = 0.3 if side == truth.side else 12000
            readings[_rk(a, b), side, "R"] = round(ohm * rng.uniform(0.9, 1.1), 3)


def _candidates(report, nets, rng: random.Random, only: str | None) -> list[Truth]:
    only = only or None
    rails = [
        (pin, lnet or rnet, exp)
        for pin, lnet, rnet in report.pins
        if (exp := nominal(lnet, rnet)) not in (None, 0.0) and exp > 0.5
    ]
    gnds = [pin for pin, lnet, rnet in report.pins if is_ground(lnet) or is_ground(rnet)]
    signals = _signal_pins(report)
    out: list[Truth] = []

    def want(kind: str) -> bool:
        return only is None or only == kind

    for pin, net, _exp in rails:
        cands = [
            f"{d}（{dev}）"
            for d, dev in nets.get(net, [])
            if d.upper() != report.connector.upper()
        ]
        if want("SHORT") and cands:
            out.append(
                Truth("SHORT", rng.choice(["left", "right"]), [pin], net, rng.choice(cands))
            )
        if want("NO_OUTPUT") and "left" in _sources(net, report.connector, nets):
            vnet = voltage_of(net)
            regs = [
                f"{d}（{dev}）"
                for d, dev in nets.get(net, [])
                if d.upper() != report.connector.upper()
                and REG.search(dev or "")
                and (
                    (dv := _reg_voltage(dev)) is None
                    or (vnet is not None and abs(dv - vnet) <= 0.2)
                )
            ]
            if regs:
                out.append(
                    Truth("NO_OUTPUT", "left", [pin], net, rng.choice(regs))
                )
    if want("GROUND_OPEN") and len(gnds) >= 2:
        for pin in gnds:
            out.append(Truth("GROUND_OPEN", rng.choice(["left", "right"]), [pin], "GND"))

    pairs: list[tuple[tuple[str, str], tuple[str, str]]] = []
    for i, a in enumerate(signals):
        for b in signals[i + 1:]:
            if a[0] != b[0] and a[1] != b[1]:
                pairs.append((a, b))
    rng.shuffle(pairs)
    for a, b in pairs[:60]:
        if want("BRIDGE"):
            out.append(Truth("BRIDGE", rng.choice(["left", "right"]), [a[0], b[0]], a[1]))
        if want("SHORT_GND") and gnds:
            out.append(
                Truth(
                    "SHORT_GND",
                    rng.choice(["left", "right"]),
                    [a[0], gnds[0]],
                    a[1],
                )
            )
    rng.shuffle(out)
    return out


def choose_faults(report, nets, rng: random.Random, count: int, only: str | None = None) -> list[Truth] | None:
    pool = _candidates(report, nets, rng, only)
    for _ in range(60):
        rng.shuffle(pool)
        out: list[Truth] = []
        used_nets: set[str] = set()
        used_pins: set[str] = set()
        for t in pool:
            if len(out) == count:
                break
            if t.net and t.net in used_nets:
                continue
            if set(t.pins) & used_pins:
                continue
            out.append(t)
            if t.net:
                used_nets.add(t.net)
            used_pins.update(t.pins)
        if len(out) == count:
            return out
    return None


def run_trial(index: int, project_dir: Path, rng: random.Random, faults: int, only: str | None = None) -> Trial | None:
    proj = load(project_dir)
    specs, _ = build_specs(proj)
    usable = [s for s in specs if s.resolved >= 2]
    if not usable:
        return None
    if faults >= 3:
        # 多处故障要互不重叠的网络，优先选网络多的连接器
        spec = max(usable, key=lambda s: len({p.net for p in s.pins if p.net}))
    else:
        spec = rng.choice(usable)
    report = mate_mod.mate_specs([spec], [spec], spec.designator, "主板", "对板")
    nets = net_index(proj)
    truths = choose_faults(report, nets, rng, faults, only)
    if truths is None:
        return None

    readings_map = baseline(report, nets, rng)
    for t in truths:
        apply_fault(readings_map, report, t, nets, rng)
        t.board = report.left if t.side == "left" else report.right
    readings = [
        locate_mod.Reading(pins, cond, kind, value)
        for (pins, cond, kind), value in readings_map.items()
    ]
    diag = locate_mod.diagnose(report, readings, nets, nets)

    trial = Trial(index, project_dir.name, spec.designator, truths, readings=len(readings))
    trial.conclusion = [
        {"board": f.board, "pins": f.pins, "kind": f.kind, "net": f.net, "confidence": f.confidence}
        for f in diag.faults
    ]

    matched = 0
    used_faults: set[int] = set()
    for t in truths:
        for i, f in enumerate(diag.faults):
            if i in used_faults or f.board != t.board or f.kind != t.kind:
                continue
            ok = f.net == t.net if t.kind in ("SHORT", "NO_OUTPUT") else bool(set(f.pins) & set(t.pins))
            if ok:
                matched += 1
                used_faults.add(i)
                break
    trial.matched = matched
    trial.extra_faults = max(0, len(diag.faults) - matched)

    from matecheck import fix as fix_mod

    fix_plans = fix_mod.build_plans(diag, report, nets, nets)
    with_culprit = [t for t in truths if t.culprit]
    trial.fix_total = len(with_culprit)
    trial.fix_found = 0
    ranks: list[int] = []
    for t in with_culprit:
        plan = next(
            (
                p
                for p in fix_plans
                if p.fault.board == t.board
                and p.fault.kind == t.kind
                and (p.fault.net == t.net or set(p.fault.pins) & set(t.pins))
            ),
            None,
        )
        if plan is None:
            continue
        labels = fix_mod._suspect_order(plan.fault.suspects)
        if t.culprit in labels:
            trial.fix_found += 1
            ranks.append(labels.index(t.culprit) + 1)
    if trial.fix_total:
        trial.fix_has_culprit = trial.fix_found == trial.fix_total
    if ranks:
        trial.fix_rank = ranks[0]
    return trial


def main() -> int:
    trials = 60
    seed = 1
    faults = 1
    suffix = ""
    only = ""
    projects = ""
    render_only = False
    for a in sys.argv[1:]:
        if a.startswith("--trials"):
            trials = int(a.split("=")[-1])
        elif a.startswith("--seed"):
            seed = int(a.split("=")[-1])
        elif a.startswith("--faults"):
            faults = int(a.split("=")[-1])
        elif a.startswith("--kind"):
            only = a.split("=", 1)[-1].strip().upper()
        elif a.startswith("--projects"):
            projects = a.split("=", 1)[-1]
        elif a.startswith("--suffix"):
            suffix = a.split("=", 1)[-1].strip("-")
        elif a == "--render-only":
            render_only = True

    out_md = ROOT / "docs" / (f"BLIND-{suffix}.md" if suffix else "BLIND.md")
    out_json = ROOT / "corpus" / (f"blind-{suffix}.json" if suffix else "blind.json")

    if render_only:
        raw = json.loads(out_json.read_text(encoding="utf-8"))
        rows = []
        for r in raw:
            rows.append(
                Trial(
                    index=r["index"],
                    project=r["project"],
                    connector=r["connector"],
                    truths=[Truth(**t) for t in r["truths"]],
                    conclusion=r["conclusion"],
                    matched=r["matched"],
                    extra_faults=r["extra_faults"],
                    fix_has_culprit=r.get("fix_has_culprit"),
                    fix_rank=r.get("fix_rank"),
                    fix_total=r.get("fix_total", 0),
                    fix_found=r.get("fix_found", 0),
                    readings=r.get("readings", 0),
                )
            )
        out_md.write_text(render(rows, seed=seed, faults=faults, only=only), encoding="utf-8")
        print(f"已用 {out_json.name} 重写 {out_md.name}（{len(rows)} 题）")
        return 0

    rng = random.Random(seed)
    project_dirs = [d for d in sorted(CORPUS.iterdir()) if d.is_dir()]
    if projects:
        wanted = [w.strip() for w in projects.split(",") if w.strip()]
        project_dirs = [d for d in project_dirs if any(w in d.name for w in wanted)]
    rng.shuffle(project_dirs)
    rows: list[Trial] = []
    attempts = 0
    pool = list(project_dirs)
    max_attempts = max(trials * 10, len(project_dirs) * (faults + 1))
    if faults >= 3:
        max_attempts = max(trials * 6, len(project_dirs) * 4)
    while len(rows) < trials and attempts < max_attempts and pool:
        attempts += 1
        d = pool.pop()
        try:
            t = run_trial(len(rows) + 1, d, rng, faults, only)
        except Exception as exc:
            print(f"! {d.name}: {type(exc).__name__}: {exc}", flush=True)
            continue
        if t is not None:
            rows.append(t)
            if len(rows) % 10 == 0:
                print(f"  {len(rows)}/{trials}", flush=True)
        if not pool:
            pool = list(project_dirs)
            rng.shuffle(pool)

    out_md.write_text(render(rows, seed=seed, faults=faults, only=only), encoding="utf-8")
    out_json.write_text(
        json.dumps([dataclasses.asdict(t) for t in rows], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    ok = sum(1 for t in rows if t.locate_ok)
    print(f"盲测 {len(rows)} 题（每题 {faults} 处故障）：全对 {ok}，错误 {len(rows) - ok}")
    return 0 if ok == len(rows) else 1


def render(rows: list[Trial], seed: int = 1, faults: int = 1, only: str = "") -> str:
    n = len(rows)
    if n == 0:
        return (
            "# 盲测：没有可出题的工程\n\n"
            f"在现有语料里找不到能同时满足 **{faults}** 处互不重叠故障的连接器（seed={seed}）。\n"
            "这说明约束比语料能力更严，不是工具判断失败。\n"
        )
    ok = sum(1 for t in rows if t.locate_ok)
    extra = sum(t.extra_faults for t in rows)
    kinds: dict[str, dict[str, int]] = {}
    for t in rows:
        for tr in t.truths:
            k = kinds.setdefault(tr.kind, {"n": 0, "ok": 0})
            k["n"] += 1
            one = [
                f
                for f in t.conclusion
                if f["board"] == tr.board
                and f["kind"] == tr.kind
                and (f.get("net") == tr.net if tr.kind in ("SHORT", "NO_OUTPUT") else set(f["pins"]) & set(tr.pins))
            ]
            k["ok"] += 1 if one else 0
    culprit_rows = [t for t in rows if t.fix_total]
    culprit_total = sum(t.fix_total for t in culprit_rows)
    culprit_ok = sum(t.fix_found for t in culprit_rows)
    ranks = [t.fix_rank for t in culprit_rows if t.fix_rank]

    lines = [
        "# 盲测：只给读数，工具自己找故障",
        "",
        "每个题都是随机挑真实工程、随机注入故障；被测工具拿不到答案，只拿得到：",
        "两块板的连接器针表、设计网络表、以及一套按物理现象造出来的万用表读数。",
        "",
        "读数由**独立的物理模型**生成（电压跌落、对地电阻、单侧上电、断地），不调用被测逻辑。",
        "",
        "> 这是引擎级盲测：验证「给对读数能不能推对」，不替代实物验证。",
        "",
        f"- 题目：**{n}**，每题 **{faults}** 处故障"
        + (f"，只出 **{only}**" if only else "")
        + f"（seed={seed}，"
        f"`python tools/blind.py --trials={n} --seed={seed} --faults={faults}"
        + (f" --kind={only}" if only else "")
        + "`）",
        f"- 全部答对：**{ok}/{n}（{ok / n:.1%}）**",
        f"- 多报的故障总数：**{extra}**（0 表示没有冤枉别的板/针）",
        "",
        "## 按故障类型",
        "",
        "| 类型 | 注入次数 | 定位正确 |",
        "|---|---:|---:|",
    ]
    for k, v in sorted(kinds.items()):
        lines.append(f"| {k} | {v['n']} | **{v['ok']}** |")
    if culprit_rows:
        lines += [
            "",
            "## 修复流程是否包含真正的坏件",
            "",
            f"- 有明确坏件的注入：**{culprit_total}**（分布在 {len(culprit_rows)} 题）",
            f"- 坏件出现在候选列表里（候选上限 8 个）：**{culprit_ok}/{culprit_total}**",
        ]
        if ranks:
            rs = sorted(ranks)
            lines.append(
                f"- 拆到第几个才找到（中位数）：**{rs[len(rs) // 2]}**；最好 {min(rs)}，最差 {max(rs)}"
            )
    lines += [
        "",
        "## 明细",
        "",
        "| # | 工程 | 注入（板·针·类型） | 工具结论 | 全对 | 多报 | 坏件在候选里 |",
        "|---:|---|---|---|---:|---:|---|",
    ]
    for t in rows:
        want = "；".join(
            f"{tr.side}·{tr.board}·{'/'.join(tr.pins)}·{tr.kind}" for tr in t.truths
        )
        got = "；".join(
            f"{c['board']}·{'/'.join(c['pins'])}·{c['kind']}" for c in t.conclusion
        ) or "（无）"
        fix = "—" if not t.fix_total else f"{t.fix_found}/{t.fix_total}"
        lines.append(
            f"| {t.index} | `{t.project[:30]}` | {want} | {got} | "
            f"{'✅' if t.locate_ok else '❌'} | {t.extra_faults} | {fix} |"
        )
    bad = [t for t in rows if not t.locate_ok]
    lines += ["", "## 错误分析", ""]
    if not bad:
        lines.append("没有定位错误。")
    else:
        for t in bad[:20]:
            want = "；".join(f"{tr.side}·{'/'.join(tr.pins)}·{tr.kind}" for tr in t.truths)
            got = "；".join(
                f"{c['board']}·{'/'.join(c['pins'])}·{c['kind']}" for c in t.conclusion
            ) or "无"
            lines.append(f"- 第 {t.index} 题（`{t.project}`）：注入 {want}，工具给出 {got}。")
    lines += [
        "",
        "## 口径",
        "",
        "- 全对：每一处注入的故障都被单独找到，板、类型一致，电源类按网络比对、其它按针号比对。",
        "- 多报：除了正确结论之外多出来的故障条数。",
        "- 坏件：注入时选定的那颗器件；只检查它有没有出现在修复流程的候选里。",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
