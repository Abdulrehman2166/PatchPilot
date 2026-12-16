"""PatchPilot sign-in and registration page."""

from __future__ import annotations

import secrets
import streamlit as st

from core.auth import login, logout, validate_registration
from core.database import SessionLocal
from core.database import hash_password
from core.models import ActivityLog, Company, ProjectAccess, User
from ui.styles import apply_theme


apply_theme()

if st.session_state.get("user_id"):
    col1, col2 = st.columns([3, 1])
    col1.success(f"Signed in as {st.session_state.get('full_name')}")
    if col2.button("Sign out", use_container_width=True):
        db = SessionLocal()
        try:
            logout(db)
        finally:
            db.close()
        st.rerun()

left, right = st.columns([1, 1])
with left:
    st.markdown(
        """
        <div class="auth-copy">
          <div class="section-kicker">PatchPilot workspace</div>
          <h1 style="font-size:2.8rem;margin-top:8px">Build safer.<br><span style="color:#67dff2">Ship faster.</span></h1>
          <p style="line-height:1.8;margin:18px 0 24px">A secure AI repair environment for teams that need traceable test failures, reviewed patches and complete rollback control.</p>
          <div class="demo-chip">Sandbox-first</div><div class="demo-chip">Human approval</div><div class="demo-chip">PilotChat RAG</div>
          <div class="demo-chip">Gemini · OpenAI · Mock</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with right:
    st.markdown("<div class='auth-panel'>", unsafe_allow_html=True)
    login_tab, register_tab = st.tabs(["Sign in", "Create account"])

with login_tab:
    with st.form("login_form"):
        email = st.text_input("Email", placeholder="dev@demotech.com")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
    if submitted:
        db = SessionLocal()
        try:
            user, error = login(db, email, password)
        finally:
            db.close()
        if user:
            st.success("Signed in successfully.")
            st.rerun()
        else:
            st.error(error)

with register_tab:
    st.caption("Register a new company or join one with an invite code.")
    with st.form("register_form"):
        full_name = st.text_input("Full name")
        email = st.text_input("Email", placeholder="you@example.com")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm password", type="password")
        mode = st.radio("Account type", ["Create a new company", "Join an existing company"])
        company_name = st.text_input("Company name") if mode == "Create a new company" else None
        invite_code = st.text_input("Company invite code") if mode == "Join an existing company" else None
        submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)

    if submitted:
        errors = validate_registration(full_name, email, password, confirm_password)
        db = SessionLocal()
        try:
            if db.query(User).filter_by(email=email.strip().lower()).first():
                errors.append("An account already exists with this email.")

            if mode == "Create a new company":
                if not company_name or len(company_name.strip()) < 2:
                    errors.append("Company name must contain at least 2 characters.")
                elif db.query(Company).filter_by(name=company_name.strip()).first():
                    errors.append("A company already exists with this name.")
            else:
                company = db.query(Company).filter_by(invite_code=invite_code.strip().upper()).first()
                if company is None:
                    errors.append("Invalid company invite code.")

            if errors:
                for error in errors:
                    st.error(error)
            else:
                if mode == "Create a new company":
                    company = Company(
                        name=company_name.strip(),
                        invite_code=f"{company_name.strip()[:6].upper()}-{secrets.token_hex(3).upper()}",
                        is_active=True,
                    )
                    db.add(company)
                    db.flush()
                    role = "company_admin"
                else:
                    role = "developer"

                user = User(
                    company_id=company.id,
                    full_name=full_name.strip(),
                    email=email.strip().lower(),
                    password_hash=hash_password(password),
                    role=role,
                    is_active=True,
                )
                db.add(user)
                db.flush()
                db.add(ActivityLog(
                    company_id=company.id,
                    user_id=user.id,
                    action="register",
                    details=f"{email.strip().lower()} registered as {role}",
                ))
                db.commit()
                st.success(f"Account created. {'New company invite code: ' + company.invite_code if role == 'company_admin' else 'You can now sign in.'}")
        finally:
            db.close()
    st.markdown("</div>", unsafe_allow_html=True)
