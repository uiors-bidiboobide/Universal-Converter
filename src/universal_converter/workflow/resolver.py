from __future__ import annotations

from universal_converter.backends import calibre, ffmpeg, pandoc
from universal_converter.util.subprocess_util import ExternalToolError
from universal_converter.workflow.models import BackendName, ConversionPlan, ConversionStep


def _norm_fmt(x: str) -> str:
    s = x.strip().lower().lstrip(".")
    return s


def resolve_backend_name(from_fmt: str, to_fmt: str) -> BackendName:
    s, t = _norm_fmt(from_fmt), _norm_fmt(to_fmt)
    if not s or not t:
        raise ExternalToolError("source_format and target_format must be non-empty (e.g. mp3, epub).")
    if s == t:
        raise ExternalToolError(f"Source and target format are the same (.{s}); nothing to convert.")
    if ffmpeg.can_handle(s, t):
        return "ffmpeg"
    if calibre.can_handle(s, t):
        return "calibre"
    if pandoc.can_handle(s, t):
        return "pandoc"
    raise ExternalToolError(
        f"No backend for .{s} → .{t}. Install/configure ffmpeg, Calibre (ebook-convert), "
        "or Pandoc, or use supported extensions."
    )


def resolve_plan(from_fmt: str, to_fmt: str) -> ConversionPlan:
    backend = resolve_backend_name(from_fmt, to_fmt)
    s, t = _norm_fmt(from_fmt), _norm_fmt(to_fmt)
    return ConversionPlan(steps=[ConversionStep(backend=backend, from_fmt=s, to_fmt=t)])
