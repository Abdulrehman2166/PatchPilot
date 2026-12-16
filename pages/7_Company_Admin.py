"""Company admin dashboard."""

from __future__ import annotations

import secrets
import shutil
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st

from core.database import SessionLocal
from core.models import ActivityLog, Company, Project, ProjectAccess, RepairRun, User
from core.permissions import require_role
from core.tenancy import company_projects, company_runs, company_users
from ui.styles import apply_theme

apply_theme()
if not require_role("company_admin"):
    st.stop()

st.markdown("<div class='section-kicker'>Organization workspace</div>", unsafe_allow_html=True)
st.title("Company Admin Dashboard")
company_id = st.session_state.get("company_id")
db = SessionLocal()
company = db.get(Company, company_id)
projects = company_projects(db).all()
users = company_users(db).all()
runs = company_runs(db).all()

m1, m2, m3, m4 = st.columns(4)
successes = sum(run.status == "passed" for run in runs)
m1.metric("Projects", len(projects))
m2.metric("Employees", len(users))
m3.metric("Repair Runs", len(runs))
m4.metric("Success Rate", f"{round(successes / len(runs) * 100, 1) if runs else 0}%")

employee_tab, project_tab, access_tab, settings_tab, report_tab = st.tabs(
    ["Employees", "Projects", "Access", "Settings", "AI Reports"]
)

with employee_tab:
    st.subheader("Employee management")
    records = [{
        "Name": user.full_name,
        "Email": user.email,
        "Role": user.role,
        "Status": "Active" if user.is_active else "Inactive",
    } for user in users]
    st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
    st.markdown("#### Create developer")
    with st.form("create_developer"):
        name = st.text_input("Full name")
        email = st.text_input("Email")
        password = st.text_input("Temporary password", type="password")
        submitted = st.form_submit_button("Create developer")
    if submitted:
        from core.auth import validate_registration
        if db.query(User).filter_by(email=email.strip().lower()).first():
            st.error("Email already exists.")
        else:
            errors = validate_registration(name, email, password, password)
            if errors:
                for error in errors:
                    st.error(error)
            else:
                from core.database import hash_password
                db.add(User(
                    company_id=company_id,
                    full_name=name.strip(),
                    email=email.strip().lower(),
                    password_hash=hash_password(password),
                    role="developer",
                ))
                db.commit()
                db.add(ActivityLog(company_id=company_id, user_id=st.session_state.get("user_id"), action="employee_created", details=email))
                db.commit()
                st.success("Developer created.")
                st.rerun()

    selected_email = st.selectbox("Select employee", [user.email for user in users]) if users else None
    if selected_email:
        selected = db.query(User).filter_by(email=selected_email, company_id=company_id).first()
        if selected and st.button("Activate" if not selected.is_active else "Deactivate"):
            selected.is_active = not selected.is_active
            db.commit()
            st.rerun()

with project_tab:
    st.subheader("Create or upload project")
    with st.form("create_project"):
        name = st.text_input("Project name")
        description = st.text_area("Description")
        test_command = st.text_input("Test command", value="pytest -q")
        uploaded = st.file_uploader("Upload project ZIP or multiple files", type=["zip", "py", "txt", "md"], accept_multiple_files=True)
        submitted = st.form_submit_button("Create project", type="primary")
    if submitted:
        if not name.strip():
            st.error("Project name is required.")
        else:
            workspace = Path(__file__).resolve().parent.parent / "workspaces" / str(company_id)
            workspace.mkdir(parents=True, exist_ok=True)
            project = Project(
                company_id=company_id,
                name=name.strip(),
                description=description.strip(),
                path="",
                test_command=test_command.strip() or "pytest -q",
                created_by=st.session_state["user_id"],
            )
            db.add(project)
            db.flush()
            project_path = workspace / str(project.id)
            project_path.mkdir(parents=True, exist_ok=True)
            project.path = str(project_path)

            for upload in uploaded or []:
                target = project_path / upload.name
                target.write_bytes(upload.getvalue())
                if upload.name.lower().endswith(".zip"):
                    with zipfile.ZipFile(target, "r") as archive:
                        archive.extractall(project_path)
                    target.unlink(missing_ok=True)
            db.commit()
            db.add(ActivityLog(
                company_id=company_id,
                user_id=st.session_state["user_id"],
                action="project_created",
                details=name.strip(),
            ))
            db.commit()
            st.success(f"Project {name} created.")
            st.rerun()

    st.markdown("#### Repository monitor")
    for project in projects:
        status = "⚠ Tests may need attention" if project.path and not Path(project.path).exists() else "● Repository available"
        st.write(f"**{project.name}** — {status}")
        st.caption(project.path)

with access_tab:
    st.subheader("Developer project access")
    if projects:
        selected_project = st.selectbox("Project", projects, format_func=lambda item: item.name)
        developers = [user for user in users if user.role == "developer"]
        for developer in developers:
            access = db.query(ProjectAccess).filter_by(project_id=selected_project.id, user_id=developer.id).first()
            granted = st.checkbox(developer.full_name, value=access is not None, key=f"access_{selected_project.id}_{developer.id}")
            if granted and access is None:
                db.add(ProjectAccess(project_id=selected_project.id, user_id=developer.id))
                db.commit()
            elif not granted and access is not None:
                db.delete(access)
                db.commit()
    else:
        st.info("Create a project first.")

with settings_tab:
    st.subheader("Company settings")
    st.text_input("Invite code", value=company.invite_code, disabled=True)
    if st.button("Regenerate invite code"):
        company.invite_code = f"{company.name[:6].upper()}-{secrets.token_hex(3).upper()}"
        db.commit()
        st.rerun()
    auto_apply = st.toggle("Enable auto-apply patches", value=company.auto_apply)
    if auto_apply != company.auto_apply:
        company.auto_apply = auto_apply
        db.commit()
        st.success("Auto-apply setting saved.")

with report_tab:
    st.subheader("Bug detection and repair report")
    rows = [{
        "Run": run.id,
        "Status": run.status,
        "Iterations": run.iterations,
        "Provider": run.llm_provider,
        "Started": run.started_at,
        "Tokens": run.tokens_used,
    } for run in runs]
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button(
        "Export CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="patchpilot-repair-report.csv",
        mime="text/csv",
    )

db.close()
