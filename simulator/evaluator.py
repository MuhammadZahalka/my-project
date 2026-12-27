from math import isfinite
from time import perf_counter
from coverage import Coverage
import json
import sys
from pathlib import Path

from simulator.shipping import shipping_cost
from simulator.mutants import mutant_1, mutant_2, mutant_3


def run_function(function, weight):
    try:
        return function(weight)
    except ValueError:
        return "ValueError"

def measure_coverage(test_cases):
    if not test_cases:
        return {
            "statement_coverage": 0.0,
            "branch_coverage": 0.0,
        }

    source = str(Path(__file__).with_name("shipping.py").resolve())

    cov = Coverage(
        branch=True,
        data_file=None,
        include=[source],
    )

    with cov.collect():
        for test in test_cases:
            run_function(shipping_cost, test["weight"])

    _, statements, _, missing, _ = cov.analysis2(source)

    # Measure the function body, excluding its definition line.
    statements = set(statements)
    statements.discard(shipping_cost.__code__.co_firstlineno)

    executed = statements - set(missing)

    statement_coverage = 100 * len(executed) / len(statements)

    branches = cov.branch_stats(source)
    total_branches = sum(total for total, taken in branches.values())
    covered_branches = sum(taken for total, taken in branches.values())

    branch_coverage = 100 * covered_branches / total_branches

    return {
        "statement_coverage": round(statement_coverage, 2),
        "branch_coverage": round(branch_coverage, 2),
    }

def validate_test_cases(test_cases):
    if not isinstance(test_cases, list):
        raise ValueError("Test cases must be a list")

    for index, test in enumerate(test_cases):
        if not isinstance(test, dict):
            raise ValueError(f"Test {index}: must be an object")

        if "weight" not in test or "expected" not in test:
            raise ValueError(f"Test {index}: missing required fields")

        weight = test["weight"]
        expected = test["expected"]

        if type(weight) not in (int, float):
            raise ValueError(f"Test {index}: weight must be numeric")

        if isinstance(weight, float) and not isfinite(weight):
            raise ValueError(f"Test {index}: weight must be finite")

        if type(expected) is not int and expected != "ValueError":
            raise ValueError(f"Test {index}: invalid expected output")

def evaluate(test_cases):
    validate_test_cases(test_cases)

    valid_tests = []
    invalid_tests = []

    for test in test_cases:
        actual = run_function(shipping_cost, test["weight"])

        if actual == test["expected"]:
            valid_tests.append(test)
        else:
            invalid_tests.append(test)

    mutants = {
        "mutant_1": mutant_1,
        "mutant_2": mutant_2,
        "mutant_3": mutant_3,
    }

    detected = []

    for name, function in mutants.items():
        for test in valid_tests:
            actual = run_function(function, test["weight"])

            if actual != test["expected"]:
                detected.append(name)
                break

    return {
        "total_tests": len(test_cases),
        "valid_tests": len(valid_tests),
        "invalid_tests": len(invalid_tests),
        "total_bugs": len(mutants),
        "detected_bugs": len(detected),
        "detected_mutants": detected,
        "mutation_score": 100 * len(detected) / len(mutants),
        **measure_coverage(valid_tests),
    }


if __name__ == "__main__":
    test_cases = json.loads(Path(sys.argv[1]).read_text())

    start = perf_counter()
    result = evaluate(test_cases)
    end = perf_counter()

    result["evaluation_time_ms"] = round(
        (end - start) * 1000, 3
    )

    print(json.dumps(result, indent=2))