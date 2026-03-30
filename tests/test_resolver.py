from __future__ import annotations

import pytest

from universal_converter.util.subprocess_util import ExternalToolError
from universal_converter.workflow.resolver import resolve_backend_name, resolve_plan


def test_resolve_ffmpeg() -> None:
    assert resolve_backend_name("flac", "mp3") == "ffmpeg"


def test_resolve_calibre() -> None:
    assert resolve_backend_name("epub", "mobi") == "calibre"


def test_resolve_pandoc() -> None:
    assert resolve_backend_name("md", "docx") == "pandoc"


def test_same_format_rejected() -> None:
    with pytest.raises(ExternalToolError, match="same"):
        resolve_backend_name("mp3", "mp3")


def test_empty_format() -> None:
    with pytest.raises(ExternalToolError):
        resolve_backend_name("", "mp3")


def test_plan_single_step() -> None:
    plan = resolve_plan("rst", "html")
    assert len(plan.steps) == 1
    assert plan.steps[0].backend == "pandoc"
    assert plan.steps[0].from_fmt == "rst"
