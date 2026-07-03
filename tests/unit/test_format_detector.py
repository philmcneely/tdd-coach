"""Unit tests for scripts/format_detector.py."""

import pytest

from format_detector import FormatDetector


PYTHON_CODE = """
import os
from typing import Optional

class UserService:
    def get_user(self, user_id: int) -> Optional[dict]:
        # look up the user
        return None
"""

TYPESCRIPT_CODE = """
import { Repo } from './repo';

interface User {
  id: number;
}

type UserId = number;

export const getUser = (id: UserId): User => {
  return { id };
};
"""

JAVASCRIPT_CODE = """
const fs = require('fs');
let counter = 0;
function increment() {
  counter += 1;
}
const double = (x) => x * 2;
"""

JAVA_CODE = """
import java.util.List;

public class CartService {
    private List<String> items;

    public void addItem(String item) {
        items.add(item);
    }
}
"""


@pytest.fixture
def detector():
    return FormatDetector()


class TestDetectLanguage:
    @pytest.mark.parametrize(
        "code,expected",
        [
            (PYTHON_CODE, "python"),
            (TYPESCRIPT_CODE, "typescript"),
            (JAVASCRIPT_CODE, "javascript"),
            (JAVA_CODE, "java"),
            ("SELECT * FROM users;", "unknown"),
        ],
    )
    def test_detects_language(self, detector, code, expected):
        assert detector.detect_language(code) == expected


class TestDetectTestFramework:
    @pytest.mark.parametrize(
        "code,expected",
        [
            ("import { describe } from '@jest/globals';", "jest"),
            ("import { describe, it, vi } from 'vitest';", "vitest"),
            ("import pytest\n\ndef test_login(): ...", "pytest"),
            (
                "import unittest\n\nclass T(unittest.TestCase): pass",
                "unittest",
            ),
            ("import org.junit.jupiter.api.Test;\n@Test\nvoid t() {}", "junit"),
            ("describe('x', () => { it('works', () => {}); });", "mocha"),
            ("plain source code", "unknown"),
        ],
    )
    def test_detects_framework(self, detector, code, expected):
        assert detector.detect_test_framework(code) == expected


class TestDetectCoverageFormat:
    def test_lcov(self, detector):
        assert detector.detect_coverage_format("TN:\nSF:a.py\n") == "lcov"

    def test_json(self, detector):
        assert detector.detect_coverage_format('{"total": {}}') == "json"

    def test_xml(self, detector):
        assert detector.detect_coverage_format('<?xml version="1.0"?>') == "xml"

    def test_unknown(self, detector):
        assert detector.detect_coverage_format("hello world") == "unknown"

    def test_invalid_json_is_unknown(self, detector):
        assert detector.detect_coverage_format("{broken json") == "unknown"


class TestFileInfo:
    def test_extracts_test_file_info(self, detector):
        info = detector.extract_file_info("src/auth/login.test.ts")

        assert info["file_name"] == "login.test.ts"
        assert info["extension"] == ".ts"
        assert info["language"] == "typescript"
        assert info["is_test"] is True
        assert info["purpose"] == "test"

    def test_extracts_source_file_info(self, detector):
        info = detector.extract_file_info("src/cart.py")

        assert info["language"] == "python"
        assert info["is_test"] is False
        assert info["purpose"] == "source"

    @pytest.mark.parametrize(
        "source,framework,expected",
        [
            ("src/cart.ts", "jest", "cart.test.ts"),
            ("src/cart.ts", "vitest", "cart.test.ts"),
            ("src/cart.py", "pytest", "test_cart.py"),
            ("src/cart.java", "junit", "CartTest.java"),
            ("src/cart.go", "gotest", "cart_test.go"),
        ],
    )
    def test_suggest_test_file_name(self, detector, source, framework, expected):
        assert detector.suggest_test_file_name(source, framework) == expected


class TestPatternsAndStructure:
    def test_identifies_aaa_and_parametrize(self, detector):
        code = """
# Arrange
# Act
# Assert
@pytest.mark.parametrize('x', [1, 2])
def test_x(x):
    assert x
"""
        patterns = detector.identify_test_patterns(code)

        assert "AAA (Arrange-Act-Assert)" in patterns
        assert "Parameterized Tests" in patterns

    def test_no_pattern_detected(self, detector):
        assert detector.identify_test_patterns("x = 1") == [
            "No specific pattern detected"
        ]

    def test_analyze_project_structure(self, detector):
        files = [
            "src/cart.py",
            "src/user.py",
            "tests/test_cart.py",
            "web/app.ts",
        ]
        analysis = detector.analyze_project_structure(files)

        assert analysis["primary_language"] == "python"
        assert analysis["source_file_count"] == 3
        assert analysis["test_file_count"] == 1
        assert analysis["suggested_framework"] == "pytest"

    def test_analyze_empty_project(self, detector):
        analysis = detector.analyze_project_structure([])

        assert analysis["primary_language"] == "unknown"
        assert analysis["test_ratio"] == 0
