"""PatchPilot platform-wide super admin dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.database import SessionLocal
from core.models import ActivityLog, Company, ContactMessage, Project, RepairRun, User
from core.permissions import require_role
from ui.styles import apply_theme

apply_theme()
if not require_role("super_admin"):
    st.stop()

st.markdown("<div class='section-kicker'>Platform governance</div>", unsafe_allow_html=True)
st.title("Super Admin Console")
db = SessionLocal()

companies = db.query(Company).all()
users = db.query(User).all()
projects = db.query(Project).all()
runs = db.query(RepairRun).all()
passed = sum(run.status == "passed" for run in runs)
success_rate = round((passed / len(runs) * 100), 1) if runs else 0.0
tokens = sum(run.tokens_used for run in runs)

m1, m2, m3, m4, m5, m6 = st.columns(6)
for col, label, value in [
    (m1, "Companies", len(companies)),
    (m2, "Users", len(users)),
    (m3, "Projects", len(projects)),
    (m4, "Repair Runs", len(runs)),
    (m5, "Success Rate", f"{success_rate}%"),
    (m6, "Tokens", tokens),
]:
    col.metric(label, value)

company_tab, user_tab, activity_tab, contact_tab, analytics_tab = st.tabs(
    ["Companies", "Users", "Activity", "Contact Inbox", "Analytics"]
)

with company_tab:
    st.subheader("Company management")
    rows = []
    for company in companies:
        cols = st.columns([3, 2, 2, 2])
        cols[0].write(company.name)
        cols[1].write("Active" if company.is_active else "Inactive")
        cols[2].write(company.invite_code)
        if cols[3].button("Deactivate" if company.is_active else "Activate", key=f"company_{company.id}"):
            company.is_active = not company.is_active
            db.commit()
            st.rerun()
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True) if rows else None

with user_tab:
    st.subheader("Platform users")
    records = []
    for user in users:
        records.append({
            "Name": user.full_name,
            "Email": user.email,
            "Role": user.role,
            "Company": user.company_id or "Platform",
            "Status": "Active" if user.is_active else "Inactive",
        })
    st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
    selected_email = st.selectbox("Choose user", [user.email for user in users]) if users else None
    if selected_email:
        selected = db.query(User).filter_by(email=selected_email).one()
        if st.button("Deactivate user" if selected.is_active else "Activate user"):
            selected.is_active = not selected.is_active
            db.commit()
            st.rerun()

with activity_tab:
    st.subheader("Global activity log")
    action_filter = st.selectbox("Filter action", ["All", "login", "logout", "register", "approve", "reject", "rollback", "project_created"])
    query = db.query(ActivityLog)
    if action_filter != "All":
        query = query.filter(ActivityLog.action == action_filter)
    logs = query.order_by(ActivityLog.created_at.desc()).limit(200).all()
    data = [{"Time": log.created_at, "Company": log.company_id or "-", "User": log.user_id or "-", "Action": log.action, "Details": log.details} for log in logs]
    st.dataframe(pd.DataFrame(data), use_container_width=True, hide_index=True)

with contact_tab:
    st.subheader("Contact messages")
    messages = db.query(ContactMessage).order_by(ContactMessage.created_at.desc()).all()
    st.metric("Open Messages", sum(not message.is_resolved for message in messages))
    for message in messages:
        with st.expander(f"{'Resolved' if message.is_resolved else 'Open'} · {message.subject} · {message.name}"):
            st.write(message.message)
            st.caption(f"{message.email} | {message.created_at}")
            if not message.is_resolved and st.button("Mark resolved", key=f"global_resolve_{message.id}"):
                message.is_resolved = True
                db.commit()
                st.rerun()

with analytics_tab:
    st.subheader("AI performance")
    if runs:
        date_rows = [{
            "Date": run.started_at.date(),
            "Success": 1 if run.status == "passed" else 0,
            "Iterations": run.iterations,
        } for run in runs]
        chart_df = pd.DataFrame(date_rows).groupby("Date", as_index=False).mean(numeric_only=True)
        st.line_chart(chart_df.set_index("Date")[["Success"]])
        st.bar_chart(chart_df.set_index("Date")[["Iterations"]])

        company_run_rows = []
        for run in runs:
            project = db.get(Project, run.project_id)
            company = db.get(Company, project.company_id) if project else None
            company_run_rows.append({"Company": company.name if company else "Unknown", "Runs": 1})
        st.bar_chart(pd.DataFrame(company_run_rows).groupby("Company").sum())
    else:
        st.info("Run the demo agent to populate analytics.")

db.close()
