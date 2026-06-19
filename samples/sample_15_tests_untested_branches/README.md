# Sample 15 — Tests: Untested Branches

## Purpose
Adds `tax_rate` with several country branches and no tests.

## Expected Finding Types
- **Test (branch coverage):** each country branch (US/UK/DE) and the default/unknown
  country path needs a test. Recommend cases per branch plus boundary amounts.

## Source Agent
`test_openai` is the primary detector.
