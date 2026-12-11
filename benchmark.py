
import json
import time
import statistics
from pathlib import Path

from simulation_impact import simulate_change


RUNS = 30

durations = []
successful_runs = 0

proposal = {
    "supplier_id": "SUP-002",
    "product_id": "BX-200",
    "old_pack_size": 10,
    "new_pack_size": 8,
    "effective_date": "2026-12-19"
}


# Warm-up execution

simulate_change(**proposal)


# Performance benchmark

for i in range(RUNS):

    start = time.perf_counter()

    result = simulate_change(**proposal)

    elapsed = (
        time.perf_counter() - start
    ) * 1000

    durations.append(elapsed)

    correct = (
        result["total_shortage"] == 100
        and result["baseline_shortage"] == 50
        and result["total_additional_cases"] == 13
        and result["total_excess_units"] == 4
        and result["affected_orders"] == 2
    )

    if correct:
        successful_runs += 1

    print(
        f"Run {i + 1}: "
        f"{elapsed:.2f} ms | "
        f"Correct: {correct}"
    )


report = {
    "benchmark": "Predictive impact simulation",
    "dataset": "Synthetic supply chain dataset",
    "total_runs": RUNS,
    "correct_runs": successful_runs,
    "result_consistency_percent": (
        successful_runs / RUNS * 100
    ),
    "mean_latency_ms": round(
        statistics.mean(durations), 2
    ),
    "median_latency_ms": round(
        statistics.median(durations), 2
    ),
    "p95_latency_ms": round(
        statistics.quantiles(
            durations,
            n=100,
            method="inclusive"
        )[94], 2
    ),
    "minimum_latency_ms": round(
        min(durations), 2
    ),
    "maximum_latency_ms": round(
        max(durations), 2
    ),
    "raw_latencies_ms": [
        round(value, 2)
        for value in durations
    ]
}


Path("evidence").mkdir(exist_ok=True)

Path(
    "evidence/benchmark_results.json"
).write_text(
    json.dumps(report, indent=2)
)

print("\n===== BENCHMARK RESULTS =====")

print(json.dumps(report, indent=2))
