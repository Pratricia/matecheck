"""故障分区：给读数，必须能说清"哪块板、哪一针、几处"，证据不足就说不足。"""

from __future__ import annotations

from pathlib import Path

import pytest

from matecheck import locate as L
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


def _report(tmp_path: Path, right_pins=None):
    left = build_project(tmp_path / "主板", "主板", "J1", PINS)
    right = build_project(tmp_path / "底板", "底板", "J1", right_pins or PINS)
    return mate_mod.mate(load(left), load(right), "J1")


def _readings(text: str):
    return L.parse_readings(text)


def test_plan_asks_for_rails_not_every_pin(tmp_path: Path) -> None:
    report = _report(tmp_path)
    probes = L.plan(report)
    pins = {p.pins for p in probes}
    assert ("1",) in pins and ("3",) in pins
    assert ("2",) in pins and ("4",) not in pins  # 同一个地网络只测一针
    assert any("共 2 针" in p.why for p in probes if p.pins == ("2",))
    assert ("5",) not in pins  # 信号针没有期望电压，不让人瞎测
    assert any(p.kind == "I" for p in probes)


def test_short_on_one_board_is_located(tmp_path: Path) -> None:
    report = _report(tmp_path)
    diag = L.diagnose(
        report,
        _readings(
            """1,both,V,0.4
2,both,V,0
3,both,V,3.3
4,both,V,0
1+2,left,R,15000
1+2,right,R,0.2
"""
        ),
    )
    assert len(diag.faults) == 1
    f = diag.faults[0]
    assert f.board == "底板"
    assert f.kind == "SHORT"
    assert f.pins == ["1"]
    assert "0.2" in f.evidence[0]


def test_no_output_uses_regulator_evidence(tmp_path: Path) -> None:
    report = _report(tmp_path)
    diag = L.diagnose(
        report,
        _readings(
            """1,both,V,0.4
2,both,V,0
3,both,V,3.3
4,both,V,0
1+2,left,R,15000
1+2,right,R,15000
1,left,V,0
1,right,V,5.0
"""
        ),
        {"+5V": [("U1", "AMS1117-5.0")]},
        {},
    )
    assert [f.kind for f in diag.faults] == ["NO_OUTPUT"]
    assert diag.faults[0].board == "主板"
    assert "AMS1117" in diag.faults[0].evidence[0]


def test_two_faults_on_two_boards_are_counted(tmp_path: Path) -> None:
    report = _report(tmp_path)
    diag = L.diagnose(
        report,
        _readings(
            """1,both,V,0.4
2,both,V,0
3,both,V,0.1
4,both,V,0
1+2,left,R,15000
1+2,right,R,15000
3+4,left,R,15000
3+2,right,R,0.3
1,left,V,0
1,right,V,5.0
"""
        ),
        {"+5V": [("U1", "AMS1117-5.0")]},
        {"+3V3": [("U2", "AMS1117-3.3")]},
    )
    assert len(diag.faults) == 2
    assert {f.board for f in diag.faults} == {"主板", "底板"}
    assert "2 处故障" in diag.verdict


def test_regulator_on_wrong_rail_is_not_treated_as_source(tmp_path: Path) -> None:
    """AMS1117-3.3 挂在 5V 上是负载，不能当成 5V 的源，否则会冤枉主板。"""
    report = _report(tmp_path)
    diag = L.diagnose(
        report,
        _readings(
            """1,both,V,0.4
2,both,V,0
3,both,V,3.3
4,both,V,0
1+2,left,R,15000
1+2,right,R,15000
1,left,V,0
1,right,V,5.0
"""
        ),
        {"+5V": [("U1", "AMS1117-3.3")]},
        {},
    )
    assert [f.kind for f in diag.faults] == ["OVERLOAD"]
    assert diag.faults[0].board == "主板"
    assert "AMS1117" not in diag.faults[0].evidence[0]


def test_regulator_voltage_parsing() -> None:
    assert L._regulator_voltage("AMS1117-3.3") == 3.3
    assert L._regulator_voltage("TP5108E23E-18") == 1.8
    assert L._regulator_voltage("MP1584") is None
    assert L._regulator_voltage("SY7201ABC") is None


def test_missing_readings_ask_instead_of_guessing(tmp_path: Path) -> None:
    report = _report(tmp_path)
    diag = L.diagnose(report, _readings("1,both,V,0.4\n"))
    assert not diag.faults
    assert diag.next_probes
    assert "补测" in diag.verdict


def test_bridge_is_partitioned_by_side(tmp_path: Path) -> None:
    report = _report(tmp_path)
    diag = L.diagnose(
        report,
        _readings(
            """1,both,V,5
2,both,V,0
3,both,V,3.3
4,both,V,0
5+6,left,R,0.3
"""
        ),
    )
    assert [f.kind for f in diag.faults] == ["BRIDGE"]
    assert diag.faults[0].board == "主板"
    assert diag.faults[0].pins == ["5", "6"]


def test_ground_open_is_located(tmp_path: Path) -> None:
    report = _report(tmp_path)
    diag = L.diagnose(
        report,
        _readings(
            """1,both,V,5
2,both,V,1.2
3,both,V,3.3
4,both,V,0
2+4,left,R,0.2
2+4,right,R,5000
"""
        ),
    )
    assert [f.kind for f in diag.faults] == ["GROUND_OPEN"]
    assert diag.faults[0].board == "底板"


def test_design_conflict_is_reported_without_measuring(tmp_path: Path) -> None:
    report = _report(tmp_path, [("1", "+3V3", "A")] + PINS[1:])
    diag = L.diagnose(report, _readings(""))
    assert diag.design and "POWER_CONFLICT" in diag.design[0]
    assert not diag.faults
    # 设计不一致的针不该出现在测点里
    assert all("1" not in p.pins for p in diag.next_probes)


def test_readings_file_errors_are_clear() -> None:
    with pytest.raises(ValueError, match="condition"):
        L.parse_readings("1,bogus,V,0")
    with pytest.raises(ValueError, match="kind"):
        L.parse_readings("1,both,X,0")
    with pytest.raises(ValueError, match="数字"):
        L.parse_readings("1,both,V,abc")
    with pytest.raises(ValueError, match="格式"):
        L.parse_readings("1,both")


def test_render_starts_with_conclusion(tmp_path: Path) -> None:
    report = _report(tmp_path)
    diag = L.diagnose(report, _readings("1,both,V,5\n"))
    text = L.render(diag, report.left, report.right, "J1")
    assert text.splitlines()[0].startswith("# 故障分区")
    assert "## 结论" in text
    assert "怎么测" in text
