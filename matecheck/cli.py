"""MateCheck 命令行入口。

现阶段只有一个自检命令：把工程读进来，报告"到底还原出了什么"。
这是后面所有判断的地基，也会作为测试的观察点。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import analyze, project


def cmd_doctor(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    proj = project.load(Path(args.path))
    print(f"工程: {proj.name}")
    print(f"清单: {proj.manifest_path}")
    sheets = proj.sheets()
    print(f"原理图页: {len(sheets)}")
    for s in sheets:
        state = "OK" if s.path else "MISSING"
        print(f"  - {s.title or '(untitled)'} [{state}]")

    rep = analyze.doctor(proj)
    print()
    print(f"文档块: {rep.docs}")
    print(f"存活元素: {rep.live_elements}")
    print(f"元件记录: {rep.components}（带位号 {rep.components_with_designator}）")
    print(f"连接器候选: {rep.connector_candidates}")
    print(f"不同网络名: {rep.distinct_nets}")
    if rep.net_parent_kinds:
        kinds = "  ".join(f"{k}={v}" for k, v in rep.net_parent_kinds.items())
        print(f"网络名挂载点类型: {kinds}")
    for note in rep.notes:
        print(f"! {note}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="matecheck", description="板对板对接检查")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_doctor = sub.add_parser("doctor", help="自检：工程能还原出什么")
    p_doctor.add_argument("path", help="工程目录或 .eprj3 文件")
    p_doctor.set_defaults(func=cmd_doctor)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
