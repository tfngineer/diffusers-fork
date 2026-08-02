# Quality gates (before self-review)

Catch day-one mistakes early. Run this checklist by hand, then the local commands
in [ci-path.md](ci-path.md). This lane has **no automated preflight enforcement** —
nothing exits non-zero on these rules. Fix issues you find before invoking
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

## After the checklist

Hand off to [self-review](../self-review/SKILL.md) — same rubric as `@claude` CI.
Do not treat this checklist as a substitute for self-review.
