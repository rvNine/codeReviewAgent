from __future__ import annotations
import sys
import tempfile
import uuid
from pathlib import Path

import streamlit as st
from langgraph.types import Command

from review_agent.graph import build_graph
from review_agent.state import new_state

# git's well-known empty-tree hash — diffing against it surfaces every tracked
# file as "added", i.e. a whole-repo review.
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"

SEV_BADGE = {"critical": "🟥", "high": "🟧", "medium": "🟨", "low": "🟦", "info": "⬜"}

AGENT_LABELS = {
    "bug_openai": "🐛 Bug & anti-pattern reviewer (OpenAI)",
    "security_nebius": "🔒 Security reviewer (Nebius)",
    "test_openai": "🧪 Test-coverage reviewer (OpenAI)",
    "aggregator_openai": "📊 Aggregator (OpenAI)",
    "tool": "🛠️ Static analysis tools",
}

CHOICE_HELP = {
    "approve": "Run the planned agents and tools.",
    "edit": "Proceed (plan editing isn't available yet — behaves like approve).",
    "reject": "Stop the review now — no agents run and no report is written.",
    "write": "Write the full report (Markdown + JSON) to the reports folder.",
    "edit_summary": "Proceed and write the report (summary editing isn't available yet).",
    "stop": "Stop without writing any report.",
}

# Per-node display labels (for the live progress bar) and the pipeline order.
NODE_LABELS = {
    "intake": "Intake", "scan": "Scanning diff", "redact_chunk": "Redacting secrets",
    "index": "Indexing (Pinecone)", "retrieve": "Retrieving context",
    "plan": "Planning", "plan_gate": "Plan approval",
    "static_tools": "Static analysis", "bug": "Bug review",
    "security": "Security review", "test": "Test review",
    "normalize": "Normalizing", "aggregate": "Aggregating",
    "final_gate": "Final approval", "report": "Writing report",
}
NODE_ORDER = list(NODE_LABELS)

# High-level phases shown in the always-visible stepper.
PHASES = [
    ("Ingest", ["intake", "scan", "redact_chunk"]),
    ("Context", ["index", "retrieve"]),
    ("Plan", ["plan"]),
    ("Plan gate", ["plan_gate"]),
    ("Review", ["static_tools", "bug", "security", "test"]),
    ("Aggregate", ["normalize", "aggregate"]),
    ("Final gate", ["final_gate"]),
    ("Report", ["report"]),
]

st.set_page_config(page_title="Code Review Agent", page_icon="🔍", layout="wide")


# ----------------------------- helpers -----------------------------
def _browse(kind: str) -> str | None:
    """Open a native picker. Returns a path, '' if cancelled, or None if unavailable.

    macOS needs a different mechanism than Linux. Streamlit runs the script off the
    main thread, and Tkinter's AppKit backend raises an uncatchable NSException
    ("NSWindow should only be instantiated on the main thread!") that aborts the
    process. So on macOS we shell out to AppleScript (osascript), which runs the
    picker in its own process and is therefore unaffected by the calling thread.
    """
    if sys.platform == "darwin":
        return _browse_macos(kind)
    return _browse_tk(kind)


def _browse_macos(kind: str) -> str | None:
    """Native macOS picker via AppleScript — safe to call from any thread."""
    import subprocess

    prompt = "Select a repository folder" if kind == "dir" else "Select a diff or patch file"
    chooser = "choose folder" if kind == "dir" else "choose file"
    # `activate` pulls the dialog in front of the browser; POSIX path yields a
    # normal /Users/... path instead of AppleScript's colon-separated HFS form.
    script = (
        'tell application "System Events" to activate\n'
        f'POSIX path of ({chooser} with prompt "{prompt}")'
    )
    try:
        proc = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=300,
        )
    except Exception:
        return None
    if proc.returncode != 0:
        return ""  # user cancelled — osascript exits non-zero with "User canceled"
    return proc.stdout.strip()


