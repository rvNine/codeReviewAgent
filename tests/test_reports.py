from review_agent.reports import render_markdown, render_json


def test_markdown_has_all_13_section_headers():
    md = render_markdown({"run_id": "r1", "status": "completed"})
    # Count level-2 markdown headers ("## ").
    header_lines = [ln for ln in md.splitlines() if ln.startswith("## ")]
    assert len(header_lines) == 13


def test_json_has_spec_top_level_keys():
    js = render_json({"run_id": "r1", "status": "completed"})
    expected = {
        "run_id", "status", "input", "review_plan", "files_reviewed",
        "retrieval_summary", "tool_results", "findings", "human_decisions",
        "errors", "report_paths",
    }
    assert expected <= set(js.keys())
    assert js["run_id"] == "r1"
    assert js["status"] == "completed"
