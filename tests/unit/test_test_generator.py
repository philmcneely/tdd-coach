"""Unit tests for scripts/test_generator.py."""

import pytest

import test_generator as tg
from test_generator import (
    _to_snake_case,
    build_test_cases_for_units,
    extract_testable_units,
)


PYTHON_SOURCE = """
def calculate_total(items):
    return sum(items)


def _private_helper():
    pass


class CartService:
    def add_item(self, item):
        pass

    def remove_item(self, item):
        pass

    def _internal(self):
        pass
"""

TYPESCRIPT_SOURCE = """
export function formatPrice(cents: number): string {
  return (cents / 100).toFixed(2);
}

const applyDiscount = (price: number): number => price * 0.9;

class Calculator {
  constructor(private precision: number) {}

  add(a: number, b: number): number {
    return a + b;
  }

  private round(value: number): number {
    return value;
  }
}
"""

JAVA_SOURCE = """
import java.util.List;

public class CartService {
    public CartService(List<String> items) {
    }

    public void addItem(String item) {
    }

    protected int getCount() {
        return 0;
    }

    private void reindex() {
    }
}
"""


class TestToSnakeCase:
    @pytest.mark.parametrize(
        "name,expected",
        [
            ("addItem", "add_item"),
            ("getHTTPResponse", "get_http_response"),
            ("already_snake", "already_snake"),
            ("Simple", "simple"),
        ],
    )
    def test_conversion(self, name, expected):
        assert _to_snake_case(name) == expected


class TestExtractTestableUnits:
    def test_python_extracts_functions_and_methods(self):
        units = extract_testable_units(PYTHON_SOURCE, "python")

        by_name = {u["name"]: u for u in units}
        assert by_name["calculate_total"]["kind"] == "function"
        assert by_name["add_item"]["class"] == "CartService"
        assert by_name["remove_item"]["kind"] == "method"

    def test_python_skips_private_names(self):
        units = extract_testable_units(PYTHON_SOURCE, "python")

        names = {u["name"] for u in units}
        assert "_private_helper" not in names
        assert "_internal" not in names

    def test_python_invalid_source_raises_syntax_error(self):
        with pytest.raises(SyntaxError):
            extract_testable_units("def broken(:", "python")

    def test_typescript_extracts_functions_arrows_and_methods(self):
        units = extract_testable_units(TYPESCRIPT_SOURCE, "typescript")

        by_name = {u["name"]: u for u in units}
        assert "formatPrice" in by_name
        assert "applyDiscount" in by_name
        assert by_name["add"]["class"] == "Calculator"

    def test_typescript_skips_constructor_and_control_flow(self):
        source = TYPESCRIPT_SOURCE + "\nif (window) { console.log('x'); }\n"
        units = extract_testable_units(source, "typescript")

        names = {u["name"] for u in units}
        assert "constructor" not in names
        assert "if" not in names

    def test_java_extracts_public_and_protected_methods(self):
        units = extract_testable_units(JAVA_SOURCE, "java")

        by_name = {u["name"]: u for u in units}
        assert by_name["addItem"]["class"] == "CartService"
        assert "getCount" in by_name

    def test_java_skips_constructor_and_private_methods(self):
        units = extract_testable_units(JAVA_SOURCE, "java")

        names = {u["name"] for u in units}
        assert "CartService" not in names
        assert "reindex" not in names

    def test_unknown_language_returns_empty(self):
        assert extract_testable_units(PYTHON_SOURCE, "cobol") == []


class TestBuildTestCasesForUnits:
    def test_two_cases_per_unit(self):
        units = [{"name": "addItem", "kind": "method", "class": "Cart"}]
        cases = build_test_cases_for_units(units)

        assert len(cases) == 2
        assert cases[0]["name"] == "should_add_item_return_expected_result"
        assert cases[0]["type"] == "happy_path"
        assert cases[1]["name"] == "should_add_item_handle_invalid_input"
        assert cases[1]["type"] == "error_case"

    def test_description_references_class_and_method(self):
        units = [{"name": "addItem", "kind": "method", "class": "Cart"}]
        cases = build_test_cases_for_units(units)

        assert "Cart.addItem()" in cases[0]["description"]

    def test_empty_units_yield_no_cases(self):
        assert build_test_cases_for_units([]) == []


