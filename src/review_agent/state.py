from __future__ import annotations
from typing import Annotated, Any, Literal, TypedDict


def _merge_findings(a: dict, b: dict) -> dict:
    # Additive reducer for concurrent fan-out writers (bug/security/test nodes).
    # Each writer uses a distinct key, so a shallow merge loses no updates.
    return {**(a or {}), **(b or {})}


class ReviewState(TypedDict, total=False):
    run_id: str
    thread_id: str
    status: Literal[
        "created", "scanned", "indexed", "planned", "needs_human",
        "running_tools", "reviewing", "aggregating", "completed", "failed", "stopped"
    ]

    input_type: Literal["repo", "diff"]
    repo_path: str | None
    diff_path: str | None
    base_branch: str | None
    head_branch: str | None
    language_hint: str | None
    mode: Literal["fast", "deep", "security-only", "tests-only"]

    repo_metadata: dict[str, Any]
    changed_files: list[dict[str, Any]]
    file_summaries: list[dict[str, Any]]
    test_inventory: dict[str, Any]

    redaction_report: dict[str, Any]
    code_chunks: list[dict[str, Any]]
    pinecone_upserts: dict[str, Any]
    retrieved_context: dict[str, list[dict[str, Any]]]

    review_plan: dict[str, Any]
    human_decisions: list[dict[str, Any]]

    tool_results: dict[str, Any]
    raw_findings: Annotated[dict[str, list[dict]], _merge_findings]
    merged_findings: list[dict[str, Any]]
    prioritized_findings: list[dict[str, Any]]

    errors: list[dict[str, Any]]
    report_paths: dict[str, str]

    # Auxiliary keys written by graph nodes (not in spec §13, but consumed by
    # reports/final-gate). Declared so LangGraph preserves them across supersteps.
    retrieval_summary: dict[str, Any]
    nebius_status: str
    _valid_findings: dict[str, Any]


def new_state(run_id: str, **inputs) -> "ReviewState":
    base: ReviewState = {"run_id": run_id, "thread_id": run_id, "status": "created",
                         "human_decisions": [], "errors": []}
    base.update({k: v for k, v in inputs.items() if v is not None})
    return base
