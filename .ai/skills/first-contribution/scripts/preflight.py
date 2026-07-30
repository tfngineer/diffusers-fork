#!/usr/bin/env python3
"""First-contribution preflight: hard gates over git diff vs base branch.

Exit 0 on success, 1 on hard failures. Soft warnings are non-fatal unless --strict.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]

DENY_PREFIXES = (
    ".ai/",
    ".github/workflows/",
    ".env",
)
DENY_EXACT = frozenset(
    {
        "AGENTS.md",
        "CLAUDE.md",
        ".env",
    }
)
DENY_SUFFIXES = (
    ".env",
    "credentials.json",
)

NEW_TRANSFORMER_FILE = re.compile(
    r"^src/diffusers/models/transformers/transformer_[^/]+\.py$"
)
NEW_PIPELINE_DIR = re.compile(
    r"^src/diffusers/(pipelines|modular_pipelines)/([^/]+)/"
)

UNITTEST_PATTERNS = (
    re.compile(r"\bunittest\.TestCase\b"),
    re.compile(r"@unittest\.skip\b"),
)
SLOW_PATTERNS = (
    re.compile(r"@slow\b"),
    re.compile(r"\bRUN_SLOW\b"),
)
COPIED_FROM = re.compile(r"#\s*Copied from\b")

# Anti-patterns in added lines
ANTIPATTERN_RULES = (
    (
        re.compile(r"monkeypatch\.(setattr|setitem)\([^,]+,\s*[\"']set_timesteps[\"']"),
        "monkeypatch of component method (e.g. set_timesteps) — assert on real component state instead",
    ),
    (
        re.compile(r"#\s*(per reviewer|as discussed in review|TODO from offline chat)", re.I),
        "ephemeral reviewer/context comment — state the reason or drop it",
    ),
    (
        re.compile(r"\bprint\s*\("),
        "debug print in added code — remove before PR",
    ),
)


def run_git(*args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {stderr or result.returncode}")
    return result.stdout


def detect_base(base: str | None) -> str:
    if base:
        return base
    for candidate in ("main", "origin/main", "master", "origin/master"):
        probe = subprocess.run(
            ["git", "rev-parse", "--verify", candidate],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        if probe.returncode == 0:
            return candidate
    raise RuntimeError("Could not find base branch (tried main/master). Pass --base.")


def changed_files(base: str) -> list[str]:
    out = run_git("diff", "--name-only", f"{base}...HEAD")
    # Also include unstaged/staged work against HEAD so preflight works mid-edit
    dirty = run_git("diff", "--name-only", "HEAD")
    staged = run_git("diff", "--name-only", "--cached")
    files = {line.strip() for line in (out + dirty + staged).splitlines() if line.strip()}
    # Untracked (not ignored) files count as additions for deny/allow checks
    porcelain = run_git("status", "--porcelain", "--untracked-files=normal")
    for line in porcelain.splitlines():
        if line.startswith("?"):
            path = line[3:].strip()
            if path:
                files.add(path)
    return sorted(files)


def unified_diff(base: str) -> str:
    committed = run_git("diff", f"{base}...HEAD")
    unstaged = run_git("diff", "HEAD")
    staged = run_git("diff", "--cached")
    return "\n".join(part for part in (committed, staged, unstaged) if part)


def load_allowlist(path: Path | None) -> set[str] | None:
    if path is None:
        return None
    lines = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        lines.append(line)
    return set(lines)


def is_denied(path: str) -> str | None:
    if path in DENY_EXACT:
        return f"hard-deny exact path: {path}"
    for prefix in DENY_PREFIXES:
        if path == prefix.rstrip("/") or path.startswith(prefix):
            # Allow reading the skill via tooling, but never ship edits under .ai/
            return f"hard-deny prefix {prefix}: {path}"
    for suffix in DENY_SUFFIXES:
        if path.endswith(suffix):
            return f"hard-deny suffix {suffix}: {path}"
    # New surface: only flag if the path is newly added (handled by caller with status)
    return None


def dir_exists_on_base(base: str, directory: str) -> bool:
    result = subprocess.run(
        ["git", "ls-tree", "--name-only", base, directory],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    return result.returncode == 0 and bool(result.stdout.strip())


def new_surface_reason(base: str, path: str, status: str) -> str | None:
    """Flag brand-new model/pipeline packages — not edits under existing ones."""
    if status != "A":
        return None
    if NEW_TRANSFORMER_FILE.match(path):
        return (
            f"new transformer module not allowed in first-contribution lane: {path} "
            "(use model-integration)"
        )
    match = NEW_PIPELINE_DIR.match(path)
    if match:
        kind, name = match.group(1), match.group(2)
        package_dir = f"src/diffusers/{kind}/{name}"
        if not dir_exists_on_base(base, package_dir):
            return (
                f"new {kind} package not allowed in first-contribution lane: {package_dir}/ "
                "(use model-integration)"
            )
    return None


def parse_added_lines_by_file(diff_text: str) -> dict[str, list[str]]:
    current: str | None = None
    added: dict[str, list[str]] = {}
    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            # diff --git a/path b/path
            parts = line.split()
            if len(parts) >= 4:
                current = parts[3][2:] if parts[3].startswith("b/") else parts[3]
                added.setdefault(current, [])
            continue
        if line.startswith("+++ "):
            rhs = line[4:]
            if rhs.startswith("b/"):
                current = rhs[2:]
                added.setdefault(current, [])
            continue
        if current is None:
            continue
        if line.startswith("+") and not line.startswith("+++"):
            added.setdefault(current, []).append(line[1:])
    return added


def file_statuses(base: str) -> dict[str, str]:
    """Return path -> status letter (A/M/D/...) from name-status + dirty."""
    status: dict[str, str] = {}
    for blob in (
        run_git("diff", "--name-status", f"{base}...HEAD"),
        run_git("diff", "--name-status", "HEAD"),
        run_git("diff", "--name-status", "--cached"),
    ):
        for line in blob.splitlines():
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            st, path = parts[0][0], parts[-1]
            status[path] = st
    porcelain = run_git("status", "--porcelain", "--untracked-files=normal")
    for line in porcelain.splitlines():
        if line.startswith("?"):
            path = line[3:].strip()
            if path:
                status[path] = "A"
    return status


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=None, help="Base ref (default: main/origin/main)")
    parser.add_argument(
        "--allow-file",
        type=Path,
        default=None,
        help="Optional allowlist file (paths relative to repo root, one per line)",
    )
    parser.add_argument(
        "--docs-only",
        action="store_true",
        help="Skip the src/ requires tests/ rule",
    )
    parser.add_argument("--issue", default=None, help="Issue URL or Fixes #N for soft check")
    parser.add_argument("--test-cmd", default=None, help="Test command string for soft check")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat soft warnings as hard failures",
    )
    args = parser.parse_args(argv)

    errors: list[str] = []
    warnings: list[str] = []

    try:
        base = detect_base(args.base)
        files = changed_files(base)
        statuses = file_statuses(base)
        diff_text = unified_diff(base)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if not files:
        print("OK: no changed files vs base/worktree.")
        return 0

    allow = load_allowlist(args.allow_file)

    src_changed = False
    tests_changed = False
    docs_changed = False
    copied_from_touched = False

    for path in files:
        if path.startswith("src/"):
            src_changed = True
        if path.startswith("tests/"):
            tests_changed = True
        if path.startswith("docs/"):
            docs_changed = True

        deny_reason = is_denied(path)
        if deny_reason:
            errors.append(deny_reason)

        if allow is not None and path not in allow:
            errors.append(f"outside allowlist (--allow-file): {path}")

        surface = new_surface_reason(base, path, statuses.get(path, "M"))
        if surface:
            errors.append(surface)

    added_by_file = parse_added_lines_by_file(diff_text)
    for path, lines in added_by_file.items():
        is_test = path.startswith("tests/") or "/test_" in path or path.startswith("examples/")
        for line in lines:
            if COPIED_FROM.search(line):
                copied_from_touched = True
            if is_test:
                for pat in UNITTEST_PATTERNS:
                    if pat.search(line):
                        errors.append(f"{path}: new unittest-style test pattern: {line.strip()}")
                for pat in SLOW_PATTERNS:
                    if pat.search(line):
                        errors.append(f"{path}: new slow-test gate in day-one lane: {line.strip()}")
            for pat, msg in ANTIPATTERN_RULES:
                if pat.search(line):
                    # print() only hard-fail under src/ or tests/
                    if "debug print" in msg and not (
                        path.startswith("src/") or path.startswith("tests/")
                    ):
                        continue
                    errors.append(f"{path}: {msg} — `{line.strip()}`")

    # Copied-from edits: warn to run make fix-copies (also scan removed/context via full diff)
    if COPIED_FROM.search(diff_text):
        copied_from_touched = True
    if copied_from_touched:
        warnings.append(
            "diff touches `# Copied from` — run `make fix-copies` and include the sync before PR"
        )

    if src_changed and not tests_changed and not args.docs_only:
        # Allow pure docs/docstring? still require tests for src/
        errors.append(
            "src/ changed but no tests/ changes — add/extend a test, or pass --docs-only "
            "only for documentation-only work that does not change src/"
        )

    if args.docs_only and src_changed:
        errors.append("--docs-only set but src/ files changed")

    if not args.issue:
        warnings.append("no --issue provided (record Fixes #N / issue URL for the PR body)")
    if src_changed and not args.test_cmd and not args.docs_only:
        warnings.append("no --test-cmd provided (record the pytest command you ran)")

    # docs-only with only docs is fine
    if args.docs_only and not docs_changed and not files:
        pass

    print(f"Base: {base}")
    print(f"Changed files ({len(files)}):")
    for path in files:
        print(f"  {statuses.get(path, '?')} {path}")

    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print("\nHard failures:")
        for e in errors:
            print(f"  - {e}")
        print("\nFAILED")
        return 1

    if warnings and args.strict:
        print("\nFAILED (--strict: warnings treated as errors)")
        return 1

    print("\nOK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
