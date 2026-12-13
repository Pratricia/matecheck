"""解释层与矩阵的离线测试：不联网、不调用模型。"""

from __future__ import annotations

import json
from pathlib import Path

from matecheck import explain as ex
from matecheck import matrix as mx
from matecheck.fixture import build_project
from matecheck.mate import mate
from matecheck.project import load


def _bad_report(tmp_path: Path):
    l = build_project(
        tmp_path / "L", "L", "J1",
        [("1", "+5V", "A"), ("2", "GND", "B")],
    )
    r = build_project(
        tmp_path / "R", "R", "J1",
        [("1", "+3V3", "A"), ("2", "GND", "B")],
    )
    return mate(load(l), load(r))


def test_prompt_contains_engine_facts(tmp_path: Path) -> None:
    report = _bad_report(tmp_path)
    prompt = ex.build_prompt(report)
    assert "POWER_CONFLICT" in prompt
    assert "+5V" in prompt and "+3V3" in prompt
    # 提示词必须明确禁止自算
    assert "不得引入事实中不存在的数值" in prompt


def test_verify_catches_invented_number(tmp_path: Path) -> None:
    report = _bad_report(tmp_path)
    facts = ex.facts_of(report)
    good = "5V 与 3.3V 直连，会反灌。"
    bad = "5V 与 3.3V 直连，建议串 47Ω 电阻。"
    assert ex.verify(good, facts) == []
    assert "47" in ex.verify(bad, facts)


def test_verify_ignores_markdown_numbering(tmp_path: Path) -> None:
    """章节号、列表序号不算编造数字。"""
    report = _bad_report(tmp_path)
    facts = ex.facts_of(report)
    text = "## 1) 会怎样\n## 2) 为什么\n## 3) 怎么改\n1. 断开针 1\n2. 复检\n5V 与 3.3V 直连。"
    assert ex.verify(text, facts) == []


def test_matrix_writes_records_with_stub_runner(tmp_path: Path) -> None:
    report = _bad_report(tmp_path)
    out = tmp_path / "records"

    def stub(model: str, prompt: str) -> tuple[str, str]:
        return "5V 与 3.3V 直连，会反灌。", model

    rows = mx.run_matrix(report, out, case="bad_power", vendors=["deepseek", "zhipu"], runner=stub)
    assert [r.vendor for r in rows] == ["deepseek", "zhipu"]
    assert all(r.ok for r in rows)

    files = list(out.rglob("*.json"))
    assert len(files) == 2
    rec = json.loads(files[0].read_text(encoding="utf-8"))
    for key in ("vendor", "model", "date", "case", "command", "expected", "actual", "pass"):
        assert key in rec
    assert rec["pass"] is True


def test_matrix_marks_failure_and_keeps_going(tmp_path: Path) -> None:
    report = _bad_report(tmp_path)
    out = tmp_path / "records"

    def flaky(model: str, prompt: str) -> tuple[str, str]:
        if "glm" in model:
            raise RuntimeError("模型不可用")
        return "5V 与 3.3V 直连。", model

    rows = mx.run_matrix(report, out, case="bad_power", vendors=["deepseek", "zhipu"], runner=flaky)
    assert rows[0].ok is True
    assert rows[1].ok is False
    assert "模型不可用" in rows[1].error
    assert "通过 1/2 家" in mx.render_matrix(rows)
