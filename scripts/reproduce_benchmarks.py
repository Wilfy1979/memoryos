#!/usr/bin/env python3
"""Reproducible Benchmark & Evidence Harness for MemoryOS / Frank-v1.

Addresses reviewer requirements for transparent, reproducible engineering evidence:
1. Captures exact hardware, OS, Python runtime, and git commit metadata.
2. Measures Frank-v1 (128->24->6, 3,246-parameter CPU MLP) forward-pass routing latency
   across N=1,000 iterations (reporting mean, p50, p95, p99, min, max in both microseconds
   and milliseconds, plus cold-load time).
3. Evaluates the 49-prompt routing benchmark suite:
   - 36 in-curriculum canonical training prompts (reported separately to prevent data-leakage claims)
   - 13 held-out out-of-sample generalization prompts
   - Continual learning retention (EWC + A-GEM vs naive SGD on new intent adaptation)
4. Measures stateless `.jtrust.json` SHA-256 + IEEE-754 FP64 neural weight replay verification
   latency across N=200 runs.
5. Writes raw machine-readable JSON evidence to `benchmarks/reproducible_benchmark_evidence.json`.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.memoryos.frank import DEFAULT_FRANK_WEIGHTS_PATH, TRAINING_CURRICULUM, FrankModel
from src.memoryos.trust_receipts import TrustReceiptStore, verify_trust_receipt

# 13 held-out prompts (not present in TRAINING_CURRICULUM) so combined benchmark = 36 + 13 = 49 prompts.
HELD_OUT_PROMPTS: List[Tuple[str, str]] = [
    ("Write a python unit test for the JSONL parser function", "fast_code"),
    ("Fix the typescript bug in our React diff component", "fast_code"),
    ("Refactor this SQL query and add a pytest test case", "fast_code"),
    ("Perform a security threat model and distributed architecture audit", "architecture"),
    ("Compare monolith vs microservices database lock contention", "architecture"),
    ("Synthesize this 40-page RFC specification and system design doc", "large_design"),
    ("Inspect the attached UI screenshot and long PRD document", "large_design"),
    ("Summarize this short note and generate 3 concise tags", "cheap_bg"),
    ("Clean up markdown bullet formatting and capitalization", "cheap_bg"),
    ("Free up locked GPU VRAM on my RTX 3070 before launching a game", "vram_reclaim"),
    ("Unload idle Ollama models and reclaim host RAM memory now", "vram_reclaim"),
    ("Pin this project rule into the persistent workspace memory vault", "memory_pin"),
    ("Remember my 8GB GPU constraint forever across sessions", "memory_pin"),
]


def _detect_cpu_name() -> str:
    try:
        if Path("/proc/cpuinfo").is_file():
            for line in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="ignore").splitlines():
                if "model name" in line:
                    return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return platform.processor() or platform.machine()


def _detect_git_sha() -> str:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=5,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except Exception:
        pass
    return "unknown"


def _percentile(sorted_vals: List[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    idx = min(len(sorted_vals) - 1, max(0, int(round((pct / 100.0) * (len(sorted_vals) - 1)))))
    return sorted_vals[idx]


def run_reproducible_benchmarks(*, iterations: int = 1000) -> Dict[str, Any]:
    assert len(TRAINING_CURRICULUM) + len(HELD_OUT_PROMPTS) == 49, "Expected 36 + 13 = 49 prompts"

    # 1. Cold Load + Warm Routing Latency Distribution
    t_load0 = time.perf_counter()
    model = FrankModel.load(DEFAULT_FRANK_WEIGHTS_PATH)
    cold_load_ms = round((time.perf_counter() - t_load0) * 1000.0, 3)

    all_49_prompts = [p for p, _ in TRAINING_CURRICULUM] + [p for p, _ in HELD_OUT_PROMPTS]
    latencies_us: List[float] = []
    for i in range(max(49, int(iterations))):
        phrase = all_49_prompts[i % len(all_49_prompts)]
        t0 = time.perf_counter()
        model.predict(phrase)
        latencies_us.append((time.perf_counter() - t0) * 1_000_000.0)

    sorted_us = sorted(latencies_us)
    mean_us = statistics.mean(sorted_us)
    p50_us = statistics.median(sorted_us)
    p95_us = _percentile(sorted_us, 95.0)
    p99_us = _percentile(sorted_us, 99.0)

    # 2. 49-Prompt Accuracy Split (In-Curriculum 36 vs Held-Out 13)
    in_curr_correct = 0
    for phrase, expected in TRAINING_CURRICULUM:
        if model.predict(phrase)["intent"] == expected:
            in_curr_correct += 1

    held_out_correct = 0
    held_out_details: List[Dict[str, Any]] = []
    for phrase, expected in HELD_OUT_PROMPTS:
        pred = model.predict(phrase)
        ok = pred["intent"] == expected
        if ok:
            held_out_correct += 1
        held_out_details.append(
            {
                "prompt": phrase,
                "expected": expected,
                "predicted": pred["intent"],
                "confidence": pred["confidence"],
                "matched": ok,
            }
        )

    total_49_correct = in_curr_correct + held_out_correct

    # 3. Continual Learning Retention (EWC + A-GEM vs Naive SGD)
    from verify import _run_live_frank_demo

    ewc_demo = _run_live_frank_demo()
    param_count = (
        model.in_dim * model.hidden_dim
        + model.hidden_dim
        + model.hidden_dim * model.out_dim
        + model.out_dim
    )

    # 4. Stateless Trust Receipt Verification Latency (N=200)
    with tempfile.TemporaryDirectory() as td:
        store = TrustReceiptStore(Path(td) / "bench_receipts.sqlite")
        sample_rec = store.issue_receipt(
            subject_kind="benchmark_probe",
            title="Reproducible receipt verification probe",
            prompt_for_router="Write a fast python function to parse JSONL files",
            selected_model="Frank-v1",
            selected_provider="Built-In CPU",
            why_selected="Deterministic benchmark probe",
            compute_cost_usd=0.0,
            local_vram_mb=0.0,
            latency_ms=round(mean_us / 1000.0, 3),
            test_command=["python", "-B", "-m", "unittest"],
            test_executed=True,
            test_passed=True,
            test_exit_code=0,
            test_duration_ms=12.4,
            test_output="Ran 1 test in 0.001s\n\nOK",
            review_verdict="PASS",
            review_confidence=95,
            review_notes="VERDICT: PASS\nCONFIDENCE: 95%",
            frank_model=model,
        )
        verify_times_ms: List[float] = []
        all_valid = True
        for _ in range(200):
            t_v0 = time.perf_counter()
            rep = verify_trust_receipt(sample_rec)
            verify_times_ms.append((time.perf_counter() - t_v0) * 1000.0)
            if not rep["valid"]:
                all_valid = False
        sorted_vms = sorted(verify_times_ms)

    return {
        "schema": "jupiter.benchmark.reproducible_evidence.v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit_sha": _detect_git_sha(),
        "environment": {
            "os": platform.platform(),
            "python_version": platform.python_version(),
            "cpu_model": _detect_cpu_name(),
            "logical_cpus": os.cpu_count() or 1,
        },
        "frank_v1_routing_latency": {
            "model_architecture": f"{model.in_dim}->{model.hidden_dim}->{model.out_dim}",
            "parameter_count": param_count,
            "iterations": len(sorted_us),
            "cold_load_ms": cold_load_ms,
            "mean_us": round(mean_us, 2),
            "mean_ms": round(mean_us / 1000.0, 3),
            "p50_us": round(p50_us, 2),
            "p50_ms": round(p50_us / 1000.0, 3),
            "p95_us": round(p95_us, 2),
            "p95_ms": round(p95_us / 1000.0, 3),
            "p99_us": round(p99_us, 2),
            "p99_ms": round(p99_us / 1000.0, 3),
            "min_us": round(sorted_us[0], 2),
            "max_us": round(sorted_us[-1], 2),
            "compute_vram_mb": 0.0,
        },
        "intent_routing_49_benchmark": {
            "total_prompts": 49,
            "total_correct": total_49_correct,
            "total_accuracy": round(total_49_correct / 49.0, 4),
            "in_curriculum_36": {
                "count": len(TRAINING_CURRICULUM),
                "correct": in_curr_correct,
                "accuracy": round(in_curr_correct / len(TRAINING_CURRICULUM), 4),
                "note": "Evaluated on the 36 training curriculum phrases shipped in TRAINING_CURRICULUM.",
            },
            "held_out_13": {
                "count": len(HELD_OUT_PROMPTS),
                "correct": held_out_correct,
                "accuracy": round(held_out_correct / len(HELD_OUT_PROMPTS), 4),
                "note": "Evaluated on 13 out-of-sample phrasing variations not in TRAINING_CURRICULUM.",
                "cases": held_out_details,
            },
            "continual_learning_ewc_agem": {
                "curriculum_retention_after_ewc_agem": ewc_demo["curriculum_after_ewc_agem"],
                "curriculum_retention_after_naive_sgd": ewc_demo["curriculum_after_naive_sgd"],
                "agem_gradient_projections": ewc_demo["agem_projections"],
            },
        },
        "trust_receipt_verification_benchmark": {
            "iterations": len(sorted_vms),
            "all_valid": all_valid,
            "mean_ms": round(statistics.mean(sorted_vms), 3),
            "p50_ms": round(statistics.median(sorted_vms), 3),
            "p95_ms": round(_percentile(sorted_vms, 95.0), 3),
            "p99_ms": round(_percentile(sorted_vms, 99.0), 3),
        },
    }


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run reproducible MemoryOS / Frank-v1 benchmarks")
    parser.add_argument("--iterations", type=int, default=1000, help="Number of routing latency iterations")
    parser.add_argument(
        "--out",
        type=str,
        default=str(REPO_ROOT / "benchmarks" / "reproducible_benchmark_evidence.json"),
        help="Output JSON file path",
    )
    parser.add_argument("--json", action="store_true", help="Print full JSON report to stdout")
    args = parser.parse_args(argv)

    report = run_reproducible_benchmarks(iterations=args.iterations)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        lat = report["frank_v1_routing_latency"]
        acc = report["intent_routing_49_benchmark"]
        ver = report["trust_receipt_verification_benchmark"]
        print("=" * 72)
        print("MemoryOS // Reproducible Benchmark Evidence")
        print("=" * 72)
        print(f"CPU / Runtime : {report['environment']['cpu_model']} (Python {report['environment']['python_version']})")
        print(f"Git Commit    : {report['git_commit_sha']}")
        print(
            f"Frank-v1 Route: mean={lat['mean_ms']} ms ({lat['mean_us']} us) | "
            f"p50={lat['p50_ms']} ms | p95={lat['p95_ms']} ms | p99={lat['p99_ms']} ms (N={lat['iterations']})"
        )
        print(
            f"49-Prompt Eval: {acc['total_correct']}/49 ({round(acc['total_accuracy']*100, 1)}%) "
            f"[In-Curriculum: {acc['in_curriculum_36']['correct']}/36 | Held-Out: {acc['held_out_13']['correct']}/13]"
        )
        print(
            f"EWC Retention : {round(acc['continual_learning_ewc_agem']['curriculum_retention_after_ewc_agem']*100, 2)}% "
            f"(vs Naive SGD {round(acc['continual_learning_ewc_agem']['curriculum_retention_after_naive_sgd']*100, 2)}%)"
        )
        print(
            f"Receipt Verify: mean={ver['mean_ms']} ms | p95={ver['p95_ms']} ms (N={ver['iterations']}, all_valid={ver['all_valid']})"
        )
        print(f"Raw Evidence  : {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
