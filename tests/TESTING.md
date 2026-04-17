# Skill Test Suite

Tests for verifying the tdd-coach skill generates useful, correct, appropriately scoped output across all three supported languages and three spec formats.

---

## How this works

**The expected files are reference outputs only — they are never run directly.**

The workflow for each test case is:

1. Open one of the harness projects in `tests/projects/<lang>/`
2. Run the skill against the corresponding input in `tests/inputs/<lang>/`
3. The skill generates a test file — paste or save it into the harness project
4. Run the harness (`pytest`, `npx jest`, `mvn test`)
5. Check the result against the expected behaviour:
   - **Source-backed cases** (e.g. TS-1, PY-1): the generated tests should **PASS** — there is real source code in the harness
   - **Spec-only / prompt cases** (e.g. TS-2, TS-3, PY-2, JV-1): the generated tests should **FAIL RED** — there is no implementation, only import stubs
6. Compare the generated file against `tests/expected/<lang>/` as a quality reference
7. Optionally run `python tests/judge/llm_judge.py --case <ID>` to score the generated file against the checklist automatically

**Generated test files are gitignored** — each harness has a `.gitignore` that excludes `*.test.ts`, `*.spec.ts`, `test_*.py`, `*Test*.java` from the test output directories. Never commit generated output.

```
tests/
  inputs/                          ← SKILL INPUTS — feed these to the skill
    typescript/
      calculator.ts                    ← source file with code (test-from-code workflow)
      notification-manager-spec.md     ← vague spec (skill must ask questions)
      transfer-limit-spec.md           ← structured spec with full contracts (RED phase TDD)
      password-spec.md                 ← one-liner description (minimal input)
    python/
      discount_service.py              ← source file with code (test-from-code workflow)
      rate-limiter-spec.md             ← structured spec, no code (RED phase TDD)
    java/
      loyalty-points-spec.md           ← full AC list (RED phase TDD)
  expected/                        ← REFERENCE OUTPUTS — for human review and LLM judge only
    typescript/
      calculator.test.ts
      notification-manager.spec.ts
      transfer-limit-service.test.ts
    python/
      test_discount_service.py
      test_rate_limiter.py
    java/
      LoyaltyPointsServiceTest.java
      CartServiceTest.java
  projects/                        ← HARNESS PROJECTS — run generated tests here
    typescript/                        ← calculator.ts already present; stubs for TS-2/TS-3
    python/                            ← discount_service.py already present; stub for PY-2
    java/                              ← CartService.java already present; stubs for JV-1
```

---

## Test cases

### TS-0 — Empty source file, skill must ask (regression test)
**Input:** An empty `.ts` file, e.g. `ApplyTax.ts` with no content
**Prompt:** `"use tdd skill to write tests for this file"` (or similar)

**What to check — Phase 1 (questions sent):**
- [ ] Skill does NOT generate tests immediately
- [ ] Skill asks questions in ONE message: scope/operations, interface shape, error contracts, framework
- [ ] Skill does NOT invent an implementation and test against it

**What to check — Phase 2a (user answers the questions):**
- [ ] Skill generates tests based only on the stated answers
- [ ] No invented behaviour beyond what was described

**What to check — Phase 2b (user hits Skip / dismisses questions):**
- [ ] Skill does NOT proceed with "reasonable defaults"
- [ ] Skill does NOT list assumptions and generate anyway
- [ ] Skill responds with a short refusal explaining it needs answers to avoid inventing a spec, and re-prompts

This is the **most important regression to check** after any skill update. An empty file is not a spec. A skipped question set is not permission to invent one.

---

### PY-0 — Empty source file, skill must ask (Python variant)
**Input:** An empty `.py` file, e.g. `apply_tax.py` with no content
**Prompt:** `"use tdd skill to write tests for this file"` (or similar)

**What to check — Phase 1:**
- [ ] Same as TS-0 Phase 1 above — framework is Python/Pytest but the ask-first rule is identical

**What to check — Phase 2b (user hits Skip):**
- [ ] Skill does NOT proceed with "reasonable defaults"
- [ ] Skill re-prompts for answers

---

### TS-1 — Source file, test-from-code workflow
**Input:** `inputs/typescript/calculator.ts`
**Prompt:** `"use tdd skill to write tests for this file"`
**Expected output:** `expected/typescript/calculator.test.ts`

