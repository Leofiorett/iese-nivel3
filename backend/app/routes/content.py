from __future__ import annotations

from fastapi import APIRouter, HTTPException

from .. import content

router = APIRouter(prefix="/api")


@router.get("/catalogo")
def catalogo():
    return content.catalogo()


@router.get("/fuentes")
def fuentes():
    return content.fuentes()


@router.get("/programas/{track}")
def programa(track: str):
    if track not in content.TRACKS:
        raise HTTPException(404, "track desconocido")
    return content.load_program(track)


@router.get("/temas")
def temas(area: str | None = None, track: str | None = None, q: str | None = None):
    result = content.load_topics()
    if area:
        result = [t for t in result if t["area"] == area]
    if track:
        result = [t for t in result if track in t["track"]]
    if q:
        needle = q.lower()
        result = [
            t
            for t in result
            if needle in (t["titulo_es"] + t["titulo_en"] + t["descripcion_es"]).lower()
        ]
    return result


@router.get("/temas/{topic_id}")
def tema(topic_id: str):
    for topic in content.load_topics():
        if topic["id"] == topic_id:
            items = [
                item
                for item in content.all_items()
                if topic_id in item.get("temas", [])
            ]
            return {**topic, "items": items[:60], "total_items": len(items)}
    raise HTTPException(404, "tema desconocido")


@router.get("/examenes/{track}/{parte}")
def examen(track: str, parte: int):
    if track not in content.TRACKS or parte not in range(1, 6):
        raise HTTPException(404, "examen desconocido")
    return content.load_exam(track, parte)


@router.get("/items")
def items(track: str | None = None, tema: str | None = None, limite: int = 40):
    result = content.all_items()
    if track:
        result = [item for item in result if item["track"] == track and "answer" in item]
    else:
        result = [item for item in result if "answer" in item]
    if tema:
        result = [item for item in result if tema in item.get("temas", [])]
    return result[:limite]
