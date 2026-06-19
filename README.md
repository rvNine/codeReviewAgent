# Code Review Agent

A LangGraph-based **multi-agent code review system**. It scans a diff or repository,
redacts secrets, retrieves related context from Pinecone, then runs specialized
reviewer agents in parallel and produces a prioritized, human-approved report.

| Agent / step | Provider | Role |
|---|---|---|
| Planner | OpenAI | Decides which agents/tools to run |
| Bug reviewer | OpenAI | Bugs, anti-patterns, correctness |
| Security reviewer | **Nebius Token Factory** | Vulnerabilities (injection, secrets, crypto) |
| Test reviewer | OpenAI | Missing tests / coverage gaps |
| Aggregator | OpenAI | Dedupe, merge, prioritize findings |
| Static tools | ruff / bandit / semgrep | Corroborating evidence (repo mode) |
| Retrieval memory | Pinecone | Related code/test context (optional) |

Every agent returns JSON validated by Pydantic. Two **human approval gates**
(plan + final write) interrupt the graph. Secrets are redacted before any content
leaves for OpenAI, Nebius, or Pinecone. Reports are written only to the output dir.

---

## 1. Prerequisites

- Python ≥ 3.11
- [`uv`](https://docs.astral.sh/uv/) (used for env + dependency management)
- API keys: **OpenAI** (required), **Nebius** (security agent), **Pinecone** (retrieval, optional)

> The system runs fully offline with mocked providers when keys are absent — see
> [Mock mode](#7-mock-mode--running-without-keys).

---

## 2. Setup (uv)

```bash
# 1. Create an isolated environment
uv venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate

# 2. Install the package (editable) + UI + dev extras
uv pip install -e ".[demo,dev]"

# 3. Configure secrets
cp .env.example .env                 # then edit .env with your keys
```

Optional extras: `demo` (Streamlit UI), `dev` (pytest/ruff/bandit), `security` (semgrep),
`nebius` (native `langchain-nebius`; without it, the code uses the OpenAI-compatible
Nebius endpoint automatically).

To run any command without activating the venv, prefix with `uv run`, e.g.
`uv run review-agent review --help`.

---

## 3. Configuration (.env)

| Variable | Required | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | yes | — | Planner, bug, test, aggregator + embeddings |
| `OPENAI_CHAT_MODEL` | no | `gpt-4o-mini` | OpenAI chat model |
| `OPENAI_EMBEDDING_MODEL` | no | `text-embedding-3-small` | Embedding model (**1536-dim**) |
| `NEBIUS_API_KEY` | for security | — | Nebius Token Factory key |
| `NEBIUS_SECURITY_MODEL` | no | `meta-llama/Llama-3.3-70B-Instruct` | Security reviewer model |
| `PINECONE_API_KEY` | for retrieval | — | Pinecone key |
| `PINECONE_INDEX_NAME` | for retrieval | `code-review-agent` | Index name (must match embedding dim) |
| `OUTPUT_DIR` | no | `reports` | Where reports are written |
| `USE_RETRIEVAL` | no | `1` | Set `0` to disable Pinecone retrieval |
| `MOCK_LLM` | no | `0` | Force fake LLM/embeddings (offline) |
| `MOCK_VECTOR` | no | `0` | Force fake vector store (offline) |

**Pinecone index requirement:** the index dimension must equal the embedding model's
output. `text-embedding-3-small` emits **1536**, so create the index as
**dimension `1536`, metric `cosine`** (serverless is fine). A mismatch makes
retrieval degrade gracefully (the run still completes) but no context is retrieved.

---

## 4. Usage (CLI)

```bash
review-agent review [OPTIONS]
# or, without installing the script:
python -m review_agent.cli review [OPTIONS]
```

### Parameters

| Option | Type | Default | Description |
|---|---|---|---|
| `--repo` | path | — | Path to a git repo; reviews its working-tree/branch diff |
| `--diff` | path | — | Path to a unified `.diff` file to review |
| `--base` | str | — | Base git ref (with `--repo`), e.g. `main` |
| `--head` | str | — | Head git ref (with `--repo`), e.g. `feature-x` |
| `--language` | str | auto | Language hint, e.g. `python` |
| `--mode` | str | `deep` | `deep` \| `fast` \| `security-only` \| `tests-only` |
| `--no-retrieval` | flag | off | Skip Pinecone retrieval for this run |

Provide **either `--repo` or `--diff`** (at least one is required).

- **`--repo`** — reviews real files on disk, so **static tools (ruff/bandit) run**.
  Use `--base`/`--head` to review a branch range; omit them to review uncommitted changes.
- **`--diff`** — reviews a saved unified diff. Static tools report `skipped`
  (no files on disk); LLM agents + retrieval still run.

### Examples

```bash
# Review a unified diff file (deep review)
review-agent review --diff samples/sample_1_bug/change.diff --language python

# Review a branch range in a repo (static tools active)
review-agent review --repo /path/to/repo --base main --head feature-x

# Security-only review of uncommitted changes
review-agent review --repo /path/to/repo --mode security-only

# Review without Pinecone retrieval
review-agent review --diff change.diff --no-retrieval
```

### Human gates

The run pauses twice and prompts in the terminal:
1. **Plan gate** — `approve` / `reject` the planned agents/tools.
2. **Final gate** — `write` / `edit_summary` / `stop` before reports are written.

---

## 5. Output

Two files are written to `OUTPUT_DIR` (default `reports/`) per run:

- **`<run_id>.md`** — human report (13 sections: executive summary, plan & approval,
  files reviewed, static-tool summary, retrieval summary, prioritized findings,
  per-agent findings, escalation log, degraded-mode notes, raw IDs).
- **`<run_id>.json`** — machine-readable: `status`, `review_plan`, `files_reviewed`,
  `retrieval_summary`, `tool_results`, `findings`, `human_decisions`, `errors`.

Each finding is a validated `Finding` (severity, confidence, evidence, impact,
recommendation, `tests_to_add`, `source_agent`, `tool_support`, `human_required`).

---

## 6. UI (Streamlit)

```bash
# requires the `demo` extra
uv run streamlit run ui/streamlit_app.py
# or, with the venv activated:
streamlit run ui/streamlit_app.py
```

Then in the browser (default http://localhost:8501):
1. Enter a **Repo path** *or* **Diff path**.
2. Pick a **Mode** (`deep` / `fast` / `security-only` / `tests-only`).
3. Click **Start review**.
4. When a **Human gate** appears, choose a decision and click **Submit decision**
   (this happens twice: plan gate, then final gate).
5. On completion the UI shows the status, the report paths, and the prioritized findings.

> **macOS note:** the **📂 native picker works on macOS via AppleScript**
> (`osascript`), not Tkinter — Tkinter can't be used here because macOS forbids
> creating windows off the main thread and Streamlit runs the script on a worker
> thread. The picker dialog opens in its own process; if it ever appears *behind* the
> browser window, click the dialog (or its Dock icon) to bring it forward. You can
> always type the **Repo/Diff path** directly or use the **diff uploader** instead.

---

## 7. Sample test cases

Three seeded samples live under `samples/`, each a unified diff with known defects:

| Sample | Exercises | Expected finding |
|---|---|---|
| `sample_1_bug` | Bug reviewer | `IndexError` (off-by-one) + unsafe None-handling |
| `sample_2_security` | Security reviewer | Hardcoded API key + `shell=True` injection |
| `sample_3_tests` | Test reviewer | Missing unit tests for new functions |

**Run all three at once** (auto-approves both gates, writes `reports/eval_sample_*.{md,json}`):

```bash
uv run python -m review_agent.evals.run_evals
```

It prints a per-sample summary: `status`, `num_findings`, `report_paths`,
`nebius_status`, `retrieval_degraded`.

**Run a single sample interactively:**

```bash
review-agent review --diff samples/sample_2_security/change.diff --language python
```

---

## 8. Static analysis tools (optional)

```bash
uv pip install ruff bandit          # semgrep: add the `security` extra
```

Static tools only produce findings in **`--repo` mode** (they need files on disk);
in `--diff` mode they report `skipped`. Their findings appear in the report with
`tool_support: ["ruff"|"bandit"]` and are redacted before reaching the LLMs.

---

## 9. Mock mode / running without keys

Tests and CI run with no network access. The provider layer falls back to fakes when
keys are missing, or when forced:

```bash
MOCK_LLM=1 MOCK_VECTOR=1 review-agent review --diff samples/sample_1_bug/change.diff
```

Run the test suite (offline, deterministic — `conftest.py` forces mock mode):

```bash
uv run pytest -q
```

---

## 10. Degraded-mode behavior

The run never crashes on optional-dependency failure — it records the issue in
`errors` / degraded-mode notes and continues:

- **Pinecone unavailable / wrong dimension** → retrieval marked degraded, review continues.
- **Static tool not installed** → that tool marked `skipped`.
- **Nebius/model error** → security agent returns no findings (logged), rest proceeds.
- **Invalid model JSON** → that agent's malformed output is dropped on validation.
