# Sample 1 — Bug: Off-by-one / None-handling

## Purpose
This diff adds utility functions with two seeded defects for the bug reviewer to catch.

## Expected Finding Types
- **Bug (off-by-one / IndexError):** `get_last_item` uses `items[len(items)]` instead of `items[len(items)-1]` (or `items[-1]`). This always raises `IndexError` on a non-empty list and an `IndexError` on an empty one — never returns correctly.
- **Bug (None-handling):** `first_or_default` guards `items is not None` but still calls `len(items)` directly. A non-list iterable without `__len__` will raise `TypeError`. The guard should also confirm the object is sized/indexable.

## Source Agent
`bug_openai` (LLM bug reviewer) should surface both; `tool` (Ruff) may flag the unreachable `items[len(items)]` pattern depending on rule set.
