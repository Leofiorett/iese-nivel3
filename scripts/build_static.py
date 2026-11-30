from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app import content  # noqa: E402

DATA = ROOT / "frontend" / "public" / "data"
MEDIA = ROOT / "frontend" / "public" / "media"


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    if DATA.exists():
        shutil.rmtree(DATA)
    if MEDIA.exists():
        shutil.rmtree(MEDIA)
    DATA.mkdir(parents=True)
    MEDIA.mkdir(parents=True)

    write_json(DATA / "catalogo.json", content.catalogo())
    write_json(DATA / "fuentes.json", content.fuentes())
    write_json(DATA / "temas.json", content.load_topics())
    write_json(DATA / "items.json", content.all_items())
    for track in content.TRACKS:
        write_json(DATA / "programas" / f"{track}.json", content.load_program(track))
        for part in range(1, 6):
            write_json(DATA / "examenes" / track / f"p{part}.json", content.load_exam(track, part))

    for source in content.fuentes().values():
        origin = ROOT / source["file"]
        if origin.exists():
            target = MEDIA / Path(source["file"]).relative_to("content")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origin, target)

    for origin in sorted((ROOT / "content" / "images").glob("*")):
        if origin.is_file():
            target = MEDIA / "images" / origin.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origin, target)

    for origin in sorted((ROOT / "content" / "audio").glob("*")):
        if origin.is_file() and origin.suffix in {".mp3", ".txt"}:
            target = MEDIA / "audio" / origin.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origin, target)

    print(f"Estático listo: {len(content.all_items())} ítems, {len(content.load_topics())} temas")


if __name__ == "__main__":
    main()
