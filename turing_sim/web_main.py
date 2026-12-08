"""Точка входа веб-сервера симулятора Машины Тьюринга (FastAPI + Uvicorn)."""

from __future__ import annotations

import os

import uvicorn


def main() -> int:
    host = os.getenv("TURING_WEB_HOST", "127.0.0.1")
    port = int(os.getenv("TURING_WEB_PORT", "8000"))
    uvicorn.run("turing_sim.api.main:app", host=host, port=port, reload=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
