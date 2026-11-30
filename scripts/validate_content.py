#!/usr/bin/env python3
"""Validate the curated IESE content against the official exam inventory."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"

EXPECTED_ITEMS = {
    ("general", 1): 20,
    ("general", 2): 15,
    ("general", 3): 20,
    ("itm", 1): 20,
    ("itm", 2): 20,
    ("itm", 3): 30,
}
EXPECTED_MINUTES = {
    ("general", 1): 20, ("general", 2): 35, ("general", 3): 30,
    ("general", 4): 45, ("general", 5): 15,
    ("itm", 1): 25, ("itm", 2): 35, ("itm", 3): 35,
    ("itm", 4): 90, ("itm", 5): 20,
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []
    topics_path = CONTENT / "temas" / "temas.json"
    if not topics_path.exists():
        print("ERROR: falta content/temas/temas.json")
        return 1
    topics = load_json(topics_path)
    topic_ids = {t["id"] for t in topics["temas"]}

    for track in ("general", "itm"):
        program = CONTENT / "programas" / f"{track}.json"
        if not program.exists():
            errors.append(f"falta {program}")
        else:
            data = load_json(program)
            for key in ("track", "titulo", "equivalencia", "carga_horaria", "objetivo_general", "gramatica", "vocabulario", "evaluacion"):
                if key not in data:
                    errors.append(f"{program.name}: falta clave {key}")

    total_items = 0
    for track in ("general", "itm"):
        for part in range(1, 6):
            path = CONTENT / "examenes" / track / f"p{part}.json"
            if not path.exists():
                errors.append(f"falta {path}")
                continue
            data = load_json(path)
            if data.get("track") != track or data.get("parte") != part:
                errors.append(f"{path}: track/parte inconsistentes")
            if data.get("duracion_min") != EXPECTED_MINUTES[(track, part)]:
                errors.append(
                    f"{path}: duracion {data.get('duracion_min')} != {EXPECTED_MINUTES[(track, part)]}"
                )
            items = [it for task in data.get("tareas", []) for it in task.get("items", [])]
            objective = [it for it in items if "answer" in it]
            if (track, part) in EXPECTED_ITEMS:
                if len(objective) != EXPECTED_ITEMS[(track, part)]:
                    errors.append(
                        f"{path}: {len(objective)} items objetivos, esperados {EXPECTED_ITEMS[(track, part)]}"
                    )
                total_items += len(objective)
                for it in objective:
                    if it.get("answer") in (None, "", []):
                        errors.append(f"{path}: item {it.get('n')} sin answer")
                    for tid in it.get("temas", []):
                        if tid not in topic_ids:
                            errors.append(f"{path}: item {it.get('n')} tema desconocido {tid}")
            else:
                if not items:
                    errors.append(f"{path}: sin tareas productivas")
                for it in items:
                    if not it.get("prompt"):
                        errors.append(f"{path}: tarea sin prompt")
                    if not it.get("rubrica"):
                        errors.append(f"{path}: tarea sin rubrica orientativa")

    for n in range(1, 4):
        for voz in ("femenina", "masculina"):
            audio = CONTENT / "audio" / f"general-ej{n}-voz-{voz}.mp3"
            if not audio.exists() or audio.stat().st_size < 100_000:
                errors.append(f"falta audio {audio}")

    if total_items != 125:
        errors.append(f"total de items objetivos {total_items} != 125")

    if errors:
        print(f"VALIDACION FALLIDA ({len(errors)} errores):")
        for error in errors[:60]:
            print(f" - {error}")
        return 1
    print(f"OK: {total_items} items objetivos, 10 examenes, 2 programas, {len(topic_ids)} temas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