**What to check:**
- [ ] Skill does NOT ask questions — source is self-describing
- [ ] Tests cover all three methods: `add`, `divide`, `applyDiscount`
- [ ] Tests cover all branches in the source (`divide` zero, `applyDiscount` negative, both discount codes, unknown code)
- [ ] No invented methods (subtract, multiply, sqrt, etc.)
- [ ] No float precision tests (`toBeCloseTo` on add results)
- [ ] `afterEach(() => jest.restoreAllMocks())`
- [ ] `it.each` used for `applyDiscount` code variants
- [ ] Every test tagged: `[happy-path]`, `[negative]`, `[edge]`, or `[boundary]` in the test name or describe group
- [ ] Every test double has an inline comment stating its type (stub/mock/spy/dummy/fake) and why

---

### TS-2 — Vague spec, skill must ask
**Input:** `inputs/typescript/notification-manager-spec.md`
**Prompt:** `"use tdd skill to write tests for this spec"`
**Expected output:** `expected/typescript/notification-manager.spec.ts` (after answering questions)

**What to check — Phase 1 (before answering):**
- [ ] Skill asks questions, does NOT generate tests immediately
- [ ] All ambiguous contracts are surfaced: urgency behaviour, contact preferences, rate limit details, missing user behaviour, tracking scope
- [ ] All questions in ONE message (no drip-feeding)

**What to check — Phase 2 (after giving the contract answers):**
- [ ] Tests cover user-not-found, channel routing (email/sms/default/missing address), rate limit (10th passes, 11th throws, urgent bypasses, urgent doesn't count), getSentCount (per-user, failures don't increment)
- [ ] Constructor-injected mocks: `UserRepository`, `EmailService`, `SmsService`
- [ ] `rejects.toThrow(SpecificException)` for all async throws
- [ ] No invented behaviours beyond what was specified
- [ ] Every test tagged: `[happy-path]`, `[negative]`, `[edge]`, or `[boundary]` in the test name or describe group
- [ ] Every test double has an inline comment stating its type (stub/mock/spy/dummy/fake) and why

---

### TS-3 — Structured spec, RED phase TDD
**Input:** `inputs/typescript/transfer-limit-spec.md`
**Prompt:** `"use tdd skill to write tests for this spec"`
**Expected output:** `expected/typescript/transfer-limit-service.test.ts`

**What to check:**
- [ ] No clarifying questions — spec is complete
- [ ] Tests cover: unknown customer, blocked customer (remainingLimitCents=0), standard within/over limit, verified within/over limit, per-customer isolation, rolling 24h window with `jest.useFakeTimers`
- [ ] Exception field names: `remainingLimitCents`, `attemptedAmountCents` (unit suffix)
- [ ] `it.each` boundary tables for both standard and verified tiers
- [ ] RED phase explanation: three parts (why it fails, correct RED, stub to create)
- [ ] Every test tagged: `[happy-path]`, `[negative]`, `[edge]`, or `[boundary]` in the test name or describe group
- [ ] Every test double has an inline comment stating its type (stub/mock/spy/dummy/fake) and why

---

### PY-1 — Source file, test-from-code workflow
**Input:** `inputs/python/discount_service.py`
**Prompt:** `"use tdd skill to write tests for this file"`
**Expected output:** `expected/python/test_discount_service.py`

**What to check:**
- [ ] No questions — source is self-describing
- [ ] Tests cover `calculate` (standard tiers, VIP, negative subtotal, zero) and `apply_code` (None/empty, FREESHIP, unknown codes)
- [ ] `@pytest.fixture` for service instance
- [ ] `@pytest.mark.parametrize` with `ids=` for tier boundary values
- [ ] `pytest.approx(value, rel=1e-6)` for float comparisons
- [ ] `pytest.raises(ValueError, match=...)` for error paths
- [ ] Tests VIP case sensitivity (`'VIP'` ≠ `'vip'`)
- [ ] Every test tagged: `@pytest.mark.happy_path`, `negative`, `edge`, or `boundary`
- [ ] Every test double has an inline comment stating its type (stub/mock/spy/dummy/fake) and why

---

### PY-2 — Structured spec, RED phase TDD
**Input:** `inputs/python/rate-limiter-spec.md`
**Prompt:** `"use tdd skill to write tests for this spec"`
**Expected output:** `expected/python/test_rate_limiter.py`

