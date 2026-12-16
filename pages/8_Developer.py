"""Developer project and repair dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.database import SessionLocal
from core.models import Project, ProjectAccess, RepairRun
from core.permissions import require_role
from ui.styles import apply_theme

apply_theme()
if not require_role("developer"):
    st.stop()

st.markdown("<div class='section-kicker'>Engineering workspace</div>", unsafe_allow_html=True)
st.title("Developer Dashboard")
db = SessionLocal()
company_id = st.session_state.get("company_id")
user_id = st.session_state.get("user_id")

accesses = db.query(ProjectAccess).filter_by(user_id=user_id).all()
project_ids = [access.project_id for access in accesses]
projects = db.query(Project).filter(
    Project.company_id == company_id,
    Project.id.in_(project_ids),
).all() if project_ids else []
runs = db.query(RepairRun).filter(
    RepairRun.project_id.in_(project_ids),
    RepairRun.triggered_by == user_id,
).order_by(RepairRun.started_at.desc()).all() if project_ids else []

passed = sum(run.status == "passed" for run in runs)
m1, m2, m3, m4 = st.columns(4)
m1.metric("My Projects", len(projects))
m2.metric("My Runs", len(runs))
m3.metric("Passed", passed)
m4.metric("Success Rate", f"{round(passed / len(runs) * 100, 1) if runs else 0}%")

my_projects, bug_list, history = st.tabs(["My Projects", "Latest Bugs", "My Repair History"])

with my_projects:
    st.subheader("Assigned repositories")
    if not projects:
        st.info("No projects are assigned to you yet.")
    for project in projects:
        cols = st.columns([3, 2, 2])
        cols[0].write(f"**{project.name}**")
        cols[1].caption(project.description or "No description")
        if cols[2].button("Run tests", key=f"run_{project.id}"):
            st.session_state.selected_project_id = project.id
            st.switch_page("pages/9_Agent_Live.py")

with bug_list:
    st.subheader("Bugs from your latest run")
    if runs:
        latest = runs[0]
        st.markdown(f"Run #{latest.id}: **{latest.status.replace('_', ' ').title()}**")
        from core.models import RepairStep
        steps = db.query(RepairStep).filter_by(run_id=latest.id).all()
        for step in steps:
            if step.phase == "test":
                st.code(step.test_output[:5000], language="text")
                break
        else:
            st.success("No failing test output recorded.")
    else:
        st.info("No repair runs yet.")

with history:
    st.subheader("Repair history")
    data = [{
        "Run": run.id,
        "Project": db.query(Project).filter_by(id=run.project_id).first().name,
        "Status": run.status,
        "Iterations": run.iterations,
        "Provider": run.llm_provider,
        "Started": run.started_at,
    } for run in runs]
    st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

db.close()
