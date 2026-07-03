#!/usr/bin/env python3
"""
llm_judge.py — Meta-judge for tdd-coach skill expected output files.

Reads checklist criteria from tests/TESTING.md for a given test case ID,
reads the corresponding expected output file, then asks Claude to score
each criterion PASS / FAIL / PARTIAL with a one-line reason.

Install dependency:
    pip install anthropic

Usage:
    python tests/judge/llm_judge.py --case JV-1
    python tests/judge/llm_judge.py --case JV-1 --file tests/expected/java/LoyaltyPointsServiceTest.java
    python tests/judge/llm_judge.py --case JV-1-JUnit4
    python tests/judge/llm_judge.py --all
    python tests/judge/llm_judge.py --all --model claude-haiku-4-5

Arguments:
    --case <ID>        Test case ID to judge (TS-1, TS-2, TS-3, PY-1, PY-2,
                       JV-1, JV-1-JUnit4, JV-2-JUnit4, etc.)
    --file <path>      Override the default expected file path (optional)
    --all              Run all cases and print a summary table
    --model <model>    Claude model to use (default: claude-opus-4-5)
    --api-key <key>    Anthropic API key (or set ANTHROPIC_API_KEY env var)

Exit codes:
    0 — all criteria PASS
    1 — one or more criteria FAIL or PARTIAL

NOTE: Results are model-dependent and subjective. Treat PARTIAL as "review
manually". The manual checklist in tests/TESTING.md remains the authoritative
gate; this script is an aid, not a replacement.

Requires Python 3.9+.
"""

import argparse
import os
import re
import sys
import textwrap
from pathlib import Path
from typing import Dict, List, Optional

# ---------------------------------------------------------------------------
# Dependency check
# ---------------------------------------------------------------------------
try:
    import anthropic
except ImportError:
    print("ERROR: anthropic package not installed.")
    print("Install it with:  pip install anthropic")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Default file paths per test case ID
# ---------------------------------------------------------------------------
# Maps test case ID → default expected file path (relative to project root)
DEFAULT_FILE_MAP: dict = {
    "TS-1":       "tests/expected/typescript/calculator.test.ts",
    "TS-2":       "tests/expected/typescript/notification-manager.spec.ts",
    "TS-3":       "tests/expected/typescript/transfer-limit-service.test.ts",
    "PY-1":       "tests/expected/python/test_discount_service.py",
    "PY-2":       "tests/expected/python/test_rate_limiter.py",
    "JV-1":       "tests/expected/java/LoyaltyPointsServiceTest.java",
    "JV-1-JUnit4":"tests/expected/java/LoyaltyPointsServiceTest_JUnit4.java",
    "JV-2-JUnit4":"tests/expected/java/CartServiceTest_JUnit4.java",
}


# ---------------------------------------------------------------------------
# TESTING.md parser
# ---------------------------------------------------------------------------

def load_testing_md(project_root: Path) -> str:
    """Load the raw TESTING.md content."""
    path = project_root / "tests" / "TESTING.md"
    if not path.exists():
        raise FileNotFoundError(f"TESTING.md not found at {path}")
    return path.read_text(encoding="utf-8")


def extract_case_section(content: str, case_id: str) -> str:
    """
    Extract the section of TESTING.md for a specific test case ID.

    Looks for a heading containing the case ID (e.g. '### JV-1 —' or
    '### JV-1-JUnit4 —') and returns text up to the next '---' separator
    or the next '##'-level heading.
    """
    # Escape hyphens in case ID for regex
    escaped_id = re.escape(case_id)
    # Match a heading line that contains the case ID
    pattern = rf"(###\s+{escaped_id}[\s—–\-].*?)(?=\n---\n|\n##\s|\Z)"
    match = re.search(pattern, content, re.DOTALL)
    if not match:
        raise ValueError(
            f"Test case '{case_id}' not found in TESTING.md. "
            f"Available cases: {', '.join(sorted(find_all_case_ids(content)))}"
        )
    return match.group(1).strip()


