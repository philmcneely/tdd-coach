"""Unit tests for scripts/coverage_analyzer.py."""

import pytest

from coverage_analyzer import CoverageAnalyzer, CoverageFormat


VALID_LCOV = """TN:
SF:src/auth/login.py
FNDA:3,login
FNDA:0,logout
DA:1,3
DA:2,3
DA:3,0
DA:4,0
BRDA:2,0,0,3
BRDA:2,0,1,-
end_of_record
"""

COBERTURA_XML = """<?xml version="1.0"?>
<coverage>
  <packages>
    <package name="src">
      <classes>
        <class filename="src/cart.py" name="cart">
          <lines>
            <line number="1" hits="5"/>
            <line number="2" hits="0"/>
            <line number="3" hits="2" branch="true" condition-coverage="50% (1/2)"/>
          </lines>
        </class>
      </classes>
    </package>
  </packages>
</coverage>
"""

ISTANBUL_JSON = """{
  "src/app.ts": {
    "s": {"0": 4, "1": 0},
    "statementMap": {
      "0": {"start": {"line": 1}},
      "1": {"start": {"line": 5}}
    },
    "f": {"0": 4, "1": 0},
    "fnMap": {"0": {"name": "add"}, "1": {"name": "remove"}},
    "b": {"0": [2, 0]}
  }
}"""


@pytest.fixture
def analyzer():
    return CoverageAnalyzer()


class TestParseLcov:
    def test_parses_lines_functions_and_branches(self, analyzer):
        files = analyzer.parse_coverage_report(VALID_LCOV, CoverageFormat.LCOV)

        assert "src/auth/login.py" in files
        data = files["src/auth/login.py"]
        assert data["lines"] == {1: 3, 2: 3, 3: 0, 4: 0}
        assert data["functions"] == {"login": 3, "logout": 0}

    def test_brda_dash_means_zero_hits(self, analyzer):
        files = analyzer.parse_coverage_report(VALID_LCOV, CoverageFormat.LCOV)

        branches = files["src/auth/login.py"]["branches"]
        assert branches["2:0:0"] == 3
        assert branches["2:0:1"] == 0

    def test_empty_report_yields_no_files(self, analyzer):
        assert analyzer.parse_coverage_report("", CoverageFormat.LCOV) == {}

    def test_record_without_end_of_record_is_dropped(self, analyzer):
        content = "SF:src/incomplete.py\nDA:1,1\n"
        assert analyzer.parse_coverage_report(content, CoverageFormat.LCOV) == {}

    def test_unsupported_format_raises(self, analyzer):
        with pytest.raises(ValueError, match="Unsupported format"):
            analyzer.parse_coverage_report(VALID_LCOV, "html")


class TestParseJson:
    def test_parses_istanbul_structure(self, analyzer):
        files = analyzer.parse_coverage_report(ISTANBUL_JSON, CoverageFormat.JSON)

        data = files["src/app.ts"]
        assert data["lines"] == {1: 4, 5: 0}
        assert data["functions"] == {"add": 4, "remove": 0}
        assert data["branches"] == {"0:0": 2, "0:1": 0}

    def test_malformed_json_raises_value_error(self, analyzer):
        with pytest.raises(ValueError, match="Invalid JSON"):
            analyzer.parse_coverage_report("{not json", CoverageFormat.JSON)


class TestParseXml:
    def test_parses_cobertura_lines_and_branches(self, analyzer):
        files = analyzer.parse_coverage_report(COBERTURA_XML, CoverageFormat.XML)

        data = files["src/cart.py"]
        assert data["lines"] == {1: 5, 2: 0, 3: 2}
        assert data["branches"] == {"3:branch": 1}

    def test_malformed_xml_raises_value_error(self, analyzer):
        with pytest.raises(ValueError, match="Invalid XML"):
            analyzer.parse_coverage_report("<coverage><unclosed>", CoverageFormat.XML)


class TestDetectFormat:
    def test_detects_lcov(self, analyzer):
        assert analyzer.detect_format(VALID_LCOV) == CoverageFormat.LCOV

    def test_detects_json(self, analyzer):
        assert analyzer.detect_format('{"a": 1}') == CoverageFormat.JSON

    def test_detects_xml(self, analyzer):
        assert analyzer.detect_format(COBERTURA_XML) == CoverageFormat.XML

    def test_unknown_format_raises(self, analyzer):
        with pytest.raises(ValueError, match="Unable to detect"):
            analyzer.detect_format("just some random text")


class TestSummaryAndGaps:
    def test_summary_on_empty_data_is_all_zero(self, analyzer):
        summary = analyzer.calculate_summary()

        assert summary["line_coverage"] == 0.0
        assert summary["branch_coverage"] == 0.0
        assert summary["function_coverage"] == 0.0
        assert summary["total_lines"] == 0

    def test_summary_percentages(self, analyzer):
        analyzer.parse_coverage_report(VALID_LCOV, CoverageFormat.LCOV)
        summary = analyzer.calculate_summary()

        assert summary["line_coverage"] == 50.0  # 2 of 4
        assert summary["branch_coverage"] == 50.0  # 1 of 2
        assert summary["function_coverage"] == 50.0  # 1 of 2

    def test_gap_reported_below_threshold(self, analyzer):
        analyzer.parse_coverage_report(VALID_LCOV, CoverageFormat.LCOV)
        gaps = analyzer.identify_gaps(threshold=80.0)

        assert len(gaps) == 1
        gap = gaps[0]
        assert gap["file"] == "src/auth/login.py"
        assert gap["uncovered_lines"] == [3, 4]
        assert gap["priority"] == "P1"  # gap of 30 points

    def test_no_gap_when_threshold_met(self, analyzer):
        analyzer.parse_coverage_report(VALID_LCOV, CoverageFormat.LCOV)
        assert analyzer.identify_gaps(threshold=40.0) == []

    @pytest.mark.parametrize(
        "coverage,expected_priority",
        [
            (10.0, "P0"),  # gap >= 40
            (55.0, "P1"),  # gap >= 20
            (75.0, "P2"),  # gap < 20
        ],
    )
    def test_priority_bands(self, analyzer, coverage, expected_priority):
        assert (
            analyzer._calculate_priority(coverage, coverage, 80.0) == expected_priority
        )

    def test_get_file_coverage_unknown_file_returns_empty(self, analyzer):
        assert analyzer.get_file_coverage("does/not/exist.py") == {}

    def test_recommendations_flag_low_coverage(self, analyzer):
        analyzer.parse_coverage_report(VALID_LCOV, CoverageFormat.LCOV)
        analyzer.calculate_summary()
        analyzer.identify_gaps(threshold=80.0)

        recommendations = analyzer.generate_recommendations()

        types = {rec["type"] for rec in recommendations}
        assert "overall_coverage" in types
        assert "branch_coverage" in types
        assert all(rec["priority"] in ("P0", "P1", "P2") for rec in recommendations)
