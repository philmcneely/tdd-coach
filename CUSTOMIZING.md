# Customizing tdd-coach for Your Stack

`tdd-coach` works out of the box without any configuration — it auto-detects your language and framework from your project files. But if your team has specific preferences (e.g. TypeScript + Chai instead of Jest, or Spring Boot with only `@WebMvcTest` tests), you can lock that in with a config file.

---

## How It Works

Drop a `.tdd-coach.json` file in your **project root** (same level as `package.json` or `pom.xml`).

When the skill activates, it reads this file first. The values you set override the auto-detected defaults. Missing keys fall back to defaults.

---

## Quick Start

Copy the example config and edit it:

```bash
# From the skill repo
cp .tdd-coach.example.json /path/to/your/project/.tdd-coach.json
```

Then edit the values for your project.

---

## Config Reference

```jsonc
{
  // ─── Language ─────────────────────────────────────────────────────────────
  "language": "typescript",
  // Options: "typescript" | "javascript" | "python" | "java"

  // ─── Framework ────────────────────────────────────────────────────────────
  "framework": "jest",
  // Options: "jest" | "vitest" | "mocha-chai" | "pytest" | "junit4" | "junit5" | "spring-boot" | "playwright"
  // If omitted: auto-detected from package.json / pom.xml / imports

  // ─── Variant (optional) ───────────────────────────────────────────────────
  "variant": null,
  // Per-framework variants. See each frameworks/*/SKILL.md for options.
  // Examples:
  //   jest + "react-testing-library"
  //   jest + "supertest"
  //   vitest + "vue"
  //   vitest + "svelte"
  //   pytest + "django"
  //   pytest + "fastapi"
  //   pytest + "flask"
  //   playwright + "storybook"
  //   playwright + "playwright-ct"
  //   spring-boot (no variant needed — use testSlices instead)

  // ─── Libraries (override within a framework) ──────────────────────────────
  "assertionLibrary": null,
  // Override assertion style within a framework.
  // mocha-chai supports: "chai-expect" | "chai-assert" | "chai-should"
  // All others use their built-in assertion library.

  "mockLibrary": null,
  // Override mock library.
  // mocha supports: "sinon" | "none"
  // junit5 supports: "mockito" | "easymock" | "none"
  // All others use their framework's built-in mocking.

  // ─── Coverage ─────────────────────────────────────────────────────────────
  "coverageThreshold": 80,
  // Minimum line coverage % before coverage analysis flags a gap as P0. Default: 80

  "coverageReporter": "lcov",
  // Format of the coverage report. Options: "lcov" | "json" | "xml" | "cobertura"

  "coverageOutputPath": "coverage/lcov.info",
  // Path to the coverage report file, relative to project root.

  // ─── Test Files ───────────────────────────────────────────────────────────
  "testFilePattern": "**/*.test.ts",
  // Glob pattern used to find existing test files for quality scoring and analysis.

  "testDirectory": "tests",
  // Root directory where generated tests are placed.

  // ─── Style Conventions ────────────────────────────────────────────────────
  "conventions": {
    "namingStyle": "should_outcome_when_condition",
    // Options:
    //   "should_outcome_when_condition"   → should_return_401_when_password_invalid
    //   "given_when_then"                 → given_valid_user_when_login_then_returns_token
    //   "verb_noun"                       → returnsToken, throwsOnInvalidPassword
    //   "free"                            → no enforcement

    "groupingStyle": "describe-it"
    // Options:
    //   "describe-it"     → describe('Cart', () => { it('should...') })
    //   "class-method"    → class TestCart: / def test_add_item(self):
    //   "flat"            → top-level it() / def test_...() with no nesting
  },

  // ─── Spring Boot (only applies when framework = "spring-boot") ────────────
  "springBootVersion": "3",
  // Options: "2" | "3"

  "testSlices": ["webmvc", "datajpa"],
  // Which Spring test slices to generate. Remove any you don't need.
  // Options: "webmvc" | "datajpa" | "datamongo" | "dataredis" | "restclient"

  // ─── Output style ─────────────────────────────────────────────────────────
  "doubleComments": true,
  // When true (default), every test double gets an inline comment explaining
  // its type (Dummy/Stub/Fake/Spy/Mock), why it was chosen, and what it does.
  // Set to false to suppress these comments if your team finds them noisy.

  "verbose": true,
  // When true (default), the skill includes RED phase explanation prose,
  // self-check narration, and test double rationale paragraphs in Workflow 4.
  // Set to false for a quieter experience — experienced devs who don't need
  // the walkthrough. The tests themselves are never suppressed.

  // ─── Exclusions ───────────────────────────────────────────────────────────
  "skipFrameworks": []
  // Frameworks to exclude from detection and generation.
  // Useful when multiple test frameworks exist in a monorepo.
  // Example: ["vitest"] to prevent confusion when Jest and Vitest both appear.
}
```

