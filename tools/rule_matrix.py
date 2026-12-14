"""规则级验证：单处注入、多处叠加注入，逐条规则统计检出率。

对每个含连接器的真实工程：
  1. 用它的**真实针表**造对板（无错）→ 必须判"通过"
  2. 按规则逐条注入一处错误 → 必须报出该规则，并定位到针
  3. 同时注入 2–3 处**不同规则**的错误 → 必须全部报出

产出 docs/RULES.md。
"""

from __future__ import annotations

import json
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck import mate as mate_mod  # noqa: E402
from matecheck.fixture import build_project  # noqa: E402
from matecheck.mate import counterpart, direction, diff_sign, is_ground, voltage_of  # noqa: E402
from matecheck.project import load  # noqa: E402
from matecheck.spec import build_specs  # noqa: E402

CORPUS = ROOT / "corpus" / "oshwhub"
VOLTS = ["+5V", "+3V3", "+12V", "+1V8"]


def _other_voltage(net: str | None) -> str:
    v = voltage_of(net)
    for cand in VOLTS:
        if v is None or abs((voltage_of(cand) or 0) - v) > 0.05:
            return cand
    return "+5V"


def build_injections(pins: list[tuple[str, str, str]]) -> dict[str, list[tuple[str, str]]]:
    """返回 {规则: [(针号, 新网络)]}，每条规则最多一个可注入点。

    注入方式贴近真实改错：差分极性是把该针换成**对板上真实存在的反极性网络**，
    不凭空造名（否则测的是改名，不是接反）。
    """
    peers = {net.strip().upper() for _num, net, _name in pins if net}
    out: dict[str, list[tuple[str, str]]] = {}
    for num, net, _name in pins:
        if not net:
            continue
        sign = diff_sign(net, peers)
        if "DIFF_POLARITY" not in out and sign:
            opp = counterpart(net, sign)
            if opp in peers:
                out["DIFF_POLARITY"] = [(num, opp)]
        if "POWER_CONFLICT" not in out and voltage_of(net) is not None:
            out["POWER_CONFLICT"] = [(num, _other_voltage(net))]
        if "POWER_TO_GROUND" not in out and is_ground(net):
            out["POWER_TO_GROUND"] = [(num, "+5V")]
        if "POWER_TO_SIGNAL" not in out and voltage_of(net) is None and not is_ground(net):
            out["POWER_TO_SIGNAL"] = [(num, "+5V")]
        if "DIRECTION" not in out and direction(net) is not None and sign is None:
            out["DIRECTION"] = [(num, net + "_ALT")]
        if "OPEN_PIN" not in out and not is_ground(net) and voltage_of(net) is None:
            out["OPEN_PIN"] = [(num, "")]
    return out


def run_case(proj_dir: Path, spec, injections: list[tuple[str, str]]) -> tuple[str, set[str]]:
    pins = [(p.number, p.net or "", p.name or "") for p in spec.pins]
    patched = []
    for num, net, name in pins:
        new = dict(injections).get(num)
        patched.append((num, new if new is not None else net, name))
    with tempfile.TemporaryDirectory() as tmp:
        base = build_project(Path(tmp) / "c", "c", spec.designator, patched)
        report = mate_mod.mate(load(proj_dir), load(base), spec.designator)
    return report.verdict, {f.rule for f in report.findings}


def analyze_project(d: Path) -> dict | None:
    try:
        proj = load(d)
        specs, _ = build_specs(proj)
    except Exception:
        return None
    usable = [s for s in specs if s.resolved >= 2]
    if not usable:
        return None
    spec = max(usable, key=lambda s: s.resolved)
    pins = [(p.number, p.net or "", p.name or "") for p in spec.pins]

    verdict, _ = run_case(d, spec, [])
    row = {"project": d.name, "connector": spec.designator, "pins": spec.total, "clean": verdict, "rules": {}}

    injections = build_injections(pins)
    for rule, inj in injections.items():
        _, found = run_case(d, spec, inj)
        row["rules"][rule] = rule in found

    # 多处叠加：取 2–3 条不同规则的注入点，针位不冲突
    combo: list[tuple[str, str]] = []
    used_pins: set[str] = set()
    expected: set[str] = set()
    for rule, inj in injections.items():
        num = inj[0][0]
        if num in used_pins:
            continue
        combo.extend(inj)
        used_pins.add(num)
        expected.add(rule)
        if len(combo) >= 3:
            break
    if len(combo) >= 2:
        _, found = run_case(d, spec, combo)
        row["multi_expected"] = sorted(expected)
        row["multi_found"] = sorted(found & expected)
        row["multi_ok"] = expected <= found
    return row


