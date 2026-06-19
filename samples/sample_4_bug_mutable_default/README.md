# Sample 4 — Bug: Mutable Default Argument

## Purpose
Adds `add_item` using a mutable default argument (`bucket=[]`).

## Expected Finding Types
- **Bug (shared mutable default):** the default list is created once at definition
  time and shared across all calls, so items accumulate across unrelated calls.
  Fix: default to `None` and create a new list inside the function.

## Source Agent
`bug_openai` is the primary detector; Ruff/Bandit (B006) may also flag it.