def _browse_tk(kind: str) -> str | None:
    """Native picker via Tkinter (Linux / Windows)."""
    try:
        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.wm_attributes("-topmost", 1)
        if kind == "dir":
            path = filedialog.askdirectory(master=root)
        else:
            path = filedialog.askopenfilename(
                master=root,
                filetypes=[("Diff/patch", "*.diff *.patch"), ("All files", "*.*")],
            )
        root.destroy()
        return path or ""
    except Exception:
        return None


def render_stepper(completed: set, phase: str) -> None:
    """Always-visible phase tracker: ✅ done · 🔵 current · ⚪ pending."""
    first_incomplete = None
    for i, (_, nodes) in enumerate(PHASES):
        if not all(n in completed for n in nodes):
            first_incomplete = i
            break
    cols = st.columns(len(PHASES))
    for i, (label, nodes) in enumerate(PHASES):
        all_done = all(n in completed for n in nodes)
        if phase == "done" or all_done:
            icon = "✅"
        elif i == first_incomplete:
            icon = "🔵"
        else:
            icon = "⚪"
        cols[i].markdown(
            f"<div style='text-align:center'>{icon}<br>"
            f"<span style='font-size:0.72rem;color:#888'>{label}</span></div>",
            unsafe_allow_html=True,
        )


def drive(graph, inp, cfg) -> tuple[str, object]:
    """Stream the graph, updating a live progress bar per node.

    Returns ('gate', payload) when an approval interrupt fires, or ('done', state).
    """
    bar = st.progress(0.0, text="Starting…")
    completed = set(ss.completed_stages)
    interrupt = None
    for chunk in graph.stream(inp, cfg, stream_mode="updates"):
        if "__interrupt__" in chunk:
            interrupt = chunk["__interrupt__"][0].value
            continue
        for node in chunk:
            completed.add(node)
        node = next(iter(chunk))
        frac = sum(1 for n in NODE_ORDER if n in completed) / len(NODE_ORDER)
        bar.progress(min(frac, 1.0), text=f"✓ {NODE_LABELS.get(node, node)}")
    ss.completed_stages = list(completed)
    bar.empty()
    if interrupt is not None:
        return "gate", interrupt
    return "done", graph.get_state(cfg).values


def _render_plan_gate(payload: dict) -> None:
    plan = payload.get("review_plan", {})
    st.warning("⏸ **Approve the review plan** — here's what the agent will do if you approve.")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**Mode:** `{plan.get('review_mode', 'deep')}`")
        st.markdown("**Agents that will run:**")
        for a in plan.get("agents_to_run", []) or ["—"]:
            st.markdown(f"- {AGENT_LABELS.get(a, a)}")
    with c2:
        tools = plan.get("tools_to_run", [])
        st.markdown(f"**Static tools:** {', '.join(tools) if tools else 'none'}")
        st.markdown(f"**Re-run requires approval:** {plan.get('requires_human_approval', True)}")
    if plan.get("approval_reason"):
        st.info(f"📝 Planner note: {plan['approval_reason']}")
    risky = plan.get("risky_commands", [])
    if risky:
        st.error("⚠️ Risky commands flagged: " + ", ".join(risky))


def _render_final_gate(payload: dict) -> None:
    high = payload.get("escalated_findings", [])
    st.warning(f"⏸ **Approve writing the report** — {len(high)} finding(s) need your "
               f"attention before the report is saved to disk.")
    if not high:
        st.caption("No critical/high findings were escalated. Approving just writes the report.")
    for f in high:
        with st.container(border=True):
            st.markdown(f"{SEV_BADGE.get(f.get('severity'), '⬜')} "
                        f"**[{f.get('severity', '?').upper()}] {f.get('title', '')}** "
                        f"— `{f.get('file_path', '?')}`")
            if f.get("recommendation"):
                st.caption(f"Fix: {f['recommendation']}")