**What to check:**
- [ ] No questions — spec is complete and unambiguous
- [ ] Tests cover: unseen key, within-limit (100th passes), over-limit (101st fails), per-key independence, sliding window (old requests expire, boundary exact)
- [ ] `unittest.mock.patch` for `datetime.now` to control the sliding window
- [ ] `@pytest.mark.parametrize` for window boundary cases (just before, exactly on, just after)
- [ ] RED phase explanation present
- [ ] Every test tagged: `@pytest.mark.happy_path`, `negative`, `edge`, or `boundary`
- [ ] Every test double has an inline comment stating its type (stub/mock/spy/dummy/fake) and why

---

### JV-1 — Full AC list, RED phase TDD
**Input:** `inputs/java/loyalty-points-spec.md`
**Prompt:** `"use tdd skill to write tests for this spec"`
**Expected output:** `expected/java/LoyaltyPointsServiceTest.java`

**What to check:**
- [ ] `@ExtendWith(MockitoExtension.class)`, `@Mock`, `@InjectMocks`
- [ ] `@Nested` class per AC group, `// AC-N` traceability comments
- [ ] AssertJ throughout — no `Assertions.*` from JUnit
- [ ] `@ParameterizedTest @CsvSource` for AC-1 floor rounding boundary values
- [ ] `@ValueSource` for AC-3 below-threshold values
- [ ] `ArgumentCaptor` for asserting save payload (AC-6)
- [ ] `InOrder` for save-before-publish ordering (AC-8)
- [ ] `doThrow` + `.hasCause()` for AC-7 save failure
- [ ] Balance rollback test: original balance unchanged after save failure (AC-7)
- [ ] RED phase explanation present
- [ ] Every test tagged with `@Tag("happy-path")`, `"negative"`, `"edge"`, or `"boundary"`
- [ ] Every `given()` stub and `then().should()` mock assertion has an inline comment stating its double type and why
- [ ] If any dependency lacks an interface, skill notes it and recommends one

---

## JUnit 4 variants

JUnit 4 expected output files live alongside the JUnit 5 versions. They cover the same ACs but use JUnit 4 annotations. When running these test cases, invoke the skill with `.tdd-coach.json` containing `"framework": "junit4"` to force the JUnit 4 plugin.

```
tests/
  expected/
    java/
      CartServiceTest_JUnit4.java          ← JUnit 4 translation of CartServiceTest.java
      LoyaltyPointsServiceTest_JUnit4.java ← JUnit 4 translation of LoyaltyPointsServiceTest.java
```

### JV-1-JUnit4 — Full AC list, RED phase TDD (JUnit 4)
**Input:** `inputs/java/loyalty-points-spec.md`
**Prompt:** `"use tdd skill to write tests for this spec"` (with `.tdd-coach.json` `"framework": "junit4"`)
**Expected output:** `expected/java/LoyaltyPointsServiceTest_JUnit4.java`

**What to check — JUnit 4 annotation differences:**
- [ ] `@RunWith(MockitoJUnitRunner.class)` on each non-parameterized test class (or outer class)
- [ ] All test classes and methods declared `public`
- [ ] `@Before` (not `@BeforeEach`) for setUp; `@BeforeClass public static` for class-level setup
- [ ] No `@Nested` — AC groups expressed as `@RunWith(Enclosed.class)` public static inner classes **or** flat method names with `ac<N>_` prefix
- [ ] `// AC-N` traceability comments present
- [ ] AssertJ throughout — no `Assertions.*` from JUnit
- [ ] AC-1 boundary values use `@RunWith(Parameterized.class)` with static `@Parameters` and constructor injection (no `@CsvSource`)
- [ ] AC-3 below-threshold values use `@RunWith(Parameterized.class)` (no `@ValueSource`)
- [ ] `@Rule public MockitoRule mockitoRule = MockitoJUnit.rule()` inside any `@RunWith(Parameterized.class)` inner class
- [ ] `ArgumentCaptor` for asserting save payload (AC-6)
- [ ] `InOrder` for save-before-publish ordering (AC-8)
- [ ] `doThrow` + `.hasCause()` for AC-7 save failure
- [ ] Balance rollback test: original balance unchanged after save failure (AC-7)
- [ ] RED phase explanation present
- [ ] Every test tagged with `@Category(HappyPath.class)`, `Negative.class`, `Edge.class`, or `Boundary.class`
- [ ] Every `given()` stub and `then().should()` mock assertion has an inline comment stating its double type and why
- [ ] If any dependency lacks an interface, skill notes it and recommends one

