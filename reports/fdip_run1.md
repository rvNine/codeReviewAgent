# Code Review Report — fdip_run1

## 1. Executive Summary
Status: **completed**. Total findings: 13 (high:5, medium:7, low:1). Retrieval degraded: False.

## 2. Run Metadata
- Repo: fdip_rag  Base: 4b825dc642cb6eb9a060e54bf8d69288fbee4904  Head: None
- Providers: OpenAI (planner/bug/test/aggregator), Nebius (security: nebius), Pinecone (on)

## 3. Review Plan & Approval
```json
{
  "review_mode": "deep",
  "agents_to_run": [
    "bug_openai",
    "security_nebius",
    "test_openai"
  ],
  "tools_to_run": [
    "ruff",
    "bandit",
    "semgrep"
  ],
  "risky_commands": [],
  "requires_human_approval": true,
  "approval_reason": "",
  "context_strategy": {}
}
```

## 4. Files Reviewed
- `.env.example` (unknown, test=False)
- `.gitignore` (unknown, test=False)
- `ARCHITECTURE.md` (unknown, test=False)
- `CODE_REVIEW_REPORT.md` (unknown, test=False)
- `README.md` (unknown, test=False)
- `api/main.py` (python, test=False)
- `api/schemas.py` (python, test=False)
- `api/streaming.py` (python, test=False)
- `config/corpus.yaml` (unknown, test=False)
- `docker-compose.yml` (unknown, test=False)
- `fin_rag.egg-info/PKG-INFO` (unknown, test=False)
- `fin_rag.egg-info/SOURCES.txt` (unknown, test=False)
- `fin_rag.egg-info/dependency_links.txt` (unknown, test=False)
- `fin_rag.egg-info/entry_points.txt` (unknown, test=False)
- `fin_rag.egg-info/requires.txt` (unknown, test=False)
- `fin_rag.egg-info/top_level.txt` (unknown, test=False)
- `fin_rag/agent/checkpoint.py` (python, test=False)
- `fin_rag/agent/graph.py` (python, test=False)
- `fin_rag/agent/nodes.py` (python, test=False)
- `fin_rag/cli.py` (python, test=False)
- `fin_rag/config/corpus.py` (python, test=False)
- `fin_rag/config/settings.py` (python, test=False)
- `fin_rag/eval/__init__.py` (python, test=False)
- `fin_rag/eval/questions.csv` (unknown, test=False)
- `fin_rag/eval/ragas_metrics.py` (python, test=False)
- `fin_rag/eval/run_variants.py` (python, test=False)
- `fin_rag/generation/generate.py` (python, test=False)
- `fin_rag/generation/guardrails.py` (python, test=False)
- `fin_rag/generation/numeric.py` (python, test=False)
- `fin_rag/generation/prompt.py` (python, test=False)
- `fin_rag/index/build_index.py` (python, test=False)
- `fin_rag/index/embed.py` (python, test=False)
- `fin_rag/index/sparse.py` (python, test=False)
- `fin_rag/index/store.py` (python, test=False)
- `fin_rag/ingestion/chunkers/fixed.py` (python, test=False)
- `fin_rag/ingestion/chunkers/section_aware.py` (python, test=False)
- `fin_rag/ingestion/chunkers/table.py` (python, test=False)
- `fin_rag/ingestion/chunkers/transcript.py` (python, test=False)
- `fin_rag/ingestion/cleaners/sec.py` (python, test=False)
- `fin_rag/ingestion/cleaners/tables.py` (python, test=False)
- `fin_rag/ingestion/cleaners/transcript.py` (python, test=False)
- `fin_rag/ingestion/loaders/edgar.py` (python, test=False)
- `fin_rag/ingestion/loaders/transcripts.py` (python, test=False)
- `fin_rag/ingestion/loaders/xbrl.py` (python, test=False)
- `fin_rag/models.py` (python, test=False)
- `fin_rag/pipeline.py` (python, test=False)
- `fin_rag/retrieval/filters.py` (python, test=False)
- `fin_rag/retrieval/hybrid.py` (python, test=False)
- `fin_rag/retrieval/rerank.py` (python, test=False)
- `fin_rag/session/store.py` (python, test=False)
- `pyproject.toml` (unknown, test=False)
- `scripts/seed_transcripts.py` (python, test=False)
- `ui/api_client.py` (python, test=False)
- `ui/components/chat.py` (python, test=False)
- `ui/components/citations.py` (python, test=False)
- `ui/components/source_panel.py` (python, test=False)
- `ui/streamlit_app.py` (python, test=False)
- `uv.lock` (unknown, test=False)

