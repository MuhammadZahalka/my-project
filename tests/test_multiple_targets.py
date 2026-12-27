import pytest

from agent import testing_agent
from simulator.evaluator import evaluate
from baselines.testing_baselines import random_tests, boundary_tests


@pytest.mark.parametrize("target, tests", [
    ("shipping", [
        {"weight": 0, "expected": "ValueError"},
        {"weight": 1, "expected": 10},
        {"weight": 5, "expected": 20},
    ]),
    ("parking", [
        {"hours": 1.1, "expected": 10},
        {"hours": 10, "expected": 30},
        {"hours": 24, "expected": 30},
    ]),
    ("triangle", [
        {"a": 1, "b": 2, "c": 3, "expected": "ValueError"},
        {"a": 3, "b": 3, "c": 3, "expected": "equilateral"},
        {"a": 5, "b": 4, "c": 5, "expected": "isosceles"},
    ]),
])
def test_mutation_detection(target, tests):
    results = evaluate(tests, target)

    assert results["mutation_score"] == 100
    assert results["invalid_tests"] == 0


@pytest.mark.parametrize("target", [
    "shipping", "parking", "triangle"
])
def test_baselines(target):
    for tests in [
        random_tests(3, target=target),
        boundary_tests(3, target=target),
    ]:
        results = evaluate(tests, target)

        assert results["total_tests"] == 3
        assert results["invalid_tests"] == 0


@pytest.mark.parametrize("target", [
    "shipping", "parking", "triangle"
])
def test_agent_target(monkeypatch, target):
    def mock_generate(test_count, feedback, target):
        return boundary_tests(test_count, target=target)

    monkeypatch.setattr(
        testing_agent,
        "generate_tests",
        mock_generate,
    )

    stats = {}

    tests, results = testing_agent.run_agent(
        target=target,
        test_count=3,
        iterations=2,
        stats=stats,
    )

    assert len(tests) == 3
    assert results["invalid_tests"] == 0
    assert stats["completed_rounds"] == 2
    assert stats["attempted_rounds"] == 2


@pytest.mark.parametrize("test_count, iterations", [
    (0, 3),
    (21, 3),
    (3, 0),
    (3, 11),
])
def test_agent_limits(test_count, iterations):
    with pytest.raises(ValueError):
        testing_agent.run_agent(
            test_count=test_count,
            iterations=iterations,
        )