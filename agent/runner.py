"""Safe pytest subprocess runner."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Optional


def prepare_sandbox(project_path: str) -> str:
    """Copy a project into a unique temporary directory."""
    source = Path(project_path).resolve()
    if not source.is_dir():
        raise ValueError("Project folder does not exist.")
    sandbox = Path(tempfile.mkdtemp(prefix="patchpilot-"))
    shutil.copytree(source, sandbox, dirs_exist_ok=True)
    return str(sandbox)


def run_tests(project_path: str, test_command: str = "pytest -q", timeout: int = 60) -> dict:
    """Run pytest inside the project folder and capture structured results."""
    root = Path(project_path).resolve()
    if not root.is_dir():
        return {"returncode": -1, "stdout": "", "stderr": "Project folder not found.", "duration": 0.0, "timed_out": False}

    command = [sys.executable, "-m", "pytest"]
    if test_command.strip():
        extra = test_command.strip().split()
        if extra and extra[0].lower() in {"pytest", "py.test"}:
            extra = extra[1:]
        if extra:
            command.extend(extra)
    command.extend(["--tb=short", "-rf"])

    restricted_env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONPATH": str(root),
        "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        "TEMP": os.environ.get("TEMP", ""),
        "TMP": os.environ.get("TMP", ""),
        "PYTHONIOENCODING": "utf-8",
        "NO_COLOR": "1",
    }
    started = time.monotonic()
    try:
        completed = subprocess.run(
            command,
            cwd=str(root),
            env=restricted_env,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return {
            "returncode": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
            "duration": round(time.monotonic() - started, 3),
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "returncode": -1,
            "stdout": exc.stdout if isinstance(exc.stdout, str) else "",
            "stderr": "Test execution timed out.",
            "duration": round(time.monotonic() - started, 3),
            "timed_out": True,
        }
    except Exception as exc:
        return {
            "returncode": -1,
            "stdout": "",
            "stderr": f"Test runner crashed safely: {exc}",
            "duration": round(time.monotonic() - started, 3),
            "timed_out": False,
        }