## 5. Static Tool Summary
- ruff: success (12334 findings)
- bandit: success (4 findings)
- semgrep: skipped (0 findings)

## 6. Pinecone Retrieval Summary
```json
{
  "degraded": false,
  "retrieved": 125
}
```

## 7. Prioritized Findings
- **[HIGH]** Hardcoded API Keys in .env.example (conf 0.80) — `.env.example:1`
  - Evidence: The .env.example file contains placeholder API keys (OPENAI_API_KEY, VOYAGE_API_KEY, ALPHAVANTAGE_API_KEY) which should not be committed even as examples. While .env is gitignored, the example file with placeholder patterns could be misused.
  - Impact: If developers mistakenly commit .env or use similar patterns in code, secrets could be exposed.
  - Fix: Use environment variables or a secure secrets manager. Ensure .env is in .gitignore and never committed.
- **[HIGH]** Missing Module for /eval Endpoint (conf 0.90) — `CODE_REVIEW_REPORT.md:76`
  - Evidence: `api/main.py` imports `run_eval` from `fin_rag.eval.report`, but no `fin_rag/eval/report.py` file exists in the repository.
  - Impact: Calling `POST /eval` will fail at runtime before any evaluation runs.
  - Fix: Either add `fin_rag/eval/report.py` with `run_eval(variants)` that composes `load_questions`, `run_variant`, and `score_records`, or change `api/main.py` to import the actual function if it already exists under a different name.
- **[HIGH]** Missing integration tests for API endpoints (conf 0.90) — `ARCHITECTURE.md:1`
  - Evidence: New API endpoints described without corresponding integration tests to validate their functionality.
  - Impact: Unverified API endpoints may lead to undetected bugs or regressions in functionality.
  - Fix: Implement integration tests for all new API endpoints to ensure they function as expected under various scenarios.
- **[HIGH]** SSE Serialization Can Corrupt Multiline Streamed Tokens (conf 0.85) — `CODE_REVIEW_REPORT.md:7`
  - Evidence: `api/streaming.py` writes string payloads directly into one `data:` line, which can lead to malformed SSE events.
  - Impact: Answers containing paragraphs, bullets, tables, or line breaks may render incorrectly or lose content in the Streamlit UI.
  - Fix: Use one of these approaches: JSON-encode all event payloads, including tokens, and decode all payloads client-side, or split string payloads on newlines and emit one `data:` line per physical line.
- **[MEDIUM]** Missing Input Validation for Session ID (conf 0.90) — `api/main.py`
  - Evidence: Session ID is used directly from user input without validation. This could lead to session fixation or injection if not properly sanitized.
  - Impact: Potential session hijacking, unauthorized access to other users' sessions, or data leakage.
  - Fix: Validate session ID format (e.g., UUID) and ensure it's associated with the authenticated user.
- **[HIGH]** Missing unit tests for environment variable handling (conf 0.80) — `.env.example:1`
  - Evidence: New environment variables added without tests to validate their usage and loading.
  - Impact: Potential misconfiguration of environment variables leading to runtime errors or incorrect behavior.
  - Fix: Add unit tests to ensure that environment variables are loaded correctly and are accessible in the application context.
- **[MEDIUM]** Missing Rate Limiting (conf 0.80) — `api/main.py`
  - Evidence: No rate limiting on API endpoints. This could allow brute-force attacks, denial of service, or excessive API usage.
  - Impact: Increased resource consumption, potential downtime, or excessive costs.
  - Fix: Implement rate limiting per IP or user token.
- **[MEDIUM]** Potential SSRF via Qdrant URL (conf 0.70) — `.env.example:8`
  - Evidence: QDRANT_URL is configurable via environment variable. If an attacker can control this value (e.g., through environment manipulation), it could lead to SSRF attacks.
  - Impact: Internal service discovery, data exfiltration, or denial of service.
  - Fix: Restrict QDRANT_URL to localhost or internal network in production. Validate URL format and scheme.
- **[MEDIUM]** Streamlit Uses Shared Predictable Session IDs (conf 0.80) — `CODE_REVIEW_REPORT.md:21`
  - Evidence: The UI initializes every new browser session to the same server session ID, leading to potential session collisions.
  - Impact: Multiple users or browser tabs can collide on session IDs, allowing users to see or mutate each other's conversation state.
  - Fix: Generate a random per-browser session ID, for example with `uuid.uuid4()`, and store it in `st.session_state`.
