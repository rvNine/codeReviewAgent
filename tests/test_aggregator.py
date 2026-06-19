from review_agent.schemas import Finding
from review_agent.agents.aggregator import aggregate


def _f(key, sev, conf, tool=None):
    return Finding(id="x", title="t", category="bug", severity=sev, confidence=conf,
                   file_path="a.py", evidence="e", impact="i", recommendation="r",
                   source_agent="bug_openai", dedupe_key=key, tool_support=tool or [])


def _ft(key, title, conf, tool=None, file="a.py", cat="bug"):
    return Finding(id="x", title=title, category=cat, severity="high", confidence=conf,
                   file_path=file, evidence="e", impact="i", recommendation="r",
                   source_agent="bug_openai", dedupe_key=key, tool_support=tool or [])


def test_near_duplicate_titles_merge_same_file_category():
    # Same file+category, different keys, strongly overlapping titles → one finding.
    out = aggregate(None, {"bug_openai": [
        _ft("k1", "Division by Zero in average function", 0.6),
        _ft("k2", "Potential Division by Zero in Statistical Functions", 0.8, ["ruff"]),
    ]})
    assert len(out) == 1
    assert out[0].confidence == 0.8                  # higher-confidence rep survives
    assert out[0].tool_support == ["ruff"]           # tool_support unioned


def test_distinct_issues_in_same_file_do_not_merge():
    # Same file+category but unrelated titles → kept separate.
    out = aggregate(None, {"bug_openai": [
        _ft("k1", "Division by Zero in average", 0.7),
        _ft("k2", "Unclosed file handle leaks descriptor", 0.7),
    ]})
    assert len(out) == 2


def test_different_files_never_merge():
    out = aggregate(None, {"bug_openai": [
        _ft("k1", "Division by Zero error", 0.7, file="a.py"),
        _ft("k2", "Division by Zero error", 0.7, file="b.py"),
    ]})
    assert len(out) == 2


def test_dedupe_keeps_higher_confidence_and_merges_tools():
    out = aggregate(None, {"bug_openai": [_f("k", "low", 0.4, ["ruff"])],
                           "tool": [_f("k", "low", 0.8, ["bandit"])]})
    assert len(out) == 1
    assert set(out[0].tool_support) == {"ruff", "bandit"}


def test_sorted_by_priority():
    out = aggregate(None, {"a": [_f("k1", "low", 0.5)], "b": [_f("k2", "critical", 0.9)]})
    assert out[0].severity == "critical"
