from __future__ import annotations

from pathlib import Path

from universal_converter.util.subprocess_util import ExternalToolError, run_checked_or_raise, which

EBOOK_EXTS = frozenset({
    "azw", "azw3", "azw4", "cbc", "cbz", "cbr", "cb7", "cbt", "chm", "djvu", "docx",
    "epub", "fb2", "html", "htm", "htmlz", "imp", "lit", "lrf", "mobi", "odt", "oebzip",
    "opf", "pdb", "pdf", "pml", "pmlz", "poc", "prc", "rb", "rtf", "snb", "tpz", "txt",
    "txtz",
})


def ebook_convert_path() -> str | None:
    return which("ebook-convert")


def can_handle(src_ext: str, dst_ext: str) -> bool:
    s, d = src_ext.lower(), dst_ext.lower()
    return s in EBOOK_EXTS and d in EBOOK_EXTS and s != d


def convert(src: Path, dst: Path) -> None:
    exe = ebook_convert_path()
    if not exe:
        raise ExternalToolError(
            "ebook-convert (Calibre) not found in PATH. "
            "Install Calibre: https://calibre-ebook.com/download"
        )
    dst.parent.mkdir(parents=True, exist_ok=True)
    run_checked_or_raise([exe, str(src), str(dst)], timeout=None)
