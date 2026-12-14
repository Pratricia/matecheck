"""最小 MCP 服务（stdio，换行分隔的 JSON-RPC）。

只暴露只读工具，与 CLI 共用同一套引擎，保证"Agent 看到的"和"人看到的"一致。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from . import spec as spec_mod
from . import mate as mate_mod
from . import analyze, project
from .mate import render_guide

PROTOCOL = "2024-11-05"

TOOLS = [
    {
        "name": "matecheck_doctor",
        "description": "解析嘉立创EDA .eprj3 工程，报告文档块、元件、网络、连接器数量。",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "工程目录或 .eprj3 文件"}},
            "required": ["path"],
        },
    },
    {
        "name": "matecheck_spec",
        "description": "导出连接器接口规格书：每针的网络、分类、引脚名。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "connector": {"type": "string", "description": "位号，如 J1"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "matecheck_mate",
        "description": "两块板对接检查：逐针对拍，判定是否能直接插一起。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "left": {"type": "string"},
                "right": {"type": "string"},
                "connector": {"type": "string"},
            },
            "required": ["left", "right"],
        },
    },
    {
        "name": "matecheck_measure",
        "description": "接插件在位测量表：每针期望值、测量方法与建议先测哪几针。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "left": {"type": "string"},
                "right": {"type": "string"},
                "connector": {"type": "string"},
            },
            "required": ["left", "right"],
        },
    },
    {
        "name": "matecheck_locate",
        "description": "故障分区：按实测电压/电阻读数判断哪块板、哪一针出问题、共几处。不给读数时返回测点清单。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "left": {"type": "string"},
                "right": {"type": "string"},
                "connector": {"type": "string"},
                "readings": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "pins": {"type": "array", "items": {"type": "string"}},
                            "condition": {"type": "string", "enum": ["both", "left", "right"]},
                            "kind": {"type": "string", "enum": ["V", "R", "I"]},
                            "value": {"type": "number"},
                        },
                        "required": ["pins", "condition", "kind", "value"],
                    },
                },
            },
            "required": ["left", "right"],
        },
    },
    {
        "name": "matecheck_fix",
        "description": "分步修复：根据读数定位故障后，给出一步一步的修复流程（每步测什么、通过/不通过怎么办）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "left": {"type": "string"},
                "right": {"type": "string"},
                "connector": {"type": "string"},
                "readings": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "pins": {"type": "array", "items": {"type": "string"}},
                            "condition": {"type": "string", "enum": ["both", "left", "right"]},
                            "kind": {"type": "string", "enum": ["V", "R", "I"]},
                            "value": {"type": "number"},
                        },
                        "required": ["pins", "condition", "kind", "value"],
                    },
                },
            },
            "required": ["left", "right"],
        },
    },
    {
        "name": "matecheck_guide",
        "description": "上手指引：这个工程该怎么查、怎么测，给出可直接照抄的命令。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "right": {"type": "string"},
                "connector": {"type": "string"},
            },
            "required": ["path"],
        },
    },
]


def _text(s: str, is_error: bool = False) -> dict:
    return {"content": [{"type": "text", "text": s}], "isError": is_error}


def call_tool(name: str, args: dict) -> dict:
    try:
        if name == "matecheck_doctor":
            proj = project.load(Path(args["path"]))
            rep = analyze.doctor(proj)
            return _text(
                json.dumps(
                    {
                        "project": proj.name,
                        "documents": rep.docs,
                        "live_elements": rep.live_elements,
                        "components": rep.components,
                        "with_designator": rep.components_with_designator,
                        "connectors": rep.connector_candidates,
                        "nets": rep.distinct_nets,
                        "notes": rep.notes,
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        if name == "matecheck_spec":
            proj = project.load(Path(args["path"]))
            specs, issues = spec_mod.build_specs(proj)
            if args.get("connector"):
                want = args["connector"].upper()
                specs = [s for s in specs if s.designator.upper() == want]
            return _text(spec_mod.render_markdown(specs, issues))
        if name == "matecheck_mate":
            left = project.load(Path(args["left"]))
            right = project.load(Path(args["right"]))
            report = mate_mod.mate(left, right, args.get("connector"))
            return _text(render_guide(report))
        if name == "matecheck_measure":
            from . import measure as measure_mod

            left = project.load(Path(args["left"]))
            right = project.load(Path(args["right"]))
            table = measure_mod.build_table(left, right, args.get("connector"))
            return _text(measure_mod.render(table))
        if name == "matecheck_locate":
            from . import locate as locate_mod

            left = project.load(Path(args["left"]))
            right = project.load(Path(args["right"]))
            report = mate_mod.mate(left, right, args.get("connector"))
            raw = args.get("readings") or []
            if not raw:
                return _text(
                    locate_mod.render_plan(
                        report, locate_mod.plan(report), locate_mod.design_notes(report)
                    )
                )
            readings = [
                locate_mod.Reading(
                    tuple(str(p) for p in r["pins"]),
                    str(r["condition"]).lower(),
                    str(r["kind"]).upper(),
                    float(r["value"]),
                )
                for r in raw
            ]
            diag = locate_mod.diagnose(
                report, readings, spec_mod.net_index(left), spec_mod.net_index(right)
            )
            return _text(locate_mod.render(diag, report.left, report.right, report.connector))
        if name == "matecheck_fix":
            from . import fix as fix_mod
            from . import locate as locate_mod

            left = project.load(Path(args["left"]))
            right = project.load(Path(args["right"]))
            report = mate_mod.mate(left, right, args.get("connector"))
            raw = args.get("readings") or []
            if not raw:
                return _text("需要 readings（同 matecheck_locate 的读数格式）才能给修复流程", True)
            readings = [
                locate_mod.Reading(
                    tuple(str(p) for p in r["pins"]),
                    str(r["condition"]).lower(),
                    str(r["kind"]).upper(),
                    float(r["value"]),
                )
                for r in raw
            ]
            left_nets = spec_mod.net_index(left)
            right_nets = spec_mod.net_index(right)
            diag = locate_mod.diagnose(report, readings, left_nets, right_nets)
            plans = fix_mod.build_plans(diag, report, left_nets, right_nets)
            return _text(fix_mod.render_plans(plans, report.left, report.right, report.connector))
        if name == "matecheck_guide":
            from . import guide as guide_mod

            proj = project.load(Path(args["path"]))
            specs, issues = spec_mod.build_specs(proj)
            return _text(guide_mod.render(args["path"], specs, issues, args.get("right"), args.get("connector")))
        return _text(f"未知工具: {name}", True)
    except Exception as exc:  # 工具错误要回给客户端，不能把服务打挂
        return _text(f"{type(exc).__name__}: {exc}", True)


def handle(msg: dict) -> dict | None:
    method = msg.get("method")
    mid = msg.get("id")

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": PROTOCOL,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "matecheck", "version": "0.0.1"},
            },
        }
    if method in ("notifications/initialized", "initialized"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params") or {}
        result = call_tool(str(params.get("name")), params.get("arguments") or {})
        return {"jsonrpc": "2.0", "id": mid, "result": result}
    if mid is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": mid,
        "error": {"code": -32601, "message": f"method not found: {method}"},
    }


def serve(stdin=None, stdout=None) -> None:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        reply = handle(msg)
        if reply is not None:
            stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            stdout.flush()
