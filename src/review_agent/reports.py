from __future__ import annotations
import json
from pathlib import Path

_SECTIONS = [
    "Executive Summary", "Run Metadata", "Review Plan & Approval", "Files Reviewed",
    "Static Tool Summary", "Pinecone Retrieval Summary", "Prioritized Findings",
    "Security Findings (Nebius)", "Bug & Anti-pattern Findings (OpenAI)",
    "Test Coverage Recommendations (OpenAI)", "Human Escalation Log",
    "Tool Failures & Degraded-Mode Notes", "Appendix: Raw Finding IDs",
]

def _findings_by(state: dict, source: str) -> list[dict]:
    return [f for f in state.get("prioritized_findings", []) if f.get("source_agent") == source]

def _fmt_finding(f: dict) -> str:
    loc = f.get("file_path", "?")
    if f.get("start_line"):
        loc += f":{f['start_line']}"
    return (f"- **[{f['severity'].upper()}]** {f['title']} "
            f"(conf {f['confidence']:.2f}) — `{loc}`\n"
            f"  - Evidence: {f['evidence']}\n  - Impact: {f['impact']}\n"
            f"  - Fix: {f['recommendation']}")

def render_markdown(state: dict) -> str:
    p = state.get("prioritized_findings", [])
    counts: dict[str, int] = {}
    for f in p:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    degraded = state.get("retrieved_context", {}).get("degraded", False)
    lines = [f"# Code Review Report — {state.get('run_id','')}", ""]
    lines += [f"## 1. {_SECTIONS[0]}",
              f"Status: **{state.get('status','')}**. Total findings: {len(p)} "
              f"({', '.join(f'{k}:{v}' for k,v in counts.items()) or 'none'}). "
              f"Retrieval degraded: {degraded}.", ""]
    md = state.get("repo_metadata", {})
    lines += [f"## 2. {_SECTIONS[1]}",
              f"- Repo: {md.get('repo','?')}  Base: {state.get('base_branch')}  "
              f"Head: {state.get('head_branch')}",
              f"- Providers: OpenAI (planner/bug/test/aggregator), "
              f"Nebius (security: {state.get('nebius_status','n/a')}), "
              f"Pinecone ({'on' if not degraded else 'degraded'})", ""]
    plan = state.get("review_plan", {})
    lines += [f"## 3. {_SECTIONS[2]}", f"```json\n{json.dumps(plan, indent=2)}\n```", ""]
    lines += [f"## 4. {_SECTIONS[3]}"]
    for cf in state.get("changed_files", []):
        lines.append(f"- `{cf.get('file_path')}` ({cf.get('language','?')}, "
                     f"test={cf.get('is_test', False)})")
    lines.append("")
    lines += [f"## 5. {_SECTIONS[4]}"]
    for name, tr in state.get("tool_results", {}).items():
        lines.append(f"- {name}: {tr.get('status')} ({len(tr.get('parsed_findings', []))} findings)")
    lines.append("")
    rs = state.get("retrieval_summary", {})
    lines += [f"## 6. {_SECTIONS[5]}", f"```json\n{json.dumps(rs, indent=2)}\n```", ""]
    lines += [f"## 7. {_SECTIONS[6]}"] + [_fmt_finding(f) for f in p] + [""]
    lines += [f"## 8. {_SECTIONS[7]}"] + [_fmt_finding(f) for f in _findings_by(state, "security_nebius")] + [""]
    lines += [f"## 9. {_SECTIONS[8]}"] + [_fmt_finding(f) for f in _findings_by(state, "bug_openai")] + [""]
    lines += [f"## 10. {_SECTIONS[9]}"] + [_fmt_finding(f) for f in _findings_by(state, "test_openai")] + [""]
    lines += [f"## 11. {_SECTIONS[10]}"]
    for d in state.get("human_decisions", []):
        lines.append(f"- {d.get('gate')}: {d.get('decision')} — {d.get('note','')}")
    lines.append("")
    lines += [f"## 12. {_SECTIONS[11]}"]
    for e in state.get("errors", []):
        lines.append(f"- {e.get('where')}: {e.get('message')}")
    lines.append("")
    lines += [f"## 13. {_SECTIONS[12]}"] + [f"- {f['id']} :: {f['dedupe_key']}" for f in p]
    return "\n".join(lines)

def render_json(state: dict) -> dict:
    return {
        "run_id": state.get("run_id"),
        "status": state.get("status"),
        "input": {k: state.get(k) for k in
                  ("input_type", "repo_path", "diff_path", "base_branch", "head_branch", "mode")},
        "review_plan": state.get("review_plan", {}),
        "files_reviewed": state.get("changed_files", []),
        "retrieval_summary": state.get("retrieval_summary", {}),
        "tool_results": state.get("tool_results", {}),
        "findings": state.get("prioritized_findings", []),
        "human_decisions": state.get("human_decisions", []),
        "errors": state.get("errors", []),
        "report_paths": state.get("report_paths", {}),
    }

def write_reports(state: dict, output_dir: Path) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    run_id = state.get("run_id", "review")
    md_path = output_dir / f"{run_id}.md"
    js_path = output_dir / f"{run_id}.json"
    md_path.write_text(render_markdown(state))
    js_path.write_text(json.dumps(render_json(state), indent=2))
    return {"markdown": str(md_path), "json": str(js_path)}
