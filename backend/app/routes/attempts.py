from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlmodel import Session, select

from .. import content
from ..db import get_session
from ..models import Attempt, Profile, Submission

router = APIRouter(prefix="/api")


class ProfileIn(BaseModel):
    id: str
    nombre: str = "Alumno"


class AttemptIn(BaseModel):
    profile_id: str
    track: str
    parte: int
    respuestas: dict[str, str] = Field(default_factory=dict)


class SubmissionIn(BaseModel):
    profile_id: str
    track: str
    parte: int
    task_id: str
    tipo: str
    contenido: str
    autoevaluacion: int = 0


@router.post("/perfiles")
def crear_perfil(data: ProfileIn, session: Session = Depends(get_session)):
    perfil = session.get(Profile, data.id)
    if perfil is None:
        perfil = Profile(id=data.id, nombre=data.nombre)
        session.add(perfil)
        session.commit()
    return perfil


@router.post("/intentos")
def registrar_intento(data: AttemptIn, session: Session = Depends(get_session)):
    if data.track not in content.TRACKS or data.parte not in range(1, 6):
        raise HTTPException(404, "examen desconocido")
    if session.get(Profile, data.profile_id) is None:
        session.add(Profile(id=data.profile_id))
        session.commit()
    exam = content.load_exam(data.track, data.parte)
    resultado = content.grade(exam, data.respuestas)
    intento = Attempt(
        profile_id=data.profile_id,
        track=data.track,
        parte=data.parte,
        respuestas=data.respuestas,
        puntaje=resultado["puntaje"],
        correctas=resultado["correctas"],
        total=resultado["total"],
        detalle=resultado["detalle"],
    )
    session.add(intento)
    session.commit()
    session.refresh(intento)
    return {**resultado, "id": intento.id}


@router.get("/intentos")
def listar_intentos(profile_id: str, session: Session = Depends(get_session)):
    statement = select(Attempt).where(Attempt.profile_id == profile_id).order_by(Attempt.id.desc())
    return session.exec(statement).all()


@router.post("/submissions")
def crear_submission(data: SubmissionIn, session: Session = Depends(get_session)):
    if session.get(Profile, data.profile_id) is None:
        session.add(Profile(id=data.profile_id))
        session.commit()
    submission = Submission(**data.model_dump())
    session.add(submission)
    session.commit()
    session.refresh(submission)
    return submission


@router.get("/submissions")
def listar_submissions(profile_id: str, session: Session = Depends(get_session)):
    statement = select(Submission).where(Submission.profile_id == profile_id).order_by(Submission.id.desc())
    return session.exec(statement).all()