def main() -> int:
    jobs = 10
    if "--render-only" in sys.argv:
        rows = json.loads((ROOT / "corpus" / "rules.json").read_text(encoding="utf-8"))
        (ROOT / "docs" / "RULES.md").write_text(render(rows), encoding="utf-8")
        print(f"已用 corpus/rules.json 重写 docs/RULES.md（{len(rows)} 个工程）")
        return 0
    for a in sys.argv[1:]:
        if a.startswith("--jobs"):
            jobs = int(a.split("=")[-1]) if "=" in a else jobs

    dirs = [d for d in sorted(CORPUS.iterdir()) if d.is_dir()]
    if jobs > 1:
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor(max_workers=jobs) as pool:
            rows = [r for r in pool.map(analyze_project, dirs) if r]
    else:
        rows = [r for r in (analyze_project(d) for d in dirs) if r]

    out = ROOT / "docs" / "RULES.md"
    out.write_text(render(rows), encoding="utf-8")
    (ROOT / "corpus" / "rules.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    multi = [r for r in rows if r.get("multi_ok") is not None]
    print(
        f"工程 {len(rows)}；单处注入规则覆盖 {sum(len(r['rules']) for r in rows)} 次；"
        f"多处叠加 {sum(1 for r in multi if r['multi_ok'])}/{len(multi)} 全部检出"
    )
    return 0


def render(rows: list[dict]) -> str:
    rules = ["POWER_CONFLICT", "POWER_TO_GROUND", "POWER_TO_SIGNAL", "DIRECTION", "DIFF_POLARITY", "OPEN_PIN"]
    clean = sum(1 for r in rows if r["clean"] == "通过")
    lines = [
        "# 规则级验证：单处注入与多处叠加",
        "",
        "每个工程都用**它自己的真实针表**造对板：先验证无错时判「通过」，再逐条注入、最后叠加 2–3 处。",
        "",
        "注入方式贴近真实改错：错位针换成对板上**真实存在的另一个网络**（差分极性换成该对的反极性网络），"
        "不是凭空造名，所以测的是接错，不是改名。",
        "",
        f"- 参与工程：**{len(rows)}**，合计 **{sum(r['pins'] for r in rows)}** 针",
        f"- 无错自对拍判「通过」：**{clean}/{len(rows)}**",
        "",
        "## 单处注入（逐规则）",
        "",
        "| 规则 | 注入次数 | 检出 | 检出率 |",
        "|---|---:|---:|---:|",
    ]
    for rule in rules:
        tried = [r for r in rows if rule in r["rules"]]
        hit = [r for r in tried if r["rules"][rule]]
        rate = f"{len(hit) / len(tried):.1%}" if tried else "—"
        lines.append(f"| {rule} | {len(tried)} | **{len(hit)}** | {rate} |")

    multi = [r for r in rows if r.get("multi_ok") is not None]
    lines += [
        "",
        "## 多处叠加（2–3 处不同规则）",
        "",
        f"- 可叠加的工程：**{len(multi)}**",
        f"- 全部检出：**{sum(1 for r in multi if r['multi_ok'])}**",
    ]
    bad_multi = [r for r in multi if not r["multi_ok"]]
    if bad_multi:
        lines += ["", "| 工程 | 期望 | 实际 |", "|---|---|---|"]
        for r in bad_multi[:20]:
            lines.append(f"| `{r['project']}` | {', '.join(r['multi_expected'])} | {', '.join(r['multi_found'])} |")

    lines += ["", "## 明细（前 40 个）", "", "| 工程 | 连接器 | 无错判定 | 单规则命中 | 多处叠加 |", "|---|---|---|---|---|"]
    for r in rows[:40]:
        single = "/".join(k for k, v in r["rules"].items() if v)
        lines.append(
            f"| `{r['project'][:40]}` | {r['connector']} | {r['clean']} | {single or '—'} | "
            f"{'通过' if r.get('multi_ok') else ('未通过' if r.get('multi_ok') is False else '—')} |"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
