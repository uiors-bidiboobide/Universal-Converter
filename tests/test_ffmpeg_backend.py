from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from universal_converter.backends import ffmpeg
from universal_converter.util.subprocess_util import ExternalToolError


def test_can_handle_audio() -> None:
    assert ffmpeg.can_handle("flac", "mp3")
    assert ffmpeg.can_handle("WAV", "ogg")
    assert not ffmpeg.can_handle("flac", "epub")


@patch("universal_converter.backends.ffmpeg.ffmpeg_path", return_value="/bin/ffmpeg")
@patch("universal_converter.backends.ffmpeg.run_checked_or_raise")
def test_convert_builds_expected_argv(mock_run: object, _mock_ff: object, tmp_path: Path) -> None:
    src = tmp_path / "a.wav"
    dst = tmp_path / "b.mp3"
    src.write_bytes(b"fake")
    ffmpeg.convert(src, dst, extra_args=["-b:a", "192k"])
    mock_run.assert_called_once()
    args, kwargs = mock_run.call_args
    argv = args[0]
    assert argv[0] == "/bin/ffmpeg"
    assert "-i" in argv
    assert str(src) in argv
    assert str(dst) in argv
    assert "-b:a" in argv
    assert "192k" in argv


@patch("universal_converter.backends.ffmpeg.ffmpeg_path", return_value=None)
def test_convert_missing_ffmpeg(_mock: object, tmp_path: Path) -> None:
    src = tmp_path / "a.wav"
    dst = tmp_path / "b.mp3"
    src.write_bytes(b"x")
    with pytest.raises(ExternalToolError, match="UC_FFMPEG"):
        ffmpeg.convert(src, dst)
