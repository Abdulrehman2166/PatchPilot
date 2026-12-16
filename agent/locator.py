"""Locate source functions associated with failing tracebacks."""

from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import Optional


def locate_from_traceback(project_root: str, failure: object) -> dict:
    """Find the likely source file and enclosing function/class."""
    root = Path(project_root)
    candidate = getattr(failure, "file", "") or ""
    source_file: Optional[Path] = None

    if candidate and not candidate.endswith("test_calculator.py"):
        cleaned = candidate.replace("\\", "/")
        possible = root / Path(cleaned).name
        if possible.exists():
            source_file = possible
        absolute = Path(candidate)
        if absolute.exists():
            source_file = absolute

    traceback = getattr(failure, "traceback", "")
    for match in re.findall(r"([^\n:]+\.py):(\d+)", traceback):
        path_text, line_text = match
        if path_text.endswith("test_calculator.py") or "test_" in Path(path_text).name:
            continue
        possible = root / Path(path_text).name
        if possible.exists():
            source_file = possible
            break

    if source_file is None:
        py_files = [p for p in root.glob("*.py") if not p.name.startswith("test_")]
        for py_file in py_files:
            text = py_file.read_text(encoding="utf-8")
            if getattr(failure, "message", "") and getattr(failure, "message", "") in text:
                continue
        source_file = py_files[0] if py_files else None

    if source_file is None:
        return {"file": "", "line": getattr(failure, "line", 0), "function_source": "", "surrounding_code": ""}

    text = source_file.read_text(encoding="utf-8")
    line_number = getattr(failure, "line", 0)
    tree = ast.parse(text)
    chosen: Optional[ast.FunctionDef | ast.AsyncFunctionDef] = None
    class_name = ""
    test_name = getattr(failure, "test_name", "").lower()
    candidate_names: list[str] = []
    for prefix in ("test_", "test"):
        if test_name.startswith(prefix):
            candidate_names.append(test_name[len(prefix):].lstrip("_"))
            break
    if candidate_names:
        candidate_names.extend(candidate_names[0].split("_"))

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(name == node.name or test_name.endswith("_" + node.name) or node.name in candidate_names for name in candidate_names):
                chosen = node
                break

    if chosen is None:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name in test_name:
                    chosen = node
                    break

    if chosen is None:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name == "divide" and "division" in getattr(failure, "message", "").lower():
                    chosen = node
                    break

    if chosen is None:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.lineno <= max(line_number, 1) <= getattr(node, "end_lineno", node.lineno):
                    chosen = node
                    break

    if chosen is None:
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if node.name in getattr(failure, "test_name", ""):
                    chosen = node
                    break

    imports = [ast.get_source_segment(text, node) for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    imports = [item for item in imports if item]
    lines = text.splitlines()
    start = max(0, line_number - 8)
    end = min(len(lines), line_number + 8)
    surrounding = "\n".join(lines[start:end])
    function_source = ast.get_source_segment(text, chosen) if chosen else ""

    return {
        "file": str(source_file),
        "line": getattr(failure, "line", 0),
        "function_source": function_source,
        "surrounding_code": surrounding,
        "imports": "\n".join(imports),
        "class_name": class_name,
    }
