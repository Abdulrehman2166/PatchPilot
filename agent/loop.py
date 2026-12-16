"""Iterative self-healing agent loop."""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path
from typing import Iterator

from sqlalchemy.orm import Session

from agent.llm_client import get_llm, parse_llm_response
from agent.locator import locate_from_traceback
from agent.parser import parse_pytest_output
from agent.patcher import apply_patch, make_diff, validate_patch
from agent.diagnostics import analyze_patch_risk
from agent.prompts import SYSTEM_REPAIR_PROMPT, build_repair_prompt
from agent.runner import prepare_sandbox, run_tests
from core.config import LLM_PROVIDER
from core.database import SessionLocal
from core.models import FileSnapshot, Patch, RepairRun, RepairStep


def _read_test_code(project_path: str, failure: object) -> str:
    """Read the smallest safe test snippet related to a failure."""
    failure_file = getattr(failure, "file", "")
    if failure_file and Path(failure_file).exists():
        path = Path(failure_file)
    else:
        candidates = list(Path(project_path).glob("test_*.py"))
        path = candidates[0] if candidates else None
    if path is None:
        return "pytest test output"
    lines = path.read_text(encoding="utf-8").splitlines()
    line_number = max(0, getattr(failure, "line", 1) - 1)
    start = max(0, line_number - 8)
    end = min(len(lines), line_number + 8)
    return "\n".join(lines[start:end])


