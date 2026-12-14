"""上手指引的验收：命令能照抄、位号是工程里真有的、读不到就说读不到。"""

from __future__ import annotations

from pathlib import Path

from matecheck import guide
from matecheck.fixture import build_project
from matecheck.project import load
from matecheck.spec import build_specs

PINS = [("1", "+5V", "VIN"), ("2", "GND", "GND"), ("3", "UART1_TX", "TX"), ("4", "UART1_RX", "RX")]


def _project(tmp_path: Path):
    path = build_project(tmp_path / "board", "board", "J2", PINS)
    return path, load(path)


def test_guide_uses_real_designator_and_paths(tmp_path: Path) -> None:
    path, proj = _project(tmp_path)
    specs, issues = build_specs(proj)
    text = guide.render(path, specs, issues, right=path)

    assert "J2" in text
    assert f"matecheck doctor {path}" in text
    assert f"matecheck spec {path} -c J2" in text
    assert f"matecheck mate {path} {path} -c J2" in text
    assert f"matecheck measure {path} {path} -c J2" in text
    # 每一步都要说清"怎么算过"，不能只有命令
    assert text.count("怎么算过") >= 3
    assert "先断电" in text


def test_guide_states_limits_when_no_connector() -> None:
    text = guide.render("some/project", [], ["3 页原理图缺失"])
    assert "没有可用的连接器" in text
    assert "标准版" in text
    assert "3 页原理图缺失" in text
    # 读不到就不要给对接命令，避免假装成功
    assert "matecheck mate" not in text


def test_guide_without_right_uses_placeholder(tmp_path: Path) -> None:
    path, proj = _project(tmp_path)
    specs, issues = build_specs(proj)
    text = guide.render(path, specs, issues)
    assert "<对板工程目录>" in text
