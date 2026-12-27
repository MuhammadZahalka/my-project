import json
from pathlib import Path
from statistics import mean

from experiments.compare import run_comparison
from simulator.targets import TARGETS
from agent.testing_agent import MODEL


def run_experiments(repetitions=5):
    runs = []
    summary = {}

    output = Path("experiments/final_results.json")

    metrics = [
        "mutation_score",
        "statement_coverage",
        "branch_coverage",
        "execution_time_seconds",
    ]

    for target in TARGETS:
        target_runs = []

        for run in range(repetitions):
            print(f"\n===== {target.upper()} - Run {run + 1} =====")

            seed_start = 42 + run * 3

            results = run_comparison(
                target=target,
                seed_start=seed_start,
            )

            runs.append({
                "target": target,
                "run": run + 1,
                "seed_start": seed_start,
                "results": results,
            })

            target_runs.append(results)

            output.write_text(json.dumps({
                "model": MODEL,
                "test_budget": 3,
                "ai_iteration_budget": 3,
                "runs": runs,
                "summary": summary,
            }, indent=2))

        complete = [
            result for result in target_runs
            if result["ai_agent"].get("completed_rounds") == 3
        ]

        summary[target] = {
            "complete_runs": len(complete),
            "incomplete_runs": repetitions - len(complete),
        }

        if complete:
            for method in ("random", "boundary", "ai_agent"):
                summary[target][method] = {
                    metric: round(mean(
                        result[method][metric]
                        for result in complete
                    ), 4)
                    for metric in metrics
                }

    output.write_text(json.dumps({
        "model": MODEL,
        "test_budget": 3,
        "ai_iteration_budget": 3,
        "runs": runs,
        "summary": summary,
    }, indent=2))

    print("\n===== FINAL AVERAGE RESULTS =====")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    run_experiments()