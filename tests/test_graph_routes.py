from langgraph.types import Command

from review_agent.graph import build_graph
from review_agent.state import new_state
from review_agent.schemas import Finding


def _run(diff_path, thread_id="t1"):
    g = build_graph(None)
    cfg = {"configurable": {"thread_id": thread_id}}
    res = g.invoke(new_state(thread_id, diff_path=diff_path, mode="deep"), cfg)
    # auto-approve every gate
    while "__interrupt__" in res:
        payload = res["__interrupt__"][0].value
        res = g.invoke(Command(resume={"decision": payload["choices"][0]}), cfg)
    return res


def _write_diff(tmp_path):
    d = tmp_path / "c.diff"
    d.write_text("diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,2 @@\n+x = 1\n")
    return str(d)


def test_end_to_end_completes(tmp_path):
    res = _run(_write_diff(tmp_path))
    assert res["status"] in {"completed", "stopped"}
    assert "report_paths" in res


def test_plan_reject_stops(tmp_path):
    d = tmp_path / "c.diff"
    d.write_text("diff --git a/x.py b/x.py\n--- a/x.py\n+++ b/x.py\n@@ -1,1 +1,2 @@\n+x = 1\n")
    g = build_graph(None)
    cfg = {"configurable": {"thread_id": "t2"}}
    res = g.invoke(new_state("t2", diff_path=str(d)), cfg)
    res = g.invoke(Command(resume={"decision": "reject"}), cfg)
    assert res["status"] == "stopped"


def _mk(source_agent, key):
    return Finding(id=key, title="t", category="bug", severity="high", confidence=0.8,
                   file_path="x.py", start_line=1, evidence="e", impact="i",
                   recommendation="r", source_agent=source_agent, dedupe_key=key)


def test_fanout_reducer_keeps_all_three_findings(tmp_path, monkeypatch):
    """Each reviewer node returns one distinct finding concurrently; the additive
    raw_findings reducer must preserve all three into prioritized_findings."""
    import review_agent.graph as graph

    monkeypatch.setattr(graph, "review_bugs",
                        lambda *a, **k: [_mk("bug_openai", "x.py:1:bug:b")])
    monkeypatch.setattr(graph, "review_security",
                        lambda *a, **k: [_mk("security_nebius", "x.py:1:security:s")])
    monkeypatch.setattr(graph, "review_tests",
                        lambda *a, **k: [_mk("test_openai", "x.py:1:test:t")])

    res = _run(_write_diff(tmp_path), thread_id="t_fanout")
    keys = {f["dedupe_key"] for f in res.get("prioritized_findings", [])}
    assert keys == {"x.py:1:bug:b", "x.py:1:security:s", "x.py:1:test:t"}
