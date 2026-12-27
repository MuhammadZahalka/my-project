
import argparse
import inspect
import json
import os

from time import perf_counter
from google import genai
from google.genai import types

from simulator.targets import TARGETS
from simulator.evaluator import evaluate


MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")


def generate_tests(test_count=3, feedback=None, target="shipping"):
    client = genai.Client(
        http_options=types.HttpOptions(
            timeout=30000,
            retry_options=types.HttpRetryOptions(attempts=1)
        )
    )

    function = TARGETS[target]["function"]
    parameters = TARGETS[target]["parameters"]
    source_code = inspect.getsource(function)

    prompt = f"""
You are a software testing agent.

Generate exactly {test_count} test cases for this Python function:

{source_code}

Your goals are:
- Maximize bug detection.
- Maximize branch and statement coverage.
- Consider boundary values and unusual inputs.
- Avoid unnecessary or duplicate tests.

Return a JSON array of test cases.
Each test must contain these numeric input fields:
{", ".join(parameters)}

Each test must also contain an expected output field named expected.
Use "ValueError" when the function should raise that exception.
"""

    if feedback is not None:
        prompt += f"""

Previous test suites and evaluation results:
{json.dumps(feedback, indent=2)}

Improve the best test suite.
Preserve the successful tests where possible.
Try replacing one test at a time.
Prioritize detecting additional bugs.
Pay attention to exact boundary values.
Maintain exactly {test_count} valid test cases.
"""

    properties = {
        name: {"type": "number"}
        for name in parameters
    }

    if target == "triangle":
        properties["expected"] = {
            "type": "string",
            "enum": [
                "equilateral",
                "isosceles",
                "scalene",
                "ValueError"
            ]
        }
    else:
        properties["expected"] = {
            "anyOf": [
                {"type": "integer"},
                {"type": "string", "enum": ["ValueError"]}
            ]
        }

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_json_schema={
                "type": "array",
                "minItems": test_count,
                "maxItems": test_count,
                "items": {
                    "type": "object",
                    "properties": properties,
                    "required": parameters + ["expected"]
                }
            }
        )
    )

    tests = json.loads(response.text)

    if not isinstance(tests, list) or len(tests) != test_count:
        raise ValueError("Unexpected number or format of tests")

    return tests


def run_agent(test_count=3, iterations=3, stats=None, target="shipping"):
    if target not in TARGETS:
        raise ValueError("Unknown target")

    if not 1 <= test_count <= 20:
        raise ValueError("Test count must be between 1 and 20")

    if not 1 <= iterations <= 10:
        raise ValueError("Iterations must be between 1 and 10")

    if stats is None:
        stats = {}

    stats["completed_rounds"] = 0
    stats["attempted_rounds"] = 0

    feedback = None
    best_tests = None
    best_results = None
    best_score = None

    for iteration in range(1, iterations + 1):
        print(f"\n--- Iteration {iteration} ---")
        stats["attempted_rounds"] += 1

        try:
            tests = generate_tests(
                test_count=test_count,
                feedback=feedback,
                target=target,
            )

            start = perf_counter()
            results = evaluate(tests, target)
            results["evaluation_time_ms"] = round(
                (perf_counter() - start) * 1000, 3
            )

        except Exception as error:
            print(f"Iteration failed: {error}")

            if best_tests is None:
                raise

            break

        stats["completed_rounds"] += 1

        print("Generated tests:")
        print(json.dumps(tests, indent=2))

        print("Evaluation results:")
        print(json.dumps(results, indent=2))

        score = (
            -results["invalid_tests"],
            results["mutation_score"],
            results["branch_coverage"],
            results["statement_coverage"],
        )

        if best_score is None or score > best_score:
            best_tests = tests
            best_results = results
            best_score = score
            print("New best solution found!")

        feedback = {
            "best_tests": best_tests,
            "best_evaluation": best_results,
            "latest_tests": tests,
            "latest_evaluation": results,
        }

    return best_tests, best_results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--target",
        choices=TARGETS.keys(),
        default="shipping"
    )

    parser.add_argument("--tests", type=int, default=3)
    parser.add_argument("--iterations", type=int, default=3)

    args = parser.parse_args()

    best_tests, best_results = run_agent(
        target=args.target,
        test_count=args.tests,
        iterations=args.iterations,
    )

    print("\n--- Best solution ---")
    print(json.dumps(best_tests, indent=2))
    print(json.dumps(best_results, indent=2))
