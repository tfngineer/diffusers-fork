# Context boundaries (first contribution)

Hard limits for the day-one lane. The agent must not pull context or edit files
outside these rules.

## Always readable

- The GitHub issue (title, body, comments needed for scope)
- [AGENTS.md](../../AGENTS.md)
- [review-rules.md](../../review-rules.md)
- [testing.md](../../testing.md) — only sections relevant to the change
- Contribution guide: `docs/source/en/conceptual/contribution.md` (PR + AI sections)
- Files **explicitly named** in the issue
- This skill directory (`.ai/skills/first-contribution/**`) and
  `.ai/skills/self-review/SKILL.md`

When a pattern is required, open **one** nearby reference file of the same kind
(e.g. an existing test beside the target). Do not broad-search the repo for
inspiration.

## Write allowlists by task type

### `bugfix`

- `src/diffusers/**` paths named by the issue (or clearly implied as the bug site)
- Matching `tests/**` that cover those modules
- `docs/source/**` or docstrings **only** if the public API / documented behavior changes

### `docs`

- `docs/source/**`
- Docstrings in modules the docs describe (keep docstring edits tied to the doc change)
- `docs/source/en/_toctree.yml` when adding or renaming pages

### `good-first-issue`

- Follow the issue’s proposed files and approach
- If the issue does not name files, **ask** before expanding the touch list
- Same test/docs rules as `bugfix` when code changes

## Hard deny (never edit in this lane)

- `.ai/**` (except reading this skill; never commit edits here in a contributor PR)
- Root `AGENTS.md` / `CLAUDE.md` symlinks
- `.github/workflows/**`
- New model / pipeline / modular pipeline trees (`src/diffusers/models/transformers/transformer_<new>*`,
  `src/diffusers/pipelines/<new>/`, `src/diffusers/modular_pipelines/<new>/`)
- Unrelated pipelines or models not named in the issue
- Reference-repo parity harnesses under `scripts/` that import an external research repo
- Secrets, `.env`, credentials, tokens

## Context loading rules

1. State the write allowlist before the first edit.
2. If a fix seems to require a deny-listed path, stop and ask — do not silently expand.
3. Do not load entire package trees (`src/diffusers/pipelines/`, `tests/`) into context.
4. Prefer `git grep` / path-limited reads over repo-wide exploration.
