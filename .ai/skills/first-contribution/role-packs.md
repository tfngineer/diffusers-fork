# Role packs (one change, four audiences)

Fill every section from the same branch. Post in chat / PR description — do not
commit these notes as library files.

## Engineer

```markdown
### Engineer
- **Task type:** good-first-issue | bugfix | docs
- **Issue:** <url>
- **Maintainer ack:** <link or quote>
- **Touch list:**
  - `path/a`
  - `path/b`
- **Commands run:**
  - quality checklist ([quality-gates.md](quality-gates.md)) → <notes>
  - `make quality` → <result>
  - `pytest …` → <result>
- **Self-review:** READY | NEEDS CHANGES — <link or paste summary>
- **Deliberate non-fixes:** <none | list>
```

## PM

```markdown
### PM
- **User-facing summary:** <one or two sentences>
- **Issue:** <url>
- **In scope:** <bullets>
- **Out of scope:** <bullets>
- **Risk:** docs-only | behavior change | API surface change
- **Rollout note:** merges with normal release notes from PR title
```

## QA

```markdown
### QA
- **Test commands:**
  ```bash
  pytest <paths> -q
  ```
- **What they assert:** <bullets>
- **Explicit non-coverage:** no `@slow`, no GPU PR suite, <other>
- **How to reproduce the bug (if bugfix):** <steps before/after>
```

## DevOps

```markdown
### DevOps
- **Expected PR CI:** quality → repo consistency → fast CPU tests
  (and `pr_modular_tests.yml` if modular paths touched)
- **Local green evidence:** quality checklist + quality + pytest (see Engineer pack)
- **Docs-only path filter note:** <n/a | pr_tests may not run>
- **Rollback:** revert the merge commit on `main`
```

## PR body draft

Merge Eng + PM + QA into the project template (`.github/PULL_REQUEST_TEMPLATE.md`):

```markdown
# What does this PR do?

<PM user-facing summary>

Fixes #<n>

Coordination: <maintainer ack link>

## Test plan
<QA commands + results>

## Self-review notes
<final self-review report or link>

## Before submitting
- [x] AI agent used — read Coding with AI agents guide
- [x] Ran self-review skill
- [x] Sharing self-review notes above
- [x] Contributor guideline
- [ ] Philosophy (if complex — else N/A)
- [x] Discussed/approved via issue
- [x] Docs updated (or N/A)
- [x] Necessary tests written (or N/A docs-only)
```
