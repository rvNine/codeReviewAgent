# Sample 9 — Security: SQL Injection

## Purpose
Adds `get_user` building a SQL query via string formatting of untrusted input.

## Expected Finding Types
- **Security (SQL injection):** `username` is interpolated directly into the query;
  an attacker can inject SQL. Fix: use parameterized queries (`cur.execute(sql, (username,))`).
  Severity: high/critical.

## Source Agents
`security_nebius` is the primary detector; Bandit (B608) / Semgrep should corroborate.
