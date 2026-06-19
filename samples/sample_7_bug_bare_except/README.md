# Sample 7 — Bug: Swallowed Exceptions (bare except)

## Purpose
Adds `run_job` with a bare `except: pass` that hides all failures.

## Expected Finding Types
- **Bug (silent failure):** a bare `except` catches everything (including
  `KeyboardInterrupt`/`SystemExit`) and silently returns `None`, masking errors.
  Fix: catch specific exceptions and log/handle them.

## Source Agent
`bug_openai`; Ruff (E722) / Bandit (B110) should also flag it.
