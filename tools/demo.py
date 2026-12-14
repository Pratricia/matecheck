"""一条命令跑完整条链，产出可录屏/可审阅的材料。

    python tools/demo.py

生成 demo/：
  spec.md                接口规格书
  mate.md                设计层对接检查
  plan.html              实板测点表（可打印）
  locate.html            单故障分区报告
  locate-multi.html      两块板各一处故障
  fix.html               分步修复流程
  index.html             汇总入口
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck import fix as fix_mod  # noqa: E402
from matecheck import html as html_mod  # noqa: E402
from matecheck import locate as locate_mod  # noqa: E402
from matecheck import mate as mate_mod  # noqa: E402
from matecheck import spec as spec_mod  # noqa: E402
from matecheck.project import load  # noqa: E402

OUT = ROOT / "demo"
F = ROOT / "fixtures"


def _read(name: str):
    return locate_mod.parse_readings((F / name).read_text(encoding="utf-8"))


def build(out: Path = OUT) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    bench_l, bench_r = load(F / "bench_main"), load(F / "bench_base")
    multi_l, multi_r = load(F / "multi_main"), load(F / "multi_base")

    # 1. 规格书
    specs, issues = spec_mod.build_specs(bench_l)
    (out / "spec.md").write_text(spec_mod.render_markdown(specs, issues), encoding="utf-8")

    # 2. 设计层检查（故意有 4 条发现）
    report = mate_mod.mate(multi_l, multi_r, "J1")
    (out / "mate.md").write_text(mate_mod.render_guide(report), encoding="utf-8")

    # 3. 测点表
    bench_report = mate_mod.mate(bench_l, bench_r, "J1")
    probes = locate_mod.plan(bench_report)
    design = locate_mod.design_notes(bench_report)
    (out / "plan.html").write_text(
        html_mod.render_plan(bench_report, probes, design, bench_report.left, bench_report.right),
        encoding="utf-8",
    )

    # 4. 单故障：底板 5V 对地短路
    rd1 = _read("readings-bench-short.csv")
    d1 = locate_mod.diagnose(bench_report, rd1)
    (out / "locate.html").write_text(
        html_mod.render_diagnosis(d1, bench_report, rd1, bench_report.left, bench_report.right),
        encoding="utf-8",
    )

    # 5. 两处故障：两块板各一处短路
    rd2 = _read("readings-multi.csv")
    d2 = locate_mod.diagnose(bench_report, rd2)
    (out / "locate-multi.html").write_text(
        html_mod.render_diagnosis(d2, bench_report, rd2, bench_report.left, bench_report.right),
        encoding="utf-8",
    )

    # 6. 修复流程
    plans = fix_mod.build_plans(d2, bench_report)
    (out / "fix.html").write_text(
        html_mod.render_fix(plans, bench_report.left, bench_report.right, bench_report.connector),
        encoding="utf-8",
    )

    cards = [
        ("接口规格书", "spec.md", "连接器逐针表"),
        ("设计层对接检查", "mate.md", f"{report.verdict}：{len(report.findings)} 条"),
        ("实板测点表", "plan.html", f"{len(probes)} 个测点，可打印"),
        ("故障分区（单处）", "locate.html", d1.verdict),
        ("故障分区（两块板各一处）", "locate-multi.html", d2.verdict),
        ("分步修复", "fix.html", f"{len(plans)} 处，每步带判据"),
    ]
    body = ['<div class="cards">']
    for title, href, desc in cards:
        body.append(
            f'<div class="card"><h2>{title}</h2><p class="note">{desc}</p>'
            f'<p><a class="btn" href="{href}">打开</a></p></div>'
        )
    body.append("</div>")
    (out / "index.html").write_text(
        html_mod._page("MateCheck 演示材料", "全部由 fixtures 生成，可重复运行", "".join(body)),
        encoding="utf-8",
    )
    return {"out": out, "cards": cards}


def main() -> int:
    result = build(OUT)
    print(f"已生成 {result['out']}（{len(result['cards'])} 份材料）")
    print("打开 demo/index.html 即可逐个查看。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