- **[MEDIUM]** Agentic Path Skips Numeric Validation (conf 0.75) — `CODE_REVIEW_REPORT.md:60`
  - Evidence: The agentic path emits `done` with `faithfulness_ok=True` unconditionally, skipping numeric validation.
  - Impact: Users choosing `/ask-agentic` do not get the same numeric validation guardrail as `/ask`, potentially leading to unvalidated financial answers.
  - Fix: Run the same numeric validation summary in `stream_agentic` or return enough final state from the graph for `pipeline.answer_agentic` to apply the same post-generation checks as `answer`.
- **[MEDIUM]** Missing tests for SSE event handling (conf 0.70) — `CODE_REVIEW_REPORT.md:1`
  - Evidence: SSE serialization issues identified without tests to validate the correct handling of streamed events.
  - Impact: Malformed SSE events may lead to incorrect UI rendering or data loss during streaming.
  - Fix: Add tests to validate the serialization and parsing of SSE events, especially for multiline tokens.
- **[MEDIUM]** Missing tests for session ID generation (conf 0.60) — `CODE_REVIEW_REPORT.md:1`
  - Evidence: Shared session IDs can lead to user data collisions without tests to validate unique session ID generation.
  - Impact: Multiple users may interfere with each other's sessions, leading to data leakage or incorrect session states.
  - Fix: Implement tests to ensure that session IDs are generated uniquely for each user session.
- **[LOW]** API-Level k Parameter is Unused (conf 0.70) — `CODE_REVIEW_REPORT.md:46`
  - Evidence: `answer` accepts `k: int = 8`, but does not pass it into retrieval.
  - Impact: Callers cannot control answer-time retrieval depth through this parameter, which is misleading for internal callers.
  - Fix: Remove the parameter or thread it through `retrieve_and_rerank`.

## 8. Security Findings (Nebius)
- **[HIGH]** Hardcoded API Keys in .env.example (conf 0.80) — `.env.example:1`
  - Evidence: The .env.example file contains placeholder API keys (OPENAI_API_KEY, VOYAGE_API_KEY, ALPHAVANTAGE_API_KEY) which should not be committed even as examples. While .env is gitignored, the example file with placeholder patterns could be misused.
  - Impact: If developers mistakenly commit .env or use similar patterns in code, secrets could be exposed.
  - Fix: Use environment variables or a secure secrets manager. Ensure .env is in .gitignore and never committed.
- **[MEDIUM]** Missing Input Validation for Session ID (conf 0.90) — `api/main.py`
  - Evidence: Session ID is used directly from user input without validation. This could lead to session fixation or injection if not properly sanitized.
  - Impact: Potential session hijacking, unauthorized access to other users' sessions, or data leakage.
  - Fix: Validate session ID format (e.g., UUID) and ensure it's associated with the authenticated user.
- **[MEDIUM]** Missing Rate Limiting (conf 0.80) — `api/main.py`
  - Evidence: No rate limiting on API endpoints. This could allow brute-force attacks, denial of service, or excessive API usage.
  - Impact: Increased resource consumption, potential downtime, or excessive costs.
  - Fix: Implement rate limiting per IP or user token.
- **[MEDIUM]** Potential SSRF via Qdrant URL (conf 0.70) — `.env.example:8`
  - Evidence: QDRANT_URL is configurable via environment variable. If an attacker can control this value (e.g., through environment manipulation), it could lead to SSRF attacks.
  - Impact: Internal service discovery, data exfiltration, or denial of service.
  - Fix: Restrict QDRANT_URL to localhost or internal network in production. Validate URL format and scheme.

## 9. Bug & Anti-pattern Findings (OpenAI)
- **[HIGH]** Missing Module for /eval Endpoint (conf 0.90) — `CODE_REVIEW_REPORT.md:76`
  - Evidence: `api/main.py` imports `run_eval` from `fin_rag.eval.report`, but no `fin_rag/eval/report.py` file exists in the repository.
  - Impact: Calling `POST /eval` will fail at runtime before any evaluation runs.
  - Fix: Either add `fin_rag/eval/report.py` with `run_eval(variants)` that composes `load_questions`, `run_variant`, and `score_records`, or change `api/main.py` to import the actual function if it already exists under a different name.
