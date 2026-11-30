from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlmodel import Session, select

from ..db import get_session
from ..models import Attempt, FlashcardState, Profile, Submission, utcnow

router = APIRouter(prefix="/api")


class ReviewIn(BaseModel):
    profile_id: str
    topic_id: str
    calidad: int = 4


@router.post("/flashcards/review")
def revisar(data: ReviewIn, session: Session = Depends(get_session)):
    if session.get(Profile, data.profile_id) is None:
        session.add(Profile(id=data.profile_id))
        session.commit()
    state = session.exec(
        select(FlashcardState).where(
            FlashcardState.profile_id == data.profile_id,
            FlashcardState.topic_id == data.topic_id,
        )
    ).first()
    if state is None:
        state = FlashcardState(profile_id=data.profile_id, topic_id=data.topic_id)
        session.add(state)
    calidad = max(0, min(5, data.calidad))
    if calidad < 3:
        state.repeticiones = 0
        state.intervalo = 1
    else:
        state.repeticiones += 1
        state.intervalo = 1 if state.repeticiones == 1 else max(2, round(state.intervalo * state.facilidad))
    state.facilidad = max(1.3, state.facilidad + (0.1 - (5 - calidad) * (0.08 + (5 - calidad) * 0.02)))
    state.proximo = utcnow() + timedelta(days=state.intervalo)
    session.commit()
    session.refresh(state)
    return state


@router.get("/flashcards/due")
def pendientes(profile_id: str, session: Session = Depends(get_session)):
    statement = select(FlashcardState).where(
        FlashcardState.profile_id == profile_id,
        FlashcardState.proximo <= datetime.now(timezone.utc),
    )
    return session.exec(statement).all()


@router.get("/progreso/{profile_id}")
def progreso(profile_id: str, session: Session = Depends(get_session)):
    intentos = session.exec(select(Attempt).where(Attempt.profile_id == profile_id)).all()
    submissions = session.exec(select(Submission).where(Submission.profile_id == profile_id)).all()
    por_track: dict[str, dict[str, float]] = {}
    for intento in intentos:
        bucket = por_track.setdefault(intento.track, {"intentos": 0, "puntaje": 0.0, "total": 0})
        bucket["intentos"] += 1
        bucket["puntaje"] += intento.puntaje
        bucket["total"] += intento.total
    return {
        "intentos": len(intentos),
        "promedio": round(sum(i.puntaje for i in intentos) / len(intentos), 2) if intentos else 0,
        "por_track": {
            k: {**v, "promedio": round(v["puntaje"] / v["intentos"], 2) if v["intentos"] else 0}
            for k, v in por_track.items()
        },
        "ultimos": intentos[-10:],
        "submissions": len(submissions),
        "flashcards_pendientes": len(
            session.exec(
                select(FlashcardState).where(
                    FlashcardState.profile_id == profile_id,
                    FlashcardState.proximo <= datetime.now(timezone.utc),
                )
            ).all()
        ),
    }
