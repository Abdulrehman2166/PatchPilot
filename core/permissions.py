"""Role checks and page access guards."""

from __future__ import annotations

from typing import Callable

import streamlit as st

from core.auth import is_authenticated


def require_role(*allowed_roles: str) -> bool:
    """Restrict a page to one or more allowed roles."""
    if not is_authenticated():
        st.warning("Please sign in to access this page.")
        st.switch_page("pages/5_Login_Register.py")
        return False
    if st.session_state.get("role") not in allowed_roles:
        st.error("Access denied. Your role cannot open this page.")
        return False
    return True


def require_role_decorator(*allowed_roles: str) -> Callable:
    """Decorate a page function with a role requirement."""
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            if require_role(*allowed_roles):
                return func(*args, **kwargs)
            return None
        return wrapper
    return decorator
