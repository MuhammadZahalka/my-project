
import json
import sys

from math import isfinite
from time import perf_counter
from pathlib import Path
from coverage import Coverage

from simulator.targets import TARGETS


def run_function(function, *args):
    try:
        return function(*args)
    except ValueError:
        return "ValueError"


def measure_coverage(test_cases, target="shipping"):
    if not test_cases:
        return {
            "statement_coverage": 0.0,
            "branch_coverage": 0.0,
        }

    function = TARGETS[target]["function"]
    parameters = TARGETS[target]["parameters"]

    source = str(Path(function.__code__.co_filename).resolve())

    cov = Coverage(
        branch=True,
        data_file=None,
        include=[source],
    )

    with cov.collect():
        for test in test_cases:
            args = [test[name] for name in parameters]
            run_function(function, *args)

    _, statements, _, missing, _ = cov.analysis2(source)

    statements = {
    line for line in statements
    if line > function.__code__.co_firstlineno
    }
    executed = statements - set(missing)

    statement_coverage = 100 * len(executed) / len(statements)

    branches = cov.branch_stats(source)
    total_branches = sum(total for total, taken in branches.values())
    covered_branches = sum(taken for total, taken in branches.values())

    branch_coverage = (
        100 * covered_branches / total_branches
        if total_branches else 100.0
    )

    return {
        "statement_coverage": round(statement_coverage, 2),
        "branch_coverage": round(branch_coverage, 2),
    }


def validate_test_cases(test_cases, target="shipping"):
    if target not in TARGETS:
        raise ValueError(f"Unknown target: {target}")

    if not isinstance(test_cases, list):
        raise ValueError("Test cases must be a list")

    parameters = TARGETS[target]["parameters"]

    for index, test in enumerate(test_cases):
        if not isinstance(test, dict):
            raise ValueError(f"Test {index}: must be an object")

        for name in parameters:
            if name not in test:
                raise ValueError(f"Test {index}: missing required fields")

            value = test[name]

            if type(value) not in (int, float):
                raise ValueError(f"Test {index}: {name} must be numeric")

            if isinstance(value, float) and not isfinite(value):
                raise ValueError(f"Test {index}: {name} must be finite")

        if "expected" not in test:
            raise ValueError(f"Test {index}: missing required fields")

        expected = test["expected"]

        if target == "triangle":
            if expected not in (
                "equilateral",
                "isosceles",
                "scalene",
                "ValueError",
            ):
                raise ValueError(f"Test {index}: invalid expected output")

        elif type(expected) is not int and expected != "ValueError":
            raise ValueError(f"Test {index}: invalid expected output")


def evaluate(test_cases, target="shipping"):
    validate_test_cases(test_cases, target)

    function = TARGETS[target]["function"]
    parameters = TARGETS[target]["parameters"]
    mutants = TARGETS[target]["mutants"]

    valid_tests = []
    invalid_tests = []

    for test in test_cases:
        args = [test[name] for name in parameters]
        actual = run_function(function, *args)

        if actual == test["expected"]:
            valid_tests.append(test)
        else:
            invalid_tests.append(test)

    detected = []

    for index, mutant in enumerate(mutants, start=1):
        for test in valid_tests:
            args = [test[name] for name in parameters]
            actual = run_function(mutant, *args)

            if actual != test["expected"]:
                detected.append(f"mutant_{index}")
                break

    return {
        "total_tests": len(test_cases),
        "valid_tests": len(valid_tests),
        "invalid_tests": len(invalid_tests),
        "total_bugs": len(mutants),
        "detected_bugs": len(detected),
        "detected_mutants": detected,
        "mutation_score": 100 * len(detected) / len(mutants),
        **measure_coverage(valid_tests, target),
    }


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())

    if isinstance(data, dict):
        target = data["target"]
        test_cases = data["tests"]
    else:
        target = "shipping"
        test_cases = data

    start = perf_counter()
    result = evaluate(test_cases, target)

    result["evaluation_time_ms"] = round(
        (perf_counter() - start) * 1000, 3
    )

    print(json.dumps(result, indent=2))
