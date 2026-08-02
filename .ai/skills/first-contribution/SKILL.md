---
name: first-contribution
description: >
  Guided day-one contribution workflow for good-first-issue, bug-fix, or small
  docs PRs. Use when onboarding a new engineer, scaffolding a first contribution,
  claiming a good first issue, or preparing a small scoped PR for CI. Does not
  cover new models or pipelines — redirect those to model-integration.
---

# First contribution

Take a labeled issue from claim to a CI-ready PR for **good-first-issue / bug fix /
small docs** work — without reading the whole codebase. Emits role packs for Eng,
PM, QA, and DevOps from the same run.

For a **new model or pipeline**, stop and use
[model-integration](../model-integration/SKILL.md) instead.

This lane has **no preflight enforcement** — apply the quality checklist by hand,
then run the local CI path and self-review. There is no hard-gate script or Make
target that blocks the workflow.

## Progress

```
Task Progress:
- [ ] 1. Classify
- [ ] 2. Coordinate
- [ ] 3. Load boundaries
- [ ] 4. Scaffold
- [ ] 5. Implement
- [ ] 6. Quality checklist
- [ ] 7. Self-review
- [ ] 8. Emit role packs
```

## 1. Classify

Pick exactly one:

| Type | When |
|------|------|
| `good-first-issue` | Issue has the "Good first issue" label (or equivalent day-one scope) |
| `bugfix` | Behavior bug with a clear fix; not a new feature surface |
| `docs` | Documentation / docstring / toc-only change |

If the user asks for a new transformer, VAE, scheduler, standard/modular pipeline,
community pipeline scaffold, or weight conversion — **stop**. Tell them to use
`model-integration` (or the community-pipeline section of the contribution guide).

Confirm the type with the user before continuing.

## 2. Coordinate

Require:

1. An **issue URL** (or number) this PR will fix.
2. For AI-assisted work: a **maintainer acknowledgment** on that issue before coding
   (see contribution guide § AI-assisted and agentic contributions).

If either is missing, ask for it and wait. Do not invent scope from a vague chat
request.

## 3. Load boundaries

Read [boundaries.md](boundaries.md). Only pull approved paths into context. Do not
search large unrelated trees "for inspiration" — if a pattern is needed, open **one**
named nearby reference file (e.g. an existing test next to the one you will edit).

State the active allowlist (write paths) back to the user before editing.

## 4. Scaffold

Produce a short plan and confirm it:

1. Branch name suggestion: `fix/<short-slug>` or `docs/<short-slug>`.
2. Minimal **touch list** — every path you expect to edit.
3. **Test plan** when `src/` changes:
   - Prefer extending an existing test under `tests/` that already covers the module.
   - Follow [testing.md](../../testing.md) rules that apply to small fixes: real classes
     at tiny config, no new `@slow` / LoRA, no hand-rolled mocks, no monkeypatching
     component methods just to assert call args.
   - Docs-only PRs: note "no code tests" explicitly.

Do not implement until the user accepts the scaffold (or clearly says to proceed).

## 5. Implement

- Follow [AGENTS.md](../../AGENTS.md): simple and explicit; no defensive fallbacks;
  no scope creep.
- Stay inside the allowlist from step 3.
- If you must edit a `# Copied from` block, plan to run `make fix-copies` before
  quality/style checks.
- Do not edit `.ai/`, workflows, or unrelated modules.

## 6. Quality checklist

1. Read [quality-gates.md](quality-gates.md) and apply the checklist to the diff.
2. Run the local CI path from [ci-path.md](ci-path.md): at minimum `make style`
   (or `make quality`) and targeted `pytest` for touched tests.

There is no automated preflight script and no `make first-contribution-preflight`
target on this branch. Treat the checklist as guidance, not a hard gate — fix
issues you find, then continue to self-review.

## 7. Self-review

Invoke the [self-review](../self-review/SKILL.md) skill on the full PR diff. Do not
duplicate its rubric. Iterate until the verdict is **READY** (or only
leave-for-review items remain).

## 8. Emit role packs

Read [role-packs.md](role-packs.md). Fill **all four** packs (Engineer, PM, QA,
DevOps) plus a PR body draft matching `.github/PULL_REQUEST_TEMPLATE.md`.

Post them in the chat. Never commit the notes as part of the diff — the contributor
pastes them into the PR description or a comment.

## Additional resources

- [boundaries.md](boundaries.md) — approved context and write trees
- [quality-gates.md](quality-gates.md) — early mistake checklist (advisory)
- [ci-path.md](ci-path.md) — local commands ↔ PR CI jobs
- [role-packs.md](role-packs.md) — multi-audience templates
