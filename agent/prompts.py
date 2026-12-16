"""Prompt templates for repair and PilotChat."""


SYSTEM_REPAIR_PROMPT = (
    "You are PatchPilot, a careful senior Python debugging assistant. "
    "Never modify tests. Preserve function signatures unless absolutely necessary."
)


def build_repair_prompt(failing_test_code: str, error_message: str, traceback: str,
                        buggy_function: str, imports: str = "") -> str:
    """Build the structured prompt required for patch generation."""
    return f"""
Failing test code:
```python
{failing_test_code}
```

Error message:
{error_message}

Traceback:
{traceback}

Imports:
```python
{imports}
```

Buggy function:
```python
{buggy_function}
```

Rules:
- Return ONLY the full corrected function in a fenced python block, then a short explanation.
- Do not modify tests.
- Do not change function signatures unless necessary.
"""
