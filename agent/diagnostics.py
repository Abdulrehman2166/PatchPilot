"""Advanced repair diagnostics and patch-risk analysis."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PatchRisk:
    score: int
    level: str
    reasons: list[str]


def analyze_patch_risk(original: str, patched: str, file_path: str) -> PatchRisk:
    """Estimate patch risk using syntax, size, test-file and signature signals."""
    reasons: list[str] = []
    score = 0
    name = Path(file_path).name.lower()

    try:
        original_tree = ast.parse(original)
        patched_tree = ast.parse(patched)
    except SyntaxError as exc:
        return PatchRisk(100, "critical", [f"Syntax error: {exc.msg}"])

    original_functions = {node.name: ast.dump(node.args) for node in ast.walk(original_tree) if isinstance(node, ast.FunctionDef)}
    patched_functions = {node.name: ast.dump(node.args) for node in ast.walk(patched_tree) if isinstance(node, ast.FunctionDef)}
    if original_functions and patched_functions:
        changed_signatures = set(original_functions.items()) ^ set(patched_functions.items())
        if changed_signatures:
            score += 35
            reasons.append("A function signature changed.")

    if name.startswith("test_") or name.endswith("_test.py"):
        score += 100
        reasons.append("Patch targets a test file.")

    original_lines = original.splitlines()
    patched_lines = patched.splitlines()
    changed = sum(left != right for left, right in zip(original_lines, patched_lines))
    changed += abs(len(original_lines) - len(patched_lines))
    if changed > 40:
        score += 25
        reasons.append("Patch changes a large amount of code.")
    elif changed <= 10:
        score += 5

    risky_calls = ("eval(", "exec(", "subprocess.", "os.system(", "pickle.")
    if any(call in patched for call in risky_calls):
        score += 30
        reasons.append("Patch introduces a potentially unsafe API.")

    score = min(score, 100)
    level = "low" if score < 30 else "medium" if score < 60 else "high" if score < 100 else "critical"
    return PatchRisk(score, level, reasons or ["Small syntax-safe function-level change."])
