# Sample 5 — Bug: Division by Zero

## Purpose
Adds two functions that divide without guarding against a zero denominator.

## Expected Finding Types
- **Bug (ZeroDivisionError):** `average([])` divides by `len(values) == 0`.
- **Bug (ZeroDivisionError):** `percentage(part, 0)` divides by `whole == 0`.
  Both need explicit zero/empty checks.

## Source Agent
`bug_openai` is the primary detector.
