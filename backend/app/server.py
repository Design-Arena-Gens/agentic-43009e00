from __future__ import annotations

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

from app.routers.stocks import router as stocks_router


def create_app() -> FastAPI:
    app = FastAPI(title="Stock Analyzer API", version="1.0.0")

    allowed_origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["health"])  # pragma: no cover - trivial
    async def health_check():
        return {"status": "ok"}

    app.include_router(stocks_router)

    return app


app = create_app()
handler = Mangum(app)
