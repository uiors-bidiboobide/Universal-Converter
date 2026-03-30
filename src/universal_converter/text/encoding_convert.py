from __future__ import annotations

from pathlib import Path

import charset_normalizer
from universal_converter.util.subprocess_util import ExternalToolError

COMMON_ENCODINGS = ("utf-8", "utf-8-sig", "gb18030", "gbk", "big5", "latin-1", "cp1252")


def detect_encoding(data: bytes) -> str:
    best = charset_normalizer.from_bytes(data).best()
    if best is None:
        return "utf-8"
    enc = best.encoding
    return enc if enc else "utf-8"


def convert_text_file(
    src: Path,
    dst: Path,
    *,
    output_encoding: str = "utf-8",
    input_encoding: str | None = None,
) -> str:
    """Read text from src, write to dst in output_encoding. Returns detected or used input encoding."""
    src = src.expanduser().resolve()
    dst = dst.expanduser()
    if not src.is_file():
        raise ExternalToolError(f"Source not found: {src}")
    raw = src.read_bytes()
    if input_encoding:
        enc_in = input_encoding
        try:
            text = raw.decode(enc_in, errors="strict")
        except UnicodeDecodeError as e:
            raise ExternalToolError(f"Decode failed with --from {enc_in}: {e}") from e
    else:
        enc_in = detect_encoding(raw)
        text = raw.decode(enc_in, errors="replace")
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        out_bytes = text.encode(output_encoding, errors="strict")
    except UnicodeEncodeError as e:
        raise ExternalToolError(f"Encode failed to {output_encoding}: {e}") from e
    dst.write_bytes(out_bytes)
    return enc_in
