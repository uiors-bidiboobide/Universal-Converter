from __future__ import annotations

from pathlib import Path

import pytest

from universal_converter.registry import resolve_backend
from universal_converter.util.subprocess_util import ExternalToolError


def test_resolve_ffmpeg(tmp_path: Path) -> None:
    a = tmp_path / "a.flac"
    b = tmp_path / "b.mp3"
    a.write_bytes(b"x")
    assert resolve_backend(a, b) == "ffmpeg"


def test_resolve_calibre(tmp_path: Path) -> None:
    a = tmp_path / "a.epub"
    b = tmp_path / "b.mobi"
    a.write_bytes(b"x")
    assert resolve_backend(a, b) == "calibre"


def test_resolve_pandoc(tmp_path: Path) -> None:
    a = tmp_path / "a.md"
    b = tmp_path / "b.docx"
    a.write_bytes(b"# x")
    assert resolve_backend(a, b) == "pandoc"


def test_same_path(tmp_path: Path) -> None:
    a = tmp_path / "a.mp3"
    a.write_bytes(b"x")
    with pytest.raises(ExternalToolError, match="different paths"):
        resolve_backend(a, a)
