from __future__ import annotations

import asyncio
import re
import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.background import BackgroundTask

from universal_converter._version import __version__ as _pkg_version
from universal_converter.api import describe_backends
from universal_converter.util.subprocess_util import ExternalToolError
from universal_converter.workflow.engine import run_conversion

_STATIC = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Universal Converter", version=_pkg_version)

if _STATIC.is_dir():
    app.mount("/assets", StaticFiles(directory=str(_STATIC)), name="assets")


def _safe_filename(name: str | None) -> str:
    base = (name or "upload").replace("\\", "_").replace("/", "_").strip()
    if not base or base in (".", ".."):
        base = "upload"
    base = re.sub(r"[^\w.\-\u4e00-\u9fff]+", "_", base, flags=re.UNICODE)
    return base[:200] if len(base) > 200 else base


@app.get("/api/health")
def api_health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/backends")
def api_backends() -> JSONResponse:
    return JSONResponse(describe_backends())


def _form_bool(value: str | None) -> bool:
    return (value or "").lower() in ("1", "true", "yes", "on")


@app.post("/api/convert")
async def api_convert(
    file: UploadFile = File(...),
    target_format: str = Form(...),
    source_format: str | None = Form(None),
    magic_check: str | None = Form(None),
) -> FileResponse:
    t_fmt = (target_format or "").strip().lstrip(".").lower()
    if not t_fmt:
        raise HTTPException(status_code=422, detail="target_format 不能为空")
    s_fmt = (source_format or "").strip().lstrip(".").lower() or None
    if not s_fmt:
        s_fmt = None
    do_validate = _form_bool(magic_check)

    td = tempfile.mkdtemp(prefix="uc-web-")
    try:
        raw_name = _safe_filename(file.filename)
        in_path = Path(td) / raw_name
        data = await file.read()
        in_path.write_bytes(data)

        out_name = f"{in_path.stem}.{t_fmt}"
        out_path = Path(td) / out_name

        def _run() -> None:
            run_conversion(
                in_path,
                out_path,
                source_format=s_fmt,
                target_format=t_fmt,
                validate=do_validate,
            )

        await asyncio.to_thread(_run)

        if not out_path.is_file():
            shutil.rmtree(td, ignore_errors=True)
            raise HTTPException(status_code=500, detail="转换完成但未找到输出文件")

        return FileResponse(
            path=str(out_path),
            filename=out_name,
            media_type="application/octet-stream",
            background=BackgroundTask(lambda: shutil.rmtree(td, ignore_errors=True)),
        )
    except ExternalToolError as e:
        shutil.rmtree(td, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(e)) from e
    except HTTPException:
        shutil.rmtree(td, ignore_errors=True)
        raise


@app.get("/")
def index() -> FileResponse:
    index_path = _STATIC / "index.html"
    if not index_path.is_file():
        raise HTTPException(status_code=404, detail="index.html missing under web/static")
    return FileResponse(path=str(index_path), media_type="text/html; charset=utf-8")
