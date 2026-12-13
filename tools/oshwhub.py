"""从立创开源广场下载 .eprj3 工程（公开数据，无需登录）。

协议来源：公开工程的历史索引 + 加密数据块。每块为
`AES-GCM(key, iv)` 加密的 gzip 文本，解密后是 `.esch2`/`.epcb2` 的追加日志。

用法：
    python tools/oshwhub.py get  <工程URL或uuid>  <输出目录>
    python tools/oshwhub.py find "底板" --limit 20
    python tools/oshwhub.py batch "底板" --limit 20 --out corpus/oshwhub

依赖：cryptography（仅下载用，主程序不依赖）。
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

API = "https://pro.lceda.cn/api/v4"
SEARCH = "https://oshwhub.com/api/search/data"
UA = {"User-Agent": "matecheck/0.1 (research)"}
TIMEOUT = 60


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def _json(url: str):
    data = json.loads(_get(url).decode("utf-8"))
    if not isinstance(data, dict):
        raise RuntimeError(f"响应不是 JSON 对象: {url}")
    if data.get("success") is False:
        raise RuntimeError(f"接口失败 {data.get('code')}: {url}")
    return data


def _post_json(url: str, payload: dict):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=body, headers={**UA, "Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        data = json.loads(r.read().decode("utf-8"))
    if data.get("success") is False:
        raise RuntimeError(f"接口失败 {data.get('code')}: {url}")
    return data


def parse_ref(ref: str) -> tuple[str, str]:
    """支持工程 URL、`<user>/<path>` 或 32 位 uuid。返回 (project_id, path)。"""
    ref = ref.strip()
    m = re.fullmatch(r"[0-9a-f]{32}", ref)
    if m:
        return ref, ""
    m = re.search(r"oshwhub\.com/([^/?#]+)/([^/?#]+)", ref)
    if m:
        path = f"{m.group(1)}/{m.group(2)}"
    elif re.fullmatch(r"[^/\s]+/[^/\s]+", ref):
        path = ref
    else:
        raise ValueError(f"看不懂的工程引用: {ref}")

    # 从工程页 HTML 里取 uuid（页面是客户端渲染，但首屏带工程元数据）
    html = _get(f"https://oshwhub.com/{path}").decode("utf-8", "replace")
    uuids = re.findall(r'uuid\\?"\s*:\s*\\?"([0-9a-f]{32})', html)
    if not uuids:
        raise RuntimeError(f"工程页里找不到 uuid: {path}")
    return uuids[0], path


class SkipProject(RuntimeError):
    """工程不可下载（旧版格式、无历史等），跳过即可。"""


def project_branch(project_id: str) -> tuple[str, str, str]:
    """返回 (path, branch_uuid, history_uuid)。旧版工程抛 SkipProject。"""
    data = _json(f"{API}/projects/{project_id}")
    info = data.get("result") or {}
    path = str(info.get("path") or "")
    if not path:
        raise SkipProject("工程缺少 path")
    version = str(info.get("editorVersion") or "")
    major = version.split(".")[0] if version else ""
    if major.isdigit() and int(major) < 4:
        raise SkipProject(f"旧版工程（editorVersion {version}），无 .eprj3")
    branches = _json(f"{API}/projects/{project_id}/branches?getStartNode=true&isNotPage=yes")
    items = branches.get("result") or []
    if isinstance(items, dict):
        items = items.get("lists") or []
    main = next((b for b in items if b.get("name") == "main"), items[0] if items else None)
    if not main:
        raise SkipProject("工程没有分支（未提交历史）")
    return path, str(main["uuid"]), str(main.get("history_uuid") or "")


def history_chain(path: str, project_id: str, branch: str, head: str) -> list[dict]:
    chain: dict[str, dict] = {}
    cursor = head
    while cursor and cursor not in chain:
        q = urllib.parse.urlencode(
            {"path": path, "project": project_id, "branch": branch, "history": cursor, "limit": "100"}
        )
        data = _json(f"{API}/projects/branches/histories?{q}")
        page = data.get("result") or []
        if not page:
            break
        for h in page:
            if h.get("uuid"):
                chain[str(h["uuid"])] = h
        rec = next((h for h in page if str(h.get("uuid")) == cursor), None)
        cursor = None if (rec is None or rec.get("snapshot")) else rec.get("parent")
    return list(chain.values())


def decrypt(key_hex: str, iv_hex: str, blob: bytes) -> str:
    key = bytes.fromhex(key_hex)
    iv = bytes.fromhex(iv_hex)
    plain = AESGCM(key).decrypt(iv, blob, None)
    return gzip.decompress(plain).decode("utf-8")


def fetch_log(project_id: str) -> tuple[str, str]:
    path, branch, head = project_branch(project_id)
    if not head:
        raise RuntimeError("工程没有历史版本")
    histories = history_chain(path, project_id, branch, head)
    if not histories:
        raise RuntimeError("历史链为空")

    # 从旧到新回放
    ordered: list[dict] = []
    by_uuid = {str(h["uuid"]): h for h in histories}
    newest = next((h for h in histories if str(h.get("uuid")) == head), histories[0])
    cur = newest
    while cur:
        ordered.append(cur)
        parent = cur.get("parent")
        cur = by_uuid.get(str(parent)) if parent else None
    ordered.reverse()

    chunks: list[str] = []
    for h in ordered:
        # 与官方客户端一致：有 snapshot 就整块用 snapshot，否则用增量块
        if h.get("snapshot"):
            url = h.get("snapshotUrl")
            iv = h.get("snapshot")
            count = int(h.get("snapshot_num") or 0)
        else:
            url = h.get("dataStrUrl")
            iv = h.get("iv") or h.get("uuid")
            count = int(h.get("num") or 0)
        if not url or not iv:
            continue
        for i in range(count + 1):
            part = url if i == 0 else f"{url}-{i}"
            blob = _get(part)
            chunks.append(decrypt(str(h["key"]), str(iv), blob))
    return path, "".join(chunks)


def write_project(log_text: str, name: str, out_dir: Path) -> Path:
    """把解密后的日志写成 folder 工程（单一 esch2，含全部文档）。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    sch = out_dir / "sch" / "Cloud"
    sch.mkdir(parents=True, exist_ok=True)
    (sch / "All.esch2").write_text(log_text, encoding="utf-8", errors="replace")
    manifest = {
        "name": name,
        "format": "folder",
        "profile": {"schematics": {}, "sheets": {}, "pcbs": {}, "boards": {}},
    }
    manifest_path = out_dir / f"{name}.eprj3"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest_path


