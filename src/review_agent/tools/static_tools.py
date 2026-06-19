from __future__ import annotations
import json
import shutil
import subprocess
import time
from ..schemas import Finding, ToolResult

def _dedupe_key(file: str, line: int | None, cat: str, rule: str) -> str:
    return f"{file}:{line or 0}:{cat}:{rule}"

def _run(cmd: list[str], repo_path: str, timeout: int = 120) -> subprocess.CompletedProcess | None:
    if shutil.which(cmd[0]) is None:
        return None
    return subprocess.run(cmd, cwd=repo_path, capture_output=True, text=True, timeout=timeout)

def _skipped(name: str) -> ToolResult:
    return ToolResult(tool_name=name, status="skipped",
                      error_message=f"{name} not installed")

def run_ruff(repo_path: str, files: list[str]) -> ToolResult:
    cmd = ["ruff", "check", "--output-format", "json", *files]
    t0 = time.time()
    try:
        cp = _run(cmd, repo_path)
    except subprocess.TimeoutExpired:
        return ToolResult(tool_name="ruff", status="timeout", command=cmd)
    if cp is None:
        return _skipped("ruff")
    findings: list[Finding] = []
    try:
        for item in json.loads(cp.stdout or "[]"):
            fp = item.get("filename", "")
            ln = (item.get("location") or {}).get("row")
            code = item.get("code") or "RUFF"
            findings.append(Finding(
                id=f"ruff_{len(findings)}", title=item.get("message", code),
                category="maintainability", severity="low", confidence=0.6,
                file_path=fp, start_line=ln, end_line=ln,
                evidence=item.get("message", ""), impact="Lint/style issue.",
                recommendation=f"Resolve {code}.", source_agent="tool",
                tool_support=["ruff"], dedupe_key=_dedupe_key(fp, ln, "maintainability", code)))
    except json.JSONDecodeError:
        pass
    return ToolResult(tool_name="ruff", status="success", command=cmd,
                      exit_code=cp.returncode, parsed_findings=findings,
                      duration_seconds=time.time() - t0)

def run_bandit(repo_path: str, files: list[str]) -> ToolResult:
    py = [f for f in files if f.endswith(".py")]
    cmd = ["bandit", "-f", "json", *py]
    t0 = time.time()
    try:
        cp = _run(cmd, repo_path)
    except subprocess.TimeoutExpired:
        return ToolResult(tool_name="bandit", status="timeout", command=cmd)
    if cp is None:
        return _skipped("bandit")
    findings: list[Finding] = []
    try:
        for r in json.loads(cp.stdout or "{}").get("results", []):
            fp = r.get("filename", "")
            ln = r.get("line_number")
            sev = {"HIGH": "high", "MEDIUM": "medium", "LOW": "low"}.get(
                r.get("issue_severity", "LOW"), "low")
            rule = r.get("test_id", "B000")
            findings.append(Finding(
                id=f"bandit_{len(findings)}", title=r.get("issue_text", rule),
                category="security", severity=sev, confidence=0.65,
                file_path=fp, start_line=ln, end_line=ln,
                evidence=r.get("issue_text", ""), impact="Potential security issue.",
                recommendation=f"Address {rule}.", source_agent="tool",
                tool_support=["bandit"], dedupe_key=_dedupe_key(fp, ln, "security", rule)))
    except json.JSONDecodeError:
        pass
    return ToolResult(tool_name="bandit", status="success", command=cmd,
                      exit_code=cp.returncode, parsed_findings=findings,
                      duration_seconds=time.time() - t0)

def run_semgrep(repo_path: str, files: list[str]) -> ToolResult:
    cmd = ["semgrep", "--config", "auto", "--json", *files]
    t0 = time.time()
    try:
        cp = _run(cmd, repo_path, timeout=180)
    except subprocess.TimeoutExpired:
        return ToolResult(tool_name="semgrep", status="timeout", command=cmd)
    if cp is None:
        return _skipped("semgrep")
    findings: list[Finding] = []
    try:
        for r in json.loads(cp.stdout or "{}").get("results", []):
            fp = r.get("path", "")
            ln = (r.get("start") or {}).get("line")
            rule = r.get("check_id", "semgrep")
            findings.append(Finding(
                id=f"semgrep_{len(findings)}",
                title=(r.get("extra", {}).get("message") or rule)[:120],
                category="security", severity="medium", confidence=0.7,
                file_path=fp, start_line=ln, end_line=(r.get("end") or {}).get("line"),
                evidence=r.get("extra", {}).get("message", ""),
                impact="Static rule match.", recommendation=f"Review {rule}.",
                source_agent="tool", tool_support=["semgrep"],
                dedupe_key=_dedupe_key(fp, ln, "security", rule)))
    except json.JSONDecodeError:
        pass
    return ToolResult(tool_name="semgrep", status="success", command=cmd,
                      exit_code=cp.returncode, parsed_findings=findings,
                      duration_seconds=time.time() - t0)

_RUNNERS = {"ruff": run_ruff, "bandit": run_bandit, "semgrep": run_semgrep}

def run_static_tools(repo_path: str, files: list[str], tools: list[str]) -> dict[str, ToolResult]:
    return {name: _RUNNERS[name](repo_path, files) for name in tools if name in _RUNNERS}
