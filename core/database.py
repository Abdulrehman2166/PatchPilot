"""Database engine, sessions, initialization and seed data."""

from __future__ import annotations

import shutil
from pathlib import Path

import bcrypt
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.config import BASE_DIR, get_database_url
from core.models import (
    Base,
    Company,
    Project,
    ProjectAccess,
    User,
)


DATABASE_URL = get_database_url()
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def hash_password(password: str) -> str:
    """Hash a password with bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def init_db() -> None:
    """Create tables and seed the demo data once."""
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


def seed(db: Session) -> None:
    """Add demo accounts and project if they do not exist."""
    super_admin = db.query(User).filter_by(email="admin@patchpilot.com").first()
    if super_admin is None:
        super_admin = User(
            full_name="PatchPilot Super Admin",
            email="admin@patchpilot.com",
            password_hash=hash_password("Admin@123"),
            role="super_admin",
            company_id=None,
        )
        db.add(super_admin)
        db.flush()

    demo_company = db.query(Company).filter_by(name="DemoTech").first()
    if demo_company is None:
        demo_company = Company(name="DemoTech", invite_code="DEMOTECH2026")
        db.add(demo_company)
        db.flush()

    company_admin = db.query(User).filter_by(email="admin@demotech.com").first()
    if company_admin is None:
        db.add(User(
            company_id=demo_company.id,
            full_name="Demo Company Admin",
            email="admin@demotech.com",
            password_hash=hash_password("Admin@123"),
            role="company_admin",
        ))
        db.flush()

    developer = db.query(User).filter_by(email="dev@demotech.com").first()
    if developer is None:
        developer = User(
            company_id=demo_company.id,
            full_name="Demo Developer",
            email="dev@demotech.com",
            password_hash=hash_password("Developer@123"),
            role="developer",
        )
        db.add(developer)
        db.flush()

    source_demo = BASE_DIR / "sample_projects" / "calculator_demo"
    workspace_demo = BASE_DIR / "workspaces" / str(demo_company.id) / "1"
    if source_demo.exists():
        workspace_demo.parent.mkdir(parents=True, exist_ok=True)
        if not workspace_demo.exists():
            shutil.copytree(source_demo, workspace_demo)

    project = db.query(Project).filter_by(company_id=demo_company.id, name="Calculator Demo").first()
    if project is None:
        company_admin = db.query(User).filter_by(email="admin@demotech.com").one()
        project = Project(
            company_id=demo_company.id,
            name="Calculator Demo",
            description="Offline demo project with deliberately seeded calculator bugs.",
            path=str(workspace_demo),
            test_command="pytest -q",
            created_by=company_admin.id,
        )
        db.add(project)
        db.flush()

    access = db.query(ProjectAccess).filter_by(project_id=project.id, user_id=developer.id).first()
    if access is None:
        db.add(ProjectAccess(project_id=project.id, user_id=developer.id))

    db.commit()
