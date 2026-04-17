# HOW TO USE -- tdd-coach

Practical examples for every workflow. Copy, adapt, and run.

This skill is designed for **Claude Code**. Invoke it with `/tdd-coach` as a slash command, or just describe what you need -- the skill auto-activates on TDD keywords.

---

## Invoking the skill

```
/tdd-coach Write tests for src/cart/calculator.ts
```

Or without the slash command (works if only one TDD skill is installed):

```
Write tests for src/cart/calculator.ts
```

The skill detects your language and framework automatically from `package.json` / `pom.xml` / `pyproject.toml`.

---

## Contents

1. [Generate tests from source code](#1-generate-tests-from-source-code)
2. [Generate tests from acceptance criteria](#2-generate-tests-from-acceptance-criteria)
3. [Analyze coverage gaps](#3-analyze-coverage-gaps)
4. [Red-Green-Refactor cycle](#4-red-green-refactor-cycle)
5. [Test categories / tags](#5-test-categories--tags)
6. [Review existing test quality](#6-review-existing-test-quality)
7. [Generate fixtures and mocks](#8-generate-fixtures-and-mocks)
8. [Legacy code -- characterisation tests](#9-legacy-code--characterisation-tests)
9. [Framework migration](#11-framework-migration)

---

## 1. Generate tests from source code

### Python / Pytest

```
/tdd-coach

Generate comprehensive tests for this function:

def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b

Framework: Pytest
Include: happy path, error cases, boundary values
```

### TypeScript / Jest

```
/tdd-coach Write Jest tests in TypeScript for this function. Tag error-path tests with
[negative] in the test name, edge cases with [edge], and boundary values with
[boundary]. Group tagged tests in describe blocks.

export function calculateTax(amount: number, rate: number): number {
  if (amount < 0) throw new Error('Amount cannot be negative');
  if (rate < 0 || rate > 1) throw new Error('Rate must be between 0 and 1');
  return Math.round(amount * rate * 100) / 100;
}
```

### Java / JUnit 5

```
/tdd-coach Generate JUnit 5 tests using AssertJ for this class. Include @Tag("negative")
on error-path tests, @Tag("boundary") on boundary-value tests. Use @ParameterizedTest
@CsvSource for the tier boundary values.

public class DiscountCalculator {
    public double calculate(double subtotal) {
        if (subtotal < 0) throw new IllegalArgumentException("Subtotal cannot be negative");
        if (subtotal >= 500) return subtotal * 0.15;
        if (subtotal >= 250) return subtotal * 0.10;
        if (subtotal >= 100) return subtotal * 0.05;
        return 0.0;
    }
}
```

### Spring Boot -- Controller test

```
/tdd-coach Generate a @WebMvcTest for this Spring Boot controller. Include @MockBean for
CartService, and test: 200 happy path, 404 not found, 400 bad request for
missing fields. Use MockMvc with Spring Security disabled.
```

### From a file path

```
/tdd-coach Write tests for src/pricing/discount.py
```

The skill reads the file, detects the framework from your project config, and generates a complete test file.

---

## 2. Generate tests from acceptance criteria

Paste your ACs directly -- from Jira, Confluence, a spec doc, anywhere. No API access needed.

```
/tdd-coach

Generate Jest TypeScript tests from these acceptance criteria. Add a // AC-N
traceability comment above each test.

AC-1: User can log in with valid email and password -> receives JWT token
AC-2: Invalid password returns 401 Unauthorized
AC-3: Account locks after 5 consecutive failed attempts
AC-4: Locked account returns 423 with unlock instructions
```

---

## 3. Analyze coverage gaps

Generate the report first, then point the skill at it.

```bash
# JavaScript / TypeScript
npm test -- --coverage --coverageReporters=lcov

# Python
pytest --cov=src --cov-report=lcov:coverage/lcov.info

# Java (Maven + JaCoCo)
mvn test jacoco:report
```

Then:

```
/tdd-coach Analyze the coverage gaps in this LCOV report. Target is 80% line coverage.
Classify gaps as P0 (critical), P1 (core logic), or P2 (low-risk). Generate test stubs
for P0 gaps only. Framework: Pytest.

[paste contents of coverage/lcov.info here]
```

---

## 4. Red-Green-Refactor cycle

TDD is three phases run in a tight loop. Do one requirement at a time.

### Phase: RED

```
/tdd-coach Write a single failing Jest test for this requirement. Do NOT write any
implementation -- just the test. Explain why it will fail and what stub code I need.

Requirement: email validation -- must contain @ and a domain with at least
one dot after the @. Invalid emails should throw an InvalidEmailError.
Framework: Jest, TypeScript.
```

Run it, confirm it fails at the assertion, then move to GREEN.

### Phase: GREEN

```
/tdd-coach My tests are failing. Write the MINIMUM implementation to make them pass --
no extra logic, no early abstraction. Just enough to go green.

[paste failing tests and error output]
```

### Phase: REFACTOR

```
/tdd-coach All tests are green. Suggest refactoring improvements for this implementation.
Keep all tests green -- do not change any test-visible behaviour.

[paste current implementation]
```

Commit after each GREEN. Then start RED again for the next requirement.

---

## 5. Test categories / tags

The skill annotates every error, edge, and boundary test so you can filter and report on them. Happy path tests are left untagged.

| Tag | When to use |
|-----|-------------|
| `negative` | Raises exception / returns error / rejects invalid input |
| `edge` | Unusual but valid input -- null, empty string, zero, max int, unicode |
| `boundary` | Value at the exact edge of a rule -- limit-1, limit, limit+1 |

---

## 6. Review existing test quality

```
/tdd-coach Score this test file on isolation, assertion quality, naming, and coverage breadth.
Suggest improvements.

[paste test file contents]
```

---

## 7. Generate fixtures and mocks

```
/tdd-coach Generate realistic test fixtures for a User entity with these fields:
id (UUID), email, name, role (ADMIN/USER/GUEST), createdAt, lastLogin.
Include: valid fixture, edge cases (empty name, future dates), boundary values.
Framework: Pytest
```

---

## 8. Legacy code -- characterisation tests

```
/tdd-coach Write characterisation tests for this legacy function. I don't know what it's
supposed to do -- just lock in the current behaviour so I can refactor safely.

[paste legacy function]
```

---

## 9. Framework migration

```
/tdd-coach Convert these JUnit 4 tests to JUnit 5. Replace @RunWith(MockitoJUnitRunner.class)
with @ExtendWith(MockitoExtension.class), @Before with @BeforeEach, @Test(expected=...)
with assertThrows.

[paste JUnit 4 tests]
```
