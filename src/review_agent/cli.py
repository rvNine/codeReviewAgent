from __future__ import annotations
import uuid
import typer
from rich import print as rprint
from langgraph.types import Command
from .graph import build_graph
from .state import new_state

app = typer.Typer(add_completion=False)

@app.callback()
def main() -> None:
    """Multi-agent code review agent."""

def _prompt(payload: dict) -> dict:
    rprint(f"[bold yellow]HUMAN GATE:[/] {payload.get('gate')}")
    rprint(payload)
    choice = typer.prompt(f"Choose {payload.get('choices')}", default=payload["choices"][0])
    return {"decision": choice, "note": ""}

@app.command()
def review(
    repo: str = typer.Option(None, "--repo"),
    diff: str = typer.Option(None, "--diff"),
    base: str = typer.Option(None, "--base"),
    head: str = typer.Option(None, "--head"),
    language: str = typer.Option(None, "--language"),
    mode: str = typer.Option("deep", "--mode"),
    no_retrieval: bool = typer.Option(False, "--no-retrieval"),
):
    import os
    from .config import get_settings
    if no_retrieval:
        os.environ["USE_RETRIEVAL"] = "0"
        get_settings.cache_clear()
    run_id = "review_" + uuid.uuid4().hex[:8]
    state = new_state(run_id, repo_path=repo, diff_path=diff, base_branch=base,
                      head_branch=head, language_hint=language, mode=mode)
    app_graph = build_graph()
    cfg = {"configurable": {"thread_id": run_id}}
    result = app_graph.invoke(state, cfg)
    # Resume through any interrupts.
    while "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        result = app_graph.invoke(Command(resume=_prompt(payload)), cfg)
    rprint(f"[bold green]Status:[/] {result.get('status')}")
    rprint(f"Reports: {result.get('report_paths')}")

if __name__ == "__main__":
    app()
