from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field

Severity = Literal["critical", "high", "medium", "low", "info"]
Category = Literal["bug", "security", "test", "maintainability", "performance"]
SourceAgent = Literal["bug_openai", "security_nebius", "test_openai", "aggregator_openai", "tool"]

class Finding(BaseModel):
    id: str
    title: str
    category: Category
    severity: Severity
    confidence: float = Field(ge=0, le=1)
    file_path: str
    start_line: int | None = None
    end_line: int | None = None
    evidence: str
    impact: str
    recommendation: str
    suggested_patch: str | None = None
    tests_to_add: list[str] = []
    source_agent: SourceAgent
    tool_support: list[str] = []
    retrieved_context_ids: list[str] = []
    human_required: bool = False
    dedupe_key: str

class FindingList(BaseModel):
    findings: list[Finding] = []

class RetrievedContext(BaseModel):
    id: str
    namespace: str
    source_type: Literal["code", "test", "finding", "security_rule", "coding_standard"]
    repo: str | None = None
    file_path: str | None = None
    start_line: int | None = None
    end_line: int | None = None
    text: str
    score: float
    metadata: dict = {}

class ToolResult(BaseModel):
    tool_name: str
    status: Literal["success", "failed", "skipped", "timeout"]
    command: list[str] | None = None
    exit_code: int | None = None
    stdout: str | None = None
    stderr: str | None = None
    parsed_findings: list[Finding] = []
    error_message: str | None = None
    duration_seconds: float | None = None

class ReviewPlan(BaseModel):
    review_mode: Literal["fast", "deep", "security-only", "tests-only"] = "deep"
    agents_to_run: list[SourceAgent] = ["bug_openai", "security_nebius", "test_openai"]
    tools_to_run: list[str] = ["ruff", "bandit", "semgrep"]
    risky_commands: list[str] = []
    requires_human_approval: bool = True
    approval_reason: str = ""
    context_strategy: dict = {}
