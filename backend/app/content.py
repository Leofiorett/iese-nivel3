from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CONTENT = ROOT / "content"
TRACKS = ("general", "itm")
TRACK_NAMES = {
    "general": "Inglés General",
    "itm": "Inglés Técnico Militar",
}


@lru_cache(maxsize=None)
def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_program(track: str) -> dict[str, Any]:
    return load_json(CONTENT / "programas" / f"{track}.json")


def load_topics() -> list[dict[str, Any]]:
    return load_json(CONTENT / "temas" / "temas.json")["temas"]


def fuentes() -> dict[str, Any]:
    return load_json(CONTENT / "sources.json")["sources"]


def load_exam(track: str, part: int) -> dict[str, Any]:
    return load_json(CONTENT / "examenes" / track / f"p{part}.json")


def item_key(track: str, part: int, task_number: int, item_number: int) -> str:
    return f"{track}-p{part}-t{task_number}-n{item_number}"


def all_items() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for track in TRACKS:
        for part in range(1, 6):
            exam = load_exam(track, part)
            for task in exam["tareas"]:
                for item in task["items"]:
                    items.append(
                        {
                            "key": item_key(track, part, task["numero"], item["n"]),
                            "track": track,
                            "parte": part,
                            "tarea": task["id"],
                            **item,
                        }
                    )
    return items


def normalize(value: Any) -> str:
    return str(value).strip().lower()


def is_correct(item: dict[str, Any], answer: Any) -> bool:
    expected = {normalize(item.get("answer", ""))}
    expected.update(normalize(a) for a in item.get("alternatives", []))
    return normalize(answer) in expected if answer is not None else False


def grade(exam: dict[str, Any], answers: dict[str, Any]) -> dict[str, Any]:
    detalle: list[dict[str, Any]] = []
    total = correctas = 0
    for task in exam["tareas"]:
        for item in task["items"]:
            if "answer" not in item:
                continue
            key = item_key(exam["track"], exam["parte"], task["numero"], item["n"])
            given = answers.get(key)
            ok = is_correct(item, given)
            total += 1
            correctas += int(ok)
            detalle.append(
                {"key": key, "n": item["n"], "dado": given, "correcto": item["answer"], "ok": ok}
            )
    puntaje = round(correctas * exam["puntaje"] / total, 2) if total else 0.0
    return {
        "puntaje": puntaje,
        "correctas": correctas,
        "total": total,
        "detalle": detalle,
    }


def catalogo() -> dict[str, Any]:
    tracks = [
        {
            "id": track,
            "nombre": TRACK_NAMES[track],
            "equiv": load_program(track).get("equivalencia", ""),
        }
        for track in TRACKS
    ]
    partes = []
    for track in TRACKS:
        for part in range(1, 6):
            exam = load_exam(track, part)
            partes.append(
                {
                    "track": track,
                    "parte": part,
                    "titulo": exam["titulo"],
                    "duracion_min": exam["duracion_min"],
                    "items": sum(
                        1
                        for task in exam["tareas"]
                        for item in task["items"]
                        if "answer" in item
                    ),
                }
            )
    return {
        "tracks": tracks,
        "partes": partes,
        "total_items": sum(p["items"] for p in partes),
        "total_temas": len(load_topics()),
    }
