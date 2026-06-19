from __future__ import annotations
from pathlib import Path
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from .state import ReviewState
from .config import get_settings
from .providers.llm import get_llm
from .providers.security_llm import get_security_llm
from .providers.embeddings import get_embeddings
from .providers.vector_store import get_vector_store
from .tools.git_tools import git_diff, parse_unified_diff, DiffError
from .tools.file_tools import detect_language, is_test_file, is_generated
from .tools.static_tools import run_static_tools
from .retrieval.chunker import chunk_file
from .redaction import redact
from .agents.bug_reviewer import review_bugs
from .agents.security_reviewer_nebius import review_security
from .agents.test_reviewer import review_tests
from .agents.aggregator import aggregate
from .schemas import ReviewPlan, Finding
from .human import approval
from . import reports


def intake_node(state: ReviewState) -> dict:
    if not state.get("repo_path") and not state.get("diff_path"):
        return {"status": "failed",
                "errors": state.get("errors", []) + [{"where": "intake", "message": "no input"}]}
    itype = "repo" if state.get("repo_path") else "diff"
    # The repo id seeds the Pinecone namespace, so it must be distinct per input.
    # Diff files are commonly all named "change.diff", so use the containing
    # folder (e.g. sample_5_bug_div_zero) — falling back to the file stem — to
    # avoid namespace collisions that cross-contaminate retrieval between runs.
    if state.get("repo_path"):
        repo_id = Path(state["repo_path"]).name
    else:
        p = Path(state["diff_path"])
        repo_id = p.parent.name or p.stem
    return {"status": "scanned", "input_type": itype,
            "repo_metadata": {"repo": repo_id}}


def scan_node(state: ReviewState) -> dict:
    try:
        if state.get("diff_path"):
            diff_text = Path(state["diff_path"]).read_text()
        else:
            diff_text = git_diff(state["repo_path"], state.get("base_branch"),
                                 state.get("head_branch"))
    except (DiffError, OSError) as e:
        return {"status": "failed",
                "errors": state.get("errors", []) + [{"where": "scan", "message": str(e)}]}
    parsed = parse_unified_diff(diff_text)
    changed = []
    for f in parsed:
        if f["is_binary"] or is_generated(f["file_path"]):
            continue
        changed.append({"file_path": f["file_path"],
                        "language": detect_language(f["file_path"]),
                        "is_test": is_test_file(f["file_path"]), "hunks": f["hunks"]})
    return {"changed_files": changed, "status": "scanned"}


def redact_chunk_node(state: ReviewState) -> dict:
    chunks, all_hits = [], []
    new_changed = []
    for cf in state.get("changed_files", []):
        new_hunks = []
        for h in cf["hunks"]:
            red, hits = redact(h.get("content", ""))
            all_hits += hits
            new_h = {**h, "content": red}
            # Hunks may also carry raw per-line text (e.g. added_lines) that
            # build_user_payload serializes verbatim; redact those too so secrets
            # never reach the LLM payload.
            if isinstance(h.get("added_lines"), list):
                new_h["added_lines"] = [redact(ln)[0] for ln in h["added_lines"]]
            new_hunks.append(new_h)
            chunks += chunk_file(cf["file_path"], red, cf["language"], cf["is_test"])
        new_changed.append({**cf, "hunks": new_hunks})
    return {"changed_files": new_changed, "code_chunks": chunks,
            "redaction_report": {"secrets_found": len(all_hits)}, "status": "scanned"}


def index_node(state: ReviewState) -> dict:
    s = get_settings()
    if not s.use_retrieval:
        return {"pinecone_upserts": {"skipped": True}}
    store, degraded = get_vector_store()
    if degraded:
        return {"pinecone_upserts": {"degraded": True}}
    emb = get_embeddings()
    chunks = state.get("code_chunks", [])
    # Runtime embed/upsert failures (e.g. Pinecone dimension mismatch, transient
    # API errors) must degrade gracefully, never crash the run (spec FR/NFR,
    # arch §15: "Pinecone failure does not crash the full run").
    try:
        if chunks:
            vectors = emb.embed([c["text"] for c in chunks])
            ns = f"repo::{state.get('repo_metadata',{}).get('repo','x')}::code"
            store.upsert(ns, [{"id": c["id"], "vector": v, "text": c["text"],
                               "source_type": "test" if c["is_test"] else "code",
                               "metadata": {"file_path": c["file_path"]}}
                              for c, v in zip(chunks, vectors)])
    except Exception as e:
        return {"pinecone_upserts": {"degraded": True},
                "errors": state.get("errors", []) + [{"where": "index", "message": str(e)}]}
    return {"pinecone_upserts": {"count": len(chunks)}}


