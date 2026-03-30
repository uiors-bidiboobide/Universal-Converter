from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

from universal_converter._version import __version__
from universal_converter.backends import calibre, ffmpeg, pandoc
from universal_converter.util.subprocess_util import tool_version
from universal_converter.workflow.engine import run_conversion
from universal_converter.workflow.models import ConversionResult


def convert_path(
    src: Path | str,
    dst: Path | str,
    *,
    source_format: str | None = None,
    target_format: str | None = None,
    ffmpeg_extra: Sequence[str] | None = None,
    pandoc_extra: Sequence[str] | None = None,
    validate: bool = False,
) -> ConversionResult:
    """转换单个文件；可由脚本或 Web 服务调用。显式格式参数优先于路径后缀。"""
    return run_conversion(
        src,
        dst,
        source_format=source_format,
        target_format=target_format,
        ffmpeg_extra=ffmpeg_extra,
        pandoc_extra=pandoc_extra,
        validate=validate,
    )


def describe_backends() -> dict[str, Any]:
    """返回适合 JSON 序列化的后端探测结果。"""

    def entry(
        name: str,
        path: str | None,
        version_argv: list[str] | None,
    ) -> dict[str, Any]:
        ver = tool_version(version_argv) if path and version_argv else None
        return {
            "name": name,
            "found": bool(path),
            "path": path,
            "version_line": ver,
        }

    ff = ffmpeg.ffmpeg_path()
    pd = pandoc.pandoc_path()
    eb = calibre.ebook_convert_path()
    return {
        "package_version": __version__,
        "tools": [
            entry("ffmpeg", ff, [ff, "-version"] if ff else None),
            entry("pandoc", pd, ["pandoc", "--version"] if pd else None),
            entry("ebook-convert", eb, ["ebook-convert", "--version"] if eb else None),
        ],
    }


__all__ = ["ConversionResult", "convert_path", "describe_backends"]
