from agent import testing_agent
from baselines.testing_baselines import random_tests, boundary_tests
from simulator.evaluator import evaluate


def test_random_reproducibility():
    assert random_tests(3, seed=42) == random_tests(3, seed=42)


def test_boundary_detection():
    results = evaluate(boundary_tests(3))
    assert results["mutation_score"] == 100.0
    assert results["invalid_tests"] == 0


def test_agent_preserves_best_solution(monkeypatch):
    suites = iter([
        boundary_tests(3),
        random_tests(3),
    ])

    monkeypatch.setattr(
        testing_agent,
        "generate_tests",
        lambda **kwargs: next(suites),
    )

    tests, results = testing_agent.run_agent(
        test_count=3,
        iterations=2,
    )

    assert results["mutation_score"] == 100.0
    assert len(tests) == 3


def test_agent_handles_api_failure(monkeypatch):
    calls = 0

    def mock_generate(**kwargs):
        nonlocal calls
        calls += 1

        if calls > 1:
            raise RuntimeError("Simulated API failure")

        return boundary_tests(3)

    monkeypatch.setattr(
        testing_agent,
        "generate_tests",
        mock_generate,
    )

    tests, results = testing_agent.run_agent(
        test_count=3,
        iterations=3,
    )

    assert results["mutation_score"] == 100.0
    assert len(tests) == 3