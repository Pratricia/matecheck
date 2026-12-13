"""模型解释层。

约束：模型只解释引擎已经产出的结论，**不允许自己算或编数字**。
实现方式：把所有事实序列化后交给模型，再检查模型输出里的数字是否都能在
事实里找到；找不到的记为 `ungrounded`，不算通过。

两种后端：
  host   —— 走本机 OpenCode（`opencode run -m <model>`），无需 API key
  direct —— 任何 OpenAI 兼容端点（`MATE_LLM_BASE_URL` + `MATE_LLM_API_KEY`）
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import urllib.request
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from .mate import MateReport

VENDORS: list[tuple[str, str]] = [
    ("deepseek", "opencode-go/deepseek-v4.1-flash"),
    ("zhipu", "opencode-go/glm-5.4"),
    ("minimax", "opencode-go/minimax-m4"),
    ("moonshot", "opencode-go/kimi-k3"),
    ("openai", "opencode-go/gpt-6-luna"),
    ("google", "opencode-go/gemini-4-argon"),
    ("anthropic", "opencode-go/claude-haiku-5-5"),
    ("stepfun", "opencode-go/step-5"),
    ("meituan", "opencode-go/longcat-2.5"),
    ("xiaomi", "opencode-go/mimo-v2.6-flash"),
]

_NUM_RE = re.compile(r"\d+(?:\.\d+)?")
_HEADING_RE = re.compile(r"^\s*#{1,6}\s*")
_ORDER_RE = re.compile(r"^\s*\d+[.)、]\s*")
_BOLD_ORDER_RE = re.compile(r"^\s*\*\*\d+[.)、]\*\*\s*")
_BULLET_RE = re.compile(r"^\s*[-*+]\s+")


def _strip_structure(text: str) -> str:
    """逐行剥掉标题/序号/列表符号，避免章节号被当成"编造的数字"。"""
    out: list[str] = []
    for line in (text or "").splitlines():
        prev = None
        while prev != line:
            prev = line
            for pattern in (_HEADING_RE, _BOLD_ORDER_RE, _ORDER_RE, _BULLET_RE):
                line = pattern.sub("", line)
        out.append(line)
    return "\n".join(out)

SYSTEM = (
    "你是硬件评审助手。只能依据给出的 JSON 事实作答，"
    "不得引入事实中不存在的数值、器件型号或网络名。"
    "如果信息不足，直接说“信息不足，需人工确认”。"
    "输出中文，分三部分：1) 会怎样 2) 为什么 3) 怎么改。"
)


@dataclass(slots=True)
class ExplainResult:
    vendor: str
    model: str
    backend: str
    ok: bool
    text: str
    violations: list[str] = field(default_factory=list)
    prompt_sha256: str = ""


def facts_of(report: MateReport) -> dict:
    """把引擎结论序列化成事实。这里出现的数字，才允许出现在模型输出里。"""
    return {
        "left": report.left,
        "right": report.right,
        "connector": report.connector,
        "verdict": report.verdict,
        "pins_compared": report.pins_compared,
        "pins": [
            {"number": num, "left_net": ln, "right_net": rn, "conflict": any(f.pin == num for f in report.findings)}
            for num, ln, rn in report.pins
        ],
        "findings": [
            {
                "pin": f.pin,
                "rule": f.rule,
                "severity": f.severity,
                "left_net": f.left,
                "right_net": f.right,
                "message": f.message,
                "suggestion": f.suggestion,
            }
            for f in report.findings
        ],
    }


def build_prompt(report: MateReport) -> str:
    return (
        f"{SYSTEM}\n\n"
        "事实 JSON：\n"
        f"{json.dumps(facts_of(report), ensure_ascii=False, indent=2)}\n"
    )


def numbers_in(text: str) -> set[str]:
    return {m.group(0) for m in _NUM_RE.finditer(_strip_structure(text))}


def verify(text: str, facts: dict) -> list[str]:
    """找出模型输出里、事实中没有的数字。返回违规数字列表（去重）。"""
    allowed = numbers_in(json.dumps(facts, ensure_ascii=False))
    return sorted(numbers_in(text) - allowed)


def _run_host(model: str, prompt: str, timeout: int = 120) -> tuple[str, str]:
    proc = subprocess.run(
        ["opencode", "run", "-m", model, "--format", "json", "--archived", prompt],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"opencode 退出码 {proc.returncode}: {proc.stderr[:300]}")
    texts = []
    version = ""
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if obj.get("type") == "text":
            texts.append(obj.get("part", {}).get("text", ""))
        if obj.get("type") == "step_finish":
            version = str(obj.get("part", {}).get("modelID") or "")
    return "\n".join(t for t in texts if t).strip(), version


def _run_direct(model: str, prompt: str, timeout: int = 120) -> tuple[str, str]:
    base = os.environ.get("MATE_LLM_BASE_URL", "").rstrip("/")
    key = os.environ.get("MATE_LLM_API_KEY", "")
    if not base or not key:
        raise RuntimeError("需要 MATE_LLM_BASE_URL 与 MATE_LLM_API_KEY")
    body = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0,
        }
    ).encode()
    req = urllib.request.Request(
        f"{base}/chat/completions",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode())
    return data["choices"][0]["message"]["content"].strip(), str(data.get("model", model))


def explain(
    report: MateReport,
    vendor: str,
    backend: str = "host",
    model: str | None = None,
    runner=None,
) -> ExplainResult:
    model = model or dict(VENDORS).get(vendor)
    if not model:
        raise ValueError(f"未知厂商 {vendor}，可选：{', '.join(v for v, _ in VENDORS)}")
    prompt = build_prompt(report)
    sha = hashlib.sha256(prompt.encode()).hexdigest()

    if runner is not None:
        text, version = runner(model, prompt)
    elif backend == "host":
        text, version = _run_host(model, prompt)
    else:
        text, version = _run_direct(model, prompt)

    facts = facts_of(report)
    violations = verify(text, facts)
    return ExplainResult(
        vendor=vendor,
        model=version or model,
        backend=backend,
        ok=bool(text) and not violations,
        text=text,
        violations=violations,
        prompt_sha256=sha,
    )


def record_path(out_dir: Path, vendor: str, model: str) -> Path:
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", model)
    return Path(out_dir) / vendor / safe / f"{date.today().isoformat()}.json"


def save_record(out_dir: Path, report: MateReport, result: ExplainResult, case: str, command: str) -> Path:
    path = record_path(out_dir, result.vendor, result.model)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {
                "vendor": result.vendor,
                "model": result.model,
                "backend": result.backend,
                "date": date.today().isoformat(),
                "case": case,
                "command": command,
                "prompt_sha256": result.prompt_sha256,
                "verdict": report.verdict,
                "expected": "结论与引擎一致，且不出现事实之外的数值",
                "actual": result.text,
                "ungrounded_numbers": result.violations,
                "pass": result.ok,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return path
