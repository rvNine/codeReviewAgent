from __future__ import annotations
import shutil
import subprocess
import time
from ..schemas import ToolResult

def run_pytest(repo_path: str) -> ToolResult:
    if shutil.which("pytest") is None:
        return ToolResult(tool_name="pytest", status="skipped",
                          error_message="pytest not installed")
    cmd = ["pytest", "-q"]
    t0 = time.time()
    try:
        cp = subprocess.run(cmd, cwd=repo_path, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return ToolResult(tool_name="pytest", status="timeout", command=cmd)
    return ToolResult(tool_name="pytest", status="success", command=cmd,
                      exit_code=cp.returncode, stdout=cp.stdout[-4000:],
                      stderr=cp.stderr[-2000:], duration_seconds=time.time() - t0)

def run_coverage(repo_path: str) -> ToolResult:
    if shutil.which("coverage") is None:
        return ToolResult(tool_name="coverage", status="skipped",
                          error_message="coverage not installed")
    cmd = ["coverage", "run", "-m", "pytest", "-q"]
    t0 = time.time()
    try:
        cp = subprocess.run(cmd, cwd=repo_path, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return ToolResult(tool_name="coverage", status="timeout", command=cmd)
    return ToolResult(tool_name="coverage", status="success", command=cmd,
                      exit_code=cp.returncode, stdout=cp.stdout[-4000:],
                      duration_seconds=time.time() - t0)
