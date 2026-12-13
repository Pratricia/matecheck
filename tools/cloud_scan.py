"""扫描云工程语料，产出统计与"可疑工程"清单。

可疑不是形容词，是四个可判定的条件：
  P1 解析异常
  P2 有文档但解析不出元件
  P3 元件很多但一个连接器都没识别出（可能是漏判）
  P4 连接器有引脚但一针都没落到导线上（几何/符号问题）
  P5 存在坏行（文件截断/跨行）
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck.analyze import doctor  # noqa: E402
from matecheck.analyze import _CONN_STRONG, _CONN_WEAK  # noqa: E402
from matecheck.esch2 import parse_documents  # noqa: E402
from matecheck.project import load  # noqa: E402
from matecheck.spec import build_specs  # noqa: E402

CORPUS = ROOT / "corpus" / "oshwhub"
SCAN_VERSION = 7


def _sig(path: Path) -> str:
    total = 0
    count = 0
    for f in path.rglob("*"):
        if f.is_file():
            total += f.stat().st_size
            count += 1
    return f"{SCAN_VERSION}:{total}:{count}"


def _near_miss(proj) -> list[str]:
    """名字明显是连接器、但没被识别出来的器件（真近似漏判）。"""
    from matecheck.analyze import build_components, is_connector

    docs = [d for f in proj.sheet_files() for d in parse_documents(f)]
    dev = {d.uuid: d.title for d in docs if d.doc_type == "DEVICE" and d.title}
    fp = {d.uuid: d.title for d in docs if d.doc_type == "FOOTPRINT" and d.title}
    out: list[str] = []
    for d in docs:
        if d.doc_type != "SCH_PAGE":
            continue
        for c in build_components(d, dev, fp):
            if not c.designator or is_connector(c):
                continue
            name = f"{c.device} {c.footprint}"
            if _CONN_STRONG.search(name):
                out.append(f"{c.designator}={c.device}")
    return out[:3]


def scan_one(path: Path) -> dict:
    row = {"name": path.name, "ok": False, "_sig": _sig(path)}
    t0 = time.time()
    try:
        proj = load(path)
        rep = doctor(proj)
        specs, issues = build_specs(proj)
        row.update(
            ok=True,
            docs=rep.docs,
            components=rep.components_with_designator,
            connectors=len(specs),
            pins=sum(s.total for s in specs),
            named=sum(s.resolved for s in specs),
            landed=sum(s.landed for s in specs),
            bad_lines=rep.bad_lines,
            issues=len(issues),
            seconds=round(time.time() - t0, 2),
        )

        # 不变量（复用这次解析的结果，不额外读盘）
        violations: list[str] = []
        for s in specs:
            if not (s.resolved <= s.landed <= s.total):
                violations.append(f"I1 {s.designator}: {s.resolved}/{s.landed}/{s.total}")
            for p in s.pins:
                if p.net and not p.landed:
                    violations.append(f"I2 {s.designator}.{p.number}")
        designators = [s.designator for s in specs]
        if len(designators) != len(set(designators)):
            violations.append("I4 位号重复")
        if specs:
            try:
                from matecheck import mate as mate_mod

                if mate_mod.mate_specs(specs, specs, specs[0].designator).verdict != "通过":
                    violations.append("I5 自对拍未通过")
            except Exception as exc:  # noqa: BLE001
                violations.append(f"I5 异常: {exc}"[:80])
        row["violations"] = violations[:20]
        flags = []
        if rep.components_with_designator == 0 and rep.docs > 0:
            flags.append("P2 无元件")
        else:
            near = _near_miss(proj)
            if near:
                flags.append(f"P3 疑似漏判 {near[0]}")
        if specs and row["pins"] > 0 and row["landed"] == 0:
            flags.append("P4 引脚未落地")
        if rep.bad_lines:
            flags.append(f"P5 坏行 {rep.bad_lines}")
        row["flags"] = flags
    except Exception as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"[:160]
        row["flags"] = ["P1 解析异常"]
    return row


def render(rows: list[dict]) -> str:
    ok = [r for r in rows if r.get("ok")]
    total = len(rows) or 1
    pins = sum(r["pins"] for r in ok)
    named = sum(r["named"] for r in ok)
    landed = sum(r["landed"] for r in ok)
    flagged = [r for r in rows if r.get("flags")]

    lines = [
        "# 立创开源广场工程批量验证",
        "",
        "数据来源：公开工程的历史索引（见 `docs/OSHWHUB.md`），解密后按 `.esch2` 日志解析。",
        "",
        f"- 工程数：**{len(rows)}**",
        f"- 解析成功：**{len(ok)}**（{len(ok) / total:.1%}）",
        f"- 失败：{len(rows) - len(ok)}",
    ]
    if ok:
        lines += [
            f"- 文档块合计：{sum(r['docs'] for r in ok)}",
            f"- 元件合计：{sum(r['components'] for r in ok)}",
            f"- 识别出连接器的工程：{sum(1 for r in ok if r['connectors'] > 0)}",
            f"- 连接器引脚：{pins}",
            f"- 已连到导线：**{landed}**（{landed / pins:.1%}）" if pins else "- 已连到导线：—",
            f"- 其中有网名：**{named}**（{named / pins:.1%}）" if pins else "- 其中有网名：—",
        ]
    if flagged:
        lines += ["", "## 可疑工程（待修）", "", "| 工程 | 标记 | 元件 | 连接器 | 引脚 |", "|---|---|---:|---:|---:|"]
        for r in flagged:
            lines.append(
                f"| `{r['name']}` | {', '.join(r['flags'])} | {r.get('components', '—')} | "
                f"{r.get('connectors', '—')} | {r.get('pins', '—')} |"
            )

    broken = [r for r in ok if r.get("violations")]
    lines += ["", "## 不变量违反（I1–I5）", ""]
    if broken:
        lines += ["| 工程 | 违反项 |", "|---|---|"]
        for r in broken[:30]:
            lines.append(f"| `{r['name']}` | {', '.join(r['violations'][:3])} |")
    else:
        lines.append(f"无。{len(ok)} 个工程全部通过 I1/I2/I4/I5。")
    lines += ["", "## 明细", "", "| 工程 | 文档块 | 元件 | 连接器 | 引脚 | 有网名 | 耗时(s) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in sorted(ok, key=lambda x: -x.get("components", 0)):
        lines.append(
            f"| `{r['name'][:46]}` | {r['docs']} | {r['components']} | {r['connectors']} | "
            f"{r['pins']} | {r['named']} | {r['seconds']} |"
        )
    return "\n".join(lines)


def main() -> int:
    cache_path = ROOT / "corpus" / "cloud.json"
    cached: dict[str, dict] = {}
    if cache_path.exists():
        try:
            for row in json.loads(cache_path.read_text(encoding="utf-8")):
                cached[row.get("name", "")] = row
        except Exception:
            cached = {}

    dirs = [d for d in sorted(CORPUS.iterdir()) if d.is_dir()]
    todo: list[Path] = []
    rows: list[dict] = []
    for d in dirs:
        hit = cached.get(d.name)
        if hit and hit.get("_sig") == _sig(d):
            rows.append(hit)
        else:
            todo.append(d)
    print(f"缓存命中 {len(rows)}，需要计算 {len(todo)}", flush=True)

    jobs = 1
    for a in sys.argv[1:]:
        if a.startswith("--jobs"):
            jobs = int(a.split("=")[-1]) if "=" in a else jobs

    if todo and jobs > 1:
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor(max_workers=jobs) as pool:
            for i, row in enumerate(pool.map(scan_one, todo), 1):
                rows.append(row)
                if i % 10 == 0:
                    print(f"  完成 {i}/{len(todo)}", flush=True)
    else:
        for i, d in enumerate(todo, 1):
            rows.append(scan_one(d))
            if i % 10 == 0:
                print(f"  完成 {i}/{len(todo)}", flush=True)

    rows.sort(key=lambda r: r.get("name", ""))
    out = ROOT / "docs" / "CLOUD.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(rows), encoding="utf-8")
    (ROOT / "corpus" / "cloud.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    ok = sum(1 for r in rows if r.get("ok"))
    print(f"扫描 {len(rows)}，成功 {ok}，可疑 {sum(1 for r in rows if r.get('flags'))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
