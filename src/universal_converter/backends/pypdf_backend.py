from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader, PdfWriter

from universal_converter.util.subprocess_util import ExternalToolError


def merge_pdfs(sources: list[Path], output: Path) -> None:
    if not sources:
        raise ExternalToolError("No PDF files to merge.")
    writer = PdfWriter()
    for p in sources:
        if not p.is_file():
            raise ExternalToolError(f"Missing file: {p}")
        reader = PdfReader(str(p))
        for page in reader.pages:
            writer.add_page(page)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as f:
        writer.write(f)


def split_pdf(src: Path, output_dir: Path, prefix: str = "page") -> list[Path]:
    if not src.is_file():
        raise ExternalToolError(f"Missing file: {src}")
    output_dir.mkdir(parents=True, exist_ok=True)
    reader = PdfReader(str(src))
    out_paths: list[Path] = []
    for i, page in enumerate(reader.pages, start=1):
        w = PdfWriter()
        w.add_page(page)
        out = output_dir / f"{prefix}_{i:04d}.pdf"
        with out.open("wb") as f:
            w.write(f)
        out_paths.append(out)
    return out_paths
