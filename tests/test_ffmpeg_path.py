from __future__ import annotations

import sys
from pathlib import Path
from unittest import mock

import pytest

from universal_converter.backends import ffmpeg


def test_ffmpeg_path_uc_ffmpeg_file(tmp_path: Path) -> None:
    exe = tmp_path / ("ffmpeg.exe" if sys.platform == "win32" else "ffmpeg")
    exe.write_text("fake")
    with mock.patch.dict("os.environ", {"UC_FFMPEG": str(exe), "UC_FFMPEG_DIR": ""}, clear=False):
        assert ffmpeg.ffmpeg_path() == str(exe.resolve())


def test_ffmpeg_path_uc_ffmpeg_dir_root(tmp_path: Path) -> None:
    name = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    exe = tmp_path / name
    exe.write_text("fake")
    with mock.patch.dict("os.environ", {"UC_FFMPEG": "", "UC_FFMPEG_DIR": str(tmp_path)}, clear=False):
        assert ffmpeg.ffmpeg_path() == str(exe.resolve())


def test_ffmpeg_path_uc_ffmpeg_dir_bin(tmp_path: Path) -> None:
    name = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    exe = bin_dir / name
    exe.write_text("fake")
    with mock.patch.dict("os.environ", {"UC_FFMPEG": "", "UC_FFMPEG_DIR": str(tmp_path)}, clear=False):
        assert ffmpeg.ffmpeg_path() == str(exe.resolve())
