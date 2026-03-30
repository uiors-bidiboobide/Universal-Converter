from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from universal_converter.util.subprocess_util import ExternalToolError
from universal_converter.workflow.engine import run_conversion


@patch("universal_converter.workflow.engine.ffmpeg.convert")
def test_run_ffmpeg(mock_ff: object, tmp_path: Path) -> None:
    src = tmp_path / "a.flac"
    dst = tmp_path / "b.mp3"
    src.write_bytes(b"x")
    r = run_conversion(src, dst)
    assert r.backend == "ffmpeg"
    assert r.output_path.resolve() == dst.resolve()
    mock_ff.assert_called_once()


@pytest.mark.filterwarnings("ignore:source_format=.flac overrides:UserWarning")
@patch("universal_converter.workflow.engine.ffmpeg.convert")
def test_explicit_formats_override_suffix(mock_ff: object, tmp_path: Path) -> None:
    src = tmp_path / "wrong.bin"
    dst = tmp_path / "out.wrong"
    src.write_bytes(b"x")
    r = run_conversion(src, dst, source_format="flac", target_format="mp3")
    assert r.output_path.suffix == ".mp3"
    call_dst = mock_ff.call_args[0][1]
    assert Path(call_dst).suffix == ".mp3"


@patch("universal_converter.workflow.engine.ffmpeg.convert")
def test_output_to_directory(mock_ff: object, tmp_path: Path) -> None:
    src = tmp_path / "a.wav"
    out_dir = tmp_path / "outd"
    out_dir.mkdir()
    src.write_bytes(b"x")
    r = run_conversion(src, out_dir, target_format="mp3")
    assert r.output_path.parent == out_dir
    assert r.output_path.suffix == ".mp3"
    mock_ff.assert_called_once()


def test_validate_detects_mismatch(tmp_path: Path) -> None:
    pytest.importorskip("filetype")
    src = tmp_path / "claim.mp3"
    src.write_bytes(b"fLaC" + b"\x00" * 400)
    with pytest.raises(ExternalToolError, match="内容嗅探"):
        run_conversion(src, tmp_path / "out.wav", validate=True)
