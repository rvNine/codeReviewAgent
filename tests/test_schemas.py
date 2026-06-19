import pytest
from pydantic import ValidationError

from review_agent.schemas import Finding


_VALID = dict(
    id="x", title="t", category="bug", severity="high", confidence=0.5,
    file_path="a.py", evidence="e", impact="i", recommendation="r",
    source_agent="bug_openai", dedupe_key="a.py:1:bug:x",
)


def test_valid_finding_constructs():
    f = Finding(**_VALID)
    assert f.id == "x"
    assert f.human_required is False
    assert f.tests_to_add == []


def test_confidence_out_of_range_rejected():
    with pytest.raises(ValidationError):
        Finding(**{**_VALID, "confidence": 2.0})


def test_negative_confidence_rejected():
    with pytest.raises(ValidationError):
        Finding(**{**_VALID, "confidence": -0.1})
