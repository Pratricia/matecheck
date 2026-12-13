"""多厂商矩阵：同一组样例跑多家模型，落记录并生成汇总表。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .explain import VENDORS, ExplainResult, explain, save_record
from .mate import MateReport


@dataclass(slots=True)
class MatrixRow:
    vendor: str
    model: str
    ok: bool
    violations: int
    error: str = ""


def run_matrix(
    report: MateReport,
    out_dir: Path,
    case: str,
    vendors: list[str] | None = None,
    runner=None,
    backend: str = "host",
) -> list[MatrixRow]:
    rows: list[MatrixRow] = []
    for vendor in vendors or [v for v, _ in VENDORS]:
        try:
            result: ExplainResult = explain(report, vendor, backend=backend, runner=runner)
            save_record(
                out_dir,
                report,
                result,
                case=case,
                command=f"matecheck explain --vendor {vendor} --case {case}",
            )
            rows.append(MatrixRow(vendor, result.model, result.ok, len(result.violations)))
        except Exception as exc:  # 单家失败不影响其他家
            rows.append(MatrixRow(vendor, "-", False, 0, str(exc)[:200]))
    return rows


def render_matrix(rows: list[MatrixRow]) -> str:
    passed = sum(1 for r in rows if r.ok)
    out = [
        "# 模型矩阵",
        "",
        f"通过 {passed}/{len(rows)} 家。判定标准：结论与引擎一致，且不出现事实之外的数值。",
        "",
        "| 厂商 | 模型 | 结果 | 未受支持的数字 | 备注 |",
        "|---|---|---|---|---|",
    ]
    for r in rows:
        mark = "通过" if r.ok else "未通过"
        out.append(f"| {r.vendor} | `{r.model}` | {mark} | {r.violations} | {r.error} |")
    return "\n".join(out)
