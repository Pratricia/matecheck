"""三个样例 × 全部厂商：同一版本、同一组样例跑模型矩阵。

    python tools/model_matrix.py [--vendors=deepseek,zhipu]

样例：
  pass   fixtures/good_main ↔ good_base          设计通过
  power  fixtures/bad_power_main ↔ bad_power_base 单处电源冲突
  multi  fixtures/multi_main ↔ multi_base         多处冲突 + 差分 + 悬空

产出：records/<case>/<vendor>/<model>/<date>.json、docs/MODEL-MATRIX.md
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from matecheck import mate as mate_mod  # noqa: E402
from matecheck import matrix as mx  # noqa: E402
from matecheck.explain import VENDORS  # noqa: E402
from matecheck.project import load  # noqa: E402

CASES = [
    ("pass", "good_main", "good_base"),
    ("power", "bad_power_main", "bad_power_base"),
    ("multi", "multi_main", "multi_base"),
]
TITLES = {"pass": "通过", "power": "单故障", "multi": "多故障"}


def main() -> int:
    vendors = None
    for a in sys.argv[1:]:
        if a.startswith("--vendors"):
            vendors = [v.strip() for v in a.split("=", 1)[-1].split(",") if v.strip()]

    results: dict[str, dict[str, mx.MatrixRow]] = {}
    for case, left_name, right_name in CASES:
        left = load(ROOT / "fixtures" / left_name)
        right = load(ROOT / "fixtures" / right_name)
        report = mate_mod.mate(left, right, "J1")
        rows = mx.run_matrix(report, ROOT / "records" / case, case=case, vendors=vendors)
        results[case] = {r.vendor: r for r in rows}
        ok = sum(1 for r in rows if r.ok)
        print(f"{case}: {ok}/{len(rows)}", flush=True)

    table = render(results, vendors)
    (ROOT / "docs" / "MODEL-MATRIX.md").write_text(table, encoding="utf-8")
    print(table)
    bad = [
        (case, v, r.error)
        for case, per in results.items()
        for v, r in per.items()
        if not r.ok
    ]
    return 0 if not bad else 1


def render(results: dict[str, dict[str, mx.MatrixRow]], vendors: list[str] | None) -> str:
    names = vendors or [v for v, _ in VENDORS]
    cases = [c for c, _, _ in CASES]
    total = 0
    passed = 0
    lines = [
        "# 模型矩阵（3 个样例）",
        "",
        "同一作品版本、同一组样例，每个厂商跑 3 个：设计通过 / 单故障 / 多故障。",
        "判定：结论与引擎一致，且不出现事实之外的数值。",
        "",
        "| 厂商 | 模型 | " + " | ".join(TITLES[c] for c in cases) + " | 合计 |",
        "|---|---|" + "---:|" * (len(cases) + 1),
    ]
    for v in names:
        model = "-"
        cells = []
        hit = 0
        for c in cases:
            row = results.get(c, {}).get(v)
            if row is None:
                cells.append("—")
                continue
            model = row.model or model
            cells.append("通过" if row.ok else f"未通过")
            hit += 1 if row.ok else 0
        total += len(cases)
        passed += hit
        lines.append(f"| {v} | `{model}` | " + " | ".join(cells) + f" | **{hit}/{len(cases)}** |")
    lines += [
        "",
        f"合计：**{passed}/{total}**。",
        "",
        "逐条记录（含 prompt_sha256、原始输出、事实外数字）在 `records/<样例>/<厂商>/<模型>/<日期>.json`。",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
