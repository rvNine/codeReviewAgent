from review_agent.providers.llm import FakeLLM
from review_agent.schemas import Finding, FindingList
from review_agent.agents.bug_reviewer import review_bugs


def _finding():
    return Finding(id="b1", title="off-by-one", category="bug", severity="high",
                   confidence=0.8, file_path="a.py", evidence="e", impact="i",
                   recommendation="r", source_agent="bug_openai",
                   dedupe_key="a.py:1:bug:off-by-one")


def test_review_bugs_returns_canned_finding():
    llm = FakeLLM({"FindingList": FindingList(findings=[_finding()])})
    out = review_bugs(llm, [], [], [])
    assert len(out) == 1
    assert out[0].id == "b1"


class _RaisingLLM:
    def __init__(self):
        self.calls = 0

    def complete_json(self, system, user, schema):
        self.calls += 1
        raise RuntimeError("structured output failure")


def test_review_bugs_returns_empty_after_retry_on_failure():
    llm = _RaisingLLM()
    out = review_bugs(llm, [], [], [])
    assert out == []
    # one initial attempt + one schema-repair retry
    assert llm.calls == 2
