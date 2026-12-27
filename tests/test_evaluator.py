import pytest
from simulator.evaluator import evaluate


def test_all_bugs_detected():
    cases = [
        {"weight": 1, "expected": 10},
        {"weight": 5, "expected": 20},
        {"weight": 0, "expected": "ValueError"},
    ]
    result = evaluate(cases)

    assert result["detected_bugs"] == 3
    assert result["mutation_score"] == 100
    assert result["statement_coverage"] == 66.67
    assert result["branch_coverage"] == 62.5


def test_no_bugs_detected():
    result = evaluate([{"weight": 3, "expected": 20}])
    assert result["detected_bugs"] == 0


def test_one_bug_detected():
    result = evaluate([{"weight": 1, "expected": 10}])
    assert result["detected_mutants"] == ["mutant_1"]


def test_invalid_expected_output():
    result = evaluate([{"weight": 1, "expected": 20}])
    assert result["invalid_tests"] == 1
    assert result["detected_bugs"] == 0


def test_reproducibility():
    cases = [{"weight": 5, "expected": 20}]
    assert evaluate(cases) == evaluate(cases)


def test_full_coverage():
    cases = [
        {"weight": 0, "expected": "ValueError"},
        {"weight": 1, "expected": 10},
        {"weight": 5, "expected": 20},
        {"weight": 10, "expected": 35},
        {"weight": 11, "expected": 50},
    ]
    result = evaluate(cases)

    assert result["statement_coverage"] == 100
    assert result["branch_coverage"] == 100
    assert result["mutation_score"] == 100


def test_empty_suite():
    result = evaluate([])
    assert result["detected_bugs"] == 0
    assert result["statement_coverage"] == 0
    assert result["branch_coverage"] == 0

@pytest.mark.parametrize("cases", [
    {},
    [1],
    [{"weight": 1}],
    [{"weight": True, "expected": 10}],
    [{"weight": "1", "expected": 10}],
    [{"weight": float("nan"), "expected": 10}],
    [{"weight": 1, "expected": True}],
    [{"weight": 1, "expected": "10"}],
])
def test_malformed_inputs(cases):
    with pytest.raises(ValueError):
        evaluate(cases)