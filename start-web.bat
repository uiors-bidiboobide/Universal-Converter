@echo off
chcp 65001 >nul
rem 切换到本批处理所在目录（项目根目录）
cd /d "%~dp0"

rem gyan.dev essentials 等 Windows 构建解压后的根目录（须含 bin\ffmpeg.exe）。若已加入系统 PATH 可注释掉下一行。
set "UC_FFMPEG_DIR=D:\ffmpeg\ffmpeg-8.1-essentials_build"

where python >nul 2>&1
if errorlevel 1 (
    echo [错误] 未在 PATH 中找到 python。请先安装 Python 3.11 或以上，安装时勾选 “Add python.exe to PATH”。
    pause
    exit /b 1
)

set "VENV=%~dp0.venv"
set "PY=%VENV%\Scripts\python.exe"

if not exist "%PY%" (
    echo [1/3] 正在创建虚拟环境 .venv ...
    python -m venv "%VENV%" || (
        echo [错误] 创建虚拟环境失败。
        pause
        exit /b 1
    )
)

echo [2/3] 正在安装/更新本项目 ^(含 Web 界面与可选魔数校验 sniff^) ...
"%PY%" -m pip install -q --upgrade pip
"%PY%" -m pip install -q -e ".[web,sniff]"
if errorlevel 1 (
    echo [错误] pip 安装失败，请检查网络或更换 pip 源后重试。
    pause
    exit /b 1
)

echo [3/3] 启动 Web 服务 ^(默认 127.0.0.1:8765^) ...
echo.
echo     在浏览器中打开: http://127.0.0.1:8765
echo     停止服务: 在本窗口按 Ctrl+C
echo.
"%PY%" -m universal_converter.web.main
echo.
pause
