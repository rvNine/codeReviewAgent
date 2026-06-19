from __future__ import annotations
import hashlib

def _hash(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

def chunk_file(path: str, text: str, language: str, is_test: bool,
               max_lines: int = 60, overlap: int = 10) -> list[dict]:
    lines = text.splitlines()
    if not lines:
        return []
    chunks: list[dict] = []
    step = max(1, max_lines - overlap)
    for start in range(0, len(lines), step):
        window = lines[start:start + max_lines]
        if not window:
            break
        body = "\n".join(window)
        s, e = start + 1, start + len(window)
        chunks.append({
            "id": f"{path}:{s}-{e}",
            "file_path": path,
            "language": language,
            "is_test": is_test,
            "start_line": s,
            "end_line": e,
            "text": body,
            "content_hash": _hash(body),
        })
        if start + max_lines >= len(lines):
            break
    return chunks
