import json
from pathlib import Path
from statistics import mean
from time import sleep

from experiments.compare import run_comparison
from agent.testing_agent import MODEL


path = Path("experiments/final_results.json")
data = json.loads(path.read_text())

if data["model"] != MODEL:
    raise ValueError("Model differs from original experiment")

metrics = [
    "mutation_score",
    "statement_coverage",
    "branch_coverage",
    "execution_time_seconds",
]


def update_summary():
    for target in ("shipping", "parking", "triangle"):
        runs = [
            run for run in data["runs"]
            if run["target"] == target
        ]

        complete = [
            run["results"] for run in runs
            if run["results"]["ai_agent"].get(
                "completed_rounds"
            ) == 3
        ]

        summary = {
            "complete_runs": len(complete),
            "incomplete_runs": len(runs) - len(complete),
        }

        if complete:
            for method in ("random", "boundary", "ai_agent"):
                summary[method] = {
                    metric: round(mean(
                        result[method][metric]
                        for result in complete
                    ), 4)
                    for metric in metrics
                }

        data["summary"][target] = summary


pending = [
    run for run in data["runs"]
    if run["results"]["ai_agent"].get("completed_rounds") != 3
]

print(f"Incomplete experiments: {len(pending)}")

for index, run in enumerate(pending):
    if index > 0:
        print("Waiting 25 seconds for API quota...")
        sleep(25)

    print(f"\n===== Retrying {run['target']} - Run {run['run']} =====")

    results = run_comparison(
        target=run["target"],
        seed_start=run["seed_start"],
    )

    run.setdefault("previous_attempts", []).append(
        run["results"]
    )

    run["results"] = results

    update_summary()
    path.write_text(json.dumps(data, indent=2))

print("\n===== FINAL AVERAGE RESULTS =====")
print(json.dumps(data["summary"], indent=2))