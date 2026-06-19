# Sample 14 — Security: Arbitrary Code Execution via eval

## Purpose
Adds `evaluate` that runs `eval` on a user-supplied string.

## Expected Finding Types
- **Security (RCE):** `eval` on untrusted input executes arbitrary Python. Fix: use a
  safe parser (`ast.literal_eval` or a real expression evaluator). Severity: critical.

## Source Agents
`security_nebius`; Bandit (B307) should also flag `eval`.
