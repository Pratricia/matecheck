"""网页工作台后端：按正常用户的顺序走一遍。

选工程 → 接口 → 对接 → 测量 → 定位 → 分步修复 → 完成。
"""

from __future__ import annotations

from pathlib import Path

import pytest

from matecheck import ui

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "fixtures"


def _session() -> ui.Session:
    s = ui.Session()
    s.analyze(str(FIX / "bench_main"), str(FIX / "bench_base"))
    return s


def test_analyze_returns_spec_and_verdict() -> None:
    data = _session().analyze(str(FIX / "bench_main"), str(FIX / "bench_base"))
    assert data["connector"] == "J1"
    assert len(data["spec"]) == 6
    assert data["report"]["verdict"] == "通过"


def test_analyze_merges_diff_pair_findings() -> None:
    data = ui.Session().analyze(str(FIX / "multi_main"), str(FIX / "multi_base"))
    fl = data["report"]["findings"]
    rules = [f["rule"] for f in fl]
    assert rules.count("DIFF_POLARITY") == 1
    pair = next(f for f in fl if f["rule"] == "DIFF_POLARITY")
    assert pair["pin"] == "5、6"
    assert all(f.get("label") for f in fl)


def test_analyze_rejects_missing_path() -> None:
    with pytest.raises(ValueError, match="找不到"):
        ui.Session().analyze("no/such/dir", str(FIX / "bench_base"))


def test_measure_then_locate() -> None:
    s = _session()
    plan = s.measure_plan()
    assert len(plan["probes"]) >= 3
    data = s.submit_readings(
        [
            {"pins": ["1"], "condition": "both", "kind": "V", "value": 0.4},
            {"pins": ["2"], "condition": "both", "kind": "V", "value": 0},
            {"pins": ["3"], "condition": "both", "kind": "V", "value": 3.3},
            {"pins": ["4"], "condition": "both", "kind": "V", "value": 0},
            {"pins": ["1", "2"], "condition": "left", "kind": "R", "value": 12000},
            {"pins": ["1", "2"], "condition": "right", "kind": "R", "value": 0.2},
        ]
    )
    assert data["faults"] and data["faults"][0]["board"] == "bench_base"
    assert data["faults"][0]["label"] == "对地短路"
    assert data["next_probes"] == []


def test_fix_walk_reaches_done() -> None:
    s = _session()
    s.submit_readings(
        [
            {"pins": ["1"], "condition": "both", "kind": "V", "value": 0.4},
            {"pins": ["2"], "condition": "both", "kind": "V", "value": 0},
            {"pins": ["3"], "condition": "both", "kind": "V", "value": 3.3},
            {"pins": ["4"], "condition": "both", "kind": "V", "value": 0},
            {"pins": ["1", "2"], "condition": "left", "kind": "R", "value": 12000},
            {"pins": ["1", "2"], "condition": "right", "kind": "R", "value": 0.2},
        ]
    )
    p = s.fix_start()
    assert p["stage"] == "step" and p["fault"]["board"] == "bench_base"
    seen_step_fail = False
    while not p["done"]:
        if p["stage"] == "verify":
            p = s.fix_answer(5.0)
        else:
            # 每次先报"仍短路"走完候选，再报短路消失
            if not seen_step_fail:
                p = s.fix_answer(0.2)
                seen_step_fail = True
            else:
                p = s.fix_answer(9999.0)
    assert seen_step_fail
    assert p["done"] and "1/1" in p["summary"]


def test_fix_walk_two_faults() -> None:
    s = _session()
    s.submit_readings(
        [
            {"pins": ["1"], "condition": "both", "kind": "V", "value": 0.4},
            {"pins": ["2"], "condition": "both", "kind": "V", "value": 0},
            {"pins": ["3"], "condition": "both", "kind": "V", "value": 0.2},
            {"pins": ["4"], "condition": "both", "kind": "V", "value": 0},
            {"pins": ["1", "2"], "condition": "left", "kind": "R", "value": 12000},
            {"pins": ["1", "2"], "condition": "right", "kind": "R", "value": 0.2},
            {"pins": ["3", "4"], "condition": "left", "kind": "R", "value": 0.2},
            {"pins": ["3", "4"], "condition": "right", "kind": "R", "value": 12000},
        ]
    )
    p = s.fix_start()
    assert p["fault"]["total"] == 2
    guard = 0
    while not p["done"] and guard < 60:
        guard += 1
        if p["stage"] == "verify":
            exp = 5.0 if p["fault"]["net"] == "+5V" else 3.3
            p = s.fix_answer(exp)
        else:
            p = s.fix_answer(9999.0)
    assert p["done"] and "2/2" in p["summary"]


def test_ui_html_has_no_external_resources() -> None:
    html = ui.APP_HTML
    assert "http://" not in html and "https://" not in html
    assert "cdn" not in html.lower()
    for step in ("把两块板的工程文件夹交给它", "两侧接口逐针对照", "对接检查", "按提示测", "分步修复"):
        assert step in html
