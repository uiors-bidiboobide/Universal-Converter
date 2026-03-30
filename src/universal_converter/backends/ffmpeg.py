from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Sequence

from universal_converter.util.subprocess_util import ExternalToolError, run_checked_or_raise, which

AUDIO_EXTS = frozenset({
    "aac", "ac3", "aiff", "alac", "ape", "flac", "m4a", "mp3", "oga", "ogg", "opus",
    "pcm", "wav", "wma", "wv",
})
VIDEO_EXTS = frozenset({
    "3gp", "3g2", "asf", "avi", "flv", "m4v", "mkv", "mov", "mp4", "mpeg", "mpg",
    "ogv", "ts", "vob", "webm", "wmv",
})
IMAGE_EXTS = frozenset({
    "bmp", "gif", "jfif", "jpeg", "jpg", "png", "tiff", "tif", "webp", "apng",
})

FFMPEG_MEDIA_EXTS = AUDIO_EXTS | VIDEO_EXTS | IMAGE_EXTS


def _ffmpeg_exe_name() -> str:
    return "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"


def ffmpeg_path() -> str | None:
    """解析 ffmpeg 可执行文件路径。

    优先级：
    1. 环境变量 ``UC_FFMPEG``：可执行文件的完整路径。
    2. 环境变量 ``UC_FFMPEG_DIR``：目录，依次尝试 ``<dir>/ffmpeg(.exe)``、``<dir>/bin/ffmpeg(.exe)``。
    3. 系统 ``PATH`` 中的 ``ffmpeg``。
    """
    explicit = (os.environ.get("UC_FFMPEG") or "").strip()
    if explicit:
        p = Path(explicit).expanduser()
        if p.is_file():
            return str(p.resolve())
        if p.is_dir():
            exe = p / _ffmpeg_exe_name()
            if exe.is_file():
                return str(exe.resolve())

    d = (os.environ.get("UC_FFMPEG_DIR") or "").strip()
    if d:
        root = Path(d).expanduser()
        name = _ffmpeg_exe_name()
        for cand in (root / name, root / "bin" / name):
            if cand.is_file():
                return str(cand.resolve())

    return which("ffmpeg")


def can_handle(src_ext: str, dst_ext: str) -> bool:
    s, d = src_ext.lower(), dst_ext.lower()
    if s not in FFMPEG_MEDIA_EXTS or d not in FFMPEG_MEDIA_EXTS:
        return False
    return True


def convert(
    src: Path,
    dst: Path,
    *,
    extra_args: Sequence[str] | None = None,
    overwrite: bool = True,
) -> None:
    exe = ffmpeg_path()
    if not exe:
        raise ExternalToolError(
            "未找到 ffmpeg：可将目录加入 PATH，或设置环境变量 UC_FFMPEG（可执行文件路径）/"
            "UC_FFMPEG_DIR（安装目录，含 ffmpeg.exe 或 bin\\ffmpeg.exe）。"
            "参见 https://ffmpeg.org/download.html"
        )
    dst.parent.mkdir(parents=True, exist_ok=True)
    args: list[str] = [exe, "-hide_banner", "-loglevel", "error", "-i", str(src)]
    if extra_args:
        args.extend(extra_args)
    if overwrite:
        args.append("-y")
    args.append(str(dst))
    run_checked_or_raise(args, timeout=None)
