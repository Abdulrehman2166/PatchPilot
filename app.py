"""PatchPilot public landing page and application shell."""

from __future__ import annotations

import streamlit as st

from core.database import SessionLocal, init_db
from core.models import ActivityLog, Company, Project, RepairRun, User
from ui.styles import apply_theme


apply_theme()
init_db()

with st.sidebar:
    st.markdown("<div style='padding:10px 4px 18px'><div style='font-size:1.25rem;font-weight:800;color:#eff8ff'>Patch<span style='color:#57d7ff'>Pilot</span></div><div style='font-size:.78rem;color:#7890aa'>Autonomous repair workspace</div></div>", unsafe_allow_html=True)
    if st.session_state.get("user_id"):
        st.write(f"👤 {st.session_state.get('full_name')}")
        role = st.session_state.get("role")
        st.caption(role.replace("_", " ").title())
        if role == "super_admin":
            st.page_link("pages/6_Super_Admin.py", label="Super Admin", icon="🛡️")
        elif role == "company_admin":
            st.page_link("pages/7_Company_Admin.py", label="Company Admin", icon="🏢")
        else:
            st.page_link("pages/8_Developer.py", label="Developer", icon="💻")
        st.page_link("pages/9_Agent_Live.py", label="Agent Live", icon="🤖")
        st.page_link("pages/10_Patch_Control.py", label="Patch Control", icon="🩹")
        st.page_link("pages/11_PilotChat.py", label="PilotChat", icon="💬")
        if st.button("Sign out"):
            from core.auth import logout
            db = SessionLocal()
            try:
                logout(db)
            finally:
                db.close()
            st.rerun()
    else:
        st.page_link("app.py", label="Home", icon="🏠")
        st.page_link("pages/2_About_Us.py", label="About Us", icon="ℹ️")
        st.page_link("pages/3_Contact_Us.py", label="Contact", icon="✉️")
        st.page_link("pages/4_FAQs.py", label="FAQs", icon="❓")
        st.page_link("pages/5_Login_Register.py", label="Sign in / Register", icon="🔐")

st.markdown(
    """
    <div class="hero">
      <div class="hero-eyebrow">AI-native software engineering</div>
      <div class="hero-title">PatchPilot</div>
      <div class="hero-subtitle">
        Run tests. Trace failures. Generate verified fixes. PatchPilot turns a failing repository
        into an explainable, sandbox-safe repair workflow under human control.
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

hero_left, hero_right = st.columns([2, 1])
with hero_left:
    st.markdown(
        """
        <div class="patchpilot-card">
        <div class="section-kicker">The repair loop</div>
        <h3 style="margin-top:0">From failing tests to verified fixes</h3>
        <p><b style="color:#78dff4">Run → Pinpoint → Fix → Verify</b></p>
        <p>Every iteration runs inside an isolated copy. Nothing reaches the live repository until approved.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with hero_right:
    if st.button("Sign in to workspace", type="primary", use_container_width=True):
        st.switch_page("pages/5_Login_Register.py")
    if st.button("Create an account", use_container_width=True):
        st.switch_page("pages/5_Login_Register.py")

st.markdown("<div class='section-kicker'>Workflow</div><h2>How PatchPilot works</h2>", unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
for column, number, title, text in [
    (c1, "01", "Run", "Execute pytest in an isolated temporary copy."),
    (c2, "02", "Pinpoint", "Trace failures to the exact source function."),
    (c3, "03", "Fix", "Use Gemini, OpenAI, or a deterministic demo mode."),
    (c4, "04", "Verify", "Re-run tests and require approval before live apply."),
]:
    with column:
        st.markdown(f"<div class='patchpilot-card'><div class='step-number'>STEP {number}</div><h3>{title}</h3><p>{text}</p></div>", unsafe_allow_html=True)

st.markdown("<div class='section-kicker'>Platform</div><h2>Built for real engineering teams</h2>", unsafe_allow_html=True)
f1, f2, f3 = st.columns(3)
for column, icon, title, text in [
    (f1, "🏢", "Multi-company isolation", "Strict company-scoped projects, users, patches, and chat."),
    (f2, "🧪", "Sandbox-first repair", "Original source stays untouched until human approval."),
    (f3, "🔒", "Role-based control", "Super admin, company admin, and developer permissions."),
]:
    with column:
        st.markdown(f"<div class='patchpilot-card'><div class='feature-icon'>{icon}</div><h3>{title}</h3><p>{text}</p></div>", unsafe_allow_html=True)

db = SessionLocal()
try:
    companies = db.query(Company).count()
    users = db.query(User).count()
    projects = db.query(Project).count()
    runs = db.query(RepairRun).count()
finally:
    db.close()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Companies", companies)
m2.metric("Users", users)
m3.metric("Projects", projects)
m4.metric("Repair Runs", runs)

st.markdown("<div class='section-kicker'>A safe code-first workflow</div><h2>Before and after</h2>", unsafe_allow_html=True)
before, after = st.columns(2)
with before:
    st.markdown("<div class='code-window'><div class='code-window-bar'><span class='code-dot' style='background:#ff6c7f'></span><span class='code-dot' style='background:#ffd166'></span><span class='code-dot' style='background:#5ce1c2'></span></div>", unsafe_allow_html=True)
    st.code("def subtract(a, b):\n    return b - a  # operands swapped", language="python")
    st.markdown("</div>", unsafe_allow_html=True)
with after:
    st.markdown("<div class='code-window'><div class='code-window-bar'><span class='code-dot' style='background:#ff6c7f'></span><span class='code-dot' style='background:#ffd166'></span><span class='code-dot' style='background:#5ce1c2'></span></div>", unsafe_allow_html=True)
    st.code("def subtract(a, b):\n    return a - b  # verified fix", language="python")
    st.markdown("</div>", unsafe_allow_html=True)