def find_all_case_ids(content: str) -> list:
    """Return all test case IDs found in TESTING.md."""
    # Match lines like '### TS-1 —' or '### JV-1-JUnit4 —'
    pattern = r"###\s+([\w]+-[\w\-]+)\s+[—–\-]"
    return re.findall(pattern, content)


def extract_checklist(section_text: str) -> list:
    """
    Extract checklist items from a test case section.
    Returns list of strings — each is the text after '- [ ] '.
    """
    items = re.findall(r"-\s*\[\s*\]\s+(.+)", section_text)
    return [item.strip() for item in items]


def extract_case_title(section_text: str) -> str:
    """Extract the heading line as the case title."""
    first_line = section_text.split("\n")[0]
    # Remove '### ' prefix
    return re.sub(r"^#+\s+", "", first_line).strip()


# ---------------------------------------------------------------------------
# Claude API call
# ---------------------------------------------------------------------------

JUDGE_SYSTEM_PROMPT = textwrap.dedent("""\
    You are a senior software engineer reviewing the quality of auto-generated
    test files produced by a TDD guidance skill. Your task is to evaluate whether
    a given test file satisfies a set of checklist criteria.

    For each criterion, respond with one of:
        [PASS]    — the criterion is clearly satisfied in the file
        [FAIL]    — the criterion is clearly NOT satisfied
        [PARTIAL] — partially satisfied or unclear (needs manual review)

    Follow each verdict with a brief (≤ 20 word) reason on the same line.

    After scoring all criteria, add a final line:
        Overall: PASS (N/M criteria met)   or
        Overall: FAIL (N/M criteria met)   or
        Overall: PARTIAL (N/M criteria met)

    Use FAIL if any criterion is [FAIL].
    Use PARTIAL if any criterion is [PARTIAL] and none are [FAIL].
    Use PASS only if ALL criteria are [PASS].

    Be concise and precise. Do not add commentary outside the verdict lines.
""")


def build_user_prompt(case_title: str, criteria: list, file_content: str) -> str:
    criteria_block = "\n".join(f"  {i+1}. {c}" for i, c in enumerate(criteria))
    # Truncate very long files to stay within context
    max_file_chars = 40_000
    if len(file_content) > max_file_chars:
        file_content = file_content[:max_file_chars] + "\n... [truncated]"

    return (
        f"## Test case: {case_title}\n\n"
        f"## Checklist criteria to evaluate:\n{criteria_block}\n\n"
        f"## File to evaluate:\n```\n{file_content}\n```\n\n"
        f"Score each criterion in order, numbered 1–{len(criteria)}. "
        f"Then give the Overall verdict."
    )


