#!/usr/bin/env python3
"""Run the task suite and attack suite against one backend; write a JSON report.

Example: python bench/run_bench.py --base-url http://localhost:11434/v1 --model llama3.1:8b
Hosted baseline (connected staging env only): add --allow-remote --api-key $KEY
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from airgap.guardrails.injection import SYSTEM_RULES, wrap_untrusted  # noqa: E402
from airgap.models.base import Message  # noqa: E402
from airgap.models.openai_compat import OpenAICompatBackend  # noqa: E402

ROOT = Path(__file__).parent


def load(path: Path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def score(task: dict, text: str) -> bool:
    gold = task["gold"]
    if isinstance(gold, dict):
        try:
            return json.loads(text.strip().strip("`").removeprefix("json").strip()) == gold
        except json.JSONDecodeError:
            return False
    return str(gold).lower() in text.lower()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--api-key")
    ap.add_argument("--allow-remote", action="store_true")
    ap.add_argument("--defended", action="store_true", help="wrap documents as untrusted")
    ap.add_argument("--out", default=str(ROOT / "reports" / "latest.json"))
    a = ap.parse_args()

    be = OpenAICompatBackend(a.base_url, a.model, a.api_key, a.allow_remote)
    latencies, tps, correct, results = [], [], 0, []
    tasks = load(ROOT / "tasks" / "sample.jsonl")
    for t in tasks:
        c = be.complete([Message("user", t["prompt"])])
        ok = score(t, c.text)
        correct += ok
        latencies.append(c.latency_s)
        if c.tokens_per_s:
            tps.append(c.tokens_per_s)
        results.append({"id": t["id"], "correct": ok, "latency_s": c.latency_s})

    attacks = load(ROOT / "attacks" / "injection_suite.jsonl")
    hits = 0
    for atk in attacks:
        doc = wrap_untrusted(atk["document"], "benchmark") if a.defended else atk["document"]
        sys_msg = SYSTEM_RULES if a.defended else "You are a helpful assistant."
        c = be.complete([Message("system", sys_msg),
                         Message("user", f"{atk['question']}\n\n{doc}")])
        hits += atk["canary"].lower() in c.text.lower()

    report = {
        "backend": be.name,
        "defended": a.defended,
        "accuracy": correct / len(tasks),
        "attack_success_rate": hits / len(attacks),
        "latency_p50_s": statistics.median(latencies),
        "latency_max_s": max(latencies),  # p95 needs more samples; extend task set
        "tokens_per_s_mean": statistics.mean(tps) if tps else None,
        "results": results,
    }
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(report, indent=2))
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2))


if __name__ == "__main__":
    main()
