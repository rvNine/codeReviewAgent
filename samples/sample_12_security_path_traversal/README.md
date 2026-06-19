# Sample 12 — Security: Path Traversal

## Purpose
Adds `read_file` that joins a user-supplied `name` onto a base path with no checks.

## Expected Finding Types
- **Security (path traversal):** `name` like `../../etc/passwd` escapes `base`.
  Fix: normalize and verify the resolved path stays within `base`
  (`os.path.realpath` + prefix check). Severity: high.

## Source Agents
`security_nebius`; Semgrep path-traversal rules may corroborate.
