from __future__ import annotations

import os


def main() -> None:
    import uvicorn

    host = os.environ.get("UC_WEB_HOST", "127.0.0.1")
    port = int(os.environ.get("UC_WEB_PORT", "8765"))
    uvicorn.run(
        "universal_converter.web.app:app",
        host=host,
        port=port,
        reload=False,
    )


if __name__ == "__main__":
    main()
