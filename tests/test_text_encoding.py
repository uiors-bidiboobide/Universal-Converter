from __future__ import annotations

from pathlib import Path

from universal_converter.text.encoding_convert import convert_text_file, detect_encoding


def test_detect_utf8() -> None:
    assert detect_encoding("café".encode("utf-8")).lower().startswith("utf")


def test_convert_gbk_to_utf8(tmp_path: Path) -> None:
    src = tmp_path / "in.txt"
    dst = tmp_path / "out.txt"
    src.write_bytes("\u4e2d\u6587".encode("gbk"))
    enc = convert_text_file(src, dst, output_encoding="utf-8", input_encoding="gbk")
    assert enc == "gbk"
    assert dst.read_text(encoding="utf-8") == "\u4e2d\u6587"
