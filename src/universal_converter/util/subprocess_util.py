from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Sequence


class ExternalToolError(RuntimeError):
    """Raised when an external executable is missing or fails."""


def which(name: str) -> str | None:
    return shutil.which(name)


def run_checked(
    argv: Sequence[str],
    *,
    cwd: Path | None = None,
    timeout: float | None = None,
) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            list(argv),
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as e:
        raise ExternalToolError(f"Executable not found: {argv[0]}") from e
    except subprocess.TimeoutExpired as e:
        raise ExternalToolError(f"Command timed out: {' '.join(argv)}") from e


def run_checked_or_raise(
    argv: Sequence[str],
    *,
    cwd: Path | None = None,
    timeout: float | None = None,
) -> None:
    proc = run_checked(argv, cwd=cwd, timeout=timeout)
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or "").strip()
        raise ExternalToolError(
            f"Command failed ({proc.returncode}): {' '.join(argv)}\n{err}"
        )


def tool_version(argv: Sequence[str]) -> str | None:
    proc = run_checked(argv, timeout=10.0)
    if proc.returncode != 0:
        return None
    return (proc.stdout or proc.stderr or "").strip().splitlines()[0][:200] or None