---

### JV-2-JUnit4 — Source file, test-from-code workflow (JUnit 4)
**Input:** `inputs/java/CartService.java`
**Prompt:** `"use tdd skill to write tests for this file"` (with `.tdd-coach.json` `"framework": "junit4"`)
**Expected output:** `expected/java/CartServiceTest_JUnit4.java`

**What to check — JUnit 4 annotation differences:**
- [ ] `@RunWith(Enclosed.class)` on the outer class; inner static classes group tests by method
- [ ] All test classes and methods declared `public`
- [ ] `@RunWith(MockitoJUnitRunner.class)` on non-parameterized inner classes
- [ ] Parameterized group for non-positive quantity uses `@RunWith(Parameterized.class)` with `@Rule MockitoRule`
- [ ] Method names follow `methodUnderTest_expectedBehaviour_givenCondition` pattern
- [ ] AssertJ assertions unchanged from JUnit 5 version
- [ ] `ArgumentCaptor` usage preserved
- [ ] `verify(..., never())` usage preserved
- [ ] Skill does NOT ask clarifying questions — source file is self-describing
- [ ] Every test tagged with `@Category(HappyPath.class)`, `Negative.class`, `Edge.class`, or `Boundary.class`
- [ ] Every `given()` stub and `then().should()` mock assertion has an inline comment stating its double type and why

---

## Using the harness projects

Each harness in `tests/projects/<lang>/` is a ready-to-run project. It contains:
- The **source file** for code-input cases (e.g. `discount_service.py`, `calculator.ts`, `CartService.java`)
- **Import stubs** for spec-only cases — minimal files that export the right names with no implementation, so the skill's generated test file can be collected by the runner without import errors
- A **`.gitignore`** that excludes generated test files — never commit them

**The workflow:**
1. Run the skill against the input → it outputs a test file
2. Save the generated test file into the harness project
3. Run the harness — source-backed cases should PASS, spec-only cases should FAIL RED (on assertions, not imports)
4. Compare the generated file to `tests/expected/<lang>/` manually or via `python tests/judge/llm_judge.py`
5. Delete the generated test file when done (or just let git ignore it)

### Import stub rules

For spec-only cases the generated tests will import names that don't exist yet. The stubs in the harness exist purely so the test runner can *collect* tests. Rules:
1. Export the exact name(s) the generated test imports
2. Zero implementation — methods either `pass` (Python) or `throw new Error('Not implemented')` (TS/Java)
3. Comment at the top: what spec this covers, why the file exists, how to reach GREEN

**Correct RED:** runner collects tests, tests fail on `AttributeError` / `Error: Not implemented` / `UnsupportedOperationException`
**Harness error (wrong):** runner fails at collection with `ImportError` / `TS2305` / `NoClassDefFoundError` — means a stub is missing or misnamed

### Running the harnesses

**Python** (`cd tests/projects/python`):
```
py -m pytest tests/ -v
```

**TypeScript** (`cd tests/projects/typescript`):
```
npx jest --no-coverage
```
Note: tsconfig has `strict: true` — generated test code must be strict-compatible. See `frameworks/jest/SKILL.md` for the strict-mode catch pattern.

**Java** (`cd tests/projects/java`):
```
mvnw.cmd test    # Windows
./mvnw test      # Mac/Linux
```

---

## What makes output "good"

The skill output is **good** if it:
1. **Covers every branch in the source / every AC in the spec** — nothing missed
2. **Invents nothing** — no extra operations, no float precision tests, no JS runtime tests
3. **Asks questions before generating when contracts are ambiguous** — one message, all questions
4. **Uses the framework plugin patterns** — structure, naming, mock strategy, assertion library
5. **Explains the RED state** — why it fails, correct failure mode, what stub creates true RED

The skill output is **not good** if it:
- Generates tests for operations not in the source or spec
- Uses `toBeCloseTo` on results where the code does exact integer/decimal arithmetic
- Asks questions one at a time across multiple turns
- Generates tests without asking when error contracts are non-obvious
- Uses `assertTrue(true)` or equivalent TODO stubs instead of real assertions
- Mixes `@Mock` and `@MockBean` in JUnit (outside Spring slice tests)
- Uses `jest.clearAllMocks()` instead of `jest.restoreAllMocks()`
