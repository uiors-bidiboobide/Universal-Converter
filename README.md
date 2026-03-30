# Universal Converter（`uc`）

命令行与 Web 工具：通过 **ffmpeg**、**Calibre**（`ebook-convert`）、**Pandoc** 转换常见 **音视频 / 图片 / 电子书 / 文档**；另支持 **PDF 合并与拆分**（pypdf）、**文件加密**（AES-256-GCM，UCENC）。

本项目**不会**去除或绕过 DRM。加密与转换请仅用于您有权处理的文件。

---

## 快速开始：怎么启动

### 你需要先准备什么

| 用途 | 要求 |
|------|------|
| 运行本程序 | **Python 3.11+**（[python.org](https://www.python.org/downloads/)，安装时勾选将 Python 加入 PATH） |
| 音视频等转换 | **ffmpeg**（见下方「指定 ffmpeg 路径」；或加入系统 PATH，[下载](https://ffmpeg.org/download.html)） |
| 电子书部分格式 | 可选安装 **Calibre**（自带 `ebook-convert`） |
| 文档 md/docx 等 | 可选安装 **Pandoc** |

未安装 ffmpeg 时，程序仍能启动，但对应格式转换会报错提示。

### 指定 ffmpeg 路径（不依赖系统 PATH）

若 ffmpeg 装在固定目录（例如本仓库自带的 `start-web.bat` 已写入示例路径），可通过环境变量告诉本程序：

| 变量 | 含义 |
|------|------|
| `UC_FFMPEG_DIR` | 安装根目录：会在该目录下查找 `ffmpeg.exe`（Windows）或 `ffmpeg`，以及 `bin\ffmpeg.exe` / `bin/ffmpeg`。 |
| `UC_FFMPEG` | 直接指向可执行文件完整路径（优先级高于 `UC_FFMPEG_DIR`）。 |

**Windows 示例（CMD / 批处理）：**

```bat
set UC_FFMPEG_DIR=D:\ffmpeg\ffmpeg-8.1-essentials_build
uc convert a.wav b.mp3
```

项目根目录的 **`start-web.bat`** 已默认将 `UC_FFMPEG_DIR` 设为 `D:\ffmpeg\ffmpeg-8.1-essentials_build`（gyan.dev **essentials** 解压后、含 **`bin\ffmpeg.exe`** 的根目录）。若你的安装路径不同，请用记事本编辑该 `.bat` 修改路径，或删除该行并改用系统 PATH。

**说明：** 勿指向仅有 `configure` / `libavcodec` 等的**源码树**；须使用 [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) 等提供的 **Windows 预编译包**，并将 `UC_FFMPEG_DIR` 设为解压后含 `bin\ffmpeg.exe` 的那一层。

### 方式一：Windows 下一键开 Web 界面（推荐）

1. 用资源管理器进入本项目根目录（包含 `pyproject.toml` 的文件夹）。
2. **双击 `start-web.bat`**。
3. 首次运行会自动：创建 `.venv`、安装依赖（含 Web 与魔数校验 `sniff`）、启动服务。
4. 浏览器打开：**http://127.0.0.1:8765** ，上传文件并填写目标格式即可。

关闭黑色命令行窗口，或窗口里按 **Ctrl+C**，即停止服务。

修改地址或端口（可写入系统环境变量后重开 bat）：

- `UC_WEB_HOST`（默认 `127.0.0.1`）
- `UC_WEB_PORT`（默认 `8765`）

### 方式二：命令行安装并启动

在本项目根目录执行：

```bash
# 建议先创建虚拟环境（可选但推荐）
python -m venv .venv

# Windows CMD：
.venv\Scripts\activate.bat

# Windows PowerShell：
# .\.venv\Scripts\Activate.ps1

# 安装项目：至少装一次
pip install -e ".[web,sniff]"
```

**只使用命令行转换**时，可只装核心依赖：

```bash
pip install -e .
```

**启动 Web 界面**（需已执行过带 `[web]` 的安装）：

```bash
uc-web
```

浏览器访问 **http://127.0.0.1:8765** 。

**检查外部工具是否就绪**：

```bash
uc list-backends
```

**查看全部子命令**：

```bash
uc --help
```

---

## 安装说明（与可选组件）

最小安装（仅 CLI / 库）：

```bash
cd Universal-Converter
pip install -e .
```

开发 + 运行测试：

```bash
pip install -e ".[dev]"
```

可选 **extras** 含义：

| Extra | 作用 |
|--------|------|
| `web` | 本地 Web 与 HTTP API（FastAPI、uvicorn） |
| `sniff` | `filetype`，CLI `--validate` 与网页「校验魔数」 |
| `dev` | pytest、httpx、FastAPI 等（跑测试时常用） |

`start-web.bat` 使用的是：`pip install -e ".[web,sniff]"` 。

---

## 用法摘要

### 命令行转换示例

```bash
uc convert input.flac output.mp3
uc convert book.epub book.mobi
uc convert notes.md notes.docx
```

显式格式与魔数校验（无后缀或后缀不可信时）：

```bash
uc convert wrong_name.bin output.mp3 --from-format flac --to-format mp3
uc convert suspect.mp3 out.wav --validate
```

更多参数：

```bash
uc convert a.wav b.mp3 --ffmpeg-opt -b:a --ffmpeg-opt 192k
uc convert x.md y.html --pandoc-opt --standalone
```

### Python 模块（脚本 / 工作流）

```python
from pathlib import Path
from universal_converter import convert_path, describe_backends

print(describe_backends()["tools"])
result = convert_path(
    Path("a.flac"),
    Path("b.mp3"),
    # source_format="flac", target_format="mp3",
    # validate=True,
)
print(result.backend, result.output_path)
```

### Web API（本地）

- `GET /api/health`：健康检查  
- `GET /api/backends`：本机工具探测结果（JSON）  
- `POST /api/convert`：表单字段 `file`、`target_format`，可选 `source_format`、`magic_check`  

勿在未做鉴权的情况下把服务暴露到公网。

### 文本重新编码

```bash
uc text-convert legacy.txt out.txt --to utf-8
uc text-convert legacy.txt out.txt --from gb18030 --to utf-8
```

### PDF

```bash
uc pdf merge part1.pdf part2.pdf -o combined.pdf
uc pdf split doc.pdf -o ./pages/
```

### 加密（UCENC）

**Windows CMD：**

```bat
set UC_PASSWORD=your-secret
uc encrypt secret.bin -o secret.bin.ucenc
uc decrypt secret.bin.ucenc -o secret_restored.bin
```

**PowerShell：**

```powershell
$env:UC_PASSWORD = "your-secret"
uc encrypt secret.bin -o secret.bin.ucenc
uc decrypt secret.bin.ucenc -o secret_restored.bin
```

---

## 开发

```bash
pytest
```

---

## 许可

可按项目需要自由使用与修改；若对外发布软件包，建议自行补充 SPDX 许可文件。
