"""Authentication and Streamlit session helpers."""

from __future__ import annotations

import re
from functools import wraps
from typing import Any, Callable, Optional

import bcrypt
import streamlit as st
from sqlalchemy.orm import Session

from core.models import ActivityLog, Company, User


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def validate_registration(full_name: str, email: str, password: str, confirm_password: str) -> list[str]:
    """Return user-friendly registration validation errors."""
    errors: list[str] = []
    if len(full_name.strip()) < 2:
        errors.append("Full name must contain at least 2 characters.")
    if not EMAIL_PATTERN.match(email.strip()):
        errors.append("Enter a valid email address.")
    if password != confirm_password:
        errors.append("Password and confirm password do not match.")
    if len(password) < 8:
        errors.append("Password must be at least 8 characters.")
    if not re.search(r"[A-Z]", password):
        errors.append("Password must include at least one uppercase letter.")
    if not re.search(r"[a-z]", password):
        errors.append("Password must include at least one lowercase letter.")
    if not re.search(r"\d", password):
        errors.append("Password must include at least one digit.")
    return errors


def login(db: Session, email: str, password: str) -> tuple[Optional[User], str]:
    """Authenticate a user and populate Streamlit session state."""
    user = db.query(User).filter_by(email=email.strip().lower()).first()
    if user is None:
        return None, "No account exists for that email."
    if not user.is_active:
        return None, "This account has been deactivated."
    if not verify_password(password, user.password_hash):
        return None, "Incorrect email or password."

    company = db.get(Company, user.company_id) if user.company_id else None
    if company is not None and not company.is_active:
        return None, "This company account is inactive."

    st.session_state.user_id = user.id
    st.session_state.role = user.role
    st.session_state.company_id = user.company_id
    st.session_state.full_name = user.full_name
    db.add(ActivityLog(
        company_id=user.company_id,
        user_id=user.id,
        action="login",
        details=f"{user.email} signed in",
    ))
    db.commit()
    return user, ""


def logout(db: Session) -> None:
    """Clear session state and log logout."""
    user_id = st.session_state.get("user_id")
    company_id = st.session_state.get("company_id")
    if user_id:
        db.add(ActivityLog(company_id=company_id, user_id=user_id, action="logout", details="User signed out"))
        db.commit()
    for key in ("user_id", "role", "company_id", "full_name"):
        st.session_state.pop(key, None)


def is_authenticated() -> bool:
    """Return whether a user session is present."""
    return bool(st.session_state.get("user_id"))


def require_auth() -> bool:
    """Guard a protected Streamlit page."""
    if not is_authenticated():
        st.warning("Please sign in to access this page.")
        st.switch_page("pages/5_Login_Register.py")
        return False
    return True


def require_role_decorator(*allowed_roles: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Return a decorator-style role guard for Streamlit page functions."""

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if not is_authenticated():
                st.warning("Please sign in first.")
                return None
            role = st.session_state.get("role")
            if role not in allowed_roles:
                st.error("Access denied. Your role cannot open this page.")
                return None
            return func(*args, **kwargs)

        return wrapper

    return decorator
