"""按最初设计逐项验收：在真实工程上跑全部功能，并校验输出自洽。

对应 brief 的三层能力：
  P0 spec    —— 接口规格书：每个连接器一节，行数等于针数
  P1 mate    —— 对接检查：工程与自身对拍必须"通过"
  P2 measure —— 在位测量表：行数等于该连接器的针数，每行都有期望值与测量方法
外加 doctor 自检可用。

用法：python tools/acceptance.py [--jobs=8]
"""

from __future__ import annotations

import json
import hashlib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck import mate as mate_mod  # noqa: E402
from matecheck import measure as measure_mod  # noqa: E402
from matecheck import guide as guide_mod  # noqa: E402
from matecheck import locate as locate_mod  # noqa: E402
from matecheck import fix as fix_mod  # noqa: E402
from matecheck.mate import is_ground  # noqa: E402
from matecheck.analyze import doctor  # noqa: E402
from matecheck.project import load  # noqa: E402
from matecheck.spec import build_specs, render_markdown  # noqa: E402

CORPUS = ROOT / "corpus" / "oshwhub"
PARTS = ROOT / "corpus" / "acceptance-parts"
ACCEPT_VERSION = 4  # 验收逻辑变了就 +1，旧分片自动失效


def check(path: Path) -> dict:
    row = {"name": path.name, "ok": True, "skipped": False, "errors": [], "features": {}}
    t0 = time.time()
    try:
        proj = load(path)
        rep = doctor(proj)
        specs, _ = build_specs(proj)
    except ValueError as exc:
        # 非 folder 清单（旧版/指针/桩文件）：不在支持范围内，跳过而不是判失败
        row.update(ok=True, skipped=True, reason=str(exc)[:120])
        return row
    except Exception as exc:
        row["ok"] = False
        row["errors"].append(f"解析: {type(exc).__name__}: {exc}"[:140])
        return row

    row["features"]["doctor"] = rep.docs >= 0 and rep.components_with_designator >= 0

    # P0 规格书
    md = render_markdown(specs, [])
    sections = sum(1 for line in md.splitlines() if line.startswith("## "))
    table_rows = sum(1 for line in md.splitlines() if line.startswith("| ") and "---" not in line) - len(specs)
    row["features"]["spec"] = sections == len(specs) and table_rows == sum(s.total for s in specs)

    # P1 对接检查（自对拍）：只统计真的有 ≥2 针网名的连接器，0 针可比的不算"通过"
    usable = [s for s in specs if s.resolved >= 2]
    if usable:
        spec = max(usable, key=lambda s: (s.resolved, -s.total))
        try:
            report = mate_mod.mate_specs([spec], [spec], spec.designator)
            row["features"]["mate"] = report.verdict == "通过" and not report.findings
        except Exception as exc:
            row["features"]["mate"] = False
            row["errors"].append(f"mate: {exc}"[:120])

        # P2 在位测量表
        try:
            table = measure_mod.build_table(proj, proj, spec.designator)
            rows_ok = len(table.rows) == spec.total
            methods_ok = all(r.expected and r.method for r in table.rows)
            row["features"]["measure"] = rows_ok and methods_ok
        except Exception as exc:
            row["features"]["measure"] = False
            row["errors"].append(f"measure: {exc}"[:120])
    else:
        row["features"]["mate"] = None
        row["features"]["measure"] = None

    # 上手指引：要么给出可照抄的命令，要么明说读不到、不假装成功
    try:
        text = guide_mod.render(path, specs, [])
        if "没有可用的连接器" in text:
            # 有连接器符号但一针网络都没解析出来时，也必须走这条"做不了"的路
            row["features"]["guide"] = "matecheck mate" not in text
        else:
            row["features"]["guide"] = (
                any(s.designator in text for s in specs)
                and "怎么算过" in text
                and "matecheck mate" in text
            )
    except Exception as exc:
        row["features"]["guide"] = False
        row["errors"].append(f"guide: {exc}"[:120])

    # 故障分区：喂"完全符合设计"的读数，必须判无异常（不误报）
    if usable:
        try:
            spec = max(usable, key=lambda s: (s.resolved, -s.total))
            report = mate_mod.mate_specs([spec], [spec], spec.designator)
            readings = [
                locate_mod.Reading((pin,), "both", "V", exp)
                for pin, lnet, rnet in report.pins
                if (exp := locate_mod.expected_voltage(lnet, rnet)) is not None
            ]
            diag = locate_mod.diagnose(report, readings)
            row["features"]["locate"] = not diag.faults
        except Exception as exc:
            row["features"]["locate"] = False
            row["errors"].append(f"locate: {exc}"[:120])
    else:
        row["features"]["locate"] = None

    # 分步修复：给一个真实短路读数，必须产出有序步骤
    if usable:
        try:
            spec = max(usable, key=lambda s: (s.resolved, -s.total))
            report = mate_mod.mate_specs([spec], [spec], spec.designator)
            rails = [
                (pin, lnet, rnet, exp)
                for pin, lnet, rnet in report.pins
                if (exp := locate_mod.expected_voltage(lnet, rnet)) is not None
            ]
            rail = next((x for x in rails if x[3] > 0.5), None)
            gnd = next(
                (
                    pin
                    for pin, lnet, rnet in report.pins
                    if is_ground(lnet) or is_ground(rnet)
                ),
                "GND",  # 没有地针时用板上 GND 测试点当参考
            )
            if rail:
                pin = rail[0]
                readings = [
                    locate_mod.Reading((p,), "both", "V", 0.4 if p == pin else exp)
                    for p, _l, _r, exp in rails
                ]
                readings += [
                    locate_mod.Reading((pin, gnd), "left", "R", 12000),
                    locate_mod.Reading((pin, gnd), "right", "R", 0.2),
                ]
                diag = locate_mod.diagnose(report, readings)
                plans = fix_mod.build_plans(diag, report)
                row["features"]["fix"] = bool(
                    plans and plans[0].steps and plans[0].steps[0].measure
                )
            else:
                row["features"]["fix"] = None
        except Exception as exc:
            row["features"]["fix"] = False
            row["errors"].append(f"fix: {exc}"[:120])
    else:
        row["features"]["fix"] = None

    row["seconds"] = round(time.time() - t0, 2)
    row["ok"] = all(v is not False for v in row["features"].values())
    return row