def render_results(v: dict) -> None:
    status = v.get("status")
    if status == "completed":
        st.success("✅ Review complete")
    elif status == "stopped":
        st.info("🛑 Review stopped before writing a report")
    else:
        st.info(f"Status: **{status}**")

    findings = v.get("prioritized_findings", [])
    sev_order = ["critical", "high", "medium", "low", "info"]
    counts = {s: sum(1 for f in findings if f.get("severity") == s) for s in sev_order}
    cols = st.columns(len(sev_order) + 1)
    cols[0].metric("Findings", len(findings))
    for col, s in zip(cols[1:], sev_order):
        col.metric(s.capitalize(), counts[s])

    deg = v.get("retrieval_summary", {}).get("degraded")
    st.caption(f"Retrieval: {'degraded' if deg else 'active'} · "
               f"Nebius security: {v.get('nebius_status', 'n/a')}")

    for f in findings:
        with st.expander(f"{SEV_BADGE.get(f['severity'], '⬜')} [{f['severity'].upper()}] "
                         f"{f['title']} — {f.get('file_path', '?')}"):
            st.markdown(f"**Source:** `{f.get('source_agent')}`  ·  "
                        f"**Confidence:** {f.get('confidence', 0):.2f}  ·  "
                        f"**Tools:** {f.get('tool_support') or '—'}")
            st.markdown(f"**Evidence:** {f.get('evidence', '')}")
            st.markdown(f"**Impact:** {f.get('impact', '')}")
            st.markdown(f"**Recommendation:** {f.get('recommendation', '')}")
            if f.get("tests_to_add"):
                st.markdown("**Tests to add:** " + ", ".join(f["tests_to_add"]))
            if f.get("suggested_patch"):
                st.code(f["suggested_patch"])

    paths = v.get("report_paths", {})
    if paths:
        st.divider()
        st.subheader("Reports")
        dc = st.columns(len(paths))
        for col, (kind, p) in zip(dc, paths.items()):
            try:
                col.download_button(f"⬇ {kind} ({Path(p).name})", data=Path(p).read_bytes(),
                                    file_name=Path(p).name, key=f"dl_{kind}")
            except OSError:
                col.write(p)

    if v.get("errors"):
        with st.expander("⚠ Errors / degraded-mode notes"):
            for e in v["errors"]:
                st.write(f"- **{e.get('where')}**: {e.get('message')}")


# ----------------------------- session bootstrap -----------------------------
ss = st.session_state
ss.setdefault("repo_path_w", "")        # text_input widget state (keyed)
ss.setdefault("diff_path_w", "")
ss.setdefault("browse_msg", "")
ss.setdefault("phase", "idle")          # idle | gate | done
ss.setdefault("gate_payload", None)
ss.setdefault("final", None)
ss.setdefault("thread_id", None)
ss.setdefault("completed_stages", [])

# Apply any path chosen by the native browser / uploader from the PREVIOUS run,
# BEFORE the text_input widgets are created. A keyed widget's session_state value
# can't be modified once the widget exists in a run, so the browse handler stashes
# the result in a non-widget "_pending_*" slot and we move it into the widget key
# here at the top of the next run.
if ss.get("_pending_repo") is not None:
    ss["repo_path_w"] = ss.pop("_pending_repo")
if ss.get("_pending_diff") is not None:
    ss["diff_path_w"] = ss.pop("_pending_diff")


