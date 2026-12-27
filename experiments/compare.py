import json
from time import perf_counter

from agent.testing_agent import run_agent
from baselines.testing_baselines import random_tests, boundary_tests
from simulator.evaluator import evaluate


def score(results):
    return (
        -results["invalid_tests"],
        results["mutation_score"],
        results["branch_coverage"],
        results["statement_coverage"],
    )


def run_comparison(seed_start=42, target="shipping"):
    results = {}

    start = perf_counter()

    random_results = [
        evaluate(random_tests(3, seed=seed, target=target), target)
        for seed in range(seed_start, seed_start + 3)
    ]

    results["random"] = {
        **max(random_results, key=score),
        "completed_rounds": 3,
        "execution_time_seconds": perf_counter() - start,
    }

    start = perf_counter()

    results["boundary"] = {
        **evaluate(boundary_tests(3, target=target), target),
        "completed_rounds": 1,
        "execution_time_seconds": perf_counter() - start,
    }

    start = perf_counter()
    stats = {}

    try:
        _, ai_results = run_agent(
            target=target,
            test_count=3,
            iterations=3,
            stats=stats,
        )

        results["ai_agent"] = {
            **ai_results,
            **stats,
            "execution_time_seconds": perf_counter() - start,
        }

    except Exception as error:
        results["ai_agent"] = {
            **stats,
            "error": str(error),
            "execution_time_seconds": perf_counter() - start,
        }

    return results


if __name__ == "__main__":
    print(json.dumps(run_comparison(), indent=2))