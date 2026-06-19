# Sample 3 — Tests: New Function with No Accompanying Test

## Purpose
This diff adds two new functions (`apply_discount`, `bulk_discount`) in `src/inventory/discount.py` with no corresponding test file or test cases.

## Expected Finding Types
- **Test (missing unit tests):** No `test_discount.py` or equivalent is added alongside the new functions. The test reviewer should flag missing coverage for:
  - Normal discount application (e.g., 10% off £100 → £90.00).
  - Edge case: `percent=0` (no discount) and `percent=100` (free).
  - Error case: negative or >100 percent raises `ValueError`.
  - `bulk_discount` with empty list and mixed prices.
- **Test (no regression test):** The `ValueError` path in `apply_discount` lacks a test asserting the raised exception message.

## Source Agent
`test_openai` (OpenAI test reviewer) is the primary detector. `bug_openai` may additionally note the missing guard for negative `price`.