def retrieve_node(state: ReviewState) -> dict:
    s = get_settings()
    store, degraded = get_vector_store()
    if not s.use_retrieval or degraded:
        return {"retrieved_context": {"degraded": True, "items": []},
                "retrieval_summary": {"degraded": True, "retrieved": 0}}
    emb = get_embeddings()
    repo = state.get("repo_metadata", {}).get("repo", "x")
    items = []
    # Same graceful-degradation contract as index_node: a runtime query/embed
    # failure marks retrieval degraded rather than crashing the run.
    try:
        for cf in state.get("changed_files", [])[:25]:
            q = f"{cf['file_path']} " + " ".join(h.get("content", "")[:200] for h in cf["hunks"])
            vec = emb.embed([q])[0]
            items += [c.model_dump() for c in store.query(f"repo::{repo}::code", vec, 5)]
    except Exception as e:
        return {"retrieved_context": {"degraded": True, "items": []},
                "retrieval_summary": {"degraded": True, "retrieved": 0},
                "errors": state.get("errors", []) + [{"where": "retrieve", "message": str(e)}]}
    return {"retrieved_context": {"degraded": False, "items": items},
            "retrieval_summary": {"degraded": False, "retrieved": len(items)}}


def plan_node(state: ReviewState) -> dict:
    llm = get_llm()
    from .prompts import PLANNER_SYSTEM, build_user_payload
    try:
        plan = llm.complete_json(PLANNER_SYSTEM,
                                 build_user_payload(state.get("changed_files", []),
                                                    state.get("retrieved_context", {}).get("items", []),
                                                    []), ReviewPlan)
        plan_d = plan.model_dump() if isinstance(plan, ReviewPlan) else ReviewPlan().model_dump()
    except Exception:
        plan_d = ReviewPlan().model_dump()
    mode = state.get("mode", "deep")
    if mode == "security-only":
        plan_d["agents_to_run"] = ["security_nebius"]
    elif mode == "tests-only":
        plan_d["agents_to_run"] = ["test_openai"]
    return {"review_plan": plan_d, "status": "planned"}


def plan_gate_node(state: ReviewState) -> dict:
    decision = interrupt(approval.plan_gate_payload(state))
    choice = (decision or {}).get("decision", "approve")
    decisions = approval.record_decision(state, "plan_approval", choice,
                                         (decision or {}).get("note", ""))
    if choice == "reject":
        return {"status": "stopped", "human_decisions": decisions}
    return {"status": "running_tools", "human_decisions": decisions}


# Free-text fields of a tool finding that may quote source lines verbatim.
# Static tools scan the unredacted on-disk file, so e.g. bandit's B105 embeds the
# literal secret ("Possible hardcoded password: '...'"). Redact at this boundary
# so neither the LLM payload nor the written report leaks it (same rule as diff
# content): redact secrets before they reach OpenAI/Nebius/Pinecone or disk.
_TOOL_TEXT_FIELDS = ("title", "evidence", "recommendation", "impact")


def _redact_tool_result(tr: dict) -> dict:
    out = dict(tr)
    out["parsed_findings"] = [
        {**f, **{k: redact(f[k])[0] for k in _TOOL_TEXT_FIELDS if isinstance(f.get(k), str)}}
        for f in tr.get("parsed_findings", [])
    ]
    return out


def static_tools_node(state: ReviewState) -> dict:
    if state.get("status") == "stopped":
        return {}
    from .schemas import ToolResult
    root = state.get("repo_path") or "."
    plan = state.get("review_plan", {})
    tools = plan.get("tools_to_run", ["ruff", "bandit", "semgrep"])
    # Static tools need real files on disk. In diff-only review the changed paths
    # don't exist locally, so skip cleanly instead of emitting file-not-found noise
    # (and never invoke a tool with an empty file list — it would scan the cwd).
    files = [cf["file_path"] for cf in state.get("changed_files", [])
             if (Path(root) / cf["file_path"]).exists()]
    if files:
        results = run_static_tools(root, files, tools)
    elif state.get("repo_path"):
        # Repo review with no resolvable changed files (e.g. the target is not a
        # git repo, so the diff is empty): scan the whole repo root rather than
        # skipping — otherwise the reviewers get an empty payload and the report
        # degrades to a generic placeholder finding.
        results = run_static_tools(root, [], tools)
    else:
        results = {t: ToolResult(tool_name=t, status="skipped",
                                 error_message="no changed files on disk (diff-only review)")
                   for t in tools if t in ("ruff", "bandit", "semgrep")}
    return {"tool_results": {k: _redact_tool_result(v.model_dump()) for k, v in results.items()},
            "status": "reviewing"}


def _tool_findings(state: ReviewState) -> list[dict]:
    # tool_results were already redacted at the static_tools_node boundary.
    out = []
    for tr in state.get("tool_results", {}).values():
        out += tr.get("parsed_findings", [])
    return out