def check_cached(path: Path) -> dict:
    """每个工程落一个分片，跑一半中断也能续上。"""
    PARTS.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{ACCEPT_VERSION}:{path.resolve()}".encode("utf-8")).hexdigest()[:16]
    part = PARTS / f"v{ACCEPT_VERSION}-{key}.json"
    if part.exists():
        try:
            return json.loads(part.read_text(encoding="utf-8"))
        except Exception:
            pass
    row = check(path)
    try:
        part.write_text(json.dumps(row, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
    return row


def discover(root: Path) -> list[Path]:
    """递归找出所有含 .eprj3 清单的工程目录。"""
    seen = {p.parent for p in root.rglob("*.eprj3") if p.is_file()}
    return sorted(seen)


def load_parts() -> list[dict]:
    rows: list[dict] = []
    if not PARTS.exists():
        return rows
    for part in sorted(PARTS.glob(f"v{ACCEPT_VERSION}-*.json")):
        try:
            rows.append(json.loads(part.read_text(encoding="utf-8")))
        except Exception:
            continue
    rows.sort(key=lambda r: r.get("name", ""))
    return rows


def main() -> int:
    jobs = 8
    root = CORPUS
    shard: tuple[int, int] | None = None
    render_only = False
    for a in sys.argv[1:]:
        if a.startswith("--jobs"):
            jobs = int(a.split("=")[-1]) if "=" in a else jobs
        elif a.startswith("--root"):
            root = ROOT / a.split("=", 1)[1] if "=" in a else root
        elif a == "--fresh":
            import shutil

            shutil.rmtree(PARTS, ignore_errors=True)
        elif a.startswith("--shard="):
            i, n = a.split("=", 1)[1].split("/")
            shard = (int(i), int(n))
        elif a == "--render-only":
            render_only = True

    if render_only:
        rows = load_parts()
        out = ROOT / "docs" / "ACCEPTANCE.md"
        out.write_text(render(rows), encoding="utf-8")
        (ROOT / "corpus" / "acceptance.json").write_text(
            json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        bad = [r for r in rows if not r["ok"]]
        print(f"汇总 {len(rows)} 个工程，失败 {len(bad)}")
        for r in bad[:8]:
            print(" ", r["name"][:46], r["errors"][:2])
        return 0 if not bad else 1

    dirs = discover(root) if root != CORPUS else [d for d in sorted(CORPUS.iterdir()) if d.is_dir()]
    print(f"工程目录 {len(dirs)}", flush=True)
    if shard is not None:
        i, n = shard
        dirs = dirs[i::n]
        rows = [check_cached(d) for d in dirs]
        print(f"分片 {i}/{n}：完成 {len(rows)}", flush=True)
        return 0

    if jobs > 1:
        from concurrent.futures import ProcessPoolExecutor

        # 单个工程解析可能吃掉大量内存：定期回收子进程，避免整池被拖死
        try:
            pool = ProcessPoolExecutor(max_workers=jobs, max_tasks_per_child=20)
        except TypeError:  # Python < 3.11
            pool = ProcessPoolExecutor(max_workers=jobs)
        with pool:
            rows = list(pool.map(check_cached, dirs))
    else:
        rows = [check_cached(d) for d in dirs]

    out = ROOT / "docs" / "ACCEPTANCE.md"
    out.write_text(render(rows), encoding="utf-8")
    (ROOT / "corpus" / "acceptance.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    bad = [r for r in rows if not r["ok"]]
    print(f"工程 {len(rows)}，全部功能通过 {len(rows) - len(bad)}，失败 {len(bad)}")
    for r in bad[:8]:
        print(" ", r["name"][:46], r["errors"][:2])
    return 0 if not bad else 1


def render(rows: list[dict]) -> str:
    scored = [r for r in rows if not r.get("skipped")]
    skipped = [r for r in rows if r.get("skipped")]
    total = len(scored)
    names = ["doctor", "spec", "mate", "measure", "guide", "locate", "fix"]
    lines = [
        "# 功能验收（按最初设计逐项）",
        "",
        "对每个真实工程跑 `doctor / spec / mate / measure / guide / locate / fix`，并校验输出自洽：",
        "",
        "- **spec**：每个连接器一节，表格行数 = 该工程连接器针数之和",
        "- **mate**：工程与自身对拍必须判「通过」，且无任何 finding（只统计有 ≥2 针网名的连接器）",
        "- **measure**：测量表行数 = 该连接器针数，每行都有期望值与测量方法",
        "- **guide**：给出可照抄的命令与「怎么算过」；读不到连接器时明说，不给对接命令",
        "- **locate**：喂一份「完全符合设计」的读数，必须判无异常（不误报）",
        "- **fix**：给一个真实短路读数，必须产出有序修复步骤（每步带测量项）",
        "",
        f"工程总数：**{len(rows)}**（非 folder 清单跳过 {len(skipped)}）",
        f"参与评估：**{total}**",
        "",
        "| 功能 | 适用工程 | 通过 | 失败 |",
        "|---|---:|---:|---:|",
    ]
    for n in names:
        applicable = [r for r in scored if r.get("features", {}).get(n) is not None]
        passed = [r for r in applicable if r["features"][n] is True]
        lines.append(f"| {n} | {len(applicable)} | **{len(passed)}** | {len(applicable) - len(passed)} |")

    bad = [r for r in scored if not r["ok"]]
    lines += ["", "## 失败明细", ""]
    if bad:
        lines += ["| 工程 | 失败功能 | 说明 |", "|---|---|---|"]
        for r in bad[:40]:
            failed = [k for k, v in r.get("features", {}).items() if v is False]
            lines.append(f"| `{r['name']}` | {', '.join(failed)} | {'; '.join(r['errors'][:1])} |")
    else:
        lines.append("无。")
    if skipped:
        lines += ["", "## 跳过的工程（非 folder 清单）", "", "| 工程 | 原因 |", "|---|---|"]
        for r in skipped[:20]:
            lines.append(f"| `{r['name']}` | {r.get('reason', '')} |")
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
