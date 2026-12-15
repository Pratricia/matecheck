"""MateCheck 命令行入口。

现阶段只有一个自检命令：把工程读进来，报告"到底还原出了什么"。
这是后面所有判断的地基，也会作为测试的观察点。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import analyze, project, spec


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
    print()
    if rep.live_elements == 0:
        print("结论：这个工程读不出原理图内容，先确认工程是否下载完整。")
    elif rep.connector_candidates == 0:
        print("结论：没有可用连接器，做不了对接检查。")
        print("      常见原因：标准版/旧版工程，或连接器画成焊盘/金手指。")
    else:
        print(f"结论：可以继续。下一步 `matecheck spec {args.path}` 看针表。")
    return 0


def cmd_spec(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    proj = project.load(Path(args.path))
    specs, issues = spec.build_specs(proj)
    if args.connector:
        specs = [s for s in specs if s.designator.upper() == args.connector.upper()]
        if not specs:
            print(f"没找到连接器 {args.connector}")
            return 2
    text = spec.render_markdown(specs, issues)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写入 {args.out}（{len(specs)} 个连接器）")
    else:
        print(text)
    return 0


def cmd_guide(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from . import guide as guide_mod

    proj = project.load(Path(args.path))
    specs, issues = spec.build_specs(proj)
    text = guide_mod.render(args.path, specs, issues, args.right, args.connector)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写入 {args.out}")
    else:
        print(text)
    return 0


def cmd_mate(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from . import mate as mate_mod

    left = project.load(Path(args.left))

    if getattr(args, "boards", None):
        # 同一工程内的两块板：mate <工程> --boards "板A,板B"
        names = [n.strip() for n in args.boards.split(",") if n.strip()]
        if len(names) != 2:
            print("--boards 需要两个板名，逗号分隔")
            return 2
        board_list = left.boards()
        picked = []
        for name in names:
            hit = [b for b in board_list if b.title == name or b.uuid == name]
            if not hit:
                print(f"找不到板卡 {name}；可用：{', '.join(b.title for b in board_list) or '(无)'}")
                return 2
            picked.append(hit[0])
        a, b = picked
        la, lia = spec.build_specs(left, a.sheets)
        lb, lib = spec.build_specs(left, b.sheets)
        report = mate_mod.mate_specs(la, lb, args.connector, a.title, b.title, lia + lib)
    else:
        if not args.right:
            print("需要第二个工程目录，或用 --boards \"板A,板B\" 检查同一工程内的两块板")
            return 2
        right = project.load(Path(args.right))
        report = mate_mod.mate(left, right, args.connector)

    text = mate_mod.render_guide(report) if not getattr(args, "table", False) else mate_mod.render(report)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写入 {args.out}：{report.verdict}")
    else:
        print(text)
    return 0 if report.verdict == "通过" else 1


def cmd_locate(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from . import locate as locate_mod
    from . import mate as mate_mod

    left = project.load(Path(args.left))
    right = project.load(Path(args.right))
    report = mate_mod.mate(left, right, args.connector)

    diag = None
    readings: list = []
    probes: list = []
    design: list = []

    if args.ask:
        diag = locate_mod.interact(
            report, spec.net_index(left), spec.net_index(right)
        )
        out = locate_mod.render(diag, report.left, report.right, report.connector)
        ok = not diag.next_probes
    elif args.values:
        text = Path(args.values).read_text(encoding="utf-8")
        readings = locate_mod.parse_readings(text)
        diag = locate_mod.diagnose(
            report,
            readings,
            spec.net_index(left),
            spec.net_index(right),
        )
        out = locate_mod.render(diag, report.left, report.right, report.connector)
        ok = not diag.next_probes
    else:
        probes = locate_mod.plan(report)
        design = locate_mod.design_notes(report)
        out = locate_mod.render_plan(report, probes, design)
        ok = True

    if args.html:
        from . import html as html_mod

        if diag is not None:
            page = html_mod.render_diagnosis(
                diag, report, readings, report.left, report.right
            )
        else:
            page = html_mod.render_plan(report, probes, design, report.left, report.right)
        target = Path(args.html)
        target.write_text(page, encoding="utf-8")
        print(f"已写入 {target}")
        if args.open:
            import webbrowser

            webbrowser.open(target.resolve().as_uri())
        if not args.out:
            print(f"结论：{diag.verdict if diag else '测点表'}")
            return 0 if ok else 1

    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print(f"已写入 {args.out}")
    else:
        print(out)
    return 0 if ok else 1


def cmd_fix(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from . import fix as fix_mod
    from . import locate as locate_mod
    from . import mate as mate_mod

    left = project.load(Path(args.left))
    right = project.load(Path(args.right))
    report = mate_mod.mate(left, right, args.connector)
    left_nets, right_nets = spec.net_index(left), spec.net_index(right)

    if args.values:
        text = Path(args.values).read_text(encoding="utf-8")
        readings = locate_mod.parse_readings(text)
        diag = locate_mod.diagnose(report, readings, left_nets, right_nets)
    elif args.ask:
        diag = locate_mod.interact(report, left_nets, right_nets)
    else:
        print("先跑 `matecheck locate --ask` 拿到读数，或提供 --values 读数文件")
        return 2

    plans = fix_mod.build_plans(diag, report, left_nets, right_nets)
    if not plans:
        print(locate_mod.render(diag, report.left, report.right, report.connector))
        print()
        print("没有需要修的故障。")
        return 0

    if args.ask:
        result = fix_mod.walk(plans, report.connector)
        return 0 if result == "已修复" else 1

    if args.html:
        from . import html as html_mod

        page = html_mod.render_fix(plans, report.left, report.right, report.connector)
        target = Path(args.html)
        target.write_text(page, encoding="utf-8")
        print(f"已写入 {target}（{len(plans)} 处）")
        if args.open:
            import webbrowser

            webbrowser.open(target.resolve().as_uri())
        if not args.out:
            return 0

    out = fix_mod.render_plans(plans, report.left, report.right, report.connector)
    if args.out:
        Path(args.out).write_text(out, encoding="utf-8")
        print(f"已写入 {args.out}（{len(plans)} 处）")
    else:
        print(out)
    return 0


def cmd_measure(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from . import measure as measure_mod

    left = project.load(Path(args.left))
    right = project.load(Path(args.right))
    table = measure_mod.build_table(left, right, args.connector)
    text = measure_mod.render(table)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写入 {args.out}（{len(table.rows)} 针）")
    else:
        print(text)
    return 0


def cmd_explain(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from . import explain as ex
    from . import mate as mate_mod

    left = project.load(Path(args.left))
    right = project.load(Path(args.right))
    report = mate_mod.mate(left, right, args.connector)
    result = ex.explain(report, args.vendor, backend=args.backend, model=args.model)
    print(f"厂商 {result.vendor} / 模型 {result.model} / 后端 {result.backend}")
    print(f"结论：{'通过' if result.ok else '未通过'}")
    if result.violations:
        print(f"事实之外的数字：{', '.join(result.violations)}")
    print()
    print(result.text)
    if args.out_dir:
        path = ex.save_record(
            Path(args.out_dir), report, result,
            case=args.case, command=" ".join(sys.argv),
        )
        print(f"\n记录已写入 {path}")
    return 0 if result.ok else 1


def cmd_matrix(args: argparse.Namespace) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    from . import mate as mate_mod
    from . import matrix as mx

    left = project.load(Path(args.left))
    right = project.load(Path(args.right))
    report = mate_mod.mate(left, right, args.connector)
    vendors = args.vendors.split(",") if args.vendors else None
    rows = mx.run_matrix(report, Path(args.out_dir), case=args.case, vendors=vendors)
    text = mx.render_matrix(rows)
    Path(args.out_dir).mkdir(parents=True, exist_ok=True)
    (Path(args.out_dir)).joinpath("MODEL-MATRIX.md").write_text(text, encoding="utf-8")
    print(text)
    return 0 if all(r.ok for r in rows) else 1


def cmd_ui(args: argparse.Namespace) -> int:
    from . import ui as ui_mod

    ui_mod.serve(port=args.port, open_browser=not args.no_open)
    return 0


def cmd_mcp(args: argparse.Namespace) -> int:
    from . import mcp

    mcp.serve()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="matecheck", description="板对板对接检查")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_doctor = sub.add_parser("doctor", help="自检：工程能还原出什么")
    p_doctor.add_argument("path", help="工程目录或 .eprj3 文件")
    p_doctor.set_defaults(func=cmd_doctor)

    p_spec = sub.add_parser("spec", help="导出连接器接口规格书")
    p_spec.add_argument("path", help="工程目录或 .eprj3 文件")
    p_spec.add_argument("--connector", "-c", help="只看某个位号，如 J1")
    p_spec.add_argument("--out", "-o", help="写入 Markdown 文件")
    p_spec.set_defaults(func=cmd_spec)

    p_mate = sub.add_parser("mate", help="两块板对接检查（两个工程，或同一工程的两块板）")
    p_mate.add_argument("left", help="主板工程目录")
    p_mate.add_argument("right", nargs="?", help="对板工程目录（用 --boards 时可省略）")
    p_mate.add_argument("--boards", help="同一工程内的两块板，逗号分隔，如 \"Board1,Board2\"")
    p_mate.add_argument("--connector", "-c", help="连接器位号，如 J1")
    p_mate.add_argument("--table", action="store_true", help="输出原始冲突表（默认输出排查指引）")
    p_mate.add_argument("--out", "-o", help="写入 Markdown 文件")
    p_mate.set_defaults(func=cmd_mate)

    p_guide = sub.add_parser("guide", help="上手指引：照着做的检查步骤")
    p_guide.add_argument("path", help="工程目录或 .eprj3 文件")
    p_guide.add_argument("right", nargs="?", help="对板工程目录（可选，给了就写进命令）")
    p_guide.add_argument("--connector", "-c", help="连接器位号，如 J1")
    p_guide.add_argument("--out", "-o", help="写入 Markdown 文件")
    p_guide.set_defaults(func=cmd_guide)

    p_locate = sub.add_parser("locate", help="故障分区：给读数，判断哪块板、哪一针出问题")
    p_locate.add_argument("left", help="主板工程目录")
    p_locate.add_argument("right", help="对板工程目录")
    p_locate.add_argument("--connector", "-c", help="连接器位号，如 J1")
    p_locate.add_argument("--values", "-v", help="实测读数 CSV（pins,condition,kind,value）")
    p_locate.add_argument("--ask", action="store_true", help="一问一答：按提示逐项输入读数")
    p_locate.add_argument("--html", help="额外生成单文件 HTML 报告")
    p_locate.add_argument("--open", action="store_true", help="生成 HTML 后用浏览器打开")
    p_locate.add_argument("--out", "-o", help="写入 Markdown 文件")
    p_locate.set_defaults(func=cmd_locate)

    p_fix = sub.add_parser("fix", help="分步修复：一步一步带着改，每步可验证")
    p_fix.add_argument("left", help="主板工程目录")
    p_fix.add_argument("right", help="对板工程目录")
    p_fix.add_argument("--connector", "-c", help="连接器位号，如 J1")
    p_fix.add_argument("--values", "-v", help="实测读数 CSV；不给就用 --ask 现场问")
    p_fix.add_argument("--ask", action="store_true", help="边走边问：先测后修，每步回报读数")
    p_fix.add_argument("--html", help="额外生成单文件 HTML 修复流程")
    p_fix.add_argument("--open", action="store_true", help="生成 HTML 后用浏览器打开")
    p_fix.add_argument("--out", "-o", help="写入 Markdown 文件")
    p_fix.set_defaults(func=cmd_fix)

    p_measure = sub.add_parser("measure", help="接插件在位测量表（每针期望值）")
    p_measure.add_argument("left")
    p_measure.add_argument("right")
    p_measure.add_argument("--connector", "-c", help="连接器位号，如 J1")
    p_measure.add_argument("--out", "-o", help="写入 Markdown 文件")
    p_measure.set_defaults(func=cmd_measure)

    p_explain = sub.add_parser("explain", help="用模型解释对接结论（禁止自算数字）")
    p_explain.add_argument("left")
    p_explain.add_argument("right")
    p_explain.add_argument("--connector", "-c")
    p_explain.add_argument("--vendor", "-v", required=True, help="厂商 id，如 deepseek")
    p_explain.add_argument("--model", help="覆盖默认模型，如 opencode-go/glm-5.4")
    p_explain.add_argument("--backend", choices=["host", "direct"], default="host")
    p_explain.add_argument("--case", default="bad_power", help="样例名，写进记录")
    p_explain.add_argument("--out-dir", "-o", help="记录输出目录")
    p_explain.set_defaults(func=cmd_explain)

    p_matrix = sub.add_parser("matrix", help="多厂商矩阵：同一组样例跑多家模型")
    p_matrix.add_argument("left")
    p_matrix.add_argument("right")
    p_matrix.add_argument("--connector", "-c")
    p_matrix.add_argument("--vendors", help="逗号分隔，默认全部")
    p_matrix.add_argument("--case", default="bad_power")
    p_matrix.add_argument("--out-dir", "-o", default="records")
    p_matrix.set_defaults(func=cmd_matrix)

    p_ui = sub.add_parser("ui", help="本地网页工作台：选工程 → 分析 → 实测 → 分步修复")
    p_ui.add_argument("--port", type=int, default=8765, help="监听端口（默认 8765，被占用会自动换）")
    p_ui.add_argument("--no-open", action="store_true", help="不自动打开浏览器")
    p_ui.set_defaults(func=cmd_ui)

    p_mcp = sub.add_parser("mcp", help="启动 MCP 服务（stdio）")
    p_mcp.set_defaults(func=cmd_mcp)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
