# tdd-coach -- Test-Driven Development Skill for Claude Code

A Claude Code skill for generating tests, guiding red-green-refactor cycles, analyzing coverage gaps, and reviewing test quality. Works from source code or from pasted acceptance criteria -- no Jira API required.

**Frameworks supported**: Jest, Vitest, Mocha, Pytest, JUnit 4, JUnit 5, Spring Boot (WebMvcTest / DataJpaTest), Playwright (component-level TDD)

---

## What it does

| Capability | How to trigger |
|---|---|
| Generate tests from source code | Paste or point to a file and ask for tests |
| Generate tests from user story / AC | Paste acceptance criteria or a ticket description |
| Analyze coverage gaps (P0/P1/P2) | Point to a coverage report (LCOV, JSON, XML) |
| Guide red-green-refactor cycles | Ask for TDD guidance on a feature |
| Review existing test quality | Ask it to review or score a test file |
| Generate fixtures and mocks | Ask for test data, stubs, or mock objects |

---

## Installation

### From GitHub (recommended)

```bash
claude skill install philmcneely/tdd-coach-public
```

### Manual install

```bash
git clone https://github.com/philmcneely/tdd-coach-public.git
cp -r tdd-coach-public ~/.claude/skills/tdd-coach
```

### Verify

```bash
ls ~/.claude/skills/tdd-coach/
# Should show: SKILL.md  README.md  frameworks/  scripts/  ...
```

Then test it:

```
/tdd-coach generate tests for src/auth/login.py using pytest
```

Or without the slash command (the skill activates automatically):

```
Generate pytest tests for src/auth/login.py
```

---

## Quick start

### Your first test (2 minutes)

```
/tdd-coach

Write tests for this function:

def calculate_discount(subtotal: float) -> float:
    if subtotal >= 500: return subtotal * 0.15
    if subtotal >= 250: return subtotal * 0.10
    if subtotal >= 100: return subtotal * 0.05
    return 0.0

Framework: Pytest
```

### From a file path

```
/tdd-coach Write tests for src/pricing/discount.py
```

The skill reads the file, detects the framework from your project config, and generates a complete test file.

### From acceptance criteria

```
/tdd-coach

Generate tests from these ACs. Framework: Jest, TypeScript.

AC-1: User can log in with valid email and password
AC-2: Invalid password returns 401
AC-3: Account locks after 5 consecutive failed attempts
AC-4: Locked account returns 423 with unlock instructions
```

### Coverage analysis

```
/tdd-coach Analyze coverage gaps -- target 80%:
[paste contents of coverage/lcov.info]
```

### TDD workflow

```
/tdd-coach

Guide me through TDD for a shopping cart add-item feature.
Requirements: add item, update qty if exists, reject negative qty, return total.
Framework: Pytest   Phase: RED
```

---

## Trimming unused frameworks

Each framework plugin is self-contained in its own `frameworks/<name>/` directory. If you only use Python, for example, you can delete every framework folder except `frameworks/pytest/` -- nothing will break.

---

## Customizing for your team

You don't need to fork this repo to customize it.

- **Override framework selection** or set team conventions: drop a `.tdd-coach.json` in your project root. See [CUSTOMIZING.md](CUSTOMIZING.md).
- **Write your own framework plugin** (Spock, NUnit, RSpec, etc.): create a plugin file in your project or user-level skill directory. See [WRITING_PLUGINS.md](WRITING_PLUGINS.md).
- **Add team naming/comment rules** on top of a built-in framework: write a `conventions.md` and point to it from `.tdd-coach.json`. See [WRITING_PLUGINS.md](WRITING_PLUGINS.md).

### Two flags experienced devs usually want immediately

If your team finds the generated output too noisy, two flags in `.tdd-coach.json` control it:

```json
{
  "doubleComments": false,
  "verbose": false
}
```

| Flag | Default | What it suppresses |
|------|---------|-------------------|
| `"doubleComments": false` | `true` | Inline `// stub -- ...` / `// mock -- ...` comments on every test double |
| `"verbose": false` | `true` | RED phase explanation prose, self-check narration |

---

## File structure

```
tdd-coach-public/
├── SKILL.md                    <- Claude Code skill definition (the brain)
├── README.md                   <- This file
├── HOW_TO_USE.md               <- Detailed usage examples
├── CUSTOMIZING.md              <- .tdd-coach.json reference and team config examples
├── WRITING_PLUGINS.md          <- How to write or override framework plugins
│
├── frameworks/                 <- Framework-specific pattern libraries
│   ├── jest/SKILL.md
│   ├── vitest/SKILL.md
│   ├── mocha-chai/SKILL.md
│   ├── pytest/SKILL.md
│   ├── junit4/SKILL.md
│   ├── junit5/SKILL.md
│   ├── spring-boot/SKILL.md
│   └── playwright/SKILL.md
│
├── scripts/                    <- Standalone Python tools (stdlib only, no pip)
│   ├── test_generator.py
│   ├── coverage_analyzer.py
│   ├── metrics_calculator.py
│   ├── framework_adapter.py
│   ├── tdd_workflow.py
│   ├── fixture_generator.py
│   ├── format_detector.py
│   └── output_formatter.py
│
└── tests/                      <- Skill test suite
    ├── inputs/
    ├── expected/
    ├── projects/
    └── judge/
```

---

## Frameworks and versions

| Language | Framework | Min version |
|----------|-----------|-------------|
| TypeScript/JS | Jest | 29+ |
| TypeScript/JS | Vitest | 0.34+ |
| TypeScript/JS | Mocha + Chai | 10+ |
| Python | Pytest | 7+ |
| Python | unittest | stdlib |
| Java | JUnit 4 | 4.13.2 |
| Java | JUnit 5 | 5.9+ |
| Java | Spring Boot (WebMvcTest, DataJpaTest) | 2.7+ / 3.x |
| Java | Mockito | 3+ (JUnit 4) / 5+ (JUnit 5) |
| Any | Playwright (component TDD) | 1.40+ |

---

## Removing

```bash
rm -rf ~/.claude/skills/tdd-coach
```

---

## Assessing your team's TDD maturity

See [TDD-Maturity-Matrix.md](TDD-Maturity-Matrix.md) -- an 8-dimension scoring framework (test-first discipline, test quality, coverage practices, refactoring, test doubles, SOLID, CI/CD, team culture) with five maturity levels and concrete next-milestone guidance.

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT -- see [LICENSE](LICENSE).
