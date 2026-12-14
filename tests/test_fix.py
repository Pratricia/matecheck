"""分步修复：候选顺序、每步判据、复验通过才算修好。"""

from __future__ import annotations

from pathlib import Path

from matecheck import fix as F
from matecheck import locate as L
from matecheck import mate as mate_mod
from matecheck.fixture import build_project
from matecheck.project import load

PINS = [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "UART1_TX", "C"), ("4", "GND", "D")]


def _report(tmp_path: Path):
    left = build_project(tmp_path / "主板", "主板", "J1", PINS)
    right = build_project(tmp_path / "底板", "底板", "J1", PINS)
    return mate_mod.mate(load(left), load(right), "J1")


def _short_fault(**kw) -> L.Fault:
    return L.Fault(
        board="底板",
        pins=["1"],
        net="+5V",
        kind="SHORT",
        confidence="确定",
        evidence=["接上时 0.4 V"],
        suspects=["U3（AMS1117-5.0）", "C7（100uF）", "R9（10k）"],
        **kw,
    )


def test_caps_are_tried_before_ics() -> None:
    plan = F.build_plans(L.Diagnosis(faults=[_short_fault()]), _report_fixture(None))
    actions = [s.action for s in plan[0].steps]
    assert any("C7" in a for a in actions)
    assert actions.index(next(a for a in actions if "C7" in a)) < actions.index(
        next(a for a in actions if "U3" in a)
    )


def _report_fixture(tmp_path):
    import tempfile

    return _report(Path(tempfile.mkdtemp()))


def test_no_output_plan_goes_input_en_replace() -> None:
    fault = L.Fault(
        board="主板", pins=["1"], net="+5V", kind="NO_OUTPUT", confidence="确定",
        evidence=["只给主板上电 0 V"], source="U1（AMS1117-5.0）",
    )
    plan = F.build_plans(L.Diagnosis(faults=[fault]), _report_fixture(None))[0]
    text = " ".join(s.action for s in plan.steps)
    assert "输入脚" in text and "EN" in text and "更换 U1" in text


def test_walk_stops_at_the_shorted_part(tmp_path: Path) -> None:
    plan = F.build_plans(L.Diagnosis(faults=[_short_fault()]), _report(tmp_path))[0]
    said: list[str] = []
    answers = iter(["0.2", "300", "5.0"])  # 目视仍短 → 拆 C7 后恢复 → 复验 5V
    result = F.walk([plan], "J1", ask=lambda _p: next(answers), say=said.append)
    text = "\n".join(said)
    assert "短路件就是 C7" in text
    assert result == "已修复"


def test_walk_reports_unfixed_when_verify_fails(tmp_path: Path) -> None:
    plan = F.build_plans(L.Diagnosis(faults=[_short_fault()]), _report(tmp_path))[0]
    said: list[str] = []
    answers = iter(["0.2", "0.2", "0.2", "0.2", "0.2", "0.4"])
    result = F.walk([plan], "J1", ask=lambda _p: next(answers), say=said.append)
    assert result == "未完成"
    assert "还没修好" in "\n".join(said)


def test_signal_bridge_verifies_by_resistance_not_voltage(tmp_path: Path) -> None:
    fault = L.Fault("主板", ["3", "4"], None, "BRIDGE", "确定", ["两针 0.3 Ω"])
    plan = F.build_plans(L.Diagnosis(faults=[fault]), _report(tmp_path))[0]
    assert plan.expected is None
    said: list[str] = []
    calls: list[str] = []

    def ask(prompt: str) -> str:
        calls.append(prompt)
        return "2e6"

    assert F.walk([plan], "J1", ask=ask, say=said.append) == "已修复"
    assert len(calls) == 1  # 只问电阻，不额外问电压


def test_render_has_checkpoints_and_final_verify(tmp_path: Path) -> None:
    plan = F.build_plans(L.Diagnosis(faults=[_short_fault()]), _report(tmp_path))
    text = F.render_plans(plan, "主板", "底板", "J1")
    assert "修好的标准" in text
    assert "复验" in text
    assert "matecheck locate" in text


def test_no_faults_means_nothing_to_fix(tmp_path: Path) -> None:
    assert F.build_plans(L.Diagnosis(), _report(tmp_path)) == []
    said: list[str] = []
    assert F.walk([], "J1", ask=lambda _p: "", say=said.append) == "无需修复"