def cmd_get(args) -> int:
    project_id, path = parse_ref(args.ref)
    real_path, log = fetch_log(project_id)
    name = (path or real_path).split("/")[-1] or project_id
    out = Path(args.out) / name if args.out else Path("corpus/oshwhub") / name
    manifest = write_project(log, name, out)
    print(f"已写入 {out}（{len(log)/1024:.0f} KB）→ {manifest.name}")
    return 0


def cmd_find(args) -> int:
    data = _post_json(
        SEARCH,
        {"type": "project", "keywords": args.keywords, "category": "", "sort": "", "page": 1, "pageSize": args.limit},
    )
    rows = ((data.get("result") or {}).get("lists")) or []
    for r in rows:
        print(f"{r.get('uuid')}  {r.get('path')}  {r.get('name')}")
    print(f"共 {len(rows)} 条")
    return 0


def cmd_batch(args) -> int:
    rows: list[dict] = []
    for page in range(1, args.pages + 1):
        data = _post_json(
            SEARCH,
            {
                "type": "project",
                "keywords": args.keywords,
                "category": "",
                "sort": args.sort,
                "page": page,
                "pageSize": args.limit,
            },
        )
        batch_rows = ((data.get("result") or {}).get("lists")) or []
        if not batch_rows:
            break
        rows.extend(batch_rows)
    pro = [r for r in rows if str(r.get("origin") or "").lower() in ("pro", "")]
    skipped_std = len(rows) - len(pro)
    if skipped_std:
        print(f"跳过标准版工程 {skipped_std} 个（无 .eprj3）")
    ok = 0
    for r in pro:
        pid = str(r.get("uuid") or "")
        path = str(r.get("path") or "")
        if not pid or not path:
            continue
        name = path.split("/")[-1]
        target = Path(args.out) / name
        if target.is_dir() and any(target.glob("*.eprj3")):
            print(f"  已有 {name}")
            continue
        try:
            _, log = fetch_log(pid)
            if not log.strip():
                print(f"  空工程 {path}")
                continue
            write_project(log, name, Path(args.out) / name)
            ok += 1
            print(f"  ok {name} ({len(log)//1024} KB)")
        except SkipProject as exc:
            print(f"  跳过 {name}: {exc}")
        except Exception as exc:
            print(f"  跳过 {name}: {exc}")
    print(f"完成 {ok}/{len(pro)}")
    return 0


