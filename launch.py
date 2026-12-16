"""Start PatchPilot on the first available local port."""

from __future__ import annotations

import socket
import subprocess
import sys


def find_available_port(start: int = 8501, end: int = 8599) -> int:
    """Return the first free localhost TCP port."""
    for port in range(start, end + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("No available port was found between 8501 and 8599.")


def main() -> int:
    """Launch Streamlit with a free port."""
    port = find_available_port()
    print(f"Starting PatchPilot at http://localhost:{port}")
    return subprocess.call([
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "app.py",
        "--server.headless",
        "true",
        "--server.port",
        str(port),
    ])


if __name__ == "__main__":
    raise SystemExit(main())
