"""在位测量表测试。"""

from __future__ import annotations

from pathlib import Path

from matecheck import measure
from matecheck.fixture import build_project
from matecheck.project import load


def _pair(tmp_path: Path):
    left = build_project(
        tmp_path / "L", "L", "J1",
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "UART1_TX", "C")],
    )
    right = build_project(
        tmp_path / "R", "R", "J1",
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "UART1_RX", "C")],
    )
    return load(left), load(right)


def test_expected_values_from_net_names(tmp_path: Path) -> None:
    left, right = _pair(tmp_path)
    table = measure.build_table(left, right, "J1")
    rows = {r.pin: r for r in table.rows}
    assert rows["1"].expected.startswith("5.00 V")
    assert rows["2"].expected == "0 V"
    assert "逻辑电平" in rows["3"].expected


def test_unnamed_pin_marked_not_connected(tmp_path: Path) -> None:
    left = build_project(tmp_path / "L2", "L2", "J1", [("1", "", "A")])
    right = build_project(tmp_path / "R2", "R2", "J1", [("1", "", "A")])
    table = measure.build_table(load(left), load(right), "J1")
    assert table.rows[0].expected == "未连接"


def test_render_contains_disclaimer(tmp_path: Path) -> None:
    left, right = _pair(tmp_path)
    text = measure.render(measure.build_table(left, right, "J1"))
    assert "未做供电路径分析" in text
    assert "| 针 |" in text
