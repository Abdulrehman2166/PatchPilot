"""Patch approval, rejection and rollback control."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from core.database import SessionLocal
from core.models import ActivityLog, FileSnapshot, Patch, Project, ProjectAccess, RepairRun
from core.permissions import require_role
from core.tenancy import company_patches
from ui.components import diff_viewer, status_badge
from ui.styles import apply_theme

apply_theme()
if not require_role("developer", "company_admin"):
    st.stop()

st.markdown("<div class='section-kicker'>Human review gateway</div>", unsafe_allow_html=True)
st.title("Patch & Code Control")
db = SessionLocal()
company_id = st.session_state["company_id"]
user_id = st.session_state["user_id"]
role = st.session_state["role"]

patches = company_patches(db).order_by(Patch.created_at.desc()).all()
projects = db.query(Project).filter_by(company_id=company_id).all()

project_filter = st.selectbox("Repository", ["All"] + [project.name for project in projects])
status_filter = st.selectbox("Status", ["All", "pending", "applied", "rejected", "rolled_back"])
filtered = patches
if project_filter != "All":
    project = next((item for item in projects if item.name == project_filter), None)
    if project:
        filtered = [patch for patch in filtered if patch.project_id == project.id]
if status_filter != "All":
    filtered = [patch for patch in filtered if patch.status == status_filter]

rows = []
for patch in filtered:
    project = db.get(Project, patch.project_id)
    rows.append({
        "Patch": patch.id,
        "Project": project.name if project else "-",
        "File": patch.file_path,
        "Status": patch.status,
        "Created": patch.created_at,
    })
st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

if not filtered:
    st.info("No patches match this filter.")
else:
    selected_patch_id = st.selectbox("Select patch", [patch.id for patch in filtered], format_func=lambda pid: f"Patch #{pid}")
    patch = db.get(Patch, selected_patch_id)
    project = db.get(Project, patch.project_id)

    can_control = role == "company_admin"
    if role == "developer":
        can_control = db.query(ProjectAccess).filter_by(project_id=project.id, user_id=user_id).first() is not None

    st.markdown(f"### Patch #{patch.id} · ")
    st.markdown(status_badge(patch.status), unsafe_allow_html=True)
    st.write(patch.explanation)

    unified_tab, side_tab = st.tabs(["Unified Diff", "Side-by-Side"])
    with unified_tab:
        st.code(patch.unified_diff or "No unified diff.", language="diff")
    with side_tab:
        diff_viewer(patch.original_code, patch.patched_code)

    if can_control:
        a, r, b = st.columns(3)
        if a.button("Approve", type="primary", disabled=patch.status not in {"pending", "rejected"}):
            snapshot = db.query(FileSnapshot).filter_by(patch_id=patch.id).first()
            real_file = Path(project.path) / patch.file_path
            real_file.write_text(patch.patched_code, encoding="utf-8")
            patch.status = "applied"
            patch.approved_by = user_id
            db.add(ActivityLog(
                company_id=company_id,
                user_id=user_id,
                action="approve",
                details=f"Approved patch {patch.id}",
            ))
            db.commit()
            st.success("Patch approved and applied to the project.")
            st.rerun()
        if r.button("Reject", disabled=patch.status != "pending"):
            patch.status = "rejected"
            db.add(ActivityLog(company_id=company_id, user_id=user_id, action="reject", details=f"Rejected patch {patch.id}"))
            db.commit()
            st.warning("Patch rejected.")
            st.rerun()
        if b.button("Rollback", disabled=patch.status != "applied"):
            snapshot = db.query(FileSnapshot).filter_by(patch_id=patch.id).first()
            if snapshot:
                real_file = Path(project.path) / patch.file_path
                real_file.write_text(snapshot.content, encoding="utf-8")
            patch.status = "rolled_back"
            db.add(ActivityLog(
                company_id=company_id,
                user_id=user_id,
                action="rollback",
                details=f"Rolled back patch {patch.id}",
            ))
            db.commit()
            st.success("Snapshot restored.")
            st.rerun()
    else:
        st.warning("You do not have control permission for this project.")

db.close()
