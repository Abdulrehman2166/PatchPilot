"""Company-scoped database query helpers."""

from __future__ import annotations

from typing import Optional, TypeVar

import streamlit as st
from sqlalchemy.orm import Query, Session

from core.models import ChatMessage, Project, RepairRun, Patch, User


T = TypeVar("T")


def current_company_id() -> Optional[int]:
    """Return the active user's company ID."""
    return st.session_state.get("company_id")


def company_projects(db: Session) -> Query:
    """Return projects belonging only to the current company."""
    company_id = current_company_id()
    return db.query(Project).filter(Project.company_id == company_id)


def company_users(db: Session) -> Query:
    """Return users belonging only to the current company."""
    company_id = current_company_id()
    return db.query(User).filter(User.company_id == company_id)


def company_runs(db: Session) -> Query:
    """Return repair runs whose projects belong to the current company."""
    company_id = current_company_id()
    return db.query(RepairRun).join(Project, RepairRun.project_id == Project.id).filter(
        Project.company_id == company_id
    )


def company_patches(db: Session) -> Query:
    """Return patches whose projects belong to the current company."""
    company_id = current_company_id()
    return db.query(Patch).join(Project, Patch.project_id == Project.id).filter(
        Project.company_id == company_id
    )


def company_chat(db: Session) -> Query:
    """Return chat messages only for the current company."""
    company_id = current_company_id()
    return db.query(ChatMessage).filter(ChatMessage.company_id == company_id)
