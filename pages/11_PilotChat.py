"""Company-private PilotChat page."""

from __future__ import annotations

import streamlit as st

from core.database import SessionLocal
from core.models import ChatMessage, Project, RepairRun, RepairStep
from core.permissions import require_role
from core.tenancy import company_chat, company_projects
from pilotchat.chat import answer_question
from pilotchat.indexer import index_company_codebase
from ui.styles import apply_theme

apply_theme()
if not require_role("developer", "company_admin", "super_admin"):
    st.stop()

st.markdown("<div class='section-kicker'>Company-private intelligence</div>", unsafe_allow_html=True)
st.title("PilotChat")
st.caption("Grounded answers from your indexed codebase, test failures and private chat context.")

db = SessionLocal()
company_id = st.session_state.get("company_id")
user_id = st.session_state["user_id"]

if st.session_state.get("role") == "super_admin":
    projects = db.query(Project).all()
else:
    projects = company_projects(db).all()

project_paths = [project.path for project in projects]
if "pilotchat_chunks" not in st.session_state:
    st.session_state.pilotchat_chunks = index_company_codebase(company_id or 0, project_paths)

c1, c2 = st.columns([4, 1])
c1.markdown(
    f"<div class='patchpilot-card' style='padding:14px 18px'><span style='color:#66d8ed;font-weight:800'>● Knowledge ready</span><span style='float:right'>{len(st.session_state.pilotchat_chunks)} indexed chunks</span></div>",
    unsafe_allow_html=True,
)
if c2.button("Re-index codebase"):
    st.session_state.pilotchat_chunks = index_company_codebase(company_id or 0, project_paths)
    st.success("Codebase re-indexed.")

if company_id:
    history = company_chat(db).filter(ChatMessage.user_id == user_id).order_by(ChatMessage.created_at.asc()).all()
else:
    history = []

for message in history:
    with st.chat_message(message.role):
        st.write(message.content)

latest_output = ""
if projects:
    latest_runs = db.query(RepairRun).join(Project, RepairRun.project_id == Project.id).filter(
        Project.company_id == company_id
    ).order_by(RepairRun.started_at.desc()).limit(1).all()
    if latest_runs:
        failed_step = db.query(RepairStep).filter(
            RepairStep.run_id == latest_runs[0].id,
            RepairStep.phase == "test",
        ).order_by(RepairStep.created_at.desc()).first()
        if failed_step:
            latest_output = failed_step.test_output

question = st.chat_input("Ask about a bug, function, test, or project...")
if question:
    with st.chat_message("user"):
        st.write(question)
    if company_id:
        db.add(ChatMessage(company_id=company_id, user_id=user_id, role="user", content=question))
        db.commit()

    history_data = [{"role": "user" if message.role == "user" else "assistant", "content": message.content} for message in history]
    answer, sources = answer_question(
        question,
        st.session_state.pilotchat_chunks,
        history_data,
        latest_output,
    )
    with st.chat_message("assistant"):
        st.write(answer)
        if sources:
            st.caption("Sources: " + ", ".join(sources))
    if company_id:
        db.add(ChatMessage(company_id=company_id, user_id=user_id, role="assistant", content=answer))
        db.commit()

db.close()
