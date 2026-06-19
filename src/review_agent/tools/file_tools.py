from __future__ import annotations
import re
from pathlib import Path

_EXT_LANG = {".py": "python", ".ts": "typescript", ".tsx": "typescript",
             ".js": "javascript", ".jsx": "javascript", ".java": "java", ".go": "go"}

def detect_language(path: str) -> str:
    return _EXT_LANG.get(Path(path).suffix.lower(), "unknown")

def is_test_file(path: str) -> bool:
    name = Path(path).name.lower()
    parts = {x.lower() for x in Path(path).parts}
    if {"test", "tests"} & parts:
        return True
    if name.startswith("test_") or name.endswith("_test.py"):
        return True
    if name.endswith(".spec.ts") or name.endswith(".test.ts"):
        return True
    return bool(re.search(r"(^|[_.])tests?([_.]|$)", name))

def is_generated(path: str) -> bool:
    s = path.lower()
    return any(m in s for m in ("/migrations/", ".min.js", "generated", "_pb2.py", "/dist/", "/build/"))

def read_slice(repo_path: str, file_path: str, start: int, end: int, pad: int = 5) -> str:
    fp = Path(repo_path) / file_path
    if not fp.is_file():
        return ""
    lines = fp.read_text(errors="replace").splitlines()
    lo, hi = max(0, start - 1 - pad), min(len(lines), end + pad)
    return "\n".join(lines[lo:hi])
