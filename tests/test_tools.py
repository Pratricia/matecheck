"""工具脚本：测点包与演示材料必须能重复生成。"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import bench  # noqa: E402
import demo  # noqa: E402


def test_bench_builds_printable_kit(tmp_path: Path) -> None:
    result = bench.build(
        tmp_path / "bench",
        ROOT / "fixtures" / "bench_main",
        ROOT / "fixtures" / "bench_base",
        "J1",
    )
    out = tmp_path / "bench"
    assert (out / "probe-sheet.html").exists()
    assert (out / "BENCH.txt").read_text(encoding="utf-8").count("安全") >= 1
    csv = (out / "readings.csv").read_text(encoding="utf-8")
    assert "pins,condition,kind,value" in csv
    assert "both,V," in csv  # 留空，等人填
    assert result["probes"] >= 3


def test_demo_builds_all_reports(tmp_path: Path) -> None:
    result = demo.build(tmp_path / "demo")
    out = tmp_path / "demo"
    for name in (
        "spec.md",
        "mate.md",
        "plan.html",
        "locate.html",
        "locate-multi.html",
        "fix.html",
        "index.html",
    ):
        assert (out / name).exists(), name
    index = (out / "index.html").read_text(encoding="utf-8")
    assert "演示材料" in index
    assert "locate-multi.html" in index
    assert len(result["cards"]) == 6
