"""Authenticated home shortcut."""

from __future__ import annotations

import streamlit as st

from core.auth import is_authenticated
from ui.styles import apply_theme


apply_theme()
st.markdown("<div class='hero' style='padding:48px 20px'><div class='hero-eyebrow'>Personal workspace</div><div class='hero-title' style='font-size:3.6rem'>PatchPilot Home</div></div>", unsafe_allow_html=True)
if not is_authenticated():
    st.info("Sign in to access your personalized projects and repair dashboards.")
    if st.button("Go to sign in", type="primary"):
        st.switch_page("pages/5_Login_Register.py")
else:
    role = st.session_state.get("role")
    st.success(f"Welcome back, {st.session_state.get('full_name')}.")
    if role == "super_admin":
        st.switch_page("pages/6_Super_Admin.py")
    elif role == "company_admin":
        st.switch_page("pages/7_Company_Admin.py")
    else:
        st.switch_page("pages/8_Developer.py")
