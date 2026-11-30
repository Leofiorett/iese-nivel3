from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .db import init_db
from .routes import attempts, content, progress

ROOT = Path(__file__).resolve().parents[2]


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="IESE Nivel 3 · Plataforma de estudio", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(content.router)
app.include_router(attempts.router)
app.include_router(progress.router)
app.mount("/media", StaticFiles(directory=ROOT / "content"), name="media")


@app.get("/api/salud")
def salud():
    return {"ok": True, "version": "1.0.0"}
