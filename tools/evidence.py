"""连接器工程的实际可用性验证。

对语料中每个"带连接器"的真实工程：
  1. 导出接口规格书，统计可用性（有几个连接器、几针有网名）
  2. 用**该板真实针表**生成一个对板 → 对接检查应为"通过"
  3. 在对板里注入一处错位（改动一针的网络名）→ 应报阻断级冲突，且定位到该针

产出 docs/EVIDENCE.md 与 corpus/evidence.json。
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck import mate as mate_mod  # noqa: E402
from matecheck.fixture import build_project  # noqa: E402
from matecheck.mate import voltage_of  # noqa: E402
from matecheck.project import load  # noqa: E402
from matecheck.spec import build_specs  # noqa: E402

CORPUS = ROOT / "corpus"


def pick_connector(specs):
    """选针数最多、有网名针最多的连接器。"""
    usable = [s for s in specs if s.resolved >= 2]
    if not usable:
        return None
    return max(usable, key=lambda s: (s.resolved, s.total))


def inject(spec):
    """构造 (对板针表, 期望命中的针号, 说明)。

    优先制造电压冲突；没有电压网络时制造电源对地。
    """
    pins = [(p.number, p.net) for p in spec.pins if p.net]
    if not pins:
        return None

    volts = [(n, net) for n, net in pins if voltage_of(net) is not None]
    if volts:
        num, net = volts[0]
        v = voltage_of(net) or 5.0
        other = "+3V3" if abs(v - 3.3) > 0.05 else "+5V"
        return num, other, f"把 {net} 改成 {other}"

    grounds = [(n, net) for n, net in pins if "GND" in (net or "").upper()]
    if grounds:
        num, net = grounds[0]
        return num, "+5V", f"把 {net} 改成 +5V（电源对地）"

    return None


def run_board(project_dir: Path, designator: str, pins) -> dict:
    """跑一次干净对接 + 一次注入对接。pins: [(针号, 网络, 引脚名)]"""
    with tempfile.TemporaryDirectory() as tmp:
        base = build_project(Path(tmp) / "mate_clean", "mate_clean", designator, pins)
        left = load(project_dir)
        clean = mate_mod.mate(left, load(base))

        bad_pin, bad_net, desc = inject_spec(pins)
        bad_pins = [(n, bad_net if n == bad_pin else net, name) for n, net, name in pins]
        bad = build_project(Path(tmp) / "mate_bad", "mate_bad", designator, bad_pins)
        injected = mate_mod.mate(left, load(bad))

    hit = [f for f in injected.findings if f.pin == bad_pin and f.severity == "BLOCK"]
    return {
        "clean_verdict": clean.verdict,
        "clean_findings": len(clean.findings),
        "inject_pin": bad_pin,
        "inject_desc": desc,
        "detected": bool(hit),
        "detected_rule": hit[0].rule if hit else "",
    }


def inject_spec(pins):
    """pins: [(针号, 网络, 引脚名)]，返回 (针号, 新网络, 说明)。"""
    volts = [(n, net) for n, net, _ in pins if voltage_of(net) is not None]
    if volts:
        num, net = volts[0]
        v = voltage_of(net) or 5.0
        other = "+3V3" if abs(v - 3.3) > 0.05 else "+5V"
        return num, other, f"{net} → {other}"
    grounds = [(n, net) for n, net, _ in pins if "GND" in (net or "").upper()]
    if grounds:
        num, net = grounds[0]
        return num, "+5V", f"{net} → +5V（电源对地）"
    # 只有信号针：把某个定向信号改成同向的另一个名字 → 未交叉
    for num, net, _ in pins:
        if not net:
            continue
        up = net.upper()
        if any(t in up for t in ("TX", "MOSI", "SCL", "CS", "CLK")):
            return num, net + "_ALT", f"{net} → {net}_ALT（同向未交叉）"
        if any(t in up for t in ("RX", "MISO", "SDA")):
            return num, net + "_ALT", f"{net} → {net}_ALT（同向未交叉）"
    return "", "", ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/EVIDENCE.md")
    args = ap.parse_args()

    results = json.loads((CORPUS / "results.json").read_text(encoding="utf-8"))
    boards = [r for r in results if r.get("ok") and not r.get("skipped") and r.get("connectors", 0) > 0]

    rows = []
    for r in boards:
        proj_dir = CORPUS / r["project"].rsplit("\\", 1)[0]
        t0 = time.time()
        try:
            proj = load(proj_dir)
            specs, _ = build_specs(proj)
        except Exception as exc:
            rows.append({"project": r["project"], "status": f"解析失败: {exc}"})
            continue

        spec = pick_connector(specs)
        totals = {
            "pins_all": sum(s.total for s in specs),
            "named_all": sum(s.resolved for s in specs),
            "connectors": len(specs),
        }
        if spec is None:
            rows.append({
                "project": r["project"],
                "status": "no_named_pins",
                **totals,
            })
            continue

        pins = [(p.number, p.net or "", p.name or "") for p in spec.pins]
        try:
            outcome = run_board(proj_dir, spec.designator, pins)
        except Exception as exc:
            rows.append({"project": r["project"], "status": f"对接检查失败: {exc}"})
            continue

        rows.append({
            "project": r["project"],
            "status": "ok",
            **totals,
            "connector": spec.designator,
            "pins": spec.total,
            "named": spec.resolved,
            "seconds": round(time.time() - t0, 2),
            **outcome,
        })

    (CORPUS / "evidence.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    Path(args.out).write_text(render(rows, example_for(best_row(rows), boards)), encoding="utf-8")
    ok = [r for r in rows if r.get("status") == "ok"]
    print(f"板卡 {len(rows)}，可用 {len(ok)}，注入检出 {sum(1 for r in ok if r.get('detected'))}")
    return 0


def best_row(rows):
    ok = [r for r in rows if r.get("status") == "ok"]
    if not ok:
        return None
    return max(ok, key=lambda r: r.get("named", 0))


def example_for(row, boards) -> list[str]:
    """取针名最多的那个工程，输出它的真实针表（截断到 20 行）。"""
    if not row:
        return []
    proj_dir = CORPUS / row["project"].rsplit("\\", 1)[0]
    try:
        specs, _ = build_specs(load(proj_dir))
    except Exception:
        return []
    spec = pick_connector(specs)
    if spec is None:
        return []
    from matecheck.spec import render_markdown

    text = render_markdown([spec], [])
    body = [ln for ln in text.splitlines() if ln.strip()]
    return [
        "",
        f"## 一个真实例子：`{row['project'].split(chr(92))[0]}`",
        "",
        f"连接器 `{spec.designator}`（{spec.device}），{spec.resolved}/{spec.total} 针有网名。",
        "",
        *body[:26],
    ]


def render(rows: list[dict], example: list[str] | None = None) -> str:
    ok = [r for r in rows if r.get("status") == "ok"]
    clean_pass = [r for r in ok if r.get("clean_verdict") == "通过"]
    injectable = [r for r in ok if r.get("inject_desc")]
    detected = [r for r in injectable if r.get("detected")]

    lines = [
        "# 带连接器工程的实际可用性验证",
        "",
        "两个口径分开算：**规格书**只要连接器有引脚就有内容；**对接检查**要求至少两针有网名才能比对。",
        "",
        f"- 带连接器的真实工程：**{len(rows)}**",
        f"- 规格书可用（有连接器引脚）：**{sum(1 for r in rows if r.get('pins_all', 0) > 0)}**",
        f"- 对接检查可用（≥2 针有网名）：**{len(ok)}**",
        f"- 干净对接判定为「通过」：**{len(clean_pass)}**",
        f"- 可注入错位的板卡：**{len(injectable)}**",
        f"- 注入后被检出：**{len(detected)}**",
    ]
    if injectable:
        lines.append(f"- 注入检出率：**{len(detected) / len(injectable):.1%}**")
    lines += [
        "",
        "注入方式：按真实针表造一个对板，只改其中一针（电压冲突 / 电源对地 / 同向信号未交叉），看工具能否定位到该针。",
        "",
        "## 明细",
        "",
        "| 工程 | 连接器 | 针数 | 有网名 | 干净对接 | 注入 | 检出规则 |",
        "|---|---|---:|---:|---|---|---|",
    ]
    for r in ok[:60]:
        lines.append(
            f"| `{r['project']}` | {r['connector']} | {r['pins']} | {r['named']} | "
            f"{r['clean_verdict']} | {r.get('inject_desc') or '无法注入'} | {r.get('detected_rule') or '—'} |"
        )
    skipped = [r for r in rows if r.get("status") != "ok"]
    if skipped:
        lines += ["", "## 未参与", "", "| 工程 | 原因 |", "|---|---|"]
        for r in skipped[:40]:
            lines.append(f"| `{r['project']}` | {r.get('status')} |")
    if example:
        lines += example
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
