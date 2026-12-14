"""对接检查的规则测试：每条判定一正一负。

夹具用 `matecheck.fixture` 现造，不依赖任何真实工程。
"""

from __future__ import annotations

from pathlib import Path

import pytest

from matecheck import mate as mate_mod
from matecheck.fixture import build_project
from matecheck.project import load


def _pair(tmp_path: Path, left_pins, right_pins, right_designator="J1"):
    l = build_project(tmp_path / "L", "L", "J1", left_pins)
    r = build_project(tmp_path / "R", "R", right_designator, right_pins)
    return load(l), load(r)


GOOD_L = [("1", "+5V", "VBUS"), ("2", "GND", "GND"), ("3", "UART1_TX", "PA9"), ("4", "UART1_RX", "PA10")]
GOOD_R = [("1", "+5V", "VIN"), ("2", "GND", "GND"), ("3", "UART1_RX", "PB10"), ("4", "UART1_TX", "PB11")]


def codes(report) -> list[str]:
    return [f.rule for f in report.findings]


def test_matching_boards_pass(tmp_path: Path) -> None:
    left, right = _pair(tmp_path, GOOD_L, GOOD_R)
    report = mate_mod.mate(left, right)
    assert report.verdict == "通过"
    assert report.findings == []
    assert report.pins_compared == 4


def test_power_conflict_blocks(tmp_path: Path) -> None:
    left, right = _pair(tmp_path, GOOD_L, [("1", "+3V3", "VIN")] + GOOD_R[1:])
    report = mate_mod.mate(left, right)
    assert "POWER_CONFLICT" in codes(report)
    assert report.verdict == "不可直接对接"
    conflict = next(f for f in report.findings if f.rule == "POWER_CONFLICT")
    assert conflict.pin == "1"
    assert "5V" in conflict.message and "3.3V" in conflict.message


def test_power_to_ground_blocks(tmp_path: Path) -> None:
    left, right = _pair(tmp_path, GOOD_L, [("1", "GND", "GND")] + GOOD_R[1:])
    report = mate_mod.mate(left, right)
    assert "POWER_TO_GROUND" in codes(report)
    assert report.verdict == "不可直接对接"


def test_same_direction_blocks(tmp_path: Path) -> None:
    # 两个不同名的输出接在同一针上：同名才算同一条网，异名同向即为未交叉
    left, right = _pair(
        tmp_path,
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "UART1_TX", "C")],
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "UART3_TX", "C")],
    )
    report = mate_mod.mate(left, right)
    assert "DIRECTION" in codes(report)


def test_crossed_pair_is_fine(tmp_path: Path) -> None:
    left, right = _pair(
        tmp_path,
        [("1", "UART1_TX", "A"), ("2", "UART1_RX", "B")],
        [("1", "UART1_RX", "A"), ("2", "UART1_TX", "B")],
    )
    assert mate_mod.mate(left, right).findings == []


def test_open_pin_warns(tmp_path: Path) -> None:
    # 针数一致，但右侧第 3 针没有网络 → 单边悬空
    left, right = _pair(
        tmp_path,
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "STATUS_LED", "C")],
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "", "C")],
    )
    report = mate_mod.mate(left, right)
    assert "OPEN_PIN" in codes(report)
    assert next(f for f in report.findings if f.rule == "OPEN_PIN").pin == "3"


def test_pin_count_mismatch(tmp_path: Path) -> None:
    left, right = _pair(tmp_path, GOOD_L, GOOD_R[:3])
    report = mate_mod.mate(left, right)
    assert "PIN_COUNT" in codes(report)
    assert report.verdict == "不可直接对接"


def test_unnamed_pins_are_reported_not_silently_passed(tmp_path: Path) -> None:
    """两侧都没网名的针不能静默当作通过，必须在备注里说明。"""
    left, right = _pair(
        tmp_path,
        [("1", "+5V", "A"), ("2", "", "B")],
        [("1", "+5V", "A"), ("2", "", "B")],
    )
    report = mate_mod.mate(left, right)
    assert any("未参与比对" in n for n in report.notes)


def test_direction_tokens_cover_real_names() -> None:
    """SWCLK / I2S_BCLK 这类没有下划线的名字也要认。"""
    assert mate_mod.direction("SWCLK") == "out"
    assert mate_mod.direction("I2S_BCLK") == "out"
    assert mate_mod.direction("UART1_TX") == "out"
    assert mate_mod.direction("UART1_RX") == "in"
    assert mate_mod.direction("MOSI") == "out"
    assert mate_mod.direction("MISO") == "in"
    assert mate_mod.direction("VBUS") is None