def heal(project: object, user: object, max_iterations: int = 3,
         auto_apply: bool = False, provider: str | None = None) -> Iterator[dict]:
    """Yield live repair events and persist run/patch records."""
    db: Session = SessionLocal()
    sandbox = prepare_sandbox(project.path)
    active_provider = (provider or LLM_PROVIDER).strip().lower()
    llm = get_llm(active_provider)
    if active_provider in {"gemini", "openai"}:
        try:
            llm.generate_with_retry("You are a configuration check.", "Reply with OK.")
        except Exception as exc:
            yield {
                "type": "PROVIDER_FALLBACK",
                "iteration": 1,
                "message": f"{active_provider} is unavailable; switching safely to MockLLM.",
                "error": str(exc),
            }
            llm = get_llm("mock")
            active_provider = "mock"

    run = RepairRun(
        project_id=project.id,
        triggered_by=user.id,
        status="running",
        iterations=0,
        llm_provider=active_provider,
        tokens_used=0,
    )
    db.add(run)
    db.flush()

    repeated: set[str] = set()
    patches: list[Patch] = []

    try:
        for iteration in range(1, max_iterations + 1):
            yield {"type": "RUN_TESTS", "iteration": iteration, "message": "Running tests safely in a sandbox."}
            result = run_tests(sandbox, project.test_command or "pytest -q")
            output = result["stdout"] + "\n" + result["stderr"]

            if result["returncode"] == 0:
                run.status = "passed"
                run.iterations = iteration - 1
                run.finished_at = datetime.utcnow()
                db.add(RepairStep(
                    run_id=run.id,
                    iteration=iteration,
                    phase="verify",
                    message="All tests passed.",
                    test_output=output,
                ))
                db.commit()
                yield {"type": "DONE_PASSED", "iteration": iteration, "message": "All tests passed.", "output": output}
                return

            failures = parse_pytest_output(output)
            yield {
                "type": "TESTS_FAILED",
                "iteration": iteration,
                "message": f"{len(failures) if failures else 'Unknown'} test failure(s).",
                "output": output,
                "failures": [vars(item) for item in failures],
            }
            db.add(RepairStep(
                run_id=run.id,
                iteration=iteration,
                phase="test",
                message="Tests failed.",
                test_output=output,
            ))

            if not failures:
                run.status = "failed"
                run.iterations = iteration
                run.finished_at = datetime.utcnow()
                db.commit()
                yield {"type": "DONE_FAILED", "iteration": iteration, "message": "The test output could not be diagnosed safely.", "output": output}
                return

            failure = failures[0]
            yield {"type": "LOCATE", "iteration": iteration, "message": "Locating the broken source function."}
            location = locate_from_traceback(sandbox, failure)
            db.add(RepairStep(
                run_id=run.id,
                iteration=iteration,
                phase="locate",
                message=f"Located {location['file']} near line {location['line']}.",
                test_output=failure.traceback,
            ))
            if not location["function_source"]:
                run.status = "needs_review"
                run.iterations = iteration
                run.finished_at = datetime.utcnow()
                db.commit()
                yield {"type": "DONE_FAILED", "iteration": iteration, "message": "No safe source function could be located."}
                return

            yield {
                "type": "ASK_LLM",
                "iteration": iteration,
                "message": "AI is analyzing the bug...",
                "location": location,
            }
            test_code = _read_test_code(sandbox, failure)
            prompt = build_repair_prompt(
                failing_test_code=test_code,
                error_message=f"{failure.error_type}: {failure.message}",
                traceback=failure.traceback,
                buggy_function=location["function_source"],
                imports=location.get("imports", ""),
            )
            response = llm.generate_with_retry(SYSTEM_REPAIR_PROMPT, prompt)
            run.tokens_used += max(1, (len(prompt) + len(response)) // 4)
            code, explanation = parse_llm_response(response)
            if code is None:
                response = llm.generate(SYSTEM_REPAIR_PROMPT, prompt)
                code, explanation = parse_llm_response(response)
            if code is None or not validate_patch(code):
                run.status = "needs_review"
                run.iterations = iteration
                run.finished_at = datetime.utcnow()
                db.commit()
                yield {"type": "DONE_FAILED", "iteration": iteration, "message": "The AI response was rejected as invalid Python."}
                return

            if code in repeated:
                run.status = "needs_review"
                run.iterations = iteration
                run.finished_at = datetime.utcnow()
                db.commit()
                yield {"type": "DONE_FAILED", "iteration": iteration, "message": "A repeated patch was blocked to prevent a loop."}
                return
            repeated.add(code)

            source_path = Path(location["file"])
            original = source_path.read_text(encoding="utf-8")
            try:
                patched = apply_patch(str(source_path), location["function_source"], code)
            except ValueError as exc:
                yield {"type": "DONE_FAILED", "iteration": iteration, "message": str(exc)}
                run.status = "needs_review"
                run.iterations = iteration
                run.finished_at = datetime.utcnow()
                db.commit()
                return

            diff = make_diff(original, patched)
            risk = analyze_patch_risk(original, patched, str(source_path))
            if risk.level == "critical":
                run.status = "needs_review"
                run.iterations = iteration
                run.finished_at = datetime.utcnow()
                db.commit()
                yield {"type": "DONE_FAILED", "iteration": iteration, "message": "Patch blocked by the safety analyzer.", "risk": risk.__dict__}
                return
            relative_path = str(source_path.relative_to(Path(sandbox))).replace("\\", "/")
            yield {
                "type": "PATCH_GENERATED",
                "iteration": iteration,
                "message": "A safe patch was generated.",
                "file": relative_path,
                "original": original,
                "patched": patched,
                "diff": diff,
                "explanation": explanation or "Corrected the located function.",
                "risk": risk.__dict__,
            }
            db.add(RepairStep(
                run_id=run.id,
                iteration=iteration,
                phase="llm",
                message="LLM generated and validated a patch.",
                test_output=explanation,
            ))

            yield {"type": "APPLY_TO_SANDBOX", "iteration": iteration, "message": "Applying patch only to the sandbox copy."}
            db.add(RepairStep(
                run_id=run.id,
                iteration=iteration,
                phase="patch",
                message=f"Patched {relative_path}.",
                test_output=diff["unified"],
            ))

            patch_status = "applied" if auto_apply else "pending"
            patch_row = Patch(
                run_id=run.id,
                project_id=project.id,
                file_path=relative_path,
                original_code=original,
                patched_code=patched,
                unified_diff=diff["unified"],
                explanation=explanation or "Corrected the located function.",
                status=patch_status,
                approved_by=user.id if auto_apply else None,
            )
            db.add(patch_row)
            db.flush()
            snapshot = FileSnapshot(
                project_id=project.id,
                file_path=str(source_path.relative_to(Path(sandbox))).replace("\\", "/"),
                content=original,
                patch_id=patch_row.id,
            )
            db.add(snapshot)
            patches.append(patch_row)

            if auto_apply:
                real_file = Path(project.path) / relative_path
                real_file.write_text(patched, encoding="utf-8")
                db.commit()
                yield {"type": "VERIFY", "iteration": iteration, "message": "Re-running tests after auto-apply."}
            else:
                db.commit()
                yield {"type": "VERIFY", "iteration": iteration, "message": "Re-running tests on the patched sandbox copy."}

            verify_result = run_tests(sandbox, project.test_command or "pytest -q")
            verify_output = verify_result["stdout"] + "\n" + verify_result["stderr"]
            db.add(RepairStep(
                run_id=run.id,
                iteration=iteration,
                phase="verify",
                message="All tests passed." if verify_result["returncode"] == 0 else "Tests are still failing.",
                test_output=verify_output,
            ))
            if verify_result["returncode"] == 0:
                run.status = "passed"
                run.iterations = iteration
                run.finished_at = datetime.utcnow()
                db.commit()
                yield {
                    "type": "DONE_PASSED",
                    "iteration": iteration,
                    "message": "All tests passed after verification.",
                    "output": verify_output,
                }
                return

        run.status = "needs_review"
        run.iterations = max_iterations
        run.finished_at = datetime.utcnow()
        db.commit()
        yield {
            "type": "DONE_FAILED",
            "iteration": max_iterations,
            "message": "Maximum iterations reached. A developer should review the generated patches.",
        }
    finally:
        db.close()
        shutil.rmtree(sandbox, ignore_errors=True)
