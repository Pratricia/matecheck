"""不变量检查：证明"能跑"之外，结果本身是自洽的。

对每个工程检查（每个工程只解析一次）：
  I1 指标自洽：resolved <= landed <= total
  I2 有网名的针一定已落地（网名来自导线，导线端点必然落地）
  I3 确定性：抽样工程解析两次，指标一致
  I4 连接器位号在工程内唯一
  I5 自对拍通过（用第一名连接器，不要求工程只有一个连接器）

用法：
    python tools/invariants.py [目录...]          # 默认扫 corpus/oshwhub
    python tools/invariants.py --sample 12        # 确定性抽样数量
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck import mate as mate_mod  # noqa: E402
from matecheck.analyze import doctor  # noqa: E402
from matecheck.project import load  # noqa: E402
from matecheck.spec import build_specs  # noqa: E402


def snapshot(path: Path):
    proj = load(path)
    specs, _ = build_specs(proj)
    rep = doctor(proj)
    metrics = (
        len(specs),
        sum(s.total for s in specs),
        sum(s.landed for s in specs),
        sum(s.resolved for s in specs),
        rep.docs,
        rep.components_with_designator,
    )
    return proj, specs, metrics


def check(path: Path) -> list[str]:
    problems: list[str] = []
    try:
        proj, specs, _ = snapshot(path)
    except Exception as exc:
        return [f"I0 解析异常: {type(exc).__name__}: {exc}"[:160]]

    for s in specs:
        if not (s.resolved <= s.landed <= s.total):
            problems.append(f"I1 {s.designator}: resolved={s.resolved} landed={s.landed} total={s.total}")
        for p in s.pins:
            if p.net and not p.landed:
                problems.append(f"I2 {s.designator}.{p.number}: 有网名 {p.net} 却未落地")

    designators = [s.designator for s in specs]
    if len(designators) != len(set(designators)):
        problems.append("I4 连接器位号重复")

    if specs:
        try:
            report = mate_mod.mate_specs(specs, specs, specs[0].designator)
            if report.verdict != "通过":
                problems.append(f"I5 自对拍未通过: {report.verdict}")
        except Exception as exc:
            problems.append(f"I5 自对拍异常: {exc}"[:120])
    return problems


def check_determinism(path: Path, first: tuple) -> list[str]:
    try:
        _, _, second = snapshot(path)
    except Exception as exc:
        return [f"I3 复跑失败: {exc}"[:120]]
    if first != second:
        return [f"I3 两次解析不一致: {first} vs {second}"]
    return []


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sample = 12
    for a in sys.argv[1:]:
        if a.startswith("--sample"):
            sample = int(a.split("=")[-1]) if "=" in a else sample
    dirs = [Path(a) for a in args] or [ROOT / "corpus" / "oshwhub"]

    targets: list[Path] = []
    for d in dirs:
        targets.extend([p for p in d.iterdir() if p.is_dir()] if d.is_dir() else [d])
    targets.sort(key=lambda p: sum(f.stat().st_size for f in p.rglob("*") if f.is_file()))

    bad = 0
    det = targets[:sample]
    for t in targets:
        problems = check(t)
        if t in det:
            try:
                _, _, metrics = snapshot(t)
                problems.extend(check_determinism(t, metrics))
            except Exception:
                pass
        if problems:
            bad += 1
            print(f"✗ {t.name}")
            for p in problems[:4]:
                print("   ", p)
    print(f"\n检查 {len(targets)} 个工程（确定性抽样 {len(det)}），违反不变量 {bad} 个")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
