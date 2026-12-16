"""Core platform tests."""

from __future__ import annotations

import tempfile
from pathlib import Path
from types import SimpleNamespace

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agent.loop import heal
from agent.locator import locate_from_traceback
from agent.parser import parse_pytest_output
from agent.patcher import apply_patch, rollback_patch, validate_patch
from agent.diagnostics import analyze_patch_risk
from agent.llm_client import MockLLM
from pilotchat.chat import answer_question
from core.auth import validate_registration, verify_password, hash_password
from core.models import Base, Company, Project, User, Patch, ChatMessage


def test_password_hash_and_validation():
    password_hash = hash_password("Strong@123")
    assert verify_password("Strong@123", password_hash)
    assert not verify_password("wrong", password_hash)
    assert validate_registration("A", "bad", "weak", "weak")
    assert validate_registration("Malka", "malka@example.com", "Strong@123", "Strong@123") == []


def test_tenant_isolation():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    company_a = Company(name="A", invite_code="A1")
    company_b = Company(name="B", invite_code="B1")
    db.add_all([company_a, company_b])
    db.flush()
    project_a = Project(company_id=company_a.id, name="A Project", path="/a", created_by=1)
    project_b = Project(company_id=company_b.id, name="B Project", path="/b", created_by=1)
    db.add_all([project_a, project_b])
    db.flush()
    patch_a = Patch(run_id=1, project_id=project_a.id, file_path="a.py", original_code="a", patched_code="b")
    patch_b = Patch(run_id=2, project_id=project_b.id, file_path="b.py", original_code="b", patched_code="c")
    db.add_all([patch_a, patch_b])
    db.add_all([
        ChatMessage(company_id=company_a.id, user_id=1, role="user", content="A secret"),
        ChatMessage(company_id=company_b.id, user_id=2, role="user", content="B secret"),
    ])
    db.commit()

    assert db.query(Project).filter_by(company_id=company_a.id).one().name == "A Project"
    assert db.query(Project).filter_by(company_id=company_b.id).one().name == "B Project"
    assert db.query(ChatMessage).filter_by(company_id=company_a.id).one().content == "A secret"
    assert db.query(ChatMessage).filter_by(company_id=company_b.id).one().content == "B secret"


def test_parser_on_demo_output():
    output = """
FAILED test_subtract - assert -5 == 5
test_calculator.py:13: AssertionError: assert -5 == 5
"""
    failures = parse_pytest_output(output)
    assert failures
    assert failures[0].line == 13


def test_locator_and_patcher():
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        source = root / "calculator.py"
        source.write_text(
            "def subtract(a: float, b: float) -> float:\n"
            "    return b - a\n",
            encoding="utf-8",
        )
        failure = SimpleNamespace(
            test_name="test_subtract",
            file="test_calculator.py",
            line=13,
            message="-5 == 5",
            traceback="test_calculator.py:13\ncalculator.py:2",
        )
        location = locate_from_traceback(str(root), failure)
        assert "subtract" in location["function_source"]
        snapshot = source.read_text(encoding="utf-8")
        assert validate_patch("def subtract(a: float, b: float) -> float:\n    return a - b")
        apply_patch(str(source), location["function_source"], "def subtract(a: float, b: float) -> float:\n    return a - b")
        assert "return a - b" in source.read_text(encoding="utf-8")
        rollback_patch(str(source), snapshot)
        assert "return b - a" in source.read_text(encoding="utf-8")


def test_ai_safety_diagnostics_and_offline_chat():
    original = "def subtract(a: float, b: float) -> float:\n    return b - a\n"
    patched = "def subtract(a: float, b: float) -> float:\n    return a - b\n"
    risk = analyze_patch_risk(original, patched, "calculator.py")
    assert risk.level == "low"
    assert risk.score < 30

    risky = analyze_patch_risk(original, "import os\nos.system('danger')", "calculator.py")
    assert risky.level in {"medium", "high", "critical"}

    response = MockLLM().generate(
        "You are PilotChat, a company-private software engineering assistant.",
        "A divide bug with divide by zero in company code context",
    )
    assert "ValueError" in response


def test_full_mock_heal_loop(tmp_path):
    demo = Path(__file__).resolve().parent.parent / "sample_projects" / "calculator_demo"
    sandbox = tmp_path / "calculator"
    import shutil
    shutil.copytree(demo, sandbox)

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    company = Company(name="TestCo", invite_code="TEST")
    db.add(company)
    db.flush()
    user = User(company_id=company.id, full_name="Test User", email="test@example.com",
                password_hash=hash_password("Strong@123"), role="developer")
    db.add(user)
    db.flush()
    project = Project(company_id=company.id, name="Demo", description="", path=str(sandbox),
                      test_command="pytest -q", created_by=user.id)
    db.add(project)
    db.commit()

    events = list(heal(project, user, max_iterations=3, auto_apply=False))
    passed_events = [event for event in events if event["type"] == "DONE_PASSED"]
    assert passed_events
    assert passed_events[-1]["iteration"] <= 3