def bug_node(state: ReviewState) -> dict:
    if state.get("status") == "stopped":
        return {}
    if "bug_openai" not in state.get("review_plan", {}).get("agents_to_run", []):
        return {}
    f = review_bugs(get_llm(), state.get("changed_files", []),
                    state.get("retrieved_context", {}).get("items", []), _tool_findings(state))
    raw = dict(state.get("raw_findings", {}))
    raw["bug_openai"] = [x.model_dump() for x in f]
    return {"raw_findings": raw}


def security_node(state: ReviewState) -> dict:
    if state.get("status") == "stopped":
        return {}
    if "security_nebius" not in state.get("review_plan", {}).get("agents_to_run", []):
        return {}
    sec, status = get_security_llm()
    f = review_security(sec, state.get("changed_files", []),
                        state.get("retrieved_context", {}).get("items", []),
                        _tool_findings(state), rubric=[])
    raw = dict(state.get("raw_findings", {}))
    raw["security_nebius"] = [x.model_dump() for x in f]
    return {"raw_findings": raw, "nebius_status": status}


def test_node(state: ReviewState) -> dict:
    if state.get("status") == "stopped":
        return {}
    if "test_openai" not in state.get("review_plan", {}).get("agents_to_run", []):
        return {}
    f = review_tests(get_llm(), state.get("changed_files", []),
                     state.get("retrieved_context", {}).get("items", []), _tool_findings(state))
    raw = dict(state.get("raw_findings", {}))
    raw["test_openai"] = [x.model_dump() for x in f]
    return {"raw_findings": raw}


def normalize_node(state: ReviewState) -> dict:
    if state.get("status") == "stopped":
        return {}
    valid: dict[str, list] = {}
    for src, items in state.get("raw_findings", {}).items():
        good = []
        for it in items:
            try:
                good.append(Finding(**it))
            except Exception:
                continue
        valid[src] = good
    return {"merged_findings": [f.model_dump() for fs in valid.values() for f in fs],
            "_valid_findings": {k: [f.model_dump() for f in v] for k, v in valid.items()}}


def aggregate_node(state: ReviewState) -> dict:
    if state.get("status") == "stopped":
        return {}
    from .schemas import Finding as F
    raw = {src: [F(**d) for d in items]
           for src, items in state.get("_valid_findings", {}).items()}
    merged = aggregate(get_llm(), raw)
    return {"prioritized_findings": [f.model_dump() for f in merged], "status": "aggregating"}


def final_gate_node(state: ReviewState) -> dict:
    if state.get("status") == "stopped":
        return {}
    decision = interrupt(approval.final_gate_payload(state))
    choice = (decision or {}).get("decision", "write")
    decisions = approval.record_decision(state, "final_write", choice,
                                         (decision or {}).get("note", ""))
    if choice == "stop":
        return {"status": "stopped", "human_decisions": decisions}
    return {"status": "completed", "human_decisions": decisions}


def report_node(state: ReviewState) -> dict:
    if state.get("status") == "stopped":
        return {}
    paths = reports.write_reports(dict(state), get_settings().output_dir)
    return {"report_paths": paths}


def build_graph(checkpoint_path: str | None = "review_checkpoints.sqlite"):
    g = StateGraph(ReviewState)
    for name, fn in [
        ("intake", intake_node), ("scan", scan_node), ("redact_chunk", redact_chunk_node),
        ("index", index_node), ("retrieve", retrieve_node), ("plan", plan_node),
        ("plan_gate", plan_gate_node), ("static_tools", static_tools_node),
        ("bug", bug_node), ("security", security_node), ("test", test_node),
        ("normalize", normalize_node), ("aggregate", aggregate_node),
        ("final_gate", final_gate_node), ("report", report_node)]:
        g.add_node(name, fn)
    g.add_edge(START, "intake")
    for a, b in [("intake", "scan"), ("scan", "redact_chunk"), ("redact_chunk", "index"),
                 ("index", "retrieve"), ("retrieve", "plan"), ("plan", "plan_gate"),
                 ("plan_gate", "static_tools")]:
        g.add_edge(a, b)
    # parallel reviewer fan-out
    for r in ("bug", "security", "test"):
        g.add_edge("static_tools", r)
        g.add_edge(r, "normalize")
    g.add_edge("normalize", "aggregate")
    g.add_edge("aggregate", "final_gate")
    g.add_edge("final_gate", "report")
    g.add_edge("report", END)

    if checkpoint_path:
        import sqlite3
        from langgraph.checkpoint.sqlite import SqliteSaver
        conn = sqlite3.connect(checkpoint_path, check_same_thread=False)
        checkpointer = SqliteSaver(conn)
    else:
        from langgraph.checkpoint.memory import MemorySaver
        checkpointer = MemorySaver()
    return g.compile(checkpointer=checkpointer)
