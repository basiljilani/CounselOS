"""FastAPI application entrypoint: router registration + CORS + /health."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import admin, auth, dashboard, documents, matters, predictive, research, search
from app.config import settings

app = FastAPI(
    title="CounselOS API",
    version="0.1.0",
    description="Grounded, ethical-walled legal retrieval — MVP.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(matters.router)
app.include_router(documents.router)
app.include_router(search.router)
app.include_router(research.router)
app.include_router(predictive.router)
app.include_router(admin.router)


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}
