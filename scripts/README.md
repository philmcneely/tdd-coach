# scripts/

These are **real, executable Python scripts** — not pseudocode or examples. They are the internal tools that back the skill's coverage analysis, fixture generation, framework detection, and test generation features.

---

## Requirements

- Python 3.9+
- No third-party packages required (stdlib only)

---

## Scripts

### `coverage_analyzer.py` — parse coverage reports and find gaps

Reads an LCOV, JSON, or Cobertura/XML coverage report and identifies files below a coverage threshold.

```bash
python scripts/coverage_analyzer.py --report coverage/lcov.info --threshold 80
python scripts/coverage_analyzer.py --report coverage/lcov.info --threshold 80 --output json
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--report` | *(required)* | Path to coverage report file |
| `--threshold` | `80` | Minimum acceptable coverage % |
| `--format` | auto-detected | Force format: `lcov` \| `json` \| `xml` \| `cobertura` |
| `--output` | `text` | Output format: `text` \| `json` |

---

### `fixture_generator.py` — generate typed test fixtures

Generates a set of stub fixture records for a named entity. Useful when you need repeatable test data.

```bash
python scripts/fixture_generator.py --entity User --count 10
python scripts/fixture_generator.py --entity Order --count 5 --seed 42 --output fixtures/orders.json
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--entity` | *(required)* | Entity name (e.g. `User`, `Order`, `Cart`) |
| `--count` | `5` | Number of fixtures to generate |
| `--seed` | none | Random seed for reproducible output |
| `--output` | stdout | Write JSON to this file instead of stdout |

---

### `format_detector.py` — detect language and test framework

Detects the programming language and testing framework of a source file, or samples up to 10 source files when given a directory.

```bash
python scripts/format_detector.py --input src/auth/login.py
python scripts/format_detector.py --input src/ --output json
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--input` | *(required)* | File or directory to inspect |
| `--output` | `text` | Output format: `text` \| `json` |

---

### `framework_adapter.py` — emit framework-specific imports and structure

Outputs the import block or test file structure template for a given framework and language combination.

```bash
python scripts/framework_adapter.py --framework jest --language typescript
python scripts/framework_adapter.py --framework junit --language java --output structure
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--framework` | *(required)* | One of: `jest` \| `vitest` \| `pytest` \| `junit` \| `testng` \| `mocha` |
| `--language` | *(required)* | One of: `typescript` \| `javascript` \| `python` \| `java` |
| `--output` | `imports` | What to emit: `imports` \| `structure` |

---

### `metrics_calculator.py` — calculate test quality metrics

Scores a test file across quality dimensions: assertion density, naming quality, double usage, coverage alignment.

```bash
python scripts/metrics_calculator.py --file src/test/java/CartServiceTest.java
python scripts/metrics_calculator.py --file tests/test_cart.py --output json
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--file` | *(required)* | Test file to score |
| `--output` | `text` | Output format: `text` \| `json` |

---

### `test_generator.py` — scaffold tests from a source file

Reads a source file, extracts its public functions and methods (Python via `ast`; TypeScript/JavaScript/Java via pattern matching), and generates a test file with a happy-path and an error-case stub per unit.

```bash
python scripts/test_generator.py --input src/main/java/CartService.java --framework junit
python scripts/test_generator.py --input src/cart.py --framework pytest
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--input` | *(required)* | Source file to generate tests for |
| `--framework` | *(required)* | One of: `jest` \| `vitest` \| `pytest` \| `junit` \| `mocha` |
| `--language` | from file extension | Language override: `typescript` \| `javascript` \| `python` \| `java` |
| `--output` | stdout | Write generated test to this file |

---

## LLM judge script

The LLM judge (`llm_judge.py`) lives in **`tests/judge/`**, not here. It validates expected output files against TESTING.md checklist criteria using the Claude API.

```bash
# Run from the repo root
python tests/judge/llm_judge.py --case JV-1
python tests/judge/llm_judge.py --all
```

See `tests/judge/` for full usage and `tests/TESTING.md` for case definitions.

---

## Running all scripts from the repo root

```bash
# Windows
python scripts\coverage_analyzer.py --report coverage\lcov.info

# Mac / Linux
python scripts/coverage_analyzer.py --report coverage/lcov.info
```

No `pip install` needed — all scripts use Python stdlib only.