# ----------------------------- sidebar input -----------------------------
with st.sidebar:
    st.header("Review input")
    busy = ss.phase in ("gate",) or (ss.phase == "idle" and ss.thread_id is not None
                                     and ss.final is None)
    source = st.radio("Source", ["Git repository", "Diff file"])

    if source == "Git repository":
        c1, c2 = st.columns([4, 1])
        c1.text_input("Repo path", key="repo_path_w", placeholder="/path/to/repo")
        if c2.button("📂", help="Browse for a folder", key="browse_repo"):
            picked = _browse("dir")
            ss.browse_msg = ("No desktop GUI available — type the path manually."
                             if picked is None else "")
            if picked:
                ss["_pending_repo"] = picked  # applied to repo_path_w next run
            st.rerun()
        scope = st.radio("What to review",
                         ["Uncommitted changes", "Branch / commit range", "Entire repository"])
        base = head = None
        if scope == "Branch / commit range":
            base = st.text_input("Base ref", placeholder="main") or None
            head = st.text_input("Head ref", placeholder="my-feature") or None
        elif scope == "Entire repository":
            base = EMPTY_TREE
        repo_in, diff_in = (ss.repo_path_w or None), None
    else:
        c1, c2 = st.columns([4, 1])
        c1.text_input("Diff path", key="diff_path_w",
                      placeholder="samples/sample_1_bug/change.diff")
        if c2.button("📂", help="Browse for a .diff file", key="browse_diff"):
            picked = _browse("file")
            ss.browse_msg = ("No desktop GUI available — type the path or upload below."
                             if picked is None else "")
            if picked:
                ss["_pending_diff"] = picked  # applied to diff_path_w next run
            st.rerun()
        uploaded = st.file_uploader("…or upload a diff", type=["diff", "patch", "txt"])
        if uploaded is not None:
            tmp = Path(tempfile.gettempdir()) / f"upload_{uploaded.name}"
            tmp.write_bytes(uploaded.getvalue())
            if ss.get("diff_path_w") != str(tmp):
                ss["_pending_diff"] = str(tmp)
                st.rerun()
            st.success(f"Using uploaded file: {uploaded.name}")
        base = head = None
        repo_in, diff_in = None, (ss.diff_path_w or None)

    if ss.browse_msg:
        st.info(ss.browse_msg)
    language = st.text_input("Language hint (optional)", placeholder="python") or None
    mode = st.selectbox("Mode", ["deep", "fast", "security-only", "tests-only"])

    start = st.button("▶ Start review", type="primary", use_container_width=True,
                      disabled=ss.phase == "gate")
    if ss.thread_id is not None:
        if st.button("↺ New review", use_container_width=True):
            for k in ("phase", "gate_payload", "final", "thread_id", "completed_stages"):
                ss.pop(k, None)
            st.rerun()


# ----------------------------- main panel -----------------------------
st.title("🔍 Code Review Agent")
st.caption("Multi-agent review · OpenAI · Nebius security · Pinecone retrieval")
render_stepper(set(ss.completed_stages), ss.phase)
st.divider()

cfg = {"configurable": {"thread_id": ss.thread_id}} if ss.thread_id else None

# 1) Start a new run
if start:
    if not repo_in and not diff_in:
        st.error("Provide a repo path or a diff path first.")
    else:
        ss.thread_id = "review_" + uuid.uuid4().hex[:8]
        ss.graph = build_graph()
        ss.completed_stages = []
        ss.final = None
        cfg = {"configurable": {"thread_id": ss.thread_id}}
        state = new_state(ss.thread_id, repo_path=repo_in, diff_path=diff_in,
                          base_branch=base, head_branch=head, language_hint=language, mode=mode)
        kind, data = drive(ss.graph, state, cfg)
        ss.phase, ss.gate_payload, ss.final = (
            ("gate", data, None) if kind == "gate" else ("done", None, data))
        st.rerun()

# 2) Awaiting a human decision
if ss.phase == "gate" and ss.gate_payload:
    payload = ss.gate_payload
    gate = payload.get("gate")
    if gate == "plan_approval":
        _render_plan_gate(payload)
    elif gate == "final_write":
        _render_final_gate(payload)
    else:
        st.warning(f"⏸ Human gate: **{gate}**")

    st.markdown("#### Your decision")
    choices = payload["choices"]
    choice = st.radio("Choose an action", choices, key=f"gate_{gate}",
                      captions=[CHOICE_HELP.get(c, "") for c in choices])
    note = st.text_input("Note (optional)", key=f"note_{gate}",
                         placeholder="Recorded in the report's escalation log")
    if st.button("✅ Submit decision", type="primary"):
        kind, data = drive(ss.graph, Command(resume={"decision": choice, "note": note}), cfg)
        ss.phase, ss.gate_payload, ss.final = (
            ("gate", data, None) if kind == "gate" else ("done", None, data))
        st.rerun()

    with st.expander("Raw gate payload (debug)", expanded=False):
        st.json(payload)

# 3) Finished
elif ss.phase == "done" and ss.final is not None:
    render_results(ss.final)

# 4) Idle
elif ss.phase == "idle":
    st.info("Configure the review in the sidebar and click **Start review**.")