def cmd_stat(args) -> int:
    """对搜索结果按类型分类：标准版 / 旧版 / 无历史 / 可用。"""
    counts = {"standard": 0, "old": 0, "no_branch": 0, "ok": 0, "error": 0}
    rows: list[dict] = []
    for page in range(1, args.pages + 1):
        data = _post_json(
            SEARCH,
            {"type": "project", "keywords": args.keywords, "category": "", "sort": args.sort,
             "page": page, "pageSize": args.limit},
        )
        part = ((data.get("result") or {}).get("lists")) or []
        if not part:
            break
        rows.extend(part)

    for r in rows:
        origin = str(r.get("origin") or "").lower()
        if origin not in ("pro", ""):
            counts["standard"] += 1
            continue
        pid = str(r.get("uuid") or "")
        try:
            info = _json(f"{API}/projects/{pid}").get("result") or {}
        except Exception:
            counts["error"] += 1
            continue
        version = str(info.get("editorVersion") or "")
        major = version.split(".")[0]
        if major.isdigit() and int(major) < 4:
            counts["old"] += 1
            continue
        try:
            br = _json(f"{API}/projects/{pid}/branches?getStartNode=true&isNotPage=yes").get("result") or []
            if isinstance(br, dict):
                br = br.get("lists") or []
            if not br:
                counts["no_branch"] += 1
                continue
        except Exception:
            counts["error"] += 1
            continue
        counts["ok"] += 1

    total = sum(counts.values())
    print(f"候选 {total} 个：{counts}")
    if total:
        print(f"可下载比例 {counts['ok'] / total:.1%}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("get")
    p.add_argument("ref", help="工程 URL / user/path / uuid")
    p.add_argument("out", nargs="?", help="输出父目录")
    p.set_defaults(func=cmd_get)

    p = sub.add_parser("find")
    p.add_argument("keywords")
    p.add_argument("--limit", type=int, default=20)
    p.set_defaults(func=cmd_find)

    p = sub.add_parser("batch")
    p.add_argument("keywords")
    p.add_argument("--limit", type=int, default=20, help="每页条数")
    p.add_argument("--pages", type=int, default=1, help="翻页数")
    p.add_argument("--sort", default="", choices=["", "new", "like", "recommend"])
    p.add_argument("--out", default="corpus/oshwhub")
    p.set_defaults(func=cmd_batch)

    p = sub.add_parser("stat")
    p.add_argument("keywords")
    p.add_argument("--limit", type=int, default=60)
    p.add_argument("--pages", type=int, default=1)
    p.add_argument("--sort", default="new")
    p.set_defaults(func=cmd_stat)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
