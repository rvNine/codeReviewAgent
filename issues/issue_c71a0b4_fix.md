# Issue: Repo review returns the same canned report for every repository

- **ID / fix commit:** `c71a0b4`
- **Branch:** `ui-feature-addition`
- **Status:** Fixed
- **Area:** `src/review_agent/graph.py` → `static_tools_node`

## Symptom

On `ui-feature-addition`, reviewing any directory in "Entire repository" / deep
mode produced the **same single finding for every repo**:

> [HIGH] Missing Unit Tests for New Functionality — `src/new_feature.py:10`
> (function `calculate_total`)

…with all static tools (`ruff`, `bandit`, `semgrep`) reported as `skipped`.
The referenced file did not exist in the reviewed repos. On `main`, the same
input produced a real, repo-specific report.

## Root cause

A chain of four steps, but the real defect is step 2.

1. **Empty diff.** "Entire repository" mode diffs the target against git's
   empty-tree hash (`4b825dc6…`). This only works on a real git repo. The target
   being tested (`/home/ravi/Projects/AgenticAI/tobetested`) was **not its own
   git repo**, so the diff was empty → `changed_files = 0`.

2. **Static tools skipped (the regression).** The branch added an on-disk
   existence filter in `static_tools_node`. When `changed_files` was empty, the
   filtered file list was also empty, so the node fell into its `else` branch and
   **skipped all static tools** as "diff-only review."
   - On `main`, an empty file list was instead passed to `run_static_tools`,
     which **scans the whole repo root** and produces real findings. The branch
     threw that fallback away.

3. **Empty reviewer payload.** With no diff hunks *and* no tool findings, the
   bug/security/test reviewers received an essentially empty payload, so the LLM
   invented a generic placeholder finding.

4. **Identical output every time.** The branch also added `seed=7` to the LLM
   calls for determinism. Combined with the empty payload, this made the
   hallucinated finding **byte-identical for every repo** — hence "same report
   every time."

The `seed` (step 4) and empty payload (step 3) were downstream consequences, not
the bug. The trigger was reviewing a **non-git directory**; real git repos like
`fdip_rag` produced a non-empty 58-file diff, so the bug did not bite there.

## Fix

In `static_tools_node`, when no changed files resolve on disk, branch on input
type:

- **Repo review** (`state.get("repo_path")` set) → `run_static_tools(root, [], tools)`
  so the tools scan the repo root (restores `main`'s behavior).
- **Diff-only review** → keep skipping cleanly (missing paths are expected there).

The existence filter is preserved for genuine diff reviews. The `seed` and
`_merge_near_duplicates` were left unchanged.

## Regression tests

`tests/test_failure_modes.py`:

- `test_repo_review_with_empty_diff_scans_repo` — repo review + empty
  `changed_files` ⇒ `run_static_tools` is called against the repo root, no result
  is `skipped`. (Was RED before the fix.)
- `test_diff_only_review_skips_absent_paths` — diff review + non-existent paths
  ⇒ tools stay `skipped`, `run_static_tools` never called.

## Verification

- `python3 -m pytest -q` → 31 passed.
- Mock-mode run: `tobetested` now reports ruff/bandit `success` instead of all
  `skipped`; `fdip_rag` unchanged (58-file review).