- **[HIGH]** SSE Serialization Can Corrupt Multiline Streamed Tokens (conf 0.85) — `CODE_REVIEW_REPORT.md:7`
  - Evidence: `api/streaming.py` writes string payloads directly into one `data:` line, which can lead to malformed SSE events.
  - Impact: Answers containing paragraphs, bullets, tables, or line breaks may render incorrectly or lose content in the Streamlit UI.
  - Fix: Use one of these approaches: JSON-encode all event payloads, including tokens, and decode all payloads client-side, or split string payloads on newlines and emit one `data:` line per physical line.
- **[MEDIUM]** Streamlit Uses Shared Predictable Session IDs (conf 0.80) — `CODE_REVIEW_REPORT.md:21`
  - Evidence: The UI initializes every new browser session to the same server session ID, leading to potential session collisions.
  - Impact: Multiple users or browser tabs can collide on session IDs, allowing users to see or mutate each other's conversation state.
  - Fix: Generate a random per-browser session ID, for example with `uuid.uuid4()`, and store it in `st.session_state`.
- **[MEDIUM]** Agentic Path Skips Numeric Validation (conf 0.75) — `CODE_REVIEW_REPORT.md:60`
  - Evidence: The agentic path emits `done` with `faithfulness_ok=True` unconditionally, skipping numeric validation.
  - Impact: Users choosing `/ask-agentic` do not get the same numeric validation guardrail as `/ask`, potentially leading to unvalidated financial answers.
  - Fix: Run the same numeric validation summary in `stream_agentic` or return enough final state from the graph for `pipeline.answer_agentic` to apply the same post-generation checks as `answer`.
- **[LOW]** API-Level k Parameter is Unused (conf 0.70) — `CODE_REVIEW_REPORT.md:46`
  - Evidence: `answer` accepts `k: int = 8`, but does not pass it into retrieval.
  - Impact: Callers cannot control answer-time retrieval depth through this parameter, which is misleading for internal callers.
  - Fix: Remove the parameter or thread it through `retrieve_and_rerank`.

## 10. Test Coverage Recommendations (OpenAI)
- **[HIGH]** Missing integration tests for API endpoints (conf 0.90) — `ARCHITECTURE.md:1`
  - Evidence: New API endpoints described without corresponding integration tests to validate their functionality.
  - Impact: Unverified API endpoints may lead to undetected bugs or regressions in functionality.
  - Fix: Implement integration tests for all new API endpoints to ensure they function as expected under various scenarios.
- **[HIGH]** Missing unit tests for environment variable handling (conf 0.80) — `.env.example:1`
  - Evidence: New environment variables added without tests to validate their usage and loading.
  - Impact: Potential misconfiguration of environment variables leading to runtime errors or incorrect behavior.
  - Fix: Add unit tests to ensure that environment variables are loaded correctly and are accessible in the application context.
- **[MEDIUM]** Missing tests for SSE event handling (conf 0.70) — `CODE_REVIEW_REPORT.md:1`
  - Evidence: SSE serialization issues identified without tests to validate the correct handling of streamed events.
  - Impact: Malformed SSE events may lead to incorrect UI rendering or data loss during streaming.
  - Fix: Add tests to validate the serialization and parsing of SSE events, especially for multiline tokens.
- **[MEDIUM]** Missing tests for session ID generation (conf 0.60) — `CODE_REVIEW_REPORT.md:1`
  - Evidence: Shared session IDs can lead to user data collisions without tests to validate unique session ID generation.
  - Impact: Multiple users may interfere with each other's sessions, leading to data leakage or incorrect session states.
  - Fix: Implement tests to ensure that session IDs are generated uniquely for each user session.

## 11. Human Escalation Log
- plan_approval: approve — 
- final_write: write — 

## 12. Tool Failures & Degraded-Mode Notes

## 13. Appendix: Raw Finding IDs
- SEC-001 :: env-secrets-example
- 1 :: CODE_REVIEW_REPORT.md:76:bug:missing_module_eval
- test-002 :: test-002
- 2 :: CODE_REVIEW_REPORT.md:7:bug:sse_serialization
- SEC-002 :: session-id-validation
- test-001 :: test-001
- SEC-004 :: rate-limiting-missing
- SEC-003 :: ssrf-qdrant-url
- 3 :: CODE_REVIEW_REPORT.md:21:bug:shared_session_ids
- 4 :: CODE_REVIEW_REPORT.md:60:bug:agentic_numeric_validation
- test-003 :: test-003
- test-004 :: test-004
- 5 :: CODE_REVIEW_REPORT.md:46:bug:unused_k_parameter