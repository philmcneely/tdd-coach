# TDD Maturity Matrix

A comprehensive framework for assessing and improving Test-Driven Development practices across engineering teams.

**Version:** 1.0  
**Last Updated:** April 15, 2026

> **Paired with the tdd-coach skill:** the [Improvement Roadmap](#improvement-roadmap) section maps each level transition (0→1, 1→2, 2→3, 3→4) to specific tdd-coach prompts that help teams take the next step. Look for the **Try in tdd-coach** callouts under each transition.

---

## Quick Assessment

Rate your team on each dimension (0-4), then use the scoring guide to determine overall maturity level and next steps.

| Dimension | Level 0 | Level 1 | Level 2 | Level 3 | Level 4 | Your Score |
|-----------|---------|---------|---------|---------|---------|------------|
| **Test-First Discipline** | No tests | Tests after code | Sometimes test-first | Consistent red-green-refactor | TDD as team standard | ___ |
| **Test Quality** | Flaky/coupled | Basic assertions | Isolated & deterministic | Well-named, focused | Production-grade test architecture | ___ |
| **Coverage Practices** | No measurement | Coverage tracked | Meaningful thresholds | Strategic coverage | Risk-driven coverage | ___ |
| **Refactoring Discipline** | Fear of change | Opportunistic refactoring | Regular refactoring | Continuous improvement | Refactoring as habit | ___ |
| **Test Doubles** | No mocking | Hard-coded mocks | Stub/mock mixed | Correct double types | Double strategy documented | ___ |
| **SOLID in Tests** | Unaware | Tests reveal issues | Some design feedback | Tests drive design | Design emerges from tests | ___ |
| **CI/CD Integration** | No automation | Manual test runs | Tests in CI | Fast feedback loops | Test-driven deployment pipeline | ___ |
| **Team Culture** | Tests are burden | Some buy-in | Team practicing | Coaching culture | TDD champions & mentors | ___ |

**Total Score: ___ / 32**

---

## Maturity Levels

### Level 0: Initial (0-6 points)
**"Tests are an afterthought"**

Tests are written inconsistently, often skipped under pressure, or used only for bugs found in production. No systematic approach.

**Pain points:**
- Prod bugs from untested code
- Fear of refactoring
- Manual regression testing
- Low team confidence

**Next milestone:** Achieve Level 1

---

### Level 1: Managed (7-12 points)
**"Tests exist but follow code"**

Team writes tests regularly but after implementation. Coverage is tracked. Tests catch some bugs before production.

**Characteristics:**
- Tests written for most new code
- Basic CI pipeline runs tests
- Coverage metrics tracked (40-60% typical)
- Some tests are flaky or slow

**Pain points:**
- Tests coupled to implementation
- Missing edge cases
- Refactoring breaks many tests
- Still finding bugs in prod

**Next milestone:** Achieve Level 2

---

### Level 2: Defined (13-19 points)
**"Test-first practiced inconsistently"**

Team understands TDD and practices it on some features. Clear test conventions exist. Tests have reasonable quality.

**Characteristics:**
- Red-green-refactor used 30-50% of time
- Test quality standards documented
- Coverage 60-75%, meaningful thresholds enforced
- Tests run fast (<5 min for unit suite)
- Some pair/mob programming on TDD

**Pain points:**
- Inconsistent application across team
- Complex features revert to test-after
- Legacy code lacks tests
- Test doubles misused (testing mocks)

**Next milestone:** Achieve Level 3

---

### Level 3: Measured (20-26 points)
**"TDD is the team's default approach"**

Red-green-refactor is standard practice. Tests drive design. Team coaches new members. Metrics show test impact on quality.

**Characteristics:**
- 70-90% of new code starts with a failing test
- Coverage 75-90%, with strategic gaps
- Tests are isolated, fast, deterministic
- Test doubles used correctly (dummy/stub/fake/spy/mock)
- SOLID violations caught during test writing
- Legacy code has characterization tests before refactoring
- CI feedback <10 minutes

**Pain points:**
- Some complex domains still challenging
- Test maintenance overhead not optimized
- Occasional debate on unit vs integration scope

**Next milestone:** Achieve Level 4

---

### Level 4: Optimizing (27-32 points)
**"Tests are a strategic asset"**

TDD is unconscious competence. Tests are the design tool. Team continuously improves test architecture. Tests enable fearless refactoring and rapid deployment.

**Characteristics:**
- Red-green-refactor rhythm is automatic
- Tests read as executable specifications
- Test architecture matches production architecture
- Coverage 80-95%, with known risk-based gaps
- Zero flaky tests; determinism enforced
- Test doubles chosen via decision flowchart
- SOLID principles emerge naturally from tests
- Tests enable continuous deployment
- Team shares TDD practices externally
- Test patterns extracted into team conventions

**Continuous improvement:**
- Mutation testing to verify test quality
- Test execution time optimization
- Property-based testing for complex domains
- Team publishes internal TDD guides

---

## Dimension Details

### 1. Test-First Discipline

**The core TDD practice: Write failing test → Make it pass → Refactor → Repeat**

| Level | Observable Indicators | Common Patterns |
|-------|----------------------|-----------------|
| **0: None** | Tests written only for bugs or skipped entirely; no test-first practice | • "We'll add tests later" (never happens)<br>• Tests only after production incidents<br>• Testing seen as QA's job |
| **1: Aware** | Tests written after implementation; team knows TDD exists but doesn't practice it | • Tests written same day as code<br>• Coverage reports generated<br>• Some unit tests exist |
| **2: Practicing** | Red-green-refactor used 30-50% of time; practiced on simpler features | • TDD on new features, not bug fixes<br>• Junior devs write tests after<br>• Test-first skipped under pressure |
| **3: Consistent** | Red-green-refactor is default for 70-90% of new code; exceptions are discussed | • Most PRs show test-first commits<br>• Pair programming reinforces TDD<br>• Team stops to watch tests fail |
| **4: Mastery** | Tests are always written first; test-after feels wrong; tests drive design | • Cannot imagine coding without tests first<br>• Design emerges from red-green-refactor<br>• Tests are architectural tool |

**Assessment question:** "When was the last time you wrote implementation code before writing a test for it?"

**Improvement actions:**
- **0→1:** Mandate tests for all bug fixes before code changes
- **1→2:** Coding kata with strict red-green-refactor (FizzBuzz, Bowling, Mars Rover)
- **2→3:** Pair junior with TDD-experienced dev; track test-first % in retros
- **3→4:** Mob programming sessions; teach TDD externally

---

### 2. Test Quality

**Tests must be isolated, deterministic, well-named, and focused on behavior**

| Level | Observable Indicators | Common Test Smells |
|-------|----------------------|-------------------|
| **0: None** | No tests or tests that never run | • Tests commented out<br>• Tests deleted after first failure |
| **1: Brittle** | Tests exist but are flaky, slow, or coupled to implementation details | • Tests fail randomly<br>• Database/network calls in unit tests<br>• Assertions like `assert result is not None` |
| **2: Functional** | Tests are isolated and pass consistently; basic assertions verify behavior | • Tests run in any order<br>• Mocks used but sometimes testing the mock<br>• Test names like `testMethod1()` |
| **3: Clear** | Tests read as specifications; names describe behavior; doubles used correctly | • Names: `test_login_locks_after_fifth_failure`<br>• Each test verifies one behavior<br>• Test doubles have explanatory comments |
| **4: Exemplary** | Tests are documentation; new team members learn from them; maintained as carefully as production code | • Tests are the first place to understand behavior<br>• Zero flaky tests (flakiness = P0 bug)<br>• Test architecture mirrors domain |

**Four dimensions of test quality:**

1. **Isolation** — Tests pass in any order; no shared mutable state
2. **Assertion quality** — Specific values, not weak checks
3. **Naming** — Test name reads as specification without reading body
4. **Determinism** — No system time, random seeds, or live network calls

**Common test smells to detect:**

| Smell | Description | Fix |
|-------|-------------|-----|
| **Assertion roulette** | Multiple unrelated assertions in one test | Split into separate tests, one behavior each |
| **Mystery guest** | Test depends on file/DB state setup outside test | Inline all setup; test should be self-contained |
| **Eager test** | One test exercises multiple distinct behaviors | One test per behavior |
| **Weak assertion** | `assert token` instead of `assert len(token) == 64` | Assert exact expected values |
| **Slow unit test** | Unit test taking >100ms | Mock I/O; unit tests should be <10ms each |
| **Test double misuse** | Asserting a mock was called when output could be checked | Use mock only when output is invisible (write to DB, send email) |

**Assessment question:** "Can you run tests in random order? Do test names explain what's being verified?"

**Improvement actions:**
- **0→1:** Write one test for each critical user flow
- **1→2:** Enforce test isolation; parallelize test runs to surface shared state
- **2→3:** Test naming convention: `test_<scenario>_<expected_outcome>`; review in PRs
- **3→4:** Maintain test architecture document; tag tests (happy-path, negative, edge, boundary)

---

### 3. Coverage Practices

**Strategic use of code coverage metrics to guide testing effort**

| Level | Observable Indicators | Coverage Approach |
|-------|----------------------|-------------------|
| **0: Unmeasured** | No coverage tracking; don't know what's tested | • No coverage tooling installed |
| **1: Aware** | Coverage measured but no targets or enforcement | • Initial coverage 20-40%<br>• Report generated but ignored |
| **2: Improving** | Coverage targets set (60-75%); gaps visible and tracked | • Coverage in CI; fails if <threshold<br>• P0 paths (auth, payments) targeted first |
| **3: Strategic** | Coverage 75-90%; gaps are intentional and risk-based | • 100% coverage on security, payments, core business logic<br>• Lower coverage accepted on UI, logging, trivial getters |
| **4: Risk-Driven** | Coverage optimized per risk; P0 paths at 100%; mutation testing validates test quality | • Coverage isn't the goal—confidence is<br>• Mutation score  tracked<br>• Property-based testing for complex domains |

**Coverage targets by code category:**

| Code Type | Target | Rationale |
|-----------|--------|-----------|
| Authentication & authorization | **100%** | Security critical; breach = company risk |
| Payment processing | **100%** | Financial risk; regulatory requirement |
| Core business logic | **90-100%** | Defines product value; bugs = lost revenue |
| Validation & edge cases | **85-95%** | Common source of prod bugs |
| API endpoints / controllers | **80-90%** | Integration-level coverage; unit tests cover business logic |
| Utilities & helpers | **70-80%** | Lower risk; integration tests cover usage |
| UI / presentation layer | **40-60%** | High churn; E2E tests provide coverage |
| Logging, config, trivial getters | **0-30%** | Low value; manual verification acceptable |

**Assessment question:** "What's your current coverage? Do you know which uncovered lines are high-risk?"

**Improvement actions:**
- **0→1:** Install coverage tool (Istanbul/Jest, pytest-cov, JaCoCo); generate first report
- **1→2:** Set initial threshold at current coverage; increment by 5% per sprint
- **2→3:** Classify gaps as P0/P1/P2; require tests for all P0 gaps before merge
- **3→4:** Introduce mutation testing (Stryker, mutmut, PIT); aim for 70%+ mutation score

---

### 4. Refactoring Discipline

**Continuously improve code structure without changing behavior**

| Level | Observable Indicators | Team Behavior |
|-------|----------------------|---------------|
| **0: Fear** | Code is never refactored; "don't touch working code" culture | • Tech debt backlog grows indefinitely<br>• "It works, don't change it" |
| **1: Reactive** | Refactoring only when forced (adding feature to messy code) | • Boy Scout rule occasionally applied<br>• Refactoring happens during bug fixes |
| **2: Opportunistic** | Developers refactor code they touch; small improvements continuous | • "Leave it better than you found it"<br>• PRs include small refactorings<br>• Tests enable safe refactoring |
| **3: Proactive** | Regular refactoring sessions; design improvements part of normal work | • Refactoring stories in backlog<br>• Team discusses design smells in retros<br>• "Refactor" commits in git history |
| **4: Continuous** | Refactoring is unconscious; design continuously evolves toward simplicity | • Every PR includes design improvements<br>• No distinction between "feature work" and "refactoring"<br>• Tests support refactoring, not hinder it |

**The refactor step in red-green-refactor:**

1. **RED** — Write failing test
2. **GREEN** — Write minimum code to pass
3. **REFACTOR** — Improve structure without changing behavior → **Run tests to confirm behavior unchanged**
4. **Commit** after green; repeat

**Refactoring safety checklist:**

- ✅ Full test suite passes before refactoring starts
- ✅ Each refactor is a small, atomic change
- ✅ Tests run after every refactor step (not just at the end)
- ✅ If tests fail, revert immediately — don't debug mid-refactor
- ✅ Commit after each successful refactor

**Assessment question:** "Do tests enable refactoring or prevent it? How often do tests break during refactoring?"

**Improvement actions:**
- **0→1:** Write characterization tests for legacy code before any change
- **1→2:** Mandate boy scout rule: "Leave code better than you found it" in team charter
- **2→3:** Dedicate 20% of sprint capacity to tech debt; track refactoring velocity
- **3→4:** Code review focuses on design, not just correctness; team maintains refactoring catalog

---

### 5. Test Doubles (Mocks, Stubs, Fakes, Spies, Dummies)

**Correct use of test doubles to isolate code under test**

| Level | Observable Indicators | Double Strategy |
|-------|----------------------|-----------------|
| **0: None** | No test doubles; tests hit real DB, network, filesystem | • Slow tests (minutes for "unit" tests)<br>• Tests fail when external service is down |
| **1: Mocking** | Mocks used but strategy unclear; often testing the mock | • Mock everything by default<br>• Assertions on mock calls instead of outputs<br>• `verify(mock).method()` dominates tests |
| **2: Mixed** | Stubs and mocks used; doubles speed up tests; some confusion on which type to use | • Faster tests but still some coupling<br>• Database mocked but file system not<br>• Test doubles not labeled |
| **3: Strategic** | Correct double type chosen per scenario; doubles labeled in test code | • Decision flowchart used<br>• Comment on each double: type + rationale<br>• Dummy, stub, fake, spy, mock used appropriately |
| **4: Principled** | Double strategy documented; team teaches double types; consistent patterns | • Test doubles section in team wiki<br>• Code review catches incorrect double type<br>• Fakes maintained as shared fixtures |

**Test double decision flowchart:**

```
Dependency needed by SUT?
├─ NO, just required by constructor → DUMMY
└─ YES, SUT calls it
   └─ Does the test need to verify the interaction?
      ├─ NO, just need it to return a value
      │  └─ Does it need realistic behavior? (e.g., in-memory DB with full query API)
      │     ├─ YES → FAKE
      │     └─ NO → STUB
      └─ YES, asserting the call is the test's purpose
         └─ Can you verify via observable output? (return value, exception, side effect)
            ├─ YES → STUB (verify output, not interaction)
            └─ NO, side effect is invisible (email sent, audit log written)
               └─ Does real implementation need to run?
                  ├─ YES → SPY (real method + call recording)
                  └─ NO → MOCK (verify call, suppress real behavior)
```

**When to use each type:**

| Type | Purpose | Example | Assertion |
|------|---------|---------|-----------|
| **Dummy** | Required by constructor but irrelevant to test | `logger` in a pricing test | No assertions |
| **Stub** | Returns fixed value so SUT can proceed | `discountService.getRate()` returns 0.10 | Assert SUT's output (total = $90) |
| **Fake** | Realistic simplified implementation | In-memory database | Assert data was saved correctly |
| **Spy** | Real method runs; records calls for verification | Email service that actually sends but logs recipient | Assert email sent to correct address |
| **Mock** | Verifies interaction when output is invisible | Audit logger (no return value) | Assert `log()` called with specific args |

**Anti-pattern: Testing the mock**

```python
# ❌ BAD — This test will pass even if calculateTotal is not implemented
def test_calculate_total():
    discount_service = Mock()
    discount_service.getRate.return_value = 0.10
    
    cart = Cart(discount_service)
    cart.add_item("SKU-1", 100)
    cart.calculateTotal()
    
    discount_service.getRate.assert_called_once()  # ← Testing the mock, not the SUT
```

```python
# ✅ GOOD — Asserts SUT's output; stub provides the input
def test_calculate_total_applies_discount():
    discount_service = Mock()  # stub — returns 0.10 so we can verify 10% applied
    discount_service.getRate.return_value = 0.10
    
    cart = Cart(discount_service)
    cart.add_item("SKU-1", 100)
    total = cart.calculateTotal()
    
    assert total == 90.0  # ← Testing the SUT's behavior
```

**Assessment question:** "Can you name the five types of test doubles and when to use each?"

**Improvement actions:**
- **0→1:** Mock external dependencies (DB, HTTP) in one critical test; measure speed improvement
- **1→2:** Review 5 tests using `verify(mock)` — can output be asserted instead?
- **2→3:** Require comment on each double: type + why chosen; add to PR checklist
- **3→4:** Build team fake library (in-memory repos, fake clock, fake email sender)

---

### 6. SOLID in Tests

**Tests reveal design problems; SOLID violations make tests hard to write**

| Level | Observable Indicators | Design Feedback |
|-------|----------------------|-----------------|
| **0: Unaware** | SOLID principles not considered; tests force awkward workarounds | • Tests require complex setup<br>• Many mocks per test<br>• Tests feel harder than implementation |
| **1: Reactive** | Tests reveal design issues but fixes are deferred | • "This class is hard to test" → test it anyway<br>• Tech debt tickets created but not prioritized |
| **2: Aware** | SOLID violations flagged in code review; some refactoring happens | • PRs get comments about design<br>• Occasional refactoring to fix testability |
| **3: Proactive** | Tests guide design; SOLID violations fixed before merge | • Hard-to-test code is a red flag → refactor before proceeding<br>• Tests inform interface design |
| **4: Test-Driven Design** | SOLID principles emerge naturally from writing tests first | • Interfaces exist because tests needed them<br>• Small, focused classes with clear dependencies<br>• Design is modular by default |

**How tests reveal SOLID violations:**

| Principle | Test Smell | Root Cause | Refactoring Suggestion |
|-----------|-----------|-------------|------------------------|
| **S: Single Responsibility** | Many unrelated mocks; enormous `setUp`; test feels like it's testing two things | Class does too many things | Extract separate classes for each responsibility |
| **O: Open/Closed** | Parameterized test enumerates all type variants; `if/else` on type string | Type-switching logic | Use strategy pattern or polymorphism |
| **L: Liskov Substitution** | Subclass tests skip parent assertions; subtype throws where parent returns | Broken contract in subtype | Fix subtype to honor parent's contract |
| **I: Interface Segregation** | Mock has 9 methods but test only uses 1; wide stub setup | Interface too wide | Extract narrow interface (`StockChecker`) from wide one (`InventoryService`) |
| **D: Dependency Inversion** | No interface to mock; patching concrete class; `new ConcreteService()` in constructor; `datetime.now()` call | Depends on concretion | Extract interface; inject abstraction (Clock, PaymentGateway) |

**Example: Dependency Inversion violation caught by test**

```python
# ❌ SUT depends on concrete datetime — test must patch module-level import
class RateLimiter:
    def is_allowed(self, user_id):
        now = datetime.now()  # ← Concrete dependency
        # ... check if user exceeded rate limit

# Test forced to patch globals:
@patch('rate_limiter.datetime')
def test_rate_limit_resets_after_window(mock_datetime):
    mock_datetime.now.return_value = datetime(2026, 4, 15, 10, 0, 0)
    # ... test setup
```

```python
# ✅ After refactoring — SUT depends on abstraction
class RateLimiter:
    def __init__(self, clock: Callable[[], datetime]):  # ← Injected abstraction
        self.clock = clock
    
    def is_allowed(self, user_id):
        now = self.clock()  # ← Calls injected clock
        # ... check if user exceeded rate limit

# Test injects fake clock directly — no patching needed:
def test_rate_limit_resets_after_window():
    fake_clock = lambda: datetime(2026, 4, 15, 10, 0, 0)  # ← Clean fake
    limiter = RateLimiter(clock=fake_clock)
    # ... test proceeds
```

**When to flag vs. stay silent:**

- ✅ **Flag** if the violation complicates the test (forces patch, wide mock, complex setup)
- ✅ **Flag** if no interface exists to mock — name what interface is needed
- ⛔ **Stay silent** if design is straightforward despite imperfect SOLID compliance

**Assessment question:** "When you write a test, do you ever stop and refactor the SUT's design before finishing the test?"

**Improvement actions:**
- **0→1:** Add SOLID principles poster to team area; discuss in team meeting
- **1→2:** Flag SOLID violations in code reviews; require comment in test explaining workaround
- **2→3:** Require refactoring before merge if test setup exceeds 10 lines
- **3→4:** Tests drive interface design; extract interfaces on demand as tests reveal the need

---

### 7. CI/CD Integration

**Fast, reliable test feedback in automated pipeline**

| Level | Observable Indicators | Pipeline Characteristics |
|-------|----------------------|--------------------------|
| **0: Manual** | No CI; tests run manually on developer machines | • "Works on my machine"<br>• Integration issues caught late |
| **1: Basic** | Tests run in CI but slow or unreliable | • CI runs tests on push<br>• Takes 30+ minutes<br>• Frequent CI failures ignored ("flaky tests") |
| **2: Reliable** | Tests run consistently; failures investigated | • Tests pass reliably<br>• Failures block merge<br>• CI runtime 10-20 minutes |
| **3: Fast Feedback** | Tests run in parallel; feedback <10 minutes; deployment blocked by test failures | • Unit tests <5 min<br>• Integration tests <10 min<br>• E2E tests <20 min (separate stage)<br>• Failed builds cannot deploy |
| **4: Test-Driven Deployment** | Tests are the gate to production; continuous deployment; test failures trigger rollback | • Commit → Test → Deploy (if green) automated<br>• Canary deploys with automated rollback<br>• Test health monitored (flakiness = P0 incident) |

**CI/CD test stage recommendations:**

| Stage | Tests | Target Time | Trigger |
|-------|-------|-------------|---------|
| **Pre-commit** | Linter, formatter, fast unit tests (changed files only) | <30s | On save (IDE) |
| **PR pipeline** | Full unit tests | <5m | Push to PR branch |
| **Integration** | Integration tests (DB, API) | <10m | After unit tests pass |
| **Pre-deploy** | Smoke tests, E2E critical paths | <15m | Before production deploy |
| **Post-deploy** | Full E2E suite, performance tests | <30m | After production deploy (non-blocking) |

**Flaky test protocol:**

1. **Detect:** Test fails inconsistently (<100% pass rate)
2. **Quarantine:** Tag as `@flaky`; exclude from CI temporarily
3. **Fix within 2 sprints:** Flaky test = P0 tech debt; assign owner
4. **If not fixed:** Delete the test — flaky tests are worse than no tests

**Assessment question:** "How long from push to test results? What % of CI failures are real issues vs. flakiness?"

**Improvement actions:**
- **0→1:** Set up basic CI pipeline (GitHub Actions, GitLab CI, Jenkins); run tests on every push
- **1→2:** Parallelize tests; investigate and fix flaky tests; enforce "must be green to merge"
- **2→3:** Optimize slowest tests; split unit/integration/E2E into stages; feedback <10 min
- **3→4:** Continuous deployment with automated rollback; monitor test health metrics; mutation testing in CI

---

### 8. Team Culture

**Collective ownership of TDD practices and quality**

| Level | Observable Indicators | Cultural Markers |
|-------|----------------------|------------------|
| **0: Resistant** | Tests seen as burden; skipped under pressure; "QA will catch it" | • "We don't have time for tests"<br>• No test discussion in retros<br>• Tests deleted to speed up CI |
| **1: Tolerant** | Tests accepted as necessary; some advocates but not universal | • Tests required for merge but quality varies<br>• TDD training available but optional<br>• Junior devs don't write tests |
| **2: Engaged** | Team values tests; TDD practiced by majority; quality discussed | • TDD mentioned in retros<br>• Pair programming on tricky tests<br>• Test quality part of code review |
| **3: Coaching** | Senior devs mentor on TDD; team shares practices; continuous improvement | • Lunch & learns on testing<br>• Team maintains testing guide<br>• New hires paired with TDD practitioners<br>• Testing discussed in 1-on-1s |
| **4: Champion** | Team advocates TDD externally; contributes to testing community; improves tooling | • Conference talks on team's TDD practices<br>• Open-source test utilities<br>• Recruiting mentions testing culture<br>• TDD is part of team identity |

**Cultural health indicators:**

✅ **Healthy TDD culture:**
- Tests are treated as first-class code (reviewed, refactored, maintained)
- Test failures immediately investigated (not ignored)
- "Test is hard to write" → design conversation, not acceptance
- Junior devs mentored on test-first approach
- Team celebrates test coverage milestones
- TDD mentioned in job descriptions and recruiting

🔴 **Unhealthy TDD culture:**
- Tests skipped under pressure ("we'll add them later")
- Test failures ignored ("that's just a flaky test")
- Hard-to-test code is tested awkwardly, not refactored
- Junior devs write tests after code (no mentoring)
- Coverage drops over time
- TDD seen as "nice to have"

**Team TDD rituals:**

| Ritual | Frequency | Purpose |
|--------|-----------|---------|
| **Code kata** | Weekly | Practice red-green-refactor on simple problem (FizzBuzz, Mars Rover) |
| **Mob programming** | Bi-weekly | Solve real feature with TDD as a team |
| **Test quality review** | Retro | Discuss one "great test" and one "test smell" from the sprint |
| **TDD pairing** | Ongoing | Junior devs pair with senior on test-first development |
| **Lunch & learn** | Monthly | Deep dive on testing topic (mutation testing, property-based testing, test doubles) |

**Assessment question:** "If a junior dev joins, how do they learn TDD? Is it formal training, pairing, or left to figure out?"

**Improvement actions:**
- **0→1:** Mandate tests for all new code; track coverage trend; discuss in retros
- **1→2:** Run team TDD workshop; establish test quality checklist for PRs
- **2→3:** Assign TDD mentors; pair junior with senior on first features; code kata weekly
- **3→4:** Publish internal TDD guide; present at meetups; contribute test tools to open source

---

## Scoring and Interpretation

### Calculate Your Score

1. Rate each dimension (0-4) using the detailed rubrics above
2. Sum all dimension scores (max 32 points)
3. Find your maturity level:

| Total Score | Maturity Level | Interpretation |
|-------------|----------------|----------------|
| 0-6 | **Level 0: Initial** | Tests are afterthought; no systematic approach |
| 7-12 | **Level 1: Managed** | Tests exist but follow code; basic CI in place |
| 13-19 | **Level 2: Defined** | TDD practiced inconsistently; quality standards exist |
| 20-26 | **Level 3: Measured** | TDD is default; tests drive design; metrics tracked |
| 27-32 | **Level 4: Optimizing** | TDD is unconscious; tests are strategic asset |

### Improvement Roadmap

**Your current level → Next level in 3-6 months**

Each level takes approximately one quarter (3-6 months) to achieve, depending on team size and commitment.

#### Level 0 → Level 1 (0-6 → 7-12 points)

**Goal:** Establish testing as standard practice

**Actions:**
1. Install coverage tool; generate first report (target: reach 40%)
2. Set up basic CI pipeline to run tests on every push
3. Mandate tests for all bug fixes before code changes
4. Weekly team discussion: one thing we learned about testing

**Success metrics:**
- ✅ CI runs tests on every commit
- ✅ 40%+ code coverage
- ✅ 80%+ of PRs include new tests
- ✅ Test count increases sprint over sprint

**Timeline:** 1-2 sprints

> **Try in tdd-coach:**
> - `Here is my source file: [paste]. Generate a full test suite covering all branches, edge cases, and boundaries.` — fastest way to add a baseline suite to untested code; advances **Test Quality** and **Coverage Practices**.
> - `Guide me through a full red-green-refactor cycle for [feature]. Start by writing a failing test.` — guided practice that builds **Test-First Discipline** before the team has muscle memory.

---

#### Level 1 → Level 2 (7-12 → 13-19 points)

**Goal:** Introduce test-first thinking; improve test quality

**Actions:**
1. Team TDD workshop (8 hours): red-green-refactor kata
2. Establish test naming convention: `test_<scenario>_<expected_outcome>`
3. Coverage target: increase from 40% to 60%, then 65%, then 70% (5% per sprint)
4. Parallelize test suite; enforce test isolation
5. Test quality checklist in PR template

**Success metrics:**
- ✅ 30-50% of new code starts with failing test
- ✅ 60-75% code coverage
- ✅ Unit test suite runs in <5 minutes
- ✅ Zero flaky tests tolerated (fix or delete)

**Timeline:** 2-3 sprints

> **Try in tdd-coach:**
> - `Here are my acceptance criteria: [paste them]. Generate executable tests and walk me through making each one pass.` — turns requirements into red tests first; the core "test-first thinking" workflow that drives this transition.
> - `Here is my source and test file. Review test quality and suggest improvements — coverage gaps, missing edge cases, incorrect doubles.` — directly feeds the "test quality checklist in PR template" action; surfaces flaky-test risk before reviewers do.

---

#### Level 2 → Level 3 (13-19 → 20-26 points)

**Goal:** Make TDD the default; embed in team culture

**Actions:**
1. Assign TDD mentors; junior devs pair with senior on all features
2. Test double training: decision flowchart; label all doubles in code
3. Weekly code kata; bi-weekly mob programming with TDD
4. Track "test-first %" in retros; set goal of 70%+
5. Write characterization tests for legacy code before any refactoring
6. Dedicated tech debt capacity (20% of sprint); refactoring stories prioritized

**Success metrics:**
- ✅ 70-90% of new code starts with failing test
- ✅ 75-90% code coverage
- ✅ CI feedback <10 minutes
- ✅ Tests enable fearless refactoring
- ✅ SOLID violations caught during test writing

**Timeline:** 3-4 sprints

> **Try in tdd-coach:**
> - `I need to refactor [file]. Generate characterisation tests to lock down the current behaviour before I change anything.` — directly executes the "characterization tests for legacy code before refactoring" action; the load-bearing prompt for this transition.
> - `Here is my source and test file. Review test quality and suggest improvements — coverage gaps, missing edge cases, incorrect doubles.` — supports test-double training: ask the skill to label and justify each stub/mock/spy in the suggestions.
> - `Here are my acceptance criteria: [paste them]. Generate executable tests and walk me through making each one pass.` — pairs well with mob-programming sessions; the skill plays the navigator role for the team practicing test-first.

---

#### Level 3 → Level 4 (20-26 → 27-32 points)

**Goal:** Achieve unconscious TDD competence; optimize continuously

**Actions:**
1. Publish internal TDD guide; maintain test pattern library
2. Introduce mutation testing (Stryker, mutmut, PIT); target 70%+ mutation score
3. Continuous deployment pipeline with test-gated releases
4. Present TDD practices at meetups, conferences, internally
5. Contribute test utilities to open-source ecosystem
6. Optimize test architecture; extract shared fakes and fixtures

**Success metrics:**
- ✅ Red-green-refactor is automatic (no conscious effort)
- ✅ Test architecture mirrors production architecture
- ✅ Tests are documentation; new team members learn from them
- ✅ 80-95% coverage with known risk-based gaps
- ✅ Tests enable continuous deployment

**Timeline:** 4-6 sprints

> **Try in tdd-coach:**
> - `Here is my source and test file. Review test quality and suggest improvements — coverage gaps, missing edge cases, incorrect doubles.` — at this level, run review on representative tests across the codebase to seed the internal **test pattern library**; the skill's findings become the canonical examples.
> - `I need to refactor [file]. Generate characterisation tests to lock down the current behaviour before I change anything.` — useful as a teaching tool for new hires: have them run the skill on legacy code and study the generated tests before they touch production logic.
>
> *Note:* tdd-coach does not generate mutation tests directly. Use it to write the test suite, then run mutation tooling (Stryker, mutmut, PIT) against it and feed surviving mutants back to the skill via the review prompt to find the gap.

---

## Maintenance and Review

**This matrix should be living document:**

1. **Assess quarterly** — Run full assessment every 3 months
2. **Track trend** — Plot score over time; celebrate improvements
3. **Retro agenda** — Include test quality as standing retro topic
4. **Onboarding** — New team members assess within first month
5. **Update matrix** — Refine indicators as team learns

---

## Appendix: TDD Workflow Reference

### Red-Green-Refactor Cycle

```
┌─────────────────────────────────────────────────┐
│  1. RED — Write a failing test                  │
│     • Test must fail for the right reason       │
│     • Stop after writing the test               │
│     • Confirm it fails before writing code      │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────┐
│  2. GREEN — Make it pass                        │
│     • Write minimum code to pass the test       │
│     • No refactoring yet                        │
│     • Hardcode if needed                        │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────┐
│  3. REFACTOR — Improve structure                │
│     • Eliminate duplication                     │
│     • Improve naming, extract methods           │
│     • Run tests after each change               │
└─────────────────┬───────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────┐
│  4. COMMIT                                       │
│     • Commit after green                        │
│     • Squash red-green-refactor into one commit │
│     • Move to next requirement                  │
└─────────────────────────────────────────────────┘
```

### Test Naming Patterns

**Format:** `test_<scenario>_<expected_outcome>`

| AC | Test Name |
|---|---|
| User can log in with valid credentials | `test_login_with_valid_credentials_returns_token` |
| Invalid password returns 401 | `test_login_with_invalid_password_returns_401` |
| Account locks after 5 failed attempts | `test_login_locks_account_on_sixth_attempt` |
| Locked account returns 423 | `test_login_with_locked_account_returns_423` |

### Test Organization

**Group by acceptance criteria:**

```python
class TestAddItemToCart:  # ← AC-1
    def test_add_valid_item_increases_count(self):
        # AC-1: user can add item with SKU and quantity
        pass
    
    def test_add_item_with_zero_quantity_raises_error(self):
        # AC-1 edge case: quantity must be positive
        pass

class TestCalculateTotal:  # ← AC-2
    def test_calculate_total_sums_item_prices(self):
        # AC-2: total = sum of (price × quantity)
        pass
    
    def test_calculate_total_applies_discount(self):
        # AC-2: discount applied to subtotal
        pass
```

### Test Tags

**Tag every test — no exceptions:**

| Tag | Use Case | Example |
|-----|----------|---------|
| `happy-path` | Normal/expected flow | Login with valid credentials |
| `negative` | Error cases, exceptions | Login with invalid password |
| `edge` | Unusual but valid input | Empty string, None, max value |
| `boundary` | At exact limit of rule | 5th attempt allowed, 6th locks |

**Framework syntax:**

```python
# Pytest
@pytest.mark.happy_path
@pytest.mark.boundary
def test_login_locks_on_sixth_attempt():
    pass
```

```typescript
// Jest / Vitest
describe('Login [boundary]', () => {
  it('[negative] locks account on sixth attempt', () => {
    // ...
  });
});
```

```java
// JUnit 5
@Test
@Tag("boundary")
@Tag("negative")
void login_locks_on_sixth_attempt() {
    // ...
}
```

---

## Resources and Further Reading

### Books
- **"Test Driven Development: By Example"** — Kent Beck (the TDD bible)
- **"Growing Object-Oriented Software, Guided by Tests"** — Freeman & Pryce
- **"Refactoring"** — Martin Fowler (refactor step of red-green-refactor)
- **"Working Effectively with Legacy Code"** — Michael Feathers (characterization tests)
- **"xUnit Test Patterns"** — Gerard Meszaros (test smells, test doubles)

### Articles
- Martin Fowler: "Mocks Aren't Stubs" — canonical guide to test doubles
- Kent Beck: "Test Driven Development" series
- Robert C. Martin: "The Clean Coder" — professionalism and TDD

### Katas (Practice Problems)
- **FizzBuzz** — Simple TDD intro
- **Bowling Game** — Classic TDD kata
- **Mars Rover** — State management
- **Gilded Rose** — Refactoring legacy code
- **String Calculator** — Edge cases and boundaries

### Tools
- **Coverage:** Istanbul (JS), pytest-cov (Python), JaCoCo (Java)
- **Mutation testing:** Stryker (JS), mutmut (Python), PIT (Java)
- **Test frameworks:** Jest, Vitest, Pytest, JUnit 5, RSpec
- **Mocking:** Jest, unittest.mock, Mockito, Mocha+Sinon

---

## About This Matrix

**Version:** 1.0  
**Created:** April 15, 2026  
**Based on:** TDD-Coach skill framework, industry best practices, and SOLID principles

**Feedback and improvements:**  
This matrix is a living document. As your team learns and evolves, refine the indicators to match your context.

**License:** Open for team use and adaptation.

---

**Next Steps:**

1. ✅ Complete the Quick Assessment (page 1)
2. ✅ Calculate your score and identify your maturity level
3. ✅ Review the improvement roadmap for your current level
4. ✅ Pick 2-3 actions from the roadmap to start this sprint
5. ✅ Schedule quarterly review to track progress

**Remember:** TDD maturity isn't about perfection — it's about continuous improvement. Pick one dimension to improve this quarter, master it, then move to the next.
