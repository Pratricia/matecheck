"""HTML 报告：结构齐全、离线、转义正确。"""

from __future__ import annotations

from pathlib import Path

from matecheck import fix as fix_mod
from matecheck import html as html_mod
from matecheck import locate as locate_mod
from matecheck import mate as mate_mod
from matecheck.fixture import build_project
from matecheck.project import load

PINS = [
    ("1", "+5V", "A"),
    ("2", "GND", "B"),
    ("3", "+3V3", "C"),
    ("4", "GND", "D"),
    ("5", "UART1_TX", "E"),
    ("6", "UART1_RX", "F"),
]


def _report(tmp_path: Path):
    left = build_project(tmp_path / "L", "L", "J1", PINS)
    right = build_project(tmp_path / "R", "R", "J1", PINS)
    return mate_mod.mate(load(left), load(right), "J1")


def _readings(text: str):
    return locate_mod.parse_readings(text)


def test_plan_html_has_table_and_print(tmp_path: Path) -> None:
    report = _report(tmp_path)
    probes = locate_mod.plan(report)
    page = html_mod.render_plan(report, probes, [], "L", "R")
    assert "<!doctype html>" in page
    assert "测点表" in page
    assert "实测" in page  # 留白列
    assert "打印" in page
    assert 'class="pin ' in page
    assert "cdn" not in page.lower()
    assert "http://" not in page and "https://" not in page


def test_diagnosis_html_has_fault_evidence_and_fix(tmp_path: Path) -> None:
    report = _report(tmp_path)
    readings = _readings(
        "1,both,V,0.4\n2,both,V,0\n3,both,V,3.3\n4,both,V,0\n"
        "1+2,left,R,12000\n1+2,right,R,0.2\n1,left,V,0\n1,right,V,5\n"
    )
    diag = locate_mod.diagnose(report, readings)
    page = html_mod.render_diagnosis(diag, report, readings, "L", "R")
    assert "定位到 1 处故障" in page
    assert "对地短路" in page
    assert "怎么修" in page
    assert "读数明细" in page
    assert "fault" in page  # 故障针高亮


def test_html_escapes_untrusted_text(tmp_path: Path) -> None:
    report = _report(tmp_path)
    diag = locate_mod.Diagnosis()
    diag.faults.append(
        locate_mod.Fault(
            board="L", pins=["1"], net="+5V", kind="SHORT", confidence="确定",
            evidence=["<script>alert(1)</script>"],
        )
    )
    page = html_mod.render_diagnosis(diag, report, [], "L", "R")
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page


def test_fix_html_has_steps_and_branches(tmp_path: Path) -> None:
    report = _report(tmp_path)
    readings = _readings(
        "1,both,V,0.4\n2,both,V,0\n3,both,V,3.3\n4,both,V,0\n"
        "1+2,left,R,12000\n1+2,right,R,0.2\n1,left,V,0\n1,right,V,5\n"
    )
    diag = locate_mod.diagnose(report, readings)
    plans = fix_mod.build_plans(diag, report)
    page = html_mod.render_fix(plans, "L", "R", "J1")
    assert "分步修复" in page
    assert "通过" in page and "不通过" in page
    assert "修好的标准" in page
    assert "打印" in page


def test_cli_locate_html_end_to_end(tmp_path: Path) -> None:
    from matecheck import cli

    root = Path(__file__).resolve().parent.parent
    out = tmp_path / "report.html"
    code = cli.main(
        [
            "locate",
            str(root / "fixtures" / "bench_main"),
            str(root / "fixtures" / "bench_base"),
            "-c",
            "J1",
            "--values",
            str(root / "fixtures" / "readings-bench-short.csv"),
            "--html",
            str(out),
        ]
    )
    assert code == 0
    text = out.read_text(encoding="utf-8")
    assert "对地短路" in text
    assert "bench_base" in text
