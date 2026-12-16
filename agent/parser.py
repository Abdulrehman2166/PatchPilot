"""pytest output parser."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Failure:
    test_name: str
    file: str
    line: int
    error_type: str
    message: str
    traceback: str


def parse_pytest_output(output: str) -> list[Failure]:
    """Parse short pytest traceback output into Failure objects."""
    failures: list[Failure] = []
    failed_names: dict[str, str] = {}
    for line in output.splitlines():
        match = re.match(r"FAILED\s+([^\s]+)", line)
        if match:
            failed_names.setdefault(match.group(1).split("::")[-1], line)

    for match in re.finditer(
        r"(?m)^_{2,}\s*(.*?)\s*_{2,}\s*\n(.*?)(?=^_{2,}|^={3,}|^=+\s.*?={3,}|^FAILED\b|\Z)",
        output,
        re.DOTALL,
    ):
        test_name = match.group(1).strip()
        block = match.group(2).strip()
        location = re.search(r"([A-Za-z0-Z]:?[^:\n]*\.py):(\d+)", block)
        file_name = location.group(1) if location else ""
        line = int(location.group(2)) if location else 0
        error_match = re.search(r"(ZeroDivisionError|AssertionError|[A-Za-z_][A-Za-z0-9]*(?:Error|Exception)):\s*(.*)", block)
        error_type = error_match.group(1) if error_match else "AssertionError"
        message = error_match.group(2).strip() if error_match else block[-300:]
        failures.append(Failure(test_name, file_name, line, error_type, message, block))

    if not failures:
        for line in output.splitlines():
            failed_match = re.match(r"FAILED\s+([^\s]+)", line)
            if failed_match:
                test_name = failed_match.group(1).split("::")[-1]
                location_match = re.search(r"([^\s:]+\.py):(\d+)", output)
                failures.append(Failure(
                    test_name=test_name,
                    file=location_match.group(1) if location_match else "",
                    line=int(location_match.group(2)) if location_match else 0,
                    error_type="AssertionError",
                    message=line,
                    traceback=output,
                ))

        if not failures:
            location_matches = re.findall(r"([^\n:\s]+\.py):(\d+)", output)
            for index, (file_name, line_number) in enumerate(location_matches):
                if "test_" in Path(file_name).name:
                    continue
                failures.append(Failure(
                    test_name=f"test_failure_{index + 1}",
                    file=file_name,
                    line=int(line_number),
                    error_type="Error",
                    message=output[-300:].strip(),
                    traceback=output,
                ))
    return failures
