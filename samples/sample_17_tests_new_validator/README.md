# Sample 17 — Tests: New Validator With Error Paths

## Purpose
Adds `validate_email` with several validation/error branches and no tests.

## Expected Finding Types
- **Test (happy path):** valid email is normalized to lowercase.
- **Test (error paths):** missing `@`, empty local part, and domain without a dot each
  raise `ValueError` — assert the raised exception per case.

## Source Agent
`test_openai` is the primary detector.
