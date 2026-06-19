from review_agent.schemas import Finding
from review_agent.scoring import priority_score, apply_human_required, sort_by_priority


def _f(sev, conf=0.9, **kw):
    base = dict(id="x", title="t", category="bug", severity=sev, confidence=conf,
                file_path="a.py", evidence="e", impact="i", recommendation="r",
                source_agent="bug_openai", dedupe_key="a.py:1:bug:x")
    base.update(kw)  # allow callers to override e.g. category="security"
    return Finding(**base)


def test_critical_outranks_low():
    assert priority_score(_f("critical")) > priority_score(_f("low"))


def test_human_required_for_high():
    assert apply_human_required(_f("high")).human_required


def test_low_conf_security_flagged():
    f = _f("low", conf=0.5, category="security")
    assert apply_human_required(f).human_required


def test_sort_order():
    out = sort_by_priority([_f("low"), _f("critical")])
    assert out[0].severity == "critical"
