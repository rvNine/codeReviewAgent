from review_agent.tools.git_tools import parse_unified_diff


_DIFF = (
    "diff --git a/x.py b/x.py\n"
    "--- a/x.py\n"
    "+++ b/x.py\n"
    "@@ -10,3 +10,4 @@ def f():\n"
    "     a = 1\n"
    "+    b = 2\n"
    "     c = 3\n"
)


def test_parses_single_file_single_hunk():
    files = parse_unified_diff(_DIFF)
    assert len(files) == 1
    f = files[0]
    assert f["file_path"] == "x.py"
    assert f["is_binary"] is False
    assert len(f["hunks"]) == 1
    h = f["hunks"][0]
    assert h["start_line"] == 10
    assert h["end_line"] == 13  # start 10 + (count 4 - 1)
    # source strips only the leading "+", preserving original indentation
    assert "    b = 2" in h["added_lines"]
    assert any(line.strip() == "b = 2" for line in h["added_lines"])
    assert isinstance(h["content"], str)
