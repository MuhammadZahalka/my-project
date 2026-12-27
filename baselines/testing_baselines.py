
import json
import random

from simulator.targets import TARGETS
from simulator.evaluator import evaluate, run_function


def make_test(target, values):
    function = TARGETS[target]["function"]
    parameters = TARGETS[target]["parameters"]

    return {
        **dict(zip(parameters, values)),
        "expected": run_function(function, *values),
    }


def random_tests(test_count=3, seed=42, target="shipping"):
    rng = random.Random(seed)
    tests = []

    for _ in range(test_count):
        if target == "shipping":
            values = [rng.uniform(-5, 15)]

        elif target == "parking":
            values = [rng.uniform(-2, 26)]

        elif target == "triangle":
            values = [rng.randint(-1, 10) for _ in range(3)]

        else:
            raise ValueError("Unknown target")

        tests.append(make_test(target, values))

    return tests


def boundary_tests(test_count=3, target="shipping"):
    if target == "shipping":
        boundaries = [0, 1, 5, 10]

    elif target == "parking":
        boundaries = [0, 24, 6, 1, 2, 3, 4, 5]

    elif target == "triangle":
        candidates = [
            [0, 3, 3],
            [1, 2, 3],
            [3, 3, 3],
            [3, 3, 4],
            [4, 3, 3],
            [3, 4, 3],
            [3, 4, 5],
            [-1, 3, 3],
            [3, 0, 3],
            [3, 3, 0],
            [3, 1, 2],
            [1, 3, 2],
            [1, 2, 2.99],
            [1, 2, 3.01],
            [1, 1, 1],
            [1, 1, 2],
            [2, 1, 1],
            [1, 2, 1],
            [10, 10, 10],
            [0.01, 0.01, 0.01],
        ]

    else:
        raise ValueError("Unknown target")

    if target in ("shipping", "parking"):
        candidates = [[value] for value in boundaries]

        candidates += [
            [value + offset]
            for value in boundaries
            for offset in (-0.01, 0.01, -0.1, 0.1)
        ]

    if not 1 <= test_count <= len(candidates):
        raise ValueError("Unsupported test count")

    return [
        make_test(target, values)
        for values in candidates[:test_count]
    ]


if __name__ == "__main__":
    for target in TARGETS:
        print(f"\n===== {target.upper()} =====")

        methods = {
            "Random": random_tests(3, target=target),
            "Boundary": boundary_tests(3, target=target),
        }

        for name, tests in methods.items():
            print(f"\n--- {name} ---")
            print(json.dumps(tests, indent=2))
            print(json.dumps(evaluate(tests, target), indent=2))