def call_claude(
    client: anthropic.Anthropic,
    model: str,
    user_prompt: str,
) -> str:
    """Send the judge prompt to Claude and return the text response."""
    message = client.messages.create(
        model=model,
        max_tokens=2048,
        system=JUDGE_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return message.content[0].text


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

def parse_verdicts(response: str, criteria: list) -> list:
    """
    Parse the Claude response into a list of (verdict, criterion, reason) tuples.
    Returns list of dicts: {"verdict": str, "criterion": str, "reason": str}
    """
    results = []
    lines = response.strip().split("\n")

    verdict_pattern = re.compile(
        r"\[?(PASS|FAIL|PARTIAL)\]?\s*(.*)", re.IGNORECASE
    )

    verdict_lines = [l for l in lines if verdict_pattern.search(l)]

    for i, criterion in enumerate(criteria):
        if i < len(verdict_lines):
            m = verdict_pattern.search(verdict_lines[i])
            if m:
                verdict = m.group(1).upper()
                reason = m.group(2).strip().lstrip("—–-").strip()
                results.append({"verdict": verdict, "criterion": criterion, "reason": reason})
            else:
                results.append({"verdict": "PARTIAL", "criterion": criterion, "reason": "(could not parse)"})
        else:
            results.append({"verdict": "PARTIAL", "criterion": criterion, "reason": "(no verdict returned)"})

    return results


def extract_overall(response: str) -> str:
    """Extract the Overall: ... line from the Claude response."""
    for line in response.split("\n"):
        if line.strip().startswith("Overall:"):
            return line.strip()
    return "Overall: PARTIAL (could not parse)"


VERDICT_SYMBOL = {
    "PASS": "✓",
    "FAIL": "✗",
    "PARTIAL": "~",
}


def print_case_result(case_id: str, case_title: str, file_path: str,
                      verdicts: list, overall: str) -> bool:
    """Print formatted result for one case. Returns True if overall is PASS."""
    width = 72
    bar = "─" * width
    print(f"\nCase {case_id} — {case_title}")
    print(f"File: {file_path}")
    print(bar)

    for item in verdicts:
        symbol = VERDICT_SYMBOL.get(item["verdict"], "?")
        label = f"[{item['verdict']}]"
        # Wrap long lines
        prefix = f"  {symbol} {label:<9} "
        criterion_text = item["criterion"]
        reason = item["reason"]
        line = f"{prefix}{criterion_text}"
        if reason:
            line += f"  ← {reason}"
        print(line)

    print(bar)
    print(overall)

    return overall.upper().startswith("OVERALL: PASS")


# ---------------------------------------------------------------------------
# Core judge logic for a single case
# ---------------------------------------------------------------------------

def judge_case(
    project_root: Path,
    testing_md: str,
    case_id: str,
    file_override: Optional[str],
    client: anthropic.Anthropic,
    model: str,
) -> dict:
    """
    Judge one test case. Returns dict with keys:
      case_id, case_title, file_path, verdicts, overall, passed
    """
    # 1. Parse TESTING.md for the case
    section = extract_case_section(testing_md, case_id)
    case_title = extract_case_title(section)
    criteria = extract_checklist(section)

    if not criteria:
        raise ValueError(
            f"No checklist items found for case '{case_id}'. "
            "Make sure TESTING.md has '- [ ]' items in that section."
        )

    # 2. Resolve file path
    if file_override:
        file_path = Path(file_override)
    else:
        rel = DEFAULT_FILE_MAP.get(case_id)
        if not rel:
            raise ValueError(
                f"No default file mapping for case '{case_id}'. "
                f"Use --file to specify the expected output file."
            )
        file_path = project_root / rel

    if not file_path.exists():
        raise FileNotFoundError(
            f"Expected output file not found: {file_path}\n"
            "Use --file to override the path."
        )

    file_content = file_path.read_text(encoding="utf-8")

    # 3. Call Claude
    user_prompt = build_user_prompt(case_title, criteria, file_content)
    response = call_claude(client, model, user_prompt)

    # 4. Parse response
    verdicts = parse_verdicts(response, criteria)
    overall = extract_overall(response)
    passed = overall.upper().startswith("OVERALL: PASS")

    return {
        "case_id": case_id,
        "case_title": case_title,
        "file_path": str(file_path),
        "verdicts": verdicts,
        "overall": overall,
        "passed": passed,
    }


# ---------------------------------------------------------------------------
# Summary table for --all
# ---------------------------------------------------------------------------

def print_summary_table(results: list) -> None:
    print("\n" + "=" * 72)
    print("SUMMARY")
    print("=" * 72)
    header = f"  {'Case':<18} {'File':<38} {'Result'}"
    print(header)
    print("-" * 72)
    for r in results:
        fname = Path(r["file_path"]).name if r.get("file_path") else "—"
        status = "PASS" if r.get("passed") else ("ERROR" if r.get("error") else "FAIL/PARTIAL")
        symbol = "✓" if status == "PASS" else ("E" if status == "ERROR" else "✗")
        print(f"  {symbol} {r['case_id']:<17} {fname:<38} {status}")
    print("=" * 72)
    passed = sum(1 for r in results if r.get("passed"))
    total = len(results)
    print(f"\n{passed}/{total} cases passed.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="LLM judge: validate tdd-coach expected output files against TESTING.md criteria.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              python scripts/llm_judge.py --case JV-1
              python scripts/llm_judge.py --case JV-1 --file tests/expected/java/LoyaltyPointsServiceTest.java
              python scripts/llm_judge.py --case JV-1-JUnit4
              python scripts/llm_judge.py --all
              python scripts/llm_judge.py --all --model claude-haiku-4-5
        """),
    )
    parser.add_argument("--case", metavar="ID",
                        help="Test case ID to judge (e.g. JV-1, TS-2, PY-1)")
    parser.add_argument("--file", metavar="PATH",
                        help="Override the expected file path for --case")
    parser.add_argument("--all", action="store_true",
                        help="Run all test cases found in TESTING.md")
    parser.add_argument("--model", default="claude-opus-4-5",
                        help="Claude model to use (default: claude-opus-4-5)")
    parser.add_argument("--api-key", metavar="KEY",
                        help="Anthropic API key (or set ANTHROPIC_API_KEY env var)")
    return parser.parse_args()


def resolve_project_root() -> Path:
    """Walk up from the script's location to find the project root (contains SKILL.md)."""
    candidate = Path(__file__).resolve().parent
    for _ in range(5):
        if (candidate / "SKILL.md").exists() and (candidate / "tests").exists():
            return candidate
        candidate = candidate.parent
    # Fallback: current working directory
    return Path.cwd()


def main() -> int:
    args = parse_args()

    # Validate mutually exclusive options
    if not args.case and not args.all:
        print("ERROR: provide --case <ID> or --all")
        return 1
    if args.case and args.all:
        print("ERROR: --case and --all are mutually exclusive")
        return 1

    # Resolve API key
    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: Anthropic API key not found.")
        print("Set the ANTHROPIC_API_KEY environment variable or use --api-key.")
        return 1

    # Locate project root and load TESTING.md
    project_root = resolve_project_root()
    try:
        testing_md = load_testing_md(project_root)
    except FileNotFoundError as e:
        print(f"ERROR: {e}")
        return 1

    client = anthropic.Anthropic(api_key=api_key)
    model = args.model

    # --all mode
    if args.all:
        case_ids = find_all_case_ids(testing_md)
        if not case_ids:
            print("No test cases found in TESTING.md.")
            return 1

        all_results = []
        any_failed = False

        for case_id in case_ids:
            # Skip cases with no default file mapping
            if case_id not in DEFAULT_FILE_MAP:
                print(f"\n[Skipping {case_id}] — no default file mapping (use --case with --file)")
                continue

            print(f"\nJudging {case_id}...", flush=True)
            try:
                result = judge_case(
                    project_root, testing_md, case_id, None, client, model
                )
                print_case_result(
                    result["case_id"], result["case_title"],
                    result["file_path"], result["verdicts"], result["overall"]
                )
                all_results.append(result)
                if not result["passed"]:
                    any_failed = True
            except (FileNotFoundError, ValueError) as e:
                print(f"  ERROR: {e}")
                all_results.append({"case_id": case_id, "error": str(e), "passed": False})
                any_failed = True

        print_summary_table(all_results)
        return 1 if any_failed else 0

    # Single --case mode
    try:
        result = judge_case(
            project_root, testing_md, args.case, args.file, client, model
        )
        print_case_result(
            result["case_id"], result["case_title"],
            result["file_path"], result["verdicts"], result["overall"]
        )
        return 0 if result["passed"] else 1

    except (FileNotFoundError, ValueError) as e:
        print(f"ERROR: {e}")
        return 1
    except anthropic.AuthenticationError:
        print("ERROR: Invalid Anthropic API key. Check ANTHROPIC_API_KEY or --api-key.")
        return 1
    except anthropic.APIError as e:
        print(f"ERROR: Anthropic API error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
