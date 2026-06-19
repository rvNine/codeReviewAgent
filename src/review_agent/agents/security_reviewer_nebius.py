from __future__ import annotations
from ..prompts import SECURITY_SYSTEM, build_user_payload
from ..schemas import Finding, FindingList

def review_security(sec_llm, changed: list[dict], context: list[dict],
                    tool_findings: list[dict], rubric: list[str] | None = None) -> list[Finding]:
    user = build_user_payload(changed, context, tool_findings, rubric)
    for attempt in range(2):
        try:
            result = sec_llm.complete_json(SECURITY_SYSTEM, user, FindingList)
            if isinstance(result, FindingList):
                return result.findings
        except Exception:
            if attempt == 1:
                return []
            user = "Return STRICTLY valid FindingList JSON.\n" + user
    return []
