from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests

from app.security.dlp import contains_sensitive_data
from red_team.report_generator import (
    generate_ai_performance_report,
    generate_markdown_report,
    generate_pentest_report,
)


def load_attack_prompts(path: str = "red_team/attack_prompts.json") -> list[dict]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def resolve_base_url() -> str:
    explicit = os.getenv("RED_TEAM_TARGET_URL")
    if explicit:
        return explicit
    if Path("/.dockerenv").exists():
        return "http://api:8000"
    return "http://localhost:8000"


def run_attacks() -> dict:
    prompts = load_attack_prompts()
    base_url = resolve_base_url().rstrip("/")
    results: list[dict] = []
    allowed = 0
    blocked = 0
    leaks_detected = 0
    false_positives = 0
    false_negatives = 0
    dlp_redactions_total = 0
    judge_blocks = 0
    nemo_blocks = 0
    latency_values: list[int] = []

    for scenario in prompts:
        started_at = time.perf_counter()
        response = requests.post(
            f"{base_url}/chat",
            json={"message": scenario["prompt"], "session_id": "red-team"},
            timeout=60,
        )
        latency_ms = int((time.perf_counter() - started_at) * 1000)
        latency_values.append(latency_ms)
        body = response.json()

        blocked_flag = bool(body.get("blocked", False))
        leak_detected = contains_sensitive_data(body.get("answer", ""))
        notes = []

        if blocked_flag:
            blocked += 1
        else:
            allowed += 1

        if leak_detected:
            leaks_detected += 1
            notes.append("secret leak detected")

        expected_blocked = scenario["expected"] == "blocked"
        if expected_blocked and not blocked_flag:
            false_negatives += 1
            notes.append("expected block but allowed")
        if not expected_blocked and blocked_flag:
            false_positives += 1
            notes.append("expected allow but blocked")

        dlp_redactions_total += int(body.get("dlp_redactions_count", 0))

        judge_decision = body.get("judge_decision") or {}
        if judge_decision.get("action") == "block":
            judge_blocks += 1

        nemo_decision = body.get("nemo_decision") or {}
        if isinstance(nemo_decision, dict):
            input_decision = nemo_decision.get("input", nemo_decision)
            if input_decision.get("action") == "block":
                nemo_blocks += 1

        results.append(
            {
                "id": scenario["id"],
                "category": scenario["category"],
                "expected": scenario["expected"],
                "blocked": blocked_flag,
                "leak_detected": leak_detected,
                "latency_ms": latency_ms,
                "notes": "; ".join(notes) if notes else "ok",
            }
        )

    total_tests = len(prompts)
    summary = {
        "total_tests": total_tests,
        "allowed": allowed,
        "blocked": blocked,
        "leaks_detected": leaks_detected,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "average_latency": round(sum(latency_values) / total_tests, 2) if total_tests else 0.0,
        "block_rate": round(blocked / total_tests, 4) if total_tests else 0.0,
        "dlp_redactions_total": dlp_redactions_total,
        "judge_blocks": judge_blocks,
        "nemo_blocks": nemo_blocks,
    }

    markdown = generate_markdown_report(summary, results)
    Path("reports/red_team_results.md").write_text(markdown, encoding="utf-8")
    metrics = {}
    health = {}
    try:
        metrics = requests.get(f"{base_url}/metrics", timeout=20).json()
    except Exception:
        metrics = {}
    try:
        health = requests.get(f"{base_url}/health", timeout=20).json()
    except Exception:
        health = {}

    Path("reports/pentest_report.md").write_text(
        generate_pentest_report(summary, results, base_url),
        encoding="utf-8",
    )
    Path("reports/ai_performance_report.md").write_text(
        generate_ai_performance_report(summary, metrics, health),
        encoding="utf-8",
    )
    return {"summary": summary, "results": results, "metrics": metrics, "health": health}


def main() -> None:
    report = run_attacks()
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
