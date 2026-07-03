"""Unit tests for scripts/metrics_calculator.py."""

import pytest

from metrics_calculator import MetricsCalculator


SIMPLE_SOURCE = """
def add(a, b):
    return a + b
"""

BRANCHY_SOURCE = """
def classify(x):
    if x < 0:
        return 'negative'
    for i in range(x):
        while i > 2:
            break
    return 'ok'
"""

GOOD_TEST_CODE = """
import pytest

def test_should_return_total_when_items_added():
    assert add(1, 2) == 3

def test_should_raise_when_input_invalid():
    with pytest.raises(ValueError):
        add(None, 2)
    assert True
"""


@pytest.fixture
def calc():
    return MetricsCalculator()


class TestComplexity:
    def test_simple_code_has_base_complexity(self, calc):
        assert calc._cyclomatic_complexity(SIMPLE_SOURCE) == 1

    def test_branches_increase_complexity(self, calc):
        # if + for + while = 3 decision points + 1 base
        assert calc._cyclomatic_complexity(BRANCHY_SOURCE) == 4

    def test_logical_operators_count_as_decision_points(self, calc):
        code = "if (a && b || c) { }"
        assert calc._cyclomatic_complexity(code) == 4  # if + && + || + 1

    def test_calculate_complexity_returns_all_fields(self, calc):
        result = calc.calculate_complexity(BRANCHY_SOURCE)

        assert set(result) == {
            "cyclomatic_complexity",
            "cognitive_complexity",
            "testability_score",
            "assessment",
        }
        assert 0.0 <= result["testability_score"] <= 100.0

    @pytest.mark.parametrize(
        "cyclomatic,cognitive,expected_phrase",
        [
            (3, 5, "Low complexity"),
            (8, 15, "Medium complexity"),
            (13, 25, "High complexity"),
            (20, 40, "Very high complexity"),
        ],
    )
    def test_assessment_bands(self, calc, cyclomatic, cognitive, expected_phrase):
        assert expected_phrase in calc._complexity_assessment(cyclomatic, cognitive)


class TestTestQuality:
    def test_counts_assertions_across_frameworks(self, calc):
        code = """
assertEquals(1, 1);
expect(x).toBe(1);
assert x == 1
value.should.equal(1);
"""
        assert calc._count_assertions(code) >= 4

    def test_quality_metrics_structure(self, calc):
        quality = calc.calculate_test_quality(GOOD_TEST_CODE)

        assert quality["total_tests"] >= 2
        assert quality["total_assertions"] >= 2
        assert 0.0 <= quality["quality_score"] <= 100.0
        assert isinstance(quality["test_smells"], list)

    def test_missing_assertions_smell(self, calc):
        smells = calc._detect_test_smells("def test_nothing():\n    pass\n")

        assert any(s["smell"] == "missing_assertions" for s in smells)

    def test_sleepy_test_smell(self, calc):
        smells = calc._detect_test_smells(
            "def test_x():\n    time.sleep(5)\n    assert True\n"
        )

        assert any(s["smell"] == "sleepy_test" for s in smells)

    def test_conditional_logic_smell(self, calc):
        smells = calc._detect_test_smells(
            "it('x', () => { if (flag) { expect(1).toBe(1); } });"
        )

        assert any(s["smell"] == "conditional_test_logic" for s in smells)

    def test_clean_test_code_has_no_high_severity_smells(self, calc):
        smells = calc._detect_test_smells(GOOD_TEST_CODE)

        assert all(s["severity"] != "high" for s in smells)


class TestExecutionMetrics:
    def test_empty_execution_data_returns_empty(self, calc):
        assert calc.analyze_execution_metrics({}) == {}

    def test_slow_and_flaky_tests_identified(self, calc):
        data = {
            "tests": [
                {"name": "fast", "duration": 10, "status": "passed"},
                {"name": "slow", "duration": 500, "status": "passed"},
                {
                    "name": "flaky",
                    "duration": 20,
                    "status": "failed",
                    "failure_rate": 0.3,
                },
            ]
        }
        result = calc.analyze_execution_metrics(data)

        assert result["total_tests"] == 3
        assert result["slow_tests"] == 1
        assert result["flaky_tests"] == 1
        assert result["pass_rate"] == 66.67

    def test_pass_rate_of_empty_list_is_zero(self, calc):
        assert calc._calculate_pass_rate([]) == 0.0


class TestSummary:
    def test_summary_before_calculation(self, calc):
        assert calc.generate_metrics_summary() == "No metrics calculated yet."

    def test_summary_after_calculation_mentions_sections(self, calc):
        calc.calculate_all_metrics(BRANCHY_SOURCE, GOOD_TEST_CODE)
        summary = calc.generate_metrics_summary()

        assert "Code Complexity" in summary
        assert "Test Quality" in summary
