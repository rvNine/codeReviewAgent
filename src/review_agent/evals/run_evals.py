from __future__ import annotations
from pathlib import Path
from langgraph.types import Command
from ..graph import build_graph
from ..state import new_state

SAMPLES_DIR = Path("samples")


def discover_samples(samples_dir: Path = SAMPLES_DIR) -> list[str]:
    """Every immediate subdir of samples/ that contains a change.diff, sorted."""
    return sorted(p.name for p in samples_dir.iterdir()
                  if p.is_dir() and (p / "change.diff").exists())


def run_all(auto_approve: bool = True, samples: list[str] | None = None) -> list[dict]:
    out = []
    graph = build_graph(None)  # MemorySaver for eval isolation
    for s in samples or discover_samples():
        diff = str(SAMPLES_DIR / s / "change.diff")
        rid = f"eval_{s}"
        cfg = {"configurable": {"thread_id": rid}}
        res = graph.invoke(new_state(rid, diff_path=diff, mode="deep"), cfg)
        while "__interrupt__" in res and auto_approve:
            payload = res["__interrupt__"][0].value
            res = graph.invoke(Command(resume={"decision": payload["choices"][0]}), cfg)
        out.append({"sample": s, "status": res.get("status"),
                    "num_findings": len(res.get("prioritized_findings", [])),
                    "report_paths": res.get("report_paths", {}),
                    "nebius_status": res.get("nebius_status"),
                    "retrieval_degraded": res.get("retrieval_summary", {}).get("degraded")})
    return out

def main() -> None:
    for row in run_all():
        print(row)

if __name__ == "__main__":
    main()
