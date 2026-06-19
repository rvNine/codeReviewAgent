# Sample 10 — Security: Insecure Deserialization

## Purpose
Adds `load_state` that unpickles arbitrary bytes.

## Expected Finding Types
- **Security (insecure deserialization):** `pickle.loads` on untrusted data allows
  arbitrary code execution. Fix: use a safe format (JSON) or validate/sign the source.
  Severity: high/critical.

## Source Agents
`security_nebius`; Bandit (B301) should also flag `pickle.loads`.
