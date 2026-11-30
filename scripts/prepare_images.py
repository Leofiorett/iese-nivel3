#!/usr/bin/env python3
"""Select the visual stimuli embedded in the official PDFs and link them to tasks."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "content" / "images"
EXAMS = ROOT / "content" / "examenes"


def copy_image(source: str, target: str) -> None:
    src = IMAGES / source
    dst = IMAGES / target
    if src.suffix == ".ppm":
        Image.open(src).convert("RGB").save(dst, quality=92)
    else:
        dst.write_bytes(src.read_bytes())


def patch(path: Path, task_id: str, **fields: object) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    for task in data["tareas"]:
        if task["id"] == task_id:
            task.update(fields)
            break
    else:
        raise SystemExit(f"task not found: {task_id}")
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    selection = {
        "gen-p2-002.jpg": "general-p2-senal-6.jpg",
        "gen-p2-003.jpg": "general-p2-senal-7.jpg",
        "gen-p2-004.jpg": "general-p2-senal-8.jpg",
        "gen-p2-007.jpg": "general-p2-senal-9.jpg",
        "gen-p2-008.jpg": "general-p2-senal-10.jpg",
        "gen-p5-004.jpg": "general-p5-foto-a.jpg",
        "gen-p5-007.jpg": "general-p5-foto-b.jpg",
        "itm-p2-021.ppm": "itm-p2-defender25.jpg",
        "itm-p2-022.jpg": "itm-p2-defender25-detalle.jpg",
        "itm-p5-004.jpg": "itm-p5-foto.jpg",
    }
    for source, target in selection.items():
        copy_image(source, target)

    base = "content/images/"
    patch(
        EXAMS / "general" / "p2.json",
        "general-p2-ej2",
        imagenes={
            "6": base + "general-p2-senal-6.jpg",
            "7": base + "general-p2-senal-7.jpg",
            "8": base + "general-p2-senal-8.jpg",
            "9": base + "general-p2-senal-9.jpg",
            "10": base + "general-p2-senal-10.jpg",
        },
    )
    patch(
        EXAMS / "general" / "p5.json",
        "general-p5-t2",
        imagen={
            "A": base + "general-p5-foto-a.jpg",
            "B": base + "general-p5-foto-b.jpg",
        },
    )
    patch(
        EXAMS / "itm" / "p2.json",
        "itm-p2-ej3",
        imagen=base + "itm-p2-defender25.jpg",
        imagen_adicional=base + "itm-p2-defender25-detalle.jpg",
    )
    patch(
        EXAMS / "itm" / "p5.json",
        "itm-p5-t3",
        imagen=base + "itm-p5-foto.jpg",
    )
    print(f"OK: {len(selection)} imagenes seleccionadas y vinculadas.")


if __name__ == "__main__":
    main()
