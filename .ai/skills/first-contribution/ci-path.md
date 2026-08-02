# CI path (first contribution → PR green)

Fit the existing PR guardrails. Do not add workflows or invent GPU/slow coverage
for a day-one PR.

## Local → PR CI map

| Local command | PR CI |
|---------------|--------|
| `make style` then `make quality` | `check_code_quality` in `.github/workflows/pr_tests.yml` |
| `make fix-copies`; `python utils/check_dummies.py` (via fixup/consistency) | `check_repository_consistency` in `pr_tests.yml` (`check_copies`, `check_dummies`, support list, forward docstrings, deps table) |
| `pytest <touched test files>` | Fast CPU jobs in `pr_tests.yml` (path-filtered on `src/`, `tests/`, etc.) |
| Modular paths touched → run matching modular tests | `.github/workflows/pr_modular_tests.yml` |
| Quality checklist + self-review notes in the PR | Aligns with `@claude` / `claude_review.yml` rubric (maintainer-triggered) |

## Minimum local sequence before opening a PR

```bash
make style
make quality
# if you edited a # Copied from block:
make fix-copies
pytest path/to/touched_test.py -q
```

Paste the pytest command and relevant output into the QA role pack and PR body.

There is no `make first-contribution-preflight` on this branch — apply
[quality-gates.md](quality-gates.md) by hand instead.

## Path filters (what CI will actually run)

`pr_tests.yml` runs when the PR touches paths like `src/diffusers/**`, `tests/**`,
`examples/**`, `utils/**`, `setup.py`, or workflow yml. A **docs-only** change under
`docs/source/**` may not trigger that workflow — still run `make quality` locally if
you touched Python, and follow the docs build guidance in `docs/README.md`.

## Out of day-one lane (ask a maintainer)

- GPU PR tests (`pr_tests_gpu.yml`)
- Nightly / `RUN_SLOW=yes` suites
- Full dependency matrix workflows
- Adding LoRA or cache mixin coverage

Do not add `@slow` tests or GPU-only fixtures to clear these — note the gap in the
QA and DevOps packs instead.
