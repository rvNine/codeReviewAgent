from __future__ import annotations
import re
import subprocess

class DiffError(Exception):
    pass

_FILE_RE = re.compile(r"^\+\+\+ b/(.+)$")
_OLD_RE = re.compile(r"^--- a/(.+)$")
_HUNK_RE = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
_BIN_RE = re.compile(r"^Binary files ")

def git_diff(repo_path: str, base: str | None, head: str | None) -> str:
    rng = [x for x in (base, head) if x]
    cmd = ["git", "-C", repo_path, "diff", "--unified=3", *rng]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise DiffError(str(e)) from e
    if out.returncode != 0:
        raise DiffError(out.stderr.strip() or "git diff failed")
    return out.stdout

def parse_unified_diff(diff_text: str) -> list[dict]:
    files: list[dict] = []
    cur: dict | None = None
    hunk: dict | None = None
    for line in diff_text.splitlines():
        if line.startswith("diff --git"):
            cur = None
            hunk = None
            continue
        if _BIN_RE.match(line) and cur is not None:
            cur["is_binary"] = True
            continue
        m = _FILE_RE.match(line)
        if m:
            cur = {"file_path": m.group(1), "is_binary": False, "hunks": []}
            files.append(cur)
            continue
        if cur is None:
            continue
        hm = _HUNK_RE.match(line)
        if hm:
            start = int(hm.group(1))
            count = int(hm.group(2) or "1")
            hunk = {"start_line": start, "end_line": start + max(0, count - 1),
                    "added_lines": [], "content": []}
            cur["hunks"].append(hunk)
            continue
        if hunk is not None:
            hunk["content"].append(line)
            if line.startswith("+") and not line.startswith("+++"):
                hunk["added_lines"].append(line[1:])
    # join content lists into strings
    for f in files:
        for h in f["hunks"]:
            h["content"] = "\n".join(h["content"])
    return files
