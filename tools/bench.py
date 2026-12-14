"""实板测点包：给一块要上电的板子生成可打印的测点表 + 空白读数 CSV。

用途：把"实板演示"变成可重复的流程，而不是口头描述。
  python tools/bench.py fixtures/bench_main fixtures/bench_base -c J1 -o bench_out
产出：
  bench_out/probe-sheet.html   可打印的测点表（含"实测"空列）
  bench_out/readings.csv       空白读数模板（填完交给 locate --values）
  bench_out/BENCH.txt          现场步骤与安全注意事项
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck import html as html_mod  # noqa: E402
from matecheck import locate as locate_mod  # noqa: E402
from matecheck import mate as mate_mod  # noqa: E402
from matecheck.project import load  # noqa: E402

PROTOCOL = """实板测点流程
============

设备
- 可调限流电源（或 5V 适配器 + 限流模块）
- 万用表（直流电压、电阻/通断）
- 杜邦线/排线、待测的两块板

安全
1. 改线、插拔一律断电。
2. 第一次上电把限流设到预计电流的 1.2 倍；看到电流异常立刻断电。
3. 量电阻必须断电，并把两块板分开；量电压时黑表笔接同侧 GND。

步骤
1. 按 probe-sheet.html 逐项量电压和总电流，填进 readings.csv。
2. 若某一针电压不对，按 locate 的提示断电、只接一侧，量对地电阻，继续填。
3. 把 readings.csv 交给工具：
     matecheck locate <主板> <对板> -c <连接器> --values readings.csv --html report.html
4. 工具给出"哪块板、哪一针、什么故障"；按 fix 的步骤改，改完再测一次复验。
5. 留证：测点表、读数 CSV、report.html、改前/改后照片各一份。
"""


def build(out_dir: Path, left_path: str | Path, right_path: str | Path, connector: str | None = None) -> dict:
    left = load(Path(left_path))
    right = load(Path(right_path))
    report = mate_mod.mate(left, right, connector)
    probes = locate_mod.plan(report)
    design = locate_mod.design_notes(report)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    (out_dir / "probe-sheet.html").write_text(
        html_mod.render_plan(report, probes, design, report.left, report.right),
        encoding="utf-8",
    )

    lines = [
        "# 填完把文件保存为 UTF-8，再交给 locate --values",
        "# pins,condition,kind,value（pins 写 1 或 3+4；condition=both/left/right；kind=V/R/I）",
        "pins,condition,kind,value",
    ]
    for p in probes:
        pins = "+".join(p.pins) if p.pins else "I"
        lines.append(f"# 期望 {p.expected or '—'}：{p.why}")
        lines.append(f"{pins},{p.condition},{p.kind},")
    (out_dir / "readings.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / "BENCH.txt").write_text(PROTOCOL, encoding="utf-8")
    return {
        "dir": out_dir,
        "probes": len(probes),
        "design": len(design),
        "files": ["probe-sheet.html", "readings.csv", "BENCH.txt"],
    }


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="生成实板测点包")
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("-c", "--connector")
    parser.add_argument("-o", "--out", default=str(ROOT / "bench_out"))
    args = parser.parse_args()

    result = build(Path(args.out), args.left, args.right, args.connector)
    print(f"已生成 {result['dir']}")
    print(f"  probe-sheet.html  测点表（可打印）")
    print(f"  readings.csv      空白读数模板（{result['probes']} 项）")
    print(f"  BENCH.txt         现场步骤与安全")
    if result["design"]:
        print(f"注意：有 {result['design']} 个设计层问题，先看 probe-sheet.html 最后一节。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
