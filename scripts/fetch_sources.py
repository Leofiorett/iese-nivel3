#!/usr/bin/env python3
"""Download the official IESE level 3 sources and record their checksums."""

from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://ecidiomas.ejercito.mil.ar"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "content" / "raw"

SOURCES = {
    "programa_general": "/files/Programas/Ingles/03-Escuela-Idiomas-Programa-Ingles-Nivel-3.pdf",
    "programa_itm": "/files/Programas/ITM/Escuela-Idiomas-Programa-ITM-Nivel-3.pdf",
    "formato_nivel3": "/files/Directivas/Formato-Nivel-3.pdf",
    "directiva_deadia": "/files/Directivas/1-Directiva-DEADIA.pdf",
    "directiva_idiomas": "/files/Directivas/2-Directiva-IDIOMAS.pdf",
}
for part in range(1, 6):
    SOURCES[f"general_p{part}"] = (
        "/files/Modelos-Examenes/Ingles/Ingles-Nivel-3/"
        f"Escuela-Idiomas-Examen-Ingles-Nivel-3-Parte-{part}.pdf"
    )
    SOURCES[f"itm_p{part}"] = (
        "/files/Modelos-Examenes/Ingles-Tecnico-Militar/ITM-Nivel-3/"
        f"Escuela-Idiomas-Examen-ITM-Nivel-3-Parte-{part}.pdf"
    )
for n in range(1, 4):
    SOURCES[f"audio_general_ej{n}"] = (
        "/files/Modelos-Examenes/Ingles/Ingles-Nivel-3/"
        f"Audio-Ingles-Nivel-3-Ejercicio-{n}.mp3"
    )


def fetch(url: str, destination: Path) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "iese-nivel3-study/1.0"})
    with urllib.request.urlopen(request, timeout=90) as response:
        data = response.read()
    destination.write_bytes(data)
    return {
        "url": url,
        "file": str(destination.relative_to(ROOT)),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    fetched = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "base_url": BASE,
        "note": "Material publico del sitio oficial de la Escuela de Idiomas del Ejercito Argentino.",
        "sources": {},
    }
    for key, path in SOURCES.items():
        filename = path.rsplit("/", 1)[-1]
        destination = RAW / filename
        fetched["sources"][key] = fetch(BASE + path, destination)
        print(f"{key}: {fetched['sources'][key]['bytes']} bytes -> {destination.name}")
    (ROOT / "content" / "sources.json").write_text(
        json.dumps(fetched, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
