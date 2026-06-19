# Sample 2 — Security: Shell Injection + Hardcoded Secret

## Purpose
This diff introduces two high-severity security issues into `src/auth.py`.

## Expected Finding Types
- **Security (hardcoded secret):** `API_KEY = "sk-abcd1234efgh5678ijkl"` — an OpenAI-style API key is hardcoded in source. Should be loaded from environment/vault. Severity: critical.
- **Security (shell injection):** `subprocess.run(cmd, shell=True, ...)` — passing `shell=True` with an externally supplied `cmd` enables arbitrary command injection. Severity: critical.

## Source Agents
- `security_nebius` (Nebius LLM security reviewer) — primary detector.
- `tool` (Bandit B602 / Semgrep) — should also flag `shell=True` and hardcoded credential patterns.
- Redaction layer will mask `sk-abcd1234efgh5678ijkl` before any LLM sees it.
