from __future__ import annotations

from pathlib import Path

from universal_converter.util.subprocess_util import ExternalToolError
from universal_converter.workflow.engine import run_conversion
from universal_converter.workflow.models import BackendName
from universal_converter.workflow.resolver import resolve_backend_name


def _ext(p: Path) -> str:
    return p.suffix.lstrip(".").lower()


def resolve_backend(src: Path, dst: Path) -> BackendName:
    s, d = _ext(src), _ext(dst)
    if not s or not d:
        raise ExternalToolError(
            "Source and destination must have a file extension (e.g. .mp3, .epub)."
        )
    if src.expanduser().resolve() == dst.expanduser().resolve():
        raise ExternalToolError("Source and destination must be different paths.")
    return resolve_backend_name(s, d)


def convert(
    src: Path,
    dst: Path,
    *,
    source_format: str | None = None,
    target_format: str | None = None,
    ffmpeg_extra: list[str] | None = None,
    pandoc_extra: list[str] | None = None,
    validate: bool = False,
) -> BackendName:
    result = run_conversion(
        src,
        dst,
        source_format=source_format,
        target_format=target_format,
        ffmpeg_extra=ffmpeg_extra,
        pandoc_extra=pandoc_extra,
        validate=validate,
    )
    return result.backend
