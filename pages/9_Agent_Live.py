"""Live autonomous repair console."""

from __future__ import annotations

import streamlit as st

from agent.loop import heal
from core.database import SessionLocal
from core.models import Project, ProjectAccess, RepairRun, User
from core.permissions import require_role
from ui.components import diff_viewer
from ui.styles import apply_theme

apply_theme()
if not require_role("developer", "company_admin"):
    st.stop()

st.markdown("<div class='section-kicker'>Autonomous repair workspace</div>", unsafe_allow_html=True)
st.title("Agent Live")
st.caption("Observe every AI repair stage in one transparent, controlled workflow.")
db = SessionLocal()
company_id = st.session_state["company_id"]
user_id = st.session_state["user_id"]
role = st.session_state["role"]

if role == "developer":
    project_ids = [row.project_id for row in db.query(ProjectAccess).filter_by(user_id=user_id).all()]
    projects = db.query(Project).filter(Project.company_id == company_id, Project.id.in_(project_ids)).all() if project_ids else []
else:
    projects = db.query(Project).filter_by(company_id=company_id).all()

if not projects:
    st.info("No accessible projects. Ask a company admin to assign or create one.")
    db.close()
    st.stop()

selected_id = st.session_state.get("selected_project_id")
project = db.query(Project).filter(
    Project.company_id == company_id,
    Project.id == (selected_id if selected_id in [item.id for item in projects] else projects[0].id),
).first()
config_left, config_right = st.columns([1.6, 1])
with config_left:
    selected = st.selectbox("Target repository", projects, index=projects.index(project), format_func=lambda item: item.name)
with config_right:
    provider = st.selectbox("AI engine", ["mock", "gemini", "openai"], index=0)
max_iterations = st.slider("Maximum repair iterations", 1, 5, 3)
user = db.get(User, user_id)
company = db.query(Project).filter_by(id=selected.id).first()

st.markdown(
    """
    <div class="patchpilot-card" style="padding:18px 22px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:16px">
        <div><div class="section-kicker">Safety policy</div>
        <b style="color:#edf6ff">Sandbox copy · AST validation · Human approval</b></div>
        <div style="color:#66d8ed;font-size:.82rem">LIVE REPAIR</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)
run_button = st.button("Run Self-Healing Agent", type="primary", use_container_width=True)
if run_button:
    st.session_state.live_events = []
    st.session_state.live_running = True
    auto_apply = db.query(type(project)).filter_by(id=selected.id).first().company.auto_apply if False else False
    from core.models import Company
    auto_apply = bool(db.get(Company, company_id).auto_apply)
    timeline = st.container()
    events = st.session_state.live_events
    with st.status("PatchPilot agent is working...", expanded=True) as status:
        for event in heal(selected, user, max_iterations=max_iterations, auto_apply=auto_apply, provider=provider):
            events.append(event)
            kind = event["type"]
            if kind == "RUN_TESTS":
                st.write("🧪 Running pytest in an isolated sandbox...")
            elif kind == "TESTS_FAILED":
                st.error(event["message"])
                st.code(event["output"][:5000], language="text")
            elif kind == "LOCATE":
                st.write("🎯 Locating the exact broken source function...")
            elif kind == "ASK_LLM":
                location = event["location"]
                st.write("🤖 AI is analyzing the bug...")
                st.caption(f"{location['file']} · line {location['line']}")
            elif kind == "PATCH_GENERATED":
                st.write("🩹 Patch generated")
                st.caption(event["explanation"])
                risk = event.get("risk", {})
                if risk:
                    st.caption(f"Safety risk: {risk.get('level', 'unknown').title()} ({risk.get('score', 0)}/100)")
                diff_viewer(event["original"], event["patched"])
            elif kind == "APPLY_TO_SANDBOX":
                st.write("📦 Applying only to sandbox copy")
            elif kind == "VERIFY":
                st.write("🔄 Verifying the patched code")
            elif kind == "DONE_PASSED":
                st.success(event["message"])
                status.update(label="Repair completed successfully", state="complete", expanded=True)
            elif kind == "DONE_FAILED":
                st.warning(event["message"])
                status.update(label="Repair needs review", state="error", expanded=True)
    st.session_state.live_events = events
    st.session_state.live_running = False

if st.session_state.get("live_events"):
    st.divider()
    st.subheader("Iteration timeline")
    for event in st.session_state.live_events:
        st.write(f"Iteration {event.get('iteration', 0)} · **{event['type'].replace('_', ' ').title()}** — {event['message']}")
    if any(event["type"] == "PATCH_GENERATED" for event in st.session_state.live_events):
        c1, c2 = st.columns(2)
        if c1.button("Send to Approval", type="primary"):
            st.success("Generated patches are available in Patch Control.")
        if c2.button("View in Patch Control"):
            st.switch_page("pages/10_Patch_Control.py")

db.close()
