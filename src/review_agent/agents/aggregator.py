from __future__ import annotations
import re
from collections import defaultdict
from ..schemas import Finding
from ..scoring import apply_human_required, sort_by_priority

def _dedupe(findings: list[Finding]) -> list[Finding]:
    by_key: dict[str, Finding] = {}
    for f in findings:
        cur = by_key.get(f.dedupe_key)
        if cur is None:
            by_key[f.dedupe_key] = f
        elif f.confidence > cur.confidence:
            # Incoming wins: carry forward the union of tool_support from the loser.
            merged = sorted(set(cur.tool_support) | set(f.tool_support))
            by_key[f.dedupe_key] = f.model_copy(update={"tool_support": merged})
        else:
            # Existing wins: still accumulate tool_support from the incoming loser.
            merged = sorted(set(cur.tool_support) | set(f.tool_support))
            by_key[f.dedupe_key] = cur.model_copy(update={"tool_support": merged})
    return list(by_key.values())


# Filler words dropped before comparing titles, so phrasing differences
# ("Potential Division by Zero in X" vs "Division by Zero in Y") don't hide a dup.
_STOP = {"potential", "possible", "missing", "unsafe", "insecure", "the", "and", "or",
         "for", "with", "via", "use", "using", "function", "functions", "method",
         "code", "issue", "in", "of", "to", "a", "an", "on", "at"}


def _title_tokens(title: str) -> frozenset[str]:
    words = re.findall(r"[a-z0-9]+", title.lower())
    return frozenset(w for w in words if len(w) > 2 and w not in _STOP)


def _near_duplicate(a: Finding, b: Finding) -> bool:
    """a and b already share (file_path, category); decide if they are the same issue
    phrased differently. Conservative: strong title-token overlap, or the same
    approximate location plus some shared vocabulary."""
    ta, tb = _title_tokens(a.title), _title_tokens(b.title)
    if not ta or not tb:
        return False
    jaccard = len(ta & tb) / len(ta | tb)
    if jaccard >= 0.5:
        return True
    if (ta & tb) and a.start_line and b.start_line and abs(a.start_line - b.start_line) <= 3:
        return True
    return False


def _merge_near_duplicates(findings: list[Finding]) -> list[Finding]:
    """Collapse near-duplicates within the same file+category that survived exact
    dedupe (e.g. one bug split across two phrasings). Keeps the highest-confidence
    representative and unions tool_support / context ids / human_required."""
    groups: dict[tuple[str, str], list[Finding]] = defaultdict(list)
    for f in findings:
        groups[(f.file_path, f.category)].append(f)

    out: list[Finding] = []
    for key in sorted(groups):
        # Deterministic order so the surviving representative is stable run-to-run.
        items = sorted(groups[key], key=lambda f: (-f.confidence, f.title, f.dedupe_key))
        reps: list[Finding] = []
        for f in items:
            for i, rep in enumerate(reps):
                if _near_duplicate(rep, f):
                    reps[i] = rep.model_copy(update={
                        "tool_support": sorted(set(rep.tool_support) | set(f.tool_support)),
                        "retrieved_context_ids":
                            sorted(set(rep.retrieved_context_ids) | set(f.retrieved_context_ids)),
                        "human_required": rep.human_required or f.human_required,
                    })
                    break
            else:
                reps.append(f)
        out.extend(reps)
    return out


def aggregate(llm, raw_findings: dict[str, list[Finding]]) -> list[Finding]:
    flat: list[Finding] = []
    for items in raw_findings.values():
        flat.extend(items)
    deduped = _dedupe(flat)
    merged = _merge_near_duplicates(deduped)
    flagged = [apply_human_required(f) for f in merged]
    return sort_by_priority(flagged)
