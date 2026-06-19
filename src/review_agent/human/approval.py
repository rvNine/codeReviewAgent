from __future__ import annotations


def plan_gate_payload(state: dict) -> dict:
    return {"gate": "plan_approval", "review_plan": state.get("review_plan", {}),
            "choices": ["approve", "edit", "reject"]}


def risky_gate_payload(state: dict) -> dict:
    return {"gate": "risky_command",
            "risky_commands": state.get("review_plan", {}).get("risky_commands", []),
            "choices": ["approve", "skip", "stop"]}


def final_gate_payload(state: dict) -> dict:
    high = [f for f in state.get("prioritized_findings", [])
            if f.get("severity") in {"critical", "high"} or f.get("human_required")]
    return {"gate": "final_write", "escalated_findings": high,
            "choices": ["write", "edit_summary", "stop"]}


def record_decision(state: dict, gate: str, decision: str, note: str = "") -> list[dict]:
    decisions = list(state.get("human_decisions", []))
    decisions.append({"gate": gate, "decision": decision, "note": note})
    return decisions
