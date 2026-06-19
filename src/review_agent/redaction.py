from __future__ import annotations
import re

# (pattern_name, regex). Patterns mask the secret VALUE, never store it.
_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("openai_key", re.compile(r"sk-[A-Za-z0-9_\-]{20,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----")),
    ("generic_token", re.compile(r"(?i)(api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['\"]?([A-Za-z0-9_\-\.]{8,})['\"]?")),
    ("bearer", re.compile(r"(?i)bearer\s+[A-Za-z0-9_\-\.]{12,}")),
]

REDACTION = "«REDACTED»"

def redact(text: str) -> tuple[str, list[dict]]:
    # Phase 1: collect all matches from the ORIGINAL text, computing line
    # numbers before any mutation occurs.
    candidates: list[tuple[int, int, str, str, str]] = []  # (start, end, name, frag, replacement)
    for name, pat in _PATTERNS:
        for m in pat.finditer(text):
            frag = m.group(0)
            line = text[: m.start()].count("\n") + 1
            match_preview = frag[:4] + "…"
            if name == "generic_token" and m.lastindex == 2:
                replacement = frag.replace(m.group(2), REDACTION)
            else:
                replacement = REDACTION
            candidates.append((m.start(), m.end(), name, match_preview, replacement, line))

    # Phase 2: sort by start offset; drop overlapping matches (keep earlier one).
    candidates.sort(key=lambda c: c[0])
    accepted: list[tuple[int, int, str, str, str, int]] = []
    last_end = -1
    for c in candidates:
        start = c[0]
        if start >= last_end:
            accepted.append(c)
            last_end = c[1]

    # Phase 3: build redacted string by splicing accepted replacements into original.
    hits: list[dict] = []
    parts: list[str] = []
    pos = 0
    for start, end, name, match_preview, replacement, line in accepted:
        parts.append(text[pos:start])
        parts.append(replacement)
        pos = end
        hits.append({"type": name, "line": line, "match_preview": match_preview})
    parts.append(text[pos:])

    return "".join(parts), hits

def redact_report(text: str) -> dict:
    _, hits = redact(text)
    by_type: dict[str, int] = {}
    for h in hits:
        by_type[h["type"]] = by_type.get(h["type"], 0) + 1
    return {"secrets_found": len(hits), "by_type": by_type, "hits": hits}