class TestGenerateTestFile:
    CASES = [
        {"name": "should_work", "type": "happy_path", "description": "happy"},
        {"name": "should_fail_cleanly", "type": "error_case", "description": "sad"},
    ]

    def test_pytest_file(self):
        gen = tg.TestGenerator(tg.TestFramework.PYTEST, "python")
        content = gen.generate_test_file("cart", self.CASES)

        assert "import pytest" in content
        assert "from cart import *" in content
        assert "def test_should_work():" in content
        assert "def test_should_fail_cleanly():" in content

    def test_jest_file(self):
        gen = tg.TestGenerator(tg.TestFramework.JEST, "typescript")
        content = gen.generate_test_file("cart", self.CASES)

        assert "from '../cart'" in content
        assert "it('should_work'" in content

    def test_vitest_file_imports_vitest(self):
        gen = tg.TestGenerator(tg.TestFramework.VITEST, "typescript")
        content = gen.generate_test_file("cart", self.CASES)

        assert "from 'vitest'" in content
        assert "it('should_fail_cleanly'" in content

    def test_junit_file_uses_camel_case_methods(self):
        gen = tg.TestGenerator(tg.TestFramework.JUNIT, "java")
        content = gen.generate_test_file("cart_service", self.CASES)

        assert "public class CartServiceTest {" in content
        assert "public void shouldWork()" in content
        assert "import org.junit.jupiter.api.Test;" in content

    def test_mocha_file_imports_chai(self):
        gen = tg.TestGenerator(tg.TestFramework.MOCHA, "javascript")
        content = gen.generate_test_file("cart", self.CASES)

        assert "from 'chai'" in content
        assert "expect(true).to.equal(true);" in content
        assert "it('should_work'" in content

    def test_uses_stored_cases_when_none_passed(self):
        gen = tg.TestGenerator(tg.TestFramework.PYTEST, "python")
        gen.test_cases = self.CASES
        content = gen.generate_test_file("cart")

        assert "def test_should_work():" in content


class TestGenerateFromRequirements:
    def test_story_produces_happy_path_error_and_edge_cases(self):
        gen = tg.TestGenerator(tg.TestFramework.PYTEST, "python")
        cases = gen.generate_from_requirements(
            {
                "user_stories": [
                    {
                        "action": "login",
                        "description": "User logs in",
                        "error_conditions": [{"condition": "invalid_password"}],
                        "edge_cases": [{"scenario": "unicode_username"}],
                    }
                ]
            },
            tg.TestType.UNIT,
        )

        names = {case["name"] for case in cases}
        assert "should_login_successfully" in names
        assert "should_handle_invalid_password" in names
        assert "should_handle_unicode_username" in names

    def test_api_spec_produces_auth_and_validation_cases(self):
        gen = tg.TestGenerator(tg.TestFramework.JEST, "typescript")
        cases = gen.generate_from_requirements(
            {
                "api_specs": [
                    {
                        "method": "POST",
                        "path": "/users",
                        "required_params": ["email"],
                        "requires_auth": True,
                    }
                ]
            }
        )

        types = {case["type"] for case in cases}
        assert "api_success" in types
        assert "api_validation" in types
        assert "api_auth" in types

    def test_requirements_stored_on_instance(self):
        gen = tg.TestGenerator(tg.TestFramework.PYTEST, "python")
        cases = gen.generate_from_requirements(
            {"acceptance_criteria": [{"id": "AC1", "description": "works"}]}
        )

        assert gen.test_cases == cases
        assert cases[0]["name"] == "should_meet_AC1"


class TestSuggestMissingScenarios:
    def test_flags_untested_error_handler(self):
        gen = tg.TestGenerator(tg.TestFramework.PYTEST, "python")
        suggestions = gen.suggest_missing_scenarios(
            existing_tests=["test_happy_path"],
            code_analysis={"error_handlers": [{"type": "timeout"}]},
        )

        assert suggestions[0]["name"] == "should_handle_timeout"
        assert suggestions[0]["priority"] == "P0"

    def test_existing_coverage_suppresses_suggestion(self):
        gen = tg.TestGenerator(tg.TestFramework.PYTEST, "python")
        suggestions = gen.suggest_missing_scenarios(
            existing_tests=["test_handles_timeout_error"],
            code_analysis={"error_handlers": [{"type": "timeout"}]},
        )

        assert suggestions == []
