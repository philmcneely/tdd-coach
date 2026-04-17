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

### `format_detector.py` — detect test/coverage report format

Auto-detects the format of a coverage or test-results file (LCOV, JSON, XML, JUnit XML, etc.).

```bash
python scripts/format_detector.py --file coverage/lcov.info
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--file` | *(required)* | File whose format you want to detect |

---

### `framework_adapter.py` — translate between framework patterns

Adapts test patterns from one framework to another (e.g. JUnit 5 → JUnit 4 annotation substitutions).

```bash
python scripts/framework_adapter.py --from junit5 --to junit4 --file CartServiceTest.java
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--from` | *(required)* | Source framework |
| `--to` | *(required)* | Target framework |
| `--file` | *(required)* | Input test file |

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

Reads a source file and generates test scaffolding (class + method stubs) for each public method found.

```bash
python scripts/test_generator.py --source src/main/java/CartService.java --framework junit5
python scripts/test_generator.py --source src/cart.py --framework pytest
```

**Arguments:**

| Flag | Default | Description |
|------|---------|-------------|
| `--source` | *(required)* | Source file to generate tests for |
| `--framework` | auto-detected | Target framework |
| `--output` | stdout | Write generated test to this file |

---

### `tdd_workflow.py` — library module (not a standalone CLI)

Internal module that tracks TDD cycle phase (RED → GREEN → REFACTOR) and workflow state. Imported by other scripts. Not intended to be run directly.

---

### `output_formatter.py` — library module (not a standalone CLI)

Internal formatting utilities (text tables, JSON pretty-print, YAML serialisation). Imported by other scripts. Not intended to be run directly.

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
