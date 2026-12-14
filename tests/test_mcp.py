"""MCP 服务功能测试：工具清单、三个工具的真实调用。"""

from __future__ import annotations

import json
from pathlib import Path

from matecheck import mcp
from matecheck.fixture import build_project


def _init():
    return mcp.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})


def test_initialize_and_tool_list() -> None:
    init = _init()
    assert init["result"]["serverInfo"]["name"] == "matecheck"
    listed = mcp.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    names = [t["name"] for t in listed["result"]["tools"]]
    assert names == [
        "matecheck_doctor",
        "matecheck_spec",
        "matecheck_mate",
        "matecheck_measure",
        "matecheck_locate",
        "matecheck_fix",
        "matecheck_guide",
    ]


def test_tools_call_doctor_spec_mate(tmp_path: Path) -> None:
    left = build_project(
        tmp_path / "L", "L", "J1",
        [("1", "+5V", "A"), ("2", "GND", "B"), ("3", "UART1_TX", "C")],
    )
    right = build_project(
        tmp_path / "R", "R", "J1",
        [("1", "+3V3", "A"), ("2", "GND", "B"), ("3", "UART1_RX", "C")],
    )

    def call(name: str, args: dict) -> dict:
        reply = mcp.handle(
            {"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {"name": name, "arguments": args}}
        )
        return reply["result"]

    doc = call("matecheck_doctor", {"path": str(left)})
    payload = json.loads(doc["content"][0]["text"])
    assert payload["components"] >= 1

    spec = call("matecheck_spec", {"path": str(left), "connector": "J1"})
    assert "J1" in spec["content"][0]["text"]

    mate = call("matecheck_mate", {"left": str(left), "right": str(right), "connector": "J1"})
    text = mate["content"][0]["text"]
    assert "POWER_CONFLICT" in text
    assert "不可直接对接" in text
    # 返回的是能照着做的指引，不是光一张表
    assert "第一步做什么" in text
    assert "先断电" in text

    table = call("matecheck_measure", {"left": str(left), "right": str(right), "connector": "J1"})
    assert "期望值" in table["content"][0]["text"]

    guide = call("matecheck_guide", {"path": str(left), "right": str(right), "connector": "J1"})
    assert "matecheck mate" in guide["content"][0]["text"]

    plan = call("matecheck_locate", {"left": str(left), "right": str(right), "connector": "J1"})
    assert "第一步" in plan["content"][0]["text"]

    # 设计冲突的板对：只报设计层，不让人去测
    conflict = call(
        "matecheck_locate",
        {
            "left": str(left),
            "right": str(right),
            "connector": "J1",
            "readings": [{"pins": ["1"], "condition": "both", "kind": "V", "value": 3.3}],
        },
    )
    assert "POWER_CONFLICT" in conflict["content"][0]["text"]

    # 设计一致的板对：读数能定位到具体哪块板
    clean_l = build_project(
        tmp_path / "CL", "CL", "J1", [("1", "+5V", "A"), ("2", "GND", "B")]
    )
    clean_r = build_project(
        tmp_path / "CR", "CR", "J1", [("1", "+5V", "A"), ("2", "GND", "B")]
    )
    located = call(
        "matecheck_locate",
        {
            "left": str(clean_l),
            "right": str(clean_r),
            "connector": "J1",
            "readings": [
                {"pins": ["1"], "condition": "both", "kind": "V", "value": 0.4},
                {"pins": ["1", "2"], "condition": "left", "kind": "R", "value": 15000},
                {"pins": ["1", "2"], "condition": "right", "kind": "R", "value": 0.2},
            ],
        },
    )
    text = located["content"][0]["text"]
    assert "对地短路" in text
    assert "CR" in text

    fixed = call(
        "matecheck_fix",
        {
            "left": str(clean_l),
            "right": str(clean_r),
            "connector": "J1",
            "readings": [
                {"pins": ["1"], "condition": "both", "kind": "V", "value": 0.4},
                {"pins": ["1", "2"], "condition": "left", "kind": "R", "value": 15000},
                {"pins": ["1", "2"], "condition": "right", "kind": "R", "value": 0.2},
            ],
        },
    )
    fix_text = fixed["content"][0]["text"]
    assert "修复流程" in fix_text and "修好的标准" in fix_text


def test_unknown_tool_returns_error() -> None:
    reply = mcp.handle(
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "nope", "arguments": {}}}
    )
    assert reply["result"]["isError"] is True
