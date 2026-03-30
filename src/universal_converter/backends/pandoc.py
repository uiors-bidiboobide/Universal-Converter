from __future__ import annotations

from pathlib import Path
from typing import Sequence

from universal_converter.util.subprocess_util import ExternalToolError, run_checked_or_raise, which

PANDOC_IN = frozenset({
    "md", "markdown", "rst", "org", "tex", "latex", "html", "htm", "docx", "odt",
    "epub", "txt", "text", "csv", "json", "ipynb",
})
PANDOC_OUT = frozenset({
    "md", "markdown", "rst", "org", "tex", "latex", "html", "htm", "docx", "odt",
    "epub", "pdf", "txt", "plain", "pptx", "rtf",
})


def pandoc_path() -> str | None:
    return which("pandoc")


def can_handle(src_ext: str, dst_ext: str) -> bool:
    s, d = src_ext.lower(), dst_ext.lower()
    return s in PANDOC_IN and d in PANDOC_OUT


def convert(
    src: Path,
    dst: Path,
    *,
    extra_args: Sequence[str] | None = None,
) -> None:
    exe = pandoc_path()
    if not exe:
        raise ExternalToolError(
            "pandoc not found in PATH. Install from https://pandoc.org/installing.html"
        )
    dst.parent.mkdir(parents=True, exist_ok=True)
    args: list[str] = [exe, str(src), "-o", str(dst)]
    if extra_args:
        args.extend(extra_args)
    run_checked_or_raise(args, timeout=None)
