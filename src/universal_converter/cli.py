from __future__ import annotations

import os
import warnings
from pathlib import Path
from typing import Annotated, List, Optional

import typer
from rich.console import Console
from rich.table import Table

from universal_converter._version import __version__
from universal_converter.backends import calibre, ffmpeg, pandoc
from universal_converter.backends import pypdf_backend
from universal_converter.crypto.file_crypto import CryptoError, decrypt_file, encrypt_file
from universal_converter.workflow.engine import run_conversion
from universal_converter.text.encoding_convert import COMMON_ENCODINGS, convert_text_file
from universal_converter.util.subprocess_util import ExternalToolError, tool_version

app = typer.Typer(
    name="uc",
    help="Universal Converter — media, ebooks, documents via ffmpeg/Pandoc/Calibre; UCENC file encryption.",
    no_args_is_help=True,
)
console = Console()
pdf_app = typer.Typer(help="PDF merge/split (pypdf).")
app.add_typer(pdf_app, name="pdf")


def _password(value: Optional[str]) -> str:
    if value:
        return value
    env = os.environ.get("UC_PASSWORD")
    if env is not None and env != "":
        return env
    import getpass

    return getpass.getpass("Password: ")


@app.command("convert")
def convert_cmd(
    src: Annotated[Path, typer.Argument(help="Input file.")],
    dst: Annotated[Path, typer.Argument(help="Output file.")],
    from_format: Annotated[
        Optional[str],
        typer.Option("--from-format", help="源格式（小写扩展名，不含点）；覆盖源文件后缀。"),
    ] = None,
    to_format: Annotated[
        Optional[str],
        typer.Option("--to-format", help="目标格式（小写扩展名，不含点）；覆盖输出路径后缀。"),
    ] = None,
    validate: Annotated[
        bool,
        typer.Option(
            "--validate",
            help="校验文件魔数与 --from-format（需安装 optional: universal-converter[sniff]）。",
        ),
    ] = False,
    ffmpeg_opt: Annotated[
        Optional[List[str]],
        typer.Option("--ffmpeg-opt", help="Extra ffmpeg args before output.", metavar="ARG"),
    ] = None,
    pandoc_opt: Annotated[
        Optional[List[str]],
        typer.Option("--pandoc-opt", help="Extra pandoc args before -o.", metavar="ARG"),
    ] = None,
) -> None:
    """Convert by extension (ffmpeg, Calibre, or Pandoc)."""
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always", UserWarning)
            result = run_conversion(
                src,
                dst,
                source_format=from_format,
                target_format=to_format,
                ffmpeg_extra=ffmpeg_opt,
                pandoc_extra=pandoc_opt,
                validate=validate,
            )
            for m in w:
                if issubclass(m.category, UserWarning):
                    console.print(f"[yellow]Warning:[/yellow] {m.message}")
        console.print(f"[green]OK[/green] ({result.backend}): {result.output_path}")
    except ExternalToolError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1) from None


@app.command("text-convert")
def text_convert_cmd(
    src: Annotated[Path, typer.Argument(help="Input text file.")],
    dst: Annotated[Path, typer.Argument(help="Output text file.")],
    to_encoding: Annotated[
        str,
        typer.Option("--to", help="Output encoding.", show_default=True),
    ] = "utf-8",
    from_encoding: Annotated[
        Optional[str],
        typer.Option("--from", help="Input encoding (default: detect)."),
    ] = None,
) -> None:
    """Re-encode a text file (charset-normalizer detection unless --from is set)."""
    try:
        used = convert_text_file(src, dst, output_encoding=to_encoding, input_encoding=from_encoding)
        console.print(f"[green]OK[/green] (input encoding: {used}) → {to_encoding}: {dst}")
    except ExternalToolError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1) from None


@app.command("encrypt")
def encrypt_cmd(
    src: Annotated[Path, typer.Argument(help="File to encrypt.")],
    output: Annotated[
        Path,
        typer.Option("-o", "--output", help="Output path (UCENC container)."),
    ],
    password: Annotated[
        Optional[str],
        typer.Option(
            "--password",
            help="Password (prefer env UC_PASSWORD or empty to prompt).",
            envvar="UC_PASSWORD",
        ),
    ] = None,
    no_overwrite: Annotated[bool, typer.Option("--no-overwrite", help="Fail if output exists.")] = False,
) -> None:
    """Encrypt a file with AES-256-GCM (UCENC format)."""
    try:
        encrypt_file(src, output, _password(password), overwrite=not no_overwrite)
        console.print(f"[green]OK[/green]: {output}")
    except CryptoError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1) from None


@app.command("decrypt")
def decrypt_cmd(
    src: Annotated[Path, typer.Argument(help="UCENC file.")],
    output: Annotated[
        Path,
        typer.Option("-o", "--output", help="Decrypted output path."),
    ],
    password: Annotated[
        Optional[str],
        typer.Option("--password", help="Password.", envvar="UC_PASSWORD"),
    ] = None,
    no_overwrite: Annotated[bool, typer.Option("--no-overwrite", help="Fail if output exists.")] = False,
) -> None:
    """Decrypt a UCENC file."""
    try:
        decrypt_file(src, output, _password(password), overwrite=not no_overwrite)
        console.print(f"[green]OK[/green]: {output}")
    except CryptoError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1) from None


@app.command("list-backends")
def list_backends_cmd() -> None:
    """Show external tools detected on PATH."""
    table = Table(title=f"universal-converter {__version__}")
    table.add_column("Tool")
    table.add_column("Status")
    table.add_column("Version / note")

    def row(name: str, path: str | None, version_argv: list[str] | None) -> None:
        if path:
            ver = tool_version(version_argv) if version_argv else path
            table.add_row(name, "[green]found[/green]", ver or path)
        else:
            table.add_row(name, "[yellow]missing[/yellow]", "not in PATH")

    ff = ffmpeg.ffmpeg_path()
    row("ffmpeg", ff, [ff, "-version"] if ff else None)
    pd = pandoc.pandoc_path()
    row("pandoc", pd, ["pandoc", "--version"] if pd else None)
    eb = calibre.ebook_convert_path()
    row("ebook-convert", eb, ["ebook-convert", "--version"] if eb else None)

    console.print(table)
    console.print(
        "\nCommon encodings for [bold]text-convert --to[/bold]: "
        + ", ".join(COMMON_ENCODINGS)
    )


@pdf_app.command("merge")
def pdf_merge_cmd(
    sources: Annotated[list[Path], typer.Argument(help="PDF files in order.")],
    output: Annotated[Path, typer.Option("-o", "--output", help="Merged PDF.")],
) -> None:
    try:
        pypdf_backend.merge_pdfs(sources, output)
        console.print(f"[green]OK[/green]: {output}")
    except ExternalToolError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1) from None


@pdf_app.command("split")
def pdf_split_cmd(
    src: Annotated[Path, typer.Argument(help="Input PDF.")],
    out_dir: Annotated[
        Path,
        typer.Option("-o", "--output-dir", help="Directory for page_NNNN.pdf."),
    ],
    prefix: Annotated[str, typer.Option("--prefix", help="Output filename prefix.")] = "page",
) -> None:
    try:
        paths = pypdf_backend.split_pdf(src, out_dir, prefix=prefix)
        console.print(f"[green]OK[/green] {len(paths)} page(s) → {out_dir}")
    except ExternalToolError as e:
        console.print(f"[red]Error:[/red] {e}")
        raise typer.Exit(1) from None


def main() -> None:
    app()


if __name__ == "__main__":
    main()
