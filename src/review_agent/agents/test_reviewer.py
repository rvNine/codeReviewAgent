from __future__ import annotations
from ..prompts import TEST_SYSTEM, build_user_payload
from ..schemas import Finding, FindingList

def review_tests(llm, changed: list[dict], context: list[dict],
                 tool_findings: list[dict]) -> list[Finding]:
    user = build_user_payload(changed, context, tool_findings)
    for attempt in range(2):
        try:
            result = llm.complete_json(TEST_SYSTEM, user, FindingList)
            if isinstance(result, FindingList):
                return result.findings
        except Exception:
            if attempt == 1:
                return []
            user = "Return STRICTLY valid FindingList JSON.\n" + user
    return []
