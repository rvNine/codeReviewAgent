# Sample 13 — Security: TLS Verification Disabled

## Purpose
Adds `fetch` that disables certificate verification (`verify=False`).

## Expected Finding Types
- **Security (MITM exposure):** disabling TLS verification allows man-in-the-middle
  attacks. Fix: remove `verify=False` (or pin a trusted CA bundle). Severity: medium/high.

## Source Agents
`security_nebius`; Bandit (B501) should also flag `verify=False`.
