from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from universal_converter.web.app import app


def test_api_health() -> None:
    c = TestClient(app)
    r = c.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_api_backends() -> None:
    c = TestClient(app)
    r = c.get("/api/backends")
    assert r.status_code == 200
    data = r.json()
    assert "package_version" in data
    assert "tools" in data and isinstance(data["tools"], list)


def test_index() -> None:
    c = TestClient(app)
    r = c.get("/")
    assert r.status_code == 200
    assert b"Universal Converter" in r.content


@patch("universal_converter.web.app.run_conversion")
def test_api_convert_download(mock_run: object) -> None:
    def _fake(src: Path, dst: Path, **kwargs: object) -> None:
        Path(dst).write_bytes(b"converted")

    mock_run.side_effect = _fake
    c = TestClient(app)
    r = c.post(
        "/api/convert",
        data={"target_format": "mp3"},
        files={"file": ("track.flac", b"dummy", "application/octet-stream")},
    )
    assert r.status_code == 200
    assert r.content == b"converted"
    mock_run.assert_called_once()


@patch("universal_converter.web.app.run_conversion")
def test_api_convert_error_json(mock_run: object) -> None:
    from universal_converter.util.subprocess_util import ExternalToolError

    mock_run.side_effect = ExternalToolError("ffmpeg missing")
    c = TestClient(app)
    r = c.post(
        "/api/convert",
        data={"target_format": "mp3"},
        files={"file": ("a.bin", b"x", "application/octet-stream")},
    )
    assert r.status_code == 400
    assert "ffmpeg" in r.json()["detail"].lower()
