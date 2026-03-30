from __future__ import annotations

import warnings
from pathlib import Path
from typing import Sequence

from universal_converter.backends import calibre, ffmpeg, pandoc
from universal_converter.util.subprocess_util import ExternalToolError
from universal_converter.workflow.models import BackendName, ConversionResult
from universal_converter.workflow.resolver import resolve_plan

_EXT_ALIAS: dict[str, frozenset[str]] = {
    "jpeg": frozenset({"jpeg", "jpg", "jfif"}),
    "jpg": frozenset({"jpeg", "jpg", "jfif"}),
    "markdown": frozenset({"markdown", "md"}),
    "md": frozenset({"markdown", "md"}),
    "html": frozenset({"html", "htm"}),
    "htm": frozenset({"html", "htm"}),
    "text": frozenset({"text", "txt"}),
    "txt": frozenset({"text", "txt"}),
}


def _norm_fmt(x: str) -> str:
    return x.strip().lower().lstrip(".")


def _alias_bucket(ext: str) -> frozenset[str]:
    e = _norm_fmt(ext)
    return _EXT_ALIAS.get(e, frozenset({e}))


def _formats_compatible(claimed: str, detected: str) -> bool:
    return bool(_alias_bucket(claimed) & _alias_bucket(detected))


def _suffix_fmt(path: Path) -> str:
    return path.suffix.lstrip(".").lower()


def ensure_dst_with_target_format(
    dst: Path,
    to_fmt: str,
    *,
    explicit_to: bool,
    src: Path | None = None,
) -> Path:
    """Ensure output path ends with the target format extension (explicit wins)."""
    t = _norm_fmt(to_fmt)
    if not t:
        raise ExternalToolError("target_format is empty.")
    if dst.is_dir():
        if src is None or not src.is_file():
            raise ExternalToolError(
                "目标是目录时，请同时提供可用的源文件路径以生成输出文件名，或直接指定输出文件路径。"
            )
        return dst / f"{src.stem}.{t}"
    suf = _suffix_fmt(dst)
    if explicit_to:
        if not suf or suf != t:
            if dst.suffix:
                return dst.with_suffix(f".{t}")
            return dst.parent / f"{dst.name}.{t}"
        return dst
    if not suf:
        return dst.parent / f"{dst.name}.{t}"
    return dst


def maybe_warn_suffix_mismatch(
    src: Path,
    dst: Path,
    from_fmt: str,
    to_fmt: str,
    *,
    explicit_from: bool,
    explicit_to: bool,
) -> None:
    sf, tf = _suffix_fmt(src), _suffix_fmt(dst)
    if explicit_from and sf and _norm_fmt(from_fmt) != sf and not _formats_compatible(from_fmt, sf):
        warnings.warn(
            f"source_format=.{_norm_fmt(from_fmt)} overrides source path suffix .{sf}.",
            UserWarning,
            stacklevel=2,
        )
    if explicit_to and tf and _norm_fmt(to_fmt) != tf and not _formats_compatible(to_fmt, tf):
        warnings.warn(
            f"target_format=.{_norm_fmt(to_fmt)} overrides destination path suffix .{tf}.",
            UserWarning,
            stacklevel=2,
        )


def validate_source_magic(path: Path, claimed_source_format: str) -> None:
    try:
        import filetype  # type: ignore[import-untyped]
    except ImportError as e:
        raise ExternalToolError(
            "可选校验需要安装: pip install filetype "
            "（或 pip install universal-converter[sniff]）"
        ) from e
    claimed = _norm_fmt(claimed_source_format)
    data = path.read_bytes()[:65536]
    kind = filetype.guess(data)
    if kind is None or not kind.extension:
        return
    det = kind.extension.lower().lstrip(".")
    if not _formats_compatible(claimed, det):
        raise ExternalToolError(
            f"内容嗅探为 .{det}，与声称的源格式 .{claimed} 不一致。关闭 --validate 可跳过此检查。"
        )


def run_conversion(
    src: Path | str,
    dst: Path | str,
    *,
    source_format: str | None = None,
    target_format: str | None = None,
    ffmpeg_extra: Sequence[str] | None = None,
    pandoc_extra: Sequence[str] | None = None,
    validate: bool = False,
) -> ConversionResult:
    src_p = Path(src).expanduser().resolve()
    dst_p = Path(dst).expanduser()
    if not src_p.is_file():
        raise ExternalToolError(f"Source not found: {src_p}")

    explicit_from = source_format is not None and str(source_format).strip() != ""
    explicit_to = target_format is not None and str(target_format).strip() != ""

    from_path_ext = _suffix_fmt(src_p)
    from_fmt = _norm_fmt(source_format) if explicit_from else (from_path_ext or "")
    if not from_fmt:
        raise ExternalToolError(
            "无法确定源格式：请为无扩展名文件传入 source_format / --from-format，或使用带后缀的源路径。"
        )

    to_fmt_declared = _norm_fmt(target_format) if explicit_to else ""
    to_from_dst = _suffix_fmt(dst_p)
    to_fmt = to_fmt_declared if explicit_to else to_from_dst

    if not to_fmt:
        raise ExternalToolError(
            "无法确定目标格式：请传入 target_format / --to-format，或使用带后缀的输出路径。"
        )

    dst_final = ensure_dst_with_target_format(
        dst_p,
        to_fmt,
        explicit_to=explicit_to,
        src=src_p,
    )
    maybe_warn_suffix_mismatch(
        src_p,
        dst_final,
        from_fmt,
        to_fmt,
        explicit_from=explicit_from,
        explicit_to=explicit_to,
    )

    if validate:
        validate_source_magic(src_p, from_fmt)

    plan = resolve_plan(from_fmt, to_fmt)

    backend: BackendName | None = None
    for step in plan.steps:
        backend = step.backend
        if step.backend == "ffmpeg":
            ffmpeg.convert(src_p, dst_final, extra_args=ffmpeg_extra)
        elif step.backend == "calibre":
            calibre.convert(src_p, dst_final)
        else:
            pandoc.convert(src_p, dst_final, extra_args=pandoc_extra)

    assert backend is not None
    return ConversionResult(
        output_path=dst_final,
        backend=backend,
        steps_executed=[s.backend for s in plan.steps],
    )
