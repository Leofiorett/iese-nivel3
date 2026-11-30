from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Column, JSON
from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Profile(SQLModel, table=True):
    id: str = Field(primary_key=True)
    nombre: str = "Alumno"
    created_at: datetime = Field(default_factory=utcnow)


class Attempt(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    profile_id: str = Field(index=True)
    track: str
    parte: int
    started_at: datetime = Field(default_factory=utcnow)
    finished_at: datetime = Field(default_factory=utcnow)
    respuestas: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    puntaje: float = 0
    correctas: int = 0
    total: int = 0
    detalle: list[dict[str, Any]] = Field(default_factory=list, sa_column=Column(JSON))


class FlashcardState(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    profile_id: str = Field(index=True)
    topic_id: str = Field(index=True)
    repeticiones: int = 0
    intervalo: int = 0
    facilidad: float = 2.5
    proximo: datetime = Field(default_factory=utcnow)


class Submission(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    profile_id: str = Field(index=True)
    track: str
    parte: int
    task_id: str
    tipo: str
    contenido: str
    autoevaluacion: int = 0
    created_at: datetime = Field(default_factory=utcnow)
