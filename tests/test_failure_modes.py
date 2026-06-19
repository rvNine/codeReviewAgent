import json
import os

import pytest
from langgraph.types import Command

from review_agent.config import get_settings
from review_agent.graph import build_graph
from review_agent.state import new_state
from review_agent.tools.static_tools import run_static_tools


@pytest.fixture
def disable_retrieval():
    """Force USE_RETRIEVAL=0 and refresh the cached settings, restoring afterwards.

    get_settings is lru_cached, so the flag only takes effect after cache_clear().
    """
    prev = os.environ.get("USE_RETRIEVAL")
    os.environ["USE_RETRIEVAL"] = "0"
    get_settings.cache_clear()
    try:
        yield
    finally:
        if prev is None:
            os.environ.pop("USE_RETRIEVAL", None)
        else:
            os.environ["USE_RETRIEVAL"] = prev
        get_settings.cache_clear()


def test_degraded_retrieval_completes_gracefully(tmp_path, disable_retrieval):
    assert get_settings().use_retrieval is False
    d = tmp_path / "c.diff"
    d.write_text("diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,2 @@\n+x = 1\n")

    g = build_graph(None)
    cfg = {"configurable": {"thread_id": "t_degraded"}}
    res = g.invoke(new_state("t_degraded", diff_path=str(d), mode="deep"), cfg)
    while "__interrupt__" in res:
        payload = res["__interrupt__"][0].value
        res = g.invoke(Command(resume={"decision": payload["choices"][0]}), cfg)

    assert res["status"] in {"completed", "stopped"}
    assert res["retrieval_summary"]["degraded"] is True


def test_runtime_pinecone_failure_degrades(tmp_path, monkeypatch):
    """A Pinecone store that constructs fine but raises at upsert/query time must
    degrade the run, not crash it (spec: Pinecone failure does not crash the run).

    get_vector_store() only guards construction; this exercises the runtime path.
    """
    class RaisingStore:
        def upsert(self, *a, **k):
            raise RuntimeError("dimension 1536 does not match index 512")
        def query(self, *a, **k):
            raise RuntimeError("dimension 1536 does not match index 512")

    import review_agent.graph as gmod
    monkeypatch.setattr(gmod, "get_vector_store", lambda: (RaisingStore(), False))

    d = tmp_path / "c.diff"
    d.write_text("diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,2 @@\n+x = 1\n")

    g = build_graph(None)
    cfg = {"configurable": {"thread_id": "t_runtime_fail"}}
    res = g.invoke(new_state("t_runtime_fail", diff_path=str(d), mode="deep"), cfg)
    while "__interrupt__" in res:
        payload = res["__interrupt__"][0].value
        res = g.invoke(Command(resume={"decision": payload["choices"][0]}), cfg)

    assert res["status"] == "completed"
    assert res["retrieval_summary"]["degraded"] is True
    assert any(e["where"] in {"index", "retrieve"} for e in res.get("errors", []))


def test_tool_findings_are_redacted_at_boundary():
    """Static tools scan the unredacted file, so their findings may quote secrets
    verbatim (e.g. bandit B105). _redact_tool_result must scrub them at the
    static_tools_node boundary so neither the LLM payload nor the written report
    leaks them (spec: redact secrets before sending to OpenAI/Nebius/Pinecone).
    """
    from review_agent.graph import _redact_tool_result
    tr = {"tool_name": "bandit", "status": "success", "parsed_findings": [{
        "id": "bandit_0",
        "title": "Possible hardcoded password: 'hunter2_secret_password'",
        "evidence": "PASSWORD = 'hunter2_secret_password'",
        "recommendation": "Remove the secret",
        "impact": "Credential leak",
    }]}
    blob = json.dumps(_redact_tool_result(tr))
    assert "hunter2_secret_password" not in blob


def test_missing_static_tool_is_skipped(monkeypatch):
    # Simulate the binary being absent regardless of what is installed locally.
    import review_agent.tools.static_tools as st
    monkeypatch.setattr(st.shutil, "which", lambda _name: None)

    results = run_static_tools(".", ["a.py"], ["ruff"])
    assert results["ruff"].status == "skipped"


def test_repo_review_with_empty_diff_scans_repo(tmp_path, monkeypatch):
    """Regression: a repo review whose diff yields no changed files (e.g. the
    target directory is not a git repo) must still run the static tools against
    the repo root, not skip them as a 'diff-only review'."""
    import review_agent.graph as gmod
    from review_agent.graph import static_tools_node
    from review_agent.schemas import ToolResult

    calls = {}

    def fake_run(root, files, tools):
        calls["root"], calls["files"] = root, files
        return {t: ToolResult(tool_name=t, status="success") for t in tools}

    monkeypatch.setattr(gmod, "run_static_tools", fake_run)

    state = {"input_type": "repo", "repo_path": str(tmp_path),
             "changed_files": [], "status": "reviewing",
             "review_plan": {"tools_to_run": ["ruff", "bandit"]}}
    out = static_tools_node(state)

    assert calls.get("root") == str(tmp_path)
    for tr in out["tool_results"].values():
        assert tr["status"] != "skipped"
        assert tr["error_message"] != "no changed files on disk (diff-only review)"


def test_diff_only_review_skips_absent_paths(tmp_path, monkeypatch):
    """A diff-only review (no repo on disk) must keep skipping cleanly when the
    changed paths don't exist locally, rather than scanning the cwd."""
    import review_agent.graph as gmod
    from review_agent.graph import static_tools_node

    monkeypatch.setattr(gmod, "run_static_tools",
                        lambda *a, **k: pytest.fail("static tools must not run for diff-only"))

    state = {"input_type": "diff", "diff_path": str(tmp_path / "c.diff"),
             "changed_files": [{"file_path": "does/not/exist.py"}], "status": "reviewing",
             "review_plan": {"tools_to_run": ["ruff", "bandit"]}}
    out = static_tools_node(state)

    for tr in out["tool_results"].values():
        assert tr["status"] == "skipped"
