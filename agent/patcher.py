"""Patch validation, replacement and snapshot utilities."""

from __future__ import annotations

import ast
import difflib
from pathlib import Path


def validate_patch(code: str) -> bool:
    """Validate that patch text is non-empty and syntactically valid Python."""
    if not code or not code.strip():
        return False
    try:
        ast.parse(code)
        tree = ast.parse(code)
        if not any(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) for node in tree.body):
            return False
        return True
    except SyntaxError:
        return False


def reject_test_file(file_path: str) -> bool:
    """Return True when a path refers to a test file."""
    name = Path(file_path).name.lower()
    return name.startswith("test_") or name.endswith("_test.py")


def apply_patch(file_path: str, old_func_source: str, new_func_source: str) -> str:
    """Replace exactly one function source in a file."""
    path = Path(file_path)
    if reject_test_file(str(path)):
        raise ValueError("PatchPilot will not edit test files.")
    if not old_func_source or not new_func_source:
        raise ValueError("Function source is missing.")
    if not validate_patch(new_func_source):
        raise ValueError("Generated patch is not valid Python.")

    original = path.read_text(encoding="utf-8")
    count = original.count(old_func_source)
    if count != 1:
        raise ValueError("Could not uniquely locate the function to replace.")
    patched = original.replace(old_func_source, new_func_source, 1)
    path.write_text(patched, encoding="utf-8")
    return patched


def make_diff(original: str, patched: str) -> dict:
    """Return unified diff and side-by-side HTML diff."""
    unified = "".join(difflib.unified_diff(
        original.splitlines(keepends=True),
        patched.splitlines(keepends=True),
        fromfile="original",
        tofile="patched",
    ))
    html = difflib.HtmlDiff(wrapcolumn=80).make_table(
        original.splitlines(),
        patched.splitlines(),
        fromdesc="Original",
        todesc="Patched",
        context=True,
        numlines=3,
    )
    return {"unified": unified, "html": html}


def create_snapshot(file_path: str) -> str:
    """Capture exact source content before a patch is applied."""
    return Path(file_path).read_text(encoding="utf-8")


def rollback_patch(file_path: str, snapshot: str) -> None:
    """Restore exact prior file content from a snapshot."""
    Path(file_path).write_text(snapshot, encoding="utf-8")
