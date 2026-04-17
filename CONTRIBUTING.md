# Contributing to tdd-coach

Contributions are welcome -- bug fixes, new framework plugins, improved examples, documentation corrections.

---

## Workflow

1. **Fork the repo** on GitHub.

2. **Clone your fork:**
   ```bash
   git clone https://github.com/<your-username>/tdd-coach-public.git
   cd tdd-coach-public
   ```

3. **Create a short-lived branch** off `main`:
   ```bash
   git checkout -b fix-pytest-parametrize-example
   ```

4. **Make your changes** -- keep commits small and focused.

5. **Push to your fork:**
   ```bash
   git push -u origin fix-pytest-parametrize-example
   ```

6. **Open a Pull Request** on GitHub:
   - Source: `<your-username>/tdd-coach-public:<your-branch>`
   - Target: `philmcneely/tdd-coach-public:main`
   - Title: short description of what changed and why
   - Delete the branch after merge

---

## What makes a good contribution

- **Bug fix** -- something the skill generates that is wrong or misleading
- **Framework plugin improvement** -- better patterns, missing edge cases, updated library versions
- **New framework plugin** -- see `WRITING_PLUGINS.md` for the plugin structure
- **HOW_TO_USE example** -- a real workflow that isn't covered yet
- **Documentation correction** -- wrong commands, outdated instructions

## What to avoid

- Don't add coverage analysis features -- teams using SonarQube don't need them here
- Don't add CI/CD pipeline examples -- too environment-specific
- Don't add dependencies -- the skill is markdown only; the scripts are stdlib Python only
- Don't commit generated test files, scratch notes, or personal config

---

## Adding a new framework plugin

See `WRITING_PLUGINS.md` for the full guide. The short version:

1. Create `frameworks/<name>/SKILL.md`
2. Add the auto-detect signal to the table in the root `SKILL.md` (Step 0b)
3. Add the plugin to the plugin map in the root `SKILL.md` (Step 0c)
4. Add a worked example to `HOW_TO_USE.md`
5. Open a PR

---

## Questions

Open a GitHub issue on the repo.
