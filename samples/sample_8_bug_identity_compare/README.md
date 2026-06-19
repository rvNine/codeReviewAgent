# Sample 8 — Bug: Identity vs Equality Comparison

## Purpose
Adds `is_enabled` that compares a string with `is` instead of `==`.

## Expected Finding Types
- **Bug (wrong operator):** `value is "yes"` compares object identity, not value;
  it works only by CPython interning accident and fails for computed strings.
  Fix: use `value == "yes"`.

## Source Agent
`bug_openai`; Ruff (F632) should also flag `is` with a literal.