def test_every_finding_has_actionable_suggestion(tmp_path: Path) -> None:
    """每条结论都必须带"怎么改"，不能只报问题。"""
    cases = [
        (GOOD_L, [("1", "+3V3", "VIN")] + GOOD_R[1:]),          # POWER_CONFLICT
        (GOOD_L, [("1", "GND", "GND")] + GOOD_R[1:]),            # POWER_TO_GROUND
        (GOOD_L, [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "UART3_TX", "C"), ("4", "UART1_RX", "D")]),
        ([("1", "USB_DP", "A"), ("2", "USB_DM", "B")], [("1", "USB_DM", "A"), ("2", "USB_DP", "B")]),
    ]
    for left_pins, right_pins in cases:
        left, right = _pair(tmp_path, left_pins, right_pins)
        report = mate_mod.mate(left, right)
        for f in report.findings:
            assert f.suggestion, f"{f.rule} 缺少改法"
            assert f.message


def test_warn_only_verdict_is_not_blocking(tmp_path: Path) -> None:
    """只有提示级问题时，判定不能是"不可直接对接"。"""
    left, right = _pair(
        tmp_path,
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "STATUS_LED", "C")],
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "", "C")],
    )
    report = mate_mod.mate(left, right)
    assert {f.rule for f in report.findings} == {"OPEN_PIN"}
    assert report.verdict == "可以对接，但有风险"


def test_diff_polarity(tmp_path: Path) -> None:
    left, right = _pair(
        tmp_path,
        [("1", "USB_DP", "A"), ("2", "USB_DM", "B")],
        [("1", "USB_DM", "A"), ("2", "USB_DP", "B")],
    )
    # 交换后两侧同针分别是 DP/DM 与 DM/DP，极性判定应报警
    assert "DIFF_POLARITY" in codes(mate_mod.mate(left, right))


def test_swapped_pair_reported_as_one_issue(tmp_path: Path) -> None:
    """差分对整体接反是同一件事，不能拆成两条让人以为是两个问题。"""
    left, right = _pair(
        tmp_path,
        [("1", "USB_DP", "A"), ("2", "USB_DM", "B")],
        [("1", "USB_DM", "A"), ("2", "USB_DP", "B")],
    )
    report = mate_mod.mate(left, right)
    assert len(report.findings) == 2
    text = mate_mod.render_guide(report)
    assert "1 处会在上电时出问题" in text
    assert "第 1、2 针 · 不通（DIFF_POLARITY）" in text
    assert "成对交换" in text


def test_diff_polarity_not_confused_with_direction(tmp_path: Path) -> None:
    """差分对两侧都是 RX，天然同方向，不能报成 TX/RX 未交叉。"""
    left, right = _pair(
        tmp_path,
        [("1", "MIPI_DPHY_CSI1_RX_D0P", "A"), ("2", "MIPI_DPHY_CSI1_RX_D0N", "B")],
        [("1", "MIPI_DPHY_CSI1_RX_D0N", "A"), ("2", "MIPI_DPHY_CSI1_RX_D0P", "B")],
    )
    found = codes(mate_mod.mate(left, right))
    assert "DIFF_POLARITY" in found
    assert "DIRECTION" not in found


def test_diff_sign_ignores_embedded_markers() -> None:
    """`DPHY`、`LED+` 里的 DP / D+ 是子串，不能当成差分极性。"""
    peers = {"MIPI_DPHY_CSI1_RX_D0P", "MIPI_DPHY_CSI1_RX_D0N"}
    assert mate_mod.diff_sign("MIPI_DPHY_CSI1_RX_D0P", peers) == "+"
    assert mate_mod.diff_sign("MIPI_DPHY_CSI1_RX_D0N", peers) == "-"
    # 单看名字不认（DPHY 里的 DP 不是极性）；没有对侧网络时不猜
    assert mate_mod.diff_sign("MIPI_DPHY_CSI1_RX_D0P") is None
    assert mate_mod.diff_sign("VIN") is None
    assert mate_mod.diff_sign("I2C_DSI_VCC_LED+", {"I2C_DSI_VCC_LED+"}) is None


def test_diff_sign_requires_counterpart_for_weak_marks() -> None:
    """`+/-`、`P/N` 这类弱记号，必须连接器上真有反向网络才算差分对。"""
    assert mate_mod.diff_sign("LED_A+", {"LED_A+", "LED_A-"}) == "+"
    assert mate_mod.diff_sign("LED_A+", {"LED_A+"}) is None
    assert mate_mod.diff_sign("CLKP", {"CLKP", "CLKN"}) == "+"
    assert mate_mod.diff_sign("VIN", {"VIN"}) is None