---

## Common Examples

### TypeScript project using Jest (default — config optional)

```json
{
  "language": "typescript",
  "framework": "jest"
}
```

### TypeScript project using Mocha + Chai (instead of Jest)

```json
{
  "language": "typescript",
  "framework": "mocha-chai",
  "assertionLibrary": "chai-expect",
  "mockLibrary": "sinon"
}
```

### Python Django project

```json
{
  "language": "python",
  "framework": "pytest",
  "variant": "django",
  "testDirectory": "tests",
  "coverageOutputPath": "coverage/lcov.info"
}
```

### Java Spring Boot (only WebMvcTest, skip DataJpaTest)

```json
{
  "language": "java",
  "framework": "spring-boot",
  "springBootVersion": "3",
  "testSlices": ["webmvc"]
}
```

### Java 8 with JUnit 4

```json
{
  "language": "java",
  "framework": "junit4"
}
```

### Playwright component tests (Storybook-hosted components)

```json
{
  "framework": "playwright",
  "language": "typescript",
  "variant": "storybook",
  "coverageThreshold": 0
}
```

### Team onboarding — full guidance on, all comments, lower threshold

Best for teams adopting TDD for the first time or onboarding new members.

```json
{
  "language": "java",
  "framework": "junit5",
  "coverageThreshold": 60,
  "doubleComments": true,
  "verbose": true,
  "conventions": {
    "namingStyle": "should_outcome_when_condition",
    "groupingStyle": "describe-it"
  }
}
```

### Senior dev / quiet mode — no prose, no double comments

For experienced TDD practitioners who just want the tests.

```json
{
  "language": "typescript",
  "framework": "jest",
  "coverageThreshold": 90,
  "doubleComments": false,
  "verbose": false
}
```

---

## What Gets Auto-Detected (No Config Needed)

If you don't drop a `.tdd-coach.json`, the skill detects:

| Signal | Framework detected |
|--------|-------------------|
| `jest` in `package.json` devDependencies | Jest |
| `vitest` in `package.json` devDependencies | Vitest |
| `mocha` in `package.json` devDependencies | Mocha + Chai |
| `pytest` in `requirements*.txt` or `pyproject.toml` | Pytest |
| `junit-jupiter` in `pom.xml` or `build.gradle` | JUnit 5 |
| `<artifactId>junit</artifactId>` in `pom.xml` (without `junit-jupiter`) | JUnit 4 |
| `spring-boot-starter-test` in `pom.xml` | Spring Boot |
| `@playwright/test` in `package.json` | Playwright |

---

## Framework Plugin Files

Each framework's detailed patterns, examples, and gotchas live in:

```
frameworks/
  jest/SKILL.md
  vitest/SKILL.md
  mocha-chai/SKILL.md
  pytest/SKILL.md
  junit4/SKILL.md
  junit5/SKILL.md
  spring-boot/SKILL.md
  playwright/SKILL.md
```

When the skill loads, it reads the appropriate plugin file and applies its patterns to all generated tests.

---

## Adding a New Framework Plugin

There are three ways to add a plugin, depending on whether you want it available in one project, all your projects, or contributed back to the skill repo:

- **Project-local plugin** (e.g. Spock, NUnit, RSpec, or your own Jest variant): create `.tdd-coach/frameworks/<name>/SKILL.md` in your project root and set `"pluginDir": ".tdd-coach/frameworks"` in `.tdd-coach.json`
- **User-level plugin** (available in all your projects): create `~/.claude/skills/tdd-coach/frameworks/<name>/SKILL.md`
- **Contribute to the skill repo**: create `frameworks/<name>/SKILL.md` in this repo and submit a merge request

See **[WRITING_PLUGINS.md](WRITING_PLUGINS.md)** for a full guide including:
- How to write a plugin from scratch
- How to override a built-in plugin with your own version
- How to add team conventions (naming, comment style) on top of a built-in
- A worked Spock example
- Plugin resolution order and sharing across projects
