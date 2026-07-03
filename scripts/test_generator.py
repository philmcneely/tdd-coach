"""
Test case generation module.

Generates test cases from requirements, user stories, API specs, and code analysis.
Supports multiple testing frameworks with intelligent test scaffolding.
"""

import ast
import re
from typing import Dict, List, Any, Optional
from enum import Enum


class TestFramework(Enum):
    """Supported testing frameworks."""

    JEST = "jest"
    VITEST = "vitest"
    PYTEST = "pytest"
    JUNIT = "junit"
    MOCHA = "mocha"


class TestType(Enum):
    """Types of tests to generate."""

    UNIT = "unit"
    INTEGRATION = "integration"
    E2E = "e2e"


class TestGenerator:
    """Generate test cases and test stubs from requirements and code."""

    def __init__(self, framework: TestFramework, language: str):
        """
        Initialize test generator.

        Args:
            framework: Testing framework to use
            language: Programming language (typescript, javascript, python, java)
        """
        self.framework = framework
        self.language = language
        self.test_cases = []

    def generate_from_requirements(
        self, requirements: Dict[str, Any], test_type: TestType = TestType.UNIT
    ) -> List[Dict[str, Any]]:
        """
        Generate test cases from requirements.

        Args:
            requirements: Dictionary with user_stories, acceptance_criteria, api_specs
            test_type: Type of tests to generate

        Returns:
            List of test case specifications
        """
        test_cases = []

        # Generate from user stories
        if "user_stories" in requirements:
            for story in requirements["user_stories"]:
                test_cases.extend(self._test_cases_from_story(story))

        # Generate from acceptance criteria
        if "acceptance_criteria" in requirements:
            for criterion in requirements["acceptance_criteria"]:
                test_cases.extend(self._test_cases_from_criteria(criterion))

        # Generate from API specs
        if "api_specs" in requirements:
            for endpoint in requirements["api_specs"]:
                test_cases.extend(self._test_cases_from_api(endpoint))

        self.test_cases = test_cases
        return test_cases

    def _test_cases_from_story(self, story: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate test cases from user story."""
        test_cases = []

        # Happy path test
        test_cases.append(
            {
                "name": f"should_{story.get('action', 'work')}_successfully",
                "type": "happy_path",
                "description": story.get("description", ""),
                "given": story.get("given", []),
                "when": story.get("when", ""),
                "then": story.get("then", ""),
                "priority": "P0",
            }
        )

        # Error cases
        if "error_conditions" in story:
            for error in story["error_conditions"]:
                test_cases.append(
                    {
                        "name": f"should_handle_{error.get('condition', 'error')}",
                        "type": "error_case",
                        "description": error.get("description", ""),
                        "expected_error": error.get("error_type", ""),
                        "priority": "P0",
                    }
                )

        # Edge cases
        if "edge_cases" in story:
            for edge_case in story["edge_cases"]:
                test_cases.append(
                    {
                        "name": f"should_handle_{edge_case.get('scenario', 'edge_case')}",
                        "type": "edge_case",
                        "description": edge_case.get("description", ""),
                        "priority": "P1",
                    }
                )

        return test_cases

    def _test_cases_from_criteria(
        self, criterion: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate test cases from acceptance criteria."""
        return [
            {
                "name": f"should_meet_{criterion.get('id', 'criterion')}",
                "type": "acceptance",
                "description": criterion.get("description", ""),
                "verification": criterion.get("verification_steps", []),
                "priority": "P0",
            }
        ]

    def _test_cases_from_api(self, endpoint: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate test cases from API specification."""
        test_cases = []
        method = endpoint.get("method", "GET")
        path = endpoint.get("path", "/")

        # Success case
        test_cases.append(
            {
                "name": f"should_{method.lower()}_{path.replace('/', '_')}_successfully",
                "type": "api_success",
                "method": method,
                "path": path,
                "expected_status": endpoint.get("success_status", 200),
                "priority": "P0",
            }
        )

        # Validation errors
        if "required_params" in endpoint:
            test_cases.append(
                {
                    "name": f"should_return_400_for_missing_params",
                    "type": "api_validation",
                    "method": method,
                    "path": path,
                    "expected_status": 400,
                    "priority": "P0",
                }
            )

        # Authorization
        if endpoint.get("requires_auth", False):
            test_cases.append(
                {
                    "name": f"should_return_401_for_unauthenticated",
                    "type": "api_auth",
                    "method": method,
                    "path": path,
                    "expected_status": 401,
                    "priority": "P0",
                }
            )

        return test_cases

    def generate_test_stub(self, test_case: Dict[str, Any]) -> str:
        """
        Generate test stub code for a test case.

        Args:
            test_case: Test case specification

        Returns:
            Test stub code as string
        """
        if self.framework == TestFramework.JEST:
            return self._generate_jest_stub(test_case)
        elif self.framework == TestFramework.PYTEST:
            return self._generate_pytest_stub(test_case)
        elif self.framework == TestFramework.JUNIT:
            return self._generate_junit_stub(test_case)
        elif self.framework == TestFramework.VITEST:
            return self._generate_vitest_stub(test_case)
        elif self.framework == TestFramework.MOCHA:
            return self._generate_mocha_stub(test_case)
        else:
            return self._generate_generic_stub(test_case)

    def _generate_jest_stub(self, test_case: Dict[str, Any]) -> str:
        """Generate Jest test stub."""
        name = test_case.get("name", "test")
        description = test_case.get("description", "")

        stub = f"""
describe('{{Feature Name}}', () => {{
  it('{name}', () => {{
    // {description}

    // Arrange
    // TODO: Set up test data and dependencies

    // Act
    // TODO: Execute the code under test

    // Assert
    // TODO: Verify expected behavior
    expect(true).toBe(true); // Replace with actual assertion
  }});
}});
"""
        return stub.strip()

    def _generate_pytest_stub(self, test_case: Dict[str, Any]) -> str:
        """Generate Pytest test stub."""
        name = test_case.get("name", "test")
        description = test_case.get("description", "")

        stub = f"""
def test_{name}():
    \"\"\"
    {description}
    \"\"\"
    # Arrange
    # TODO: Set up test data and dependencies

    # Act
    # TODO: Execute the code under test

    # Assert
    # TODO: Verify expected behavior
    assert True  # Replace with actual assertion
"""
        return stub.strip()

    def _generate_junit_stub(self, test_case: Dict[str, Any]) -> str:
        """Generate JUnit test stub."""
        name = test_case.get("name", "test")
        description = test_case.get("description", "")

        # Convert snake_case to camelCase for Java
        method_name = "".join(
            word.capitalize() if i > 0 else word
            for i, word in enumerate(name.split("_"))
        )

        stub = f"""
@Test
public void {method_name}() {{
    // {description}

    // Arrange
    // TODO: Set up test data and dependencies

    // Act
    // TODO: Execute the code under test

    // Assert
    // TODO: Verify expected behavior
    assertTrue(true); // Replace with actual assertion
}}
"""
        return stub.strip()

    def _generate_vitest_stub(self, test_case: Dict[str, Any]) -> str:
        """Generate Vitest test stub (similar to Jest)."""
        name = test_case.get("name", "test")
        description = test_case.get("description", "")

        stub = f"""
describe('{{Feature Name}}', () => {{
  it('{name}', () => {{
    // {description}

    // Arrange
    // TODO: Set up test data and dependencies

    // Act
    // TODO: Execute the code under test

    // Assert
    // TODO: Verify expected behavior
    expect(true).toBe(true); // Replace with actual assertion
  }});
}});
"""
        return stub.strip()

    def _generate_mocha_stub(self, test_case: Dict[str, Any]) -> str:
        """Generate Mocha + Chai test stub."""
        name = test_case.get("name", "test")
        description = test_case.get("description", "")

        stub = f"""
describe('{{Feature Name}}', () => {{
  it('{name}', () => {{
    // {description}

    // Arrange
    // TODO: Set up test data and dependencies

    // Act
    // TODO: Execute the code under test

    // Assert
    // TODO: Verify expected behavior
    expect(true).to.equal(true); // Replace with actual assertion
  }});
}});
"""
        return stub.strip()

    def _generate_generic_stub(self, test_case: Dict[str, Any]) -> str:
        """Generate generic test stub."""
        name = test_case.get("name", "test")
        description = test_case.get("description", "")

        return f"""
# Test: {name}
# Description: {description}
#
# TODO: Implement test
# 1. Arrange: Set up test data
# 2. Act: Execute code under test
# 3. Assert: Verify expected behavior
"""

    def generate_test_file(
        self, module_name: str, test_cases: Optional[List[Dict[str, Any]]] = None
    ) -> str:
        """
        Generate complete test file with all test stubs.

        Args:
            module_name: Name of module being tested
            test_cases: List of test cases (uses self.test_cases if not provided)

        Returns:
            Complete test file content
        """
        cases = test_cases or self.test_cases

        if self.framework == TestFramework.JEST:
            return self._generate_jest_file(module_name, cases)
        elif self.framework == TestFramework.PYTEST:
            return self._generate_pytest_file(module_name, cases)
        elif self.framework == TestFramework.JUNIT:
            return self._generate_junit_file(module_name, cases)
        elif self.framework == TestFramework.VITEST:
            return self._generate_vitest_file(module_name, cases)
        elif self.framework == TestFramework.MOCHA:
            return self._generate_mocha_file(module_name, cases)
        else:
            return ""

    def _generate_jest_file(
        self, module_name: str, test_cases: List[Dict[str, Any]]
    ) -> str:
        """Generate complete Jest test file."""
        imports = f"import {{ {module_name} }} from '../{module_name}';\n\n"

        stubs = []
        for test_case in test_cases:
            stubs.append(self._generate_jest_stub(test_case))

        return imports + "\n\n".join(stubs)

    def _generate_pytest_file(
        self, module_name: str, test_cases: List[Dict[str, Any]]
    ) -> str:
        """Generate complete Pytest test file."""
        imports = f"import pytest\nfrom {module_name} import *\n\n\n"

        stubs = []
        for test_case in test_cases:
            stubs.append(self._generate_pytest_stub(test_case))

        return imports + "\n\n\n".join(stubs)

    def _generate_junit_file(
        self, module_name: str, test_cases: List[Dict[str, Any]]
    ) -> str:
        """Generate complete JUnit test file."""
        class_name = "".join(word.capitalize() for word in module_name.split("_"))

        imports = """import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

"""

        class_header = f"public class {class_name}Test {{\n\n"

        stubs = []
        for test_case in test_cases:
            stubs.append(self._generate_junit_stub(test_case))

        class_footer = "\n}"

        return imports + class_header + "\n\n".join(stubs) + class_footer

    def _generate_vitest_file(
        self, module_name: str, test_cases: List[Dict[str, Any]]
    ) -> str:
        """Generate complete Vitest test file."""
        imports = f"import {{ describe, it, expect }} from 'vitest';\nimport {{ {module_name} }} from '../{module_name}';\n\n"

        stubs = []
        for test_case in test_cases:
            stubs.append(self._generate_vitest_stub(test_case))

        return imports + "\n\n".join(stubs)

    def _generate_mocha_file(
        self, module_name: str, test_cases: List[Dict[str, Any]]
    ) -> str:
        """Generate complete Mocha + Chai test file."""
        imports = (
            f"import {{ expect }} from 'chai';\n"
            f"import {{ {module_name} }} from '../{module_name}';\n\n"
        )

        stubs = []
        for test_case in test_cases:
            stubs.append(self._generate_mocha_stub(test_case))

        return imports + "\n\n".join(stubs)

    def suggest_missing_scenarios(
        self, existing_tests: List[str], code_analysis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Suggest missing test scenarios based on code analysis.

        Args:
            existing_tests: List of existing test names
            code_analysis: Analysis of code under test (branches, error paths, etc.)

        Returns:
            List of suggested test scenarios
        """
        suggestions = []

        # Check for untested error conditions
        if "error_handlers" in code_analysis:
            for error_handler in code_analysis["error_handlers"]:
                error_name = error_handler.get("type", "error")
                if not self._has_test_for(existing_tests, error_name):
                    suggestions.append(
                        {
                            "name": f"should_handle_{error_name}",
                            "type": "error_case",
                            "reason": "Error handler exists but no corresponding test",
                            "priority": "P0",
                        }
                    )

        # Check for untested branches
        if "conditional_branches" in code_analysis:
            for branch in code_analysis["conditional_branches"]:
                branch_name = branch.get("condition", "condition")
                if not self._has_test_for(existing_tests, branch_name):
                    suggestions.append(
                        {
                            "name": f"should_test_{branch_name}_branch",
                            "type": "branch_coverage",
                            "reason": "Conditional branch not fully tested",
                            "priority": "P1",
                        }
                    )

        # Check for boundary conditions
        if "input_validation" in code_analysis:
            for validation in code_analysis["input_validation"]:
                param = validation.get("parameter", "input")
                if not self._has_test_for(existing_tests, f"{param}_boundary"):
                    suggestions.append(
                        {
                            "name": f"should_test_{param}_boundary_values",
                            "type": "boundary",
                            "reason": "Input validation exists but boundary tests missing",
                            "priority": "P1",
                        }
                    )

        return suggestions

    def _has_test_for(self, existing_tests: List[str], keyword: str) -> bool:
        """Check if existing tests cover a keyword/scenario."""
        keyword_lower = keyword.lower().replace("_", "").replace("-", "")
        for test in existing_tests:
            test_lower = test.lower().replace("_", "").replace("-", "")
            if keyword_lower in test_lower:
                return True
        return False


def _to_snake_case(name: str) -> str:
    """Convert camelCase / PascalCase identifiers to snake_case."""
    step1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", step1).lower()


def _extract_python_units(source_code: str) -> List[Dict[str, Any]]:
    """Extract public functions and methods from Python source using ast."""
    units = []
    tree = ast.parse(source_code)

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if not item.name.startswith("_"):
                        units.append(
                            {"name": item.name, "kind": "method", "class": node.name}
                        )

    class_method_names = {(u["class"], u["name"]) for u in units}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not node.name.startswith("_"):
                if not any(name == node.name for _, name in class_method_names):
                    units.append({"name": node.name, "kind": "function", "class": None})

    return units


_JS_KEYWORDS = {
    "if",
    "for",
    "while",
    "switch",
    "catch",
    "return",
    "constructor",
    "function",
    "typeof",
    "new",
    "else",
    "do",
    "try",
    "await",
    "yield",
}


def _extract_js_ts_units(source_code: str) -> List[Dict[str, Any]]:
    """Extract functions and class methods from JavaScript/TypeScript source."""
    units = []
    seen = set()

    def add(name: str, kind: str, class_name: Optional[str] = None) -> None:
        if name in _JS_KEYWORDS or name.startswith(("_", "#")) or name in seen:
            return
        seen.add(name)
        units.append({"name": name, "kind": kind, "class": class_name})

    # Named function declarations: function foo(...) / export async function foo(...)
    for match in re.finditer(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\(", source_code):
        add(match.group(1), "function")

    # Arrow / function expressions assigned to const/let/var
    for match in re.finditer(
        r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*(?::[^=]+)?=\s*(?:async\s+)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*(?::\s*[\w<>\[\], .|]+)?\s*=>",
        source_code,
    ):
        add(match.group(1), "function")

    # Class methods: indented `name(args) {` optionally preceded by modifiers,
    # excluding private members and control-flow keywords
    for class_match in re.finditer(r"\bclass\s+([A-Za-z_$][\w$]*)[^{]*\{", source_code):
        class_name = class_match.group(1)
        body_start = class_match.end()
        for match in re.finditer(
            r"^\s+(?:(?:public|protected|static|async|override|readonly)\s+)*"
            r"([A-Za-z_$][\w$]*)\s*(?:<[^>]*>)?\([^)]*\)\s*(?::\s*[^{;]+)?\{",
            source_code[body_start:],
            re.MULTILINE,
        ):
            add(match.group(1), "method", class_name)

    return units


def _extract_java_units(source_code: str) -> List[Dict[str, Any]]:
    """Extract public/protected methods from Java source."""
    units = []
    seen = set()

    class_match = re.search(r"\bclass\s+(\w+)", source_code)
    class_name = class_match.group(1) if class_match else None

    for match in re.finditer(
        r"\b(?:public|protected)\s+(?:static\s+|final\s+|synchronized\s+)*"
        r"[\w<>\[\], ?]+\s+(\w+)\s*\(",
        source_code,
    ):
        name = match.group(1)
        # Skip constructors (name matches class) and duplicates from overloads
        if name == class_name or name in seen:
            continue
        seen.add(name)
        units.append({"name": name, "kind": "method", "class": class_name})

    return units


def extract_testable_units(source_code: str, language: str) -> List[Dict[str, Any]]:
    """
    Extract testable functions/methods from source code.

    Args:
        source_code: Raw source file content
        language: Programming language (python, typescript, javascript, java)

    Returns:
        List of units: {'name': str, 'kind': 'function'|'method', 'class': str|None}
    """
    if language == "python":
        return _extract_python_units(source_code)
    elif language in ("typescript", "javascript"):
        return _extract_js_ts_units(source_code)
    elif language == "java":
        return _extract_java_units(source_code)
    return []


def build_test_cases_for_units(units: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Build test case specifications (happy path + error case) for extracted units.

    Args:
        units: Testable units from extract_testable_units()

    Returns:
        List of test case specifications consumable by TestGenerator
    """
    test_cases = []

    for unit in units:
        snake = _to_snake_case(unit["name"])
        target = (
            f"{unit['class']}.{unit['name']}" if unit.get("class") else unit["name"]
        )

        test_cases.append(
            {
                "name": f"should_{snake}_return_expected_result",
                "type": "happy_path",
                "description": f"Happy path for {target}()",
                "priority": "P0",
            }
        )
        test_cases.append(
            {
                "name": f"should_{snake}_handle_invalid_input",
                "type": "error_case",
                "description": f"Error/edge case for {target}()",
                "priority": "P1",
            }
        )

    return test_cases


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(
        description="Generate test stubs from source code or acceptance criteria."
    )
    parser.add_argument(
        "--input", required=True, help="Path to source file to generate tests for"
    )
    parser.add_argument(
        "--framework",
        required=True,
        choices=["jest", "vitest", "pytest", "junit", "mocha"],
        help="Target test framework",
    )
    parser.add_argument(
        "--language",
        help="Language override (auto-detected from file extension if omitted)",
    )
    parser.add_argument(
        "--output", help="Write test file to this path (prints to stdout if omitted)"
    )
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            source_code = f.read()
    except FileNotFoundError:
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    # Detect language from extension if not provided
    language = args.language
    if not language:
        ext = args.input.rsplit(".", 1)[-1].lower()
        language = {
            "ts": "typescript",
            "js": "javascript",
            "py": "python",
            "java": "java",
        }.get(ext, "unknown")

    framework_map = {
        "jest": TestFramework.JEST,
        "vitest": TestFramework.VITEST,
        "pytest": TestFramework.PYTEST,
        "junit": TestFramework.JUNIT,
        "mocha": TestFramework.MOCHA,
    }

    gen = TestGenerator(framework=framework_map[args.framework], language=language)

    # Extract functions/methods from the source and build one happy-path and
    # one error-case stub per unit
    try:
        units = extract_testable_units(source_code, language)
    except SyntaxError as e:
        print(f"Error: Could not parse {args.input}: {e}", file=sys.stderr)
        sys.exit(1)
    if not units:
        print(
            f"Error: No testable functions or methods found in {args.input} "
            f"(language: {language}).",
            file=sys.stderr,
        )
        sys.exit(1)

    gen.test_cases = build_test_cases_for_units(units)

    # Use the module name derived from the input filename
    import os

    module_name = os.path.splitext(os.path.basename(args.input))[0]

    result = gen.generate_test_file(module_name)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(result)
        print(f"Test stubs written to {args.output}")
    else:
        print(result)
