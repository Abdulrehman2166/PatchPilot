"""Index Python source code into company-private function/class chunks."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Iterator


def is_safe_source(path: Path) -> bool:
    """Exclude secrets and test files from indexing."""
    name = path.name.lower()
    if name.startswith(".") or name in {".env", "secrets.py"} or name.endswith(".key"):
        return False
    if "secret" in name or "key" in name or name.startswith("test_"):
        return False
    return path.suffix.lower() in {".py", ".md", ".txt"}


def index_company_codebase(company_id: int, projects: list[str]) -> list[dict]:
    """Build in-memory chunks from all accessible company project folders."""
    chunks: list[dict] = []
    for project_path in projects:
        root = Path(project_path)
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or not is_safe_source(path):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            relative = str(path.relative_to(root)).replace("\\", "/")
            if path.suffix == ".py":
                try:
                    tree = ast.parse(text)
                except SyntaxError:
                    chunks.append({"file": relative, "name": "module", "text": text[:4000]})
                    continue
                for node in ast.iter_child_nodes(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        segment = ast.get_source_segment(text, node) or ""
                        name = getattr(node, "name", "module")
                        chunks.append({"file": relative, "name": name, "text": segment[:4000]})
                if not chunks:
                    chunks.append({"file": relative, "name": "module", "text": text[:4000]})
            else:
                chunks.append({"file": relative, "name": "document", "text": text[:4000]})
    return chunks
