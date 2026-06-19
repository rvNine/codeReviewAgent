from __future__ import annotations
from .schemas import Finding

SEVERITY_WEIGHTS = {"critical": 1.00, "high": 0.80, "medium": 0.55, "low": 0.30, "info": 0.10}

def priority_score(f: Finding, exploitability: float = 0.5) -> float:
    tool_bonus = 1.0 if f.tool_support else 0.0
    return (
        SEVERITY_WEIGHTS[f.severity] * 0.45
        + f.confidence * 0.25
        + exploitability * 0.20
        + tool_bonus * 0.10
    )

def apply_human_required(f: Finding, tool_llm_disagree: bool = False) -> Finding:
    require = (
        f.severity in {"critical", "high"}
        or (f.category == "security" and f.confidence < 0.75)
        or bool(f.suggested_patch)  # recommends a patch/command → human reviews
        or tool_llm_disagree
    )
    if require and not f.human_required:
        return f.model_copy(update={"human_required": True})
    return f

def sort_by_priority(findings: list[Finding]) -> list[Finding]:
    return sorted(findings, key=priority_score, reverse=True)
