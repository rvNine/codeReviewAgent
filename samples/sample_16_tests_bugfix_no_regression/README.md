# Sample 16 — Tests: Bug Fix Without Regression Test

## Purpose
Modifies `truncate` to fix a bug (it previously always appended `...`, even when no
truncation occurred) but adds no test covering the fix.

## Expected Finding Types
- **Test (missing regression test):** the fix changes behavior for the `len(s) <= n`
  case; a regression test should assert no ellipsis is added when the string is short,
  and that it is added when truncated.

## Source Agent
`test_openai` is the primary detector.
