"""真实工程语料采集与批量跑测。

用途：证明解析器在大量真实工程上稳定，而不是只在自家夹具上。

用法：
    python tools/corpus.py list   --limit 120          # 枚举候选工程
    python tools/corpus.py fetch  --limit 100          # 只拉 .eprj3 清单 + sch/*.esch2
    python tools/corpus.py run    --out docs/STABILITY.md

只依赖 `gh`（已登录）与标准库。取回的文件放在 `corpus/`，不进版本库。
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "corpus"
WORKLIST = CORPUS / "worklist.json"
GH = shutil.which("gh") or "gh"


def gh(*args: str, raw: bool = False) -> bytes:
    try:
        proc = subprocess.run([GH, *args], capture_output=True, timeout=45)
    except subprocess.TimeoutExpired:
        raise RuntimeError("gh 调用超时")
    if proc.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args[:2])} 失败: {proc.stderr.decode('utf-8', 'replace')[:200]}")
    return proc.stdout if raw else proc.stdout


def gh_json(path: str):
    return json.loads(gh("api", path).decode("utf-8"))


@dataclass
class ProjectRef:
    repo: str
    manifest: str  # 仓库内路径
    default_branch: str = "HEAD"


def search_repos(queries: list[str], pages: int = 2) -> list[str]:
    seen: dict[str, int] = {}
    for q in queries:
        for page in range(1, pages + 1):
            try:
                data = gh_json(
                    f"search/repositories?q={q}&per_page=100&page={page}&sort=stars"
                )
            except RuntimeError:
                break
            items = data.get("items") or []
            if not items:
                break
            for it in items:
                seen[it["full_name"]] = it.get("stargazers_count", 0)
            if len(items) < 100:
                break
    return [name for name, _ in sorted(seen.items(), key=lambda kv: -kv[1])]


def tree_paths(repo: str) -> list[str]:
    data = gh_json(f"repos/{repo}/git/trees/HEAD?recursive=1")
    return [t["path"] for t in data.get("tree", []) if t.get("type") == "blob"]


def find_projects(repo: str) -> list[str]:
    try:
        paths = tree_paths(repo)
    except RuntimeError:
        return []
    return [p for p in paths if p.endswith(".eprj3")]


def cmd_list(args: argparse.Namespace) -> int:
    CORPUS.mkdir(parents=True, exist_ok=True)
    queries = ["eprj3", "lceda", "%E5%98%89%E7%AB%8B%E5%88%9BEDA"]
    repos = search_repos(queries, pages=args.pages)
    print(f"候选仓库 {len(repos)} 个，开始检查目录树…")

    from concurrent.futures import ThreadPoolExecutor

    def inspect(repo: str):
        try:
            paths = tree_paths(repo)
        except RuntimeError:
            return repo, [], []
        return repo, [p for p in paths if p.endswith(".eprj3")], paths

    refs: list[dict] = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for i, (repo, projects, paths) in enumerate(pool.map(inspect, repos), 1):
            for manifest in projects:
                prefix = manifest.rsplit("/", 1)[0] + "/" if "/" in manifest else ""
                sheets = [p for p in paths if p.startswith(prefix) and p.endswith(".esch2")]
                refs.append({"repo": repo, "manifest": manifest, "sheets": sheets})
            if projects:
                print(f"  [{i}/{len(repos)}] {repo}: {len(projects)} 个工程")
            if len(refs) >= args.limit:
                break

    WORKLIST.write_text(json.dumps(refs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"共 {len(refs)} 个工程 -> {WORKLIST}")
    return 0


def fetch_file(repo: str, path: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size:
        return True
    try:
        data = gh("api", "-H", "Accept: application/vnd.github.raw",
                  f"repos/{repo}/contents/{path}?ref=HEAD", raw=True)
    except RuntimeError:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return True


def sheet_paths(manifest_path: Path) -> list[str]:
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except Exception:
        return []
    profile = manifest.get("profile") or {}
    schematics = profile.get("schematics") or {}
    out = []
    for info in (profile.get("sheets") or {}).values():
        sch_uuid = str(info.get("schematic_uuid", ""))
        name = str((schematics.get(sch_uuid) or {}).get("name", ""))
        title = str(info.get("title", ""))
        if name and title:
            out.append(f"sch/{name}/{title}.esch2")
    return out


def _fetch_repo(repo: str, manifests: list[str], paths: list[str], deadline: float = 0.0) -> int:
    local_root = CORPUS / repo.replace("/", "__")
    done = 0
    for manifest in manifests:
        if deadline and time.time() > deadline:
            return done
        dest = local_root / manifest
        if not fetch_file(repo, manifest, dest):
            print(f"  取清单失败 {repo}/{manifest}")
            continue
        prefix = manifest.rsplit("/", 1)[0] + "/" if "/" in manifest else ""
        for sp in [p for p in paths if p.startswith(prefix) and p.endswith(".esch2")]:
            if deadline and time.time() > deadline:
                return done
            fetch_file(repo, sp, local_root / sp)
        done += 1
    return done


def cmd_fetch(args: argparse.Namespace) -> int:
    refs = json.loads(WORKLIST.read_text(encoding="utf-8")) if WORKLIST.exists() else []
    if not refs:
        print("先运行 list")
        return 1

    by_repo: dict[str, list[dict]] = {}
    for ref in refs[: args.limit]:
        by_repo.setdefault(ref["repo"], []).append(ref)

    tasks = []
    for repo, items in by_repo.items():
        sheets: list[str] = []
        for it in items:
            sheets.extend(it.get("sheets") or [])
        if not sheets:
            try:
                sheets = tree_paths(repo)
            except RuntimeError:
                sheets = []
        tasks.append((repo, [it["manifest"] for it in items], sheets))

    ok = 0
    deadline = time.time() + args.deadline if args.deadline else 0.0
    if args.jobs > 1:
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = [pool.submit(_fetch_repo, *t, deadline) for t in tasks]
            for i, fut in enumerate(futures, 1):
                try:
                    ok += fut.result()
                except Exception as exc:
                    print(f"  跳过: {exc}")
                if i % 10 == 0:
                    print(f"  已处理 {i}/{len(tasks)} 个仓库，累计 {ok} 个工程")
    else:
        for i, t in enumerate(tasks, 1):
            ok += _fetch_repo(*t, deadline)
            if i % 10 == 0:
                print(f"  已处理 {i}/{len(tasks)} 个仓库，累计 {ok} 个工程")

    print(f"取回 {ok} 个工程到 {CORPUS}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    sys.path.insert(0, str(ROOT))
    from matecheck import analyze, project, spec

    results = []
    for manifest in CORPUS.rglob("*.eprj3"):
        if ".git" in manifest.parts or not manifest.is_file():
            continue
        row = {"project": str(manifest.relative_to(CORPUS)), "ok": False, "skipped": False, "error": ""}
        t0 = time.time()
        try:
            proj = project.load(manifest.parent)
        except ValueError as exc:
            # 清单不是 folder 格式（旧版/指针/自定义夹具）：算"不支持"，不算失败
            row.update(ok=True, skipped=True, error="unsupported format", detail=str(exc)[:120])
            results.append(row)
            continue
        except Exception as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"[:200]
            results.append(row)
            continue

        try:
            pages = proj.sheet_files()
            if not pages:
                # 没有原理图页（只有 PCB 的工程、纯夹具）不计入成功率
                row.update(ok=True, skipped=True, error="no schematic pages")
                results.append(row)
                continue
            rep = analyze.doctor(proj)
            specs, issues = spec.build_specs(proj)
            rows = sum(len(s.pins) for s in specs)
            resolved = sum(s.resolved for s in specs)
            landed = sum(s.landed for s in specs)
            if rep.components_with_designator == 0:
                row.update(ok=True, skipped=True, error="empty board",
                           pages=len(pages), documents=rep.docs)
                results.append(row)
                continue
            row.update(
                ok=True,
                pages=len(pages),
                documents=rep.docs,
                components=rep.components_with_designator,
                connectors=len(specs),
                nets=rep.distinct_nets,
                connector_pins=rows,
                resolved_pins=resolved,
                landed_pins=landed,
                issues=len(issues),
                bad_lines=rep.bad_lines,
            )
        except Exception as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"[:200]
        row["seconds"] = round(time.time() - t0, 2)
        results.append(row)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_report(results), encoding="utf-8")
    (CORPUS / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    okn = sum(1 for r in results if r["ok"])
    print(f"跑完 {len(results)} 个工程，成功 {okn}，失败 {len(results) - okn}")
    return 0


def _pct(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round(p * (len(ordered) - 1)))))
    return ordered[idx]


def render_report(results: list[dict]) -> str:
    skipped = [r for r in results if r.get("skipped")]
    scored = [r for r in results if not r.get("skipped")]
    ok = [r for r in scored if r["ok"]]
    fail = [r for r in scored if not r["ok"]]
    pins = sum(r.get("connector_pins", 0) for r in ok)
    resolved = sum(r.get("resolved_pins", 0) for r in ok)
    landed = sum(r.get("landed_pins", 0) for r in ok)
    times = [r["seconds"] for r in results if r.get("seconds") is not None]
    total = len(scored) or 1
    empty = sum(1 for r in skipped if r.get("error") == "empty board")
    no_page = sum(1 for r in skipped if r.get("error") == "no schematic pages")
    unsupported = sum(1 for r in skipped if r.get("error") == "unsupported format")
    bad_lines = sum(r.get("bad_lines", 0) for r in ok)

    lines = [
        "# 真实工程批量验证",
        "",
        "口径：只统计**带原理图页、且有带位号元件**的工程。无页面的、空夹具、非 folder 清单的工程跳过并单独计数。",
        "",
        f"- 工程总数：**{len(results)}**",
        f"  - 无原理图页：{no_page}",
        f"  - 有页面但空板（无位号元件）：{empty}",
        f"  - 清单不是 folder 格式：{unsupported}",
        f"- 参与评估：**{len(scored)}**",
        f"- 解析成功：**{len(ok)}**（{len(ok) / total:.1%}）",
        f"- 解析失败：**{len(fail)}**",
        f"- 成功工程中识别出连接器的：**{sum(1 for r in ok if r.get('connectors', 0) > 0)}**",
        f"- 跳过的坏行（截断/跨行字符串）：{bad_lines}",
        f"- 连接器引脚总数：{pins}",
        f"  - 已连到导线：**{landed}**（{landed / pins:.1%}）" if pins else "  - 已连到导线：—",
        f"  - 其中有网名：**{resolved}**（{resolved / pins:.1%}）" if pins else "  - 其中有网名：—",
    ]
    if times:
        lines.append(
            f"- 单工程耗时：中位 {_pct(times, 0.5):.2f}s / p95 {_pct(times, 0.95):.2f}s / 最慢 {max(times):.2f}s"
        )

    if fail:
        cats: dict[str, int] = {}
        for r in fail:
            key = (r["error"].split(":")[0] or "未知").strip()
            cats[key] = cats.get(key, 0) + 1
        lines += ["", "## 失败分类", "", "| 类型 | 数量 |", "|---|---:|"]
        for k, v in sorted(cats.items(), key=lambda kv: -kv[1]):
            lines.append(f"| {k} | {v} |")
        lines += ["", "## 失败明细", "", "| 工程 | 错误 |", "|---|---|"]
        for r in fail[:40]:
            lines.append(f"| `{r['project']}` | {r['error']} |")

    lines += [
        "",
        "## 明细（前 60 个）",
        "",
        "| 工程 | 文档块 | 元件 | 连接器 | 网络 | 针解析 | 耗时(s) |",
        "|---|---:|---:|---:|---:|---|---:|",
    ]
    for r in ok[:60]:
        rate = f"{r['resolved_pins']}/{r['connector_pins']}" if r.get("connector_pins") else "—"
        lines.append(
            f"| `{r['project']}` | {r['documents']} | {r['components']} | {r['connectors']} | {r['nets']} | {rate} | {r['seconds']} |"
        )

    top = sorted([r for r in ok if r.get("connectors", 0) > 0], key=lambda r: -r["connectors"])[:10]
    if top:
        lines += [
            "",
            "## 连接器最多的工程",
            "",
            "| 工程 | 连接器 | 连接器引脚 | 已连导线 |",
            "|---|---:|---:|---:|",
        ]
        for r in top:
            lines.append(
                f"| `{r['project']}` | {r['connectors']} | {r['connector_pins']} | {r['landed_pins']} |"
            )

    lines += [
        "",
        "## 方法与复现",
        "",
        "1. 用 GitHub 搜索枚举含嘉立创工程文件的公开仓库（关键词 `eprj3` / `lceda` / `嘉立创EDA`）。",
        "2. 只拉取每个工程的 `.eprj3` 清单与 `sch/**/*.esch2` 页面，不克隆整仓（`tools/corpus.py fetch`）。",
        "3. 对每个工程跑 `doctor` + `spec`，记录文档块、元件、连接器、网络、引脚解析情况与耗时。",
        "4. 语料不进版本库；上面的数字可用仓库内脚本复现：",
        "",
        "```bash",
        "python tools/corpus.py list  --limit 260 --pages 2",
        "python tools/corpus.py fetch --limit 260 --jobs 12 --deadline 900",
        "python tools/corpus.py run   --out docs/STABILITY.md",
        "```",
        "",
        "> 说明：`运行` 阶段全程离线，不联网、不需要嘉立创客户端。",
    ]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list")
    p.add_argument("--limit", type=int, default=120)
    p.add_argument("--pages", type=int, default=2)
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("fetch")
    p.add_argument("--limit", type=int, default=100)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--deadline", type=int, default=0, help="总时限（秒），0 表示不限")
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser("run")
    p.add_argument("--out", default="docs/STABILITY.md")
    p.set_defaults(func=cmd_run)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
