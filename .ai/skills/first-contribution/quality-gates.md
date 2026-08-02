# Quality gates (before self-review)

Catch day-one mistakes early. Run the checklist, then
`make first-contribution-preflight`. Fix hard failures before invoking
[self-review](../self-review/SKILL.md).

## Checklist

### Scope and boundaries

- [ ] Diff stays inside the active write allowlist ([boundaries.md](boundaries.md))
- [ ] No edits under `.ai/`, `.github/workflows/`, or other hard-deny paths
- [ ] Issue link recorded for the PR (`Fixes #N`)

### Deprecated APIs and library anti-patterns

- [ ] Prefer current APIs from the modules you touch; do not reintroduce patterns the
      nearby code already migrated away from
- [ ] Modular pipelines: read config via `pipe.config.<name>`, not direct attribute access
      on the pipeline for config values (deprecated)
- [ ] No ephemeral comments (`# per reviewer`, `# as discussed in review`, `# TODO from offline chat`)
- [ ] No debug printouts left in library or test code

### Tests (when `src/` changes)

- [ ] At least one test path updated or added under `tests/`
- [ ] New tests are **pytest**-style — not new `unittest.TestCase` / `@unittest.skip`
- [ ] No new `@slow` / `RUN_SLOW` gated tests
- [ ] No new LoRA test files or `LoraTesterMixin` for this lane
- [ ] Prefer real classes at tiny config over hand-rolled mocks
- [ ] Do not monkeypatch component methods only to assert call arguments
- [ ] Docs-only PRs: explicitly mark "no code tests required"

### Copied code

- [ ] If any `# Copied from` block was edited, run `make fix-copies` and include the sync

### Local green

- [ ] `make style` or `make quality` clean for touched areas
- [ ] Targeted `pytest` on touched test files (paste output into the QA pack)

## What preflight enforces automatically

See [scripts/preflight.py](scripts/preflight.py). Hard fail (exit 1) on:

- Deny-listed path touches
- Allowlist violations when `--allow-file` is provided
- New `unittest.TestCase` / `@unittest.skip` in added test lines
- New `@slow` / `RUN_SLOW` usage in added lines
- `src/` changes with no `tests/` changes (unless `--docs-only`)
- Anti-pattern hits in added lines (monkeypatch-of-component patterns, ephemeral
  reviewer comments, deprecated `pipe.<config>` style notes)

Soft warnings (exit 0 unless `--strict`):

- No `Fixes #` / issue URL recorded via `--issue`
- No test command recorded via `--test-cmd`

## After preflight

Hand off to [self-review](../self-review/SKILL.md) — same rubric as `@claude` CI.
Do not treat preflight as a substitute for self-review.
