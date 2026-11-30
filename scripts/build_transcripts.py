#!/usr/bin/env python3
"""Transcribe the official listening audio with faster-whisper and link transcripts."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "content" / "audio"
EXAMS = ROOT / "content" / "examenes"
CORRECCIONES = {
    "polydant": "Polydent",
    "new hair Caroline from Banks and Cook": "new hair care line from Banks & Cook",
}
NOTA = "Transcripción automática revisada; verificar con el audio oficial."


def main() -> None:
    import av
    from faster_whisper import WhisperModel

    original_open = av.open

    def open_compat(*args, **kwargs):
        kwargs.pop("metadata_errors", None)
        return original_open(*args, **kwargs)

    av.open = open_compat

    model = WhisperModel("base.en", device="cpu", compute_type="int8")
    for n in range(1, 4):
        audio = AUDIO / f"general-ej{n}.mp3"
        segments, _info = model.transcribe(str(audio), beam_size=5, language="en")
        texto = " ".join(segment.text.strip() for segment in segments)
        for incorrecto, correcto in CORRECCIONES.items():
            texto = texto.replace(incorrecto, correcto)
        (AUDIO / f"general-ej{n}.txt").write_text(texto + "\n", encoding="utf-8")

        path = EXAMS / "general" / f"p1.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for task in data["tareas"]:
            if task.get("audio") == f"content/audio/general-ej{n}.mp3":
                task["transcripcion"] = texto
                task["transcripcion_nota"] = NOTA
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"ej{n}: {len(texto)} caracteres transcritos")


if __name__ == "__main__":
    main()
