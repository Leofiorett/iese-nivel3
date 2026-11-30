#!/usr/bin/env python3
"""Generate clear neural female/male listening audios with edge-tts."""

from __future__ import annotations

import asyncio
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "content" / "audio"
EXAMS = ROOT / "content" / "examenes" / "general" / "p1.json"
FEMALE = "en-US-AvaNeural"
MALE = "en-US-AndrewNeural"
RATE = "-8%"
NOTA = "Voces neuronales en inglés, Grabación didáctica basada en el modelo oficial."

EJ1_A = (
    "Listen to these advertisements. One. Protect your teeth and fight tooth decay with new Polydent. "
    "New formula Polydent contains fluoride and other active ingredients to protect your teeth, keep them "
    "white and freshen your breath. Polydent, buy a tube today. Only two dollars ninety-nine for the new "
    "economy size. It's not only cheaper, it's better. Polydent."
)
EJ1_B = (
    "Two. Is your hair dull and lifeless? Too oily or too dry? Do you have to wash it twice as often? "
    "You haven't tried Goldilocks. The new hair care line from Banks and Cook. Goldilocks shampoos are "
    "scientifically designed to treat problem hair. They're more effective than other shampoos. More "
    "economical too. Look for the distinctive gold bottle in your store now. Only five dollars. Save fifty "
    "cents. Give your hair a treat. Goldilocks."
)
EJ1_C = (
    "Three. My oh my. Do you have the washing day blues? Are your whites never white, white? Say goodbye "
    "to the blues with White Hoe. The washing powder that makes whites bright and says bye-bye to the blues. "
    "Bye-bye blues. Choose White Hoe right now. It's kinder to your clothes than other washing powders. "
    "Nine dollars ninety-nine for a king size pack. White Hoe. My oh my."
)
EJ2 = (
    "Listen to these people talking about how they met their partners. Hey, I met my girlfriend, um, it was "
    "at the theatre actually. It was Sunset Boulevard, and she was standing in the queue when I saw her first. "
    "And she was on her own, so was I. And, by chance, we ended up sitting next to each other in the theatre. "
    "She didn't have a programme, so I lent her mine. And I think I said something like, um, are you enjoying "
    "it? And she said, well, no, as a matter of fact. So I said, well, come on, let's go and have an ice cream. "
    "And we did, and we've been going out together for three years now."
)
INTRO3 = "Listen to the telephone messages and fill in the table."
MENSAJES = [
    "One. Hello, Kevin. This is Janet. I got your message about the party. I'm afraid I can't come. I've "
    "already agreed to babysit for my sister on Saturday. I hope you have a lovely time. Happy birthday for "
    "Saturday. Bye now.",
    "Two. Kevin, James here. Yes, I'd love to come. I may be a little late. I have to pick up Amanda from the "
    "gym. See you on Saturday. Bye.",
    "Three. Hello, Kevin. Carol speaking. Thanks for your invitation. I'd love to come to the party, but "
    "unfortunately I'm working at the hospital on Saturday night. What a shame. I hope the party goes well. "
    "Thanks once again. I'll speak to you soon. Bye.",
    "Four. Tom here, Kevin. Got your message about the party. Thanks. I'm going to France that weekend. "
    "There's a sales conference in Paris and I can't really miss it, unfortunately. I'll give you a call on "
    "Saturday night though. All the best. Bye.",
    "Five. Hello, Kevin. This is Susan. Why are you never at home when I call? Thanks for your invitation. "
    "How old are you going to be? Yes, I'd love to come. I've got to take Jeremy to the airport on Saturday "
    "night, but I'll be back about ten. See you then. Bye. Bye.",
    "Six. Kevin, this is Brian. I'm not sure if I can come to your party or not. I've got an assignment to do "
    "and I haven't finished it yet. Can I call you back on Saturday morning? Bye.",
]


def segments(n: int, voz: str) -> list[tuple[str, str]]:
    if voz == "femenina":
        if n == 1:
            return [(EJ1_A, FEMALE), (EJ1_B, MALE), (EJ1_C, FEMALE)]
        if n == 2:
            return [(EJ2, MALE)]
        return [(INTRO3, FEMALE)] + [
            (texto, FEMALE if i % 2 == 0 else MALE) for i, texto in enumerate(MENSAJES)
        ]
    if n == 1:
        return [(EJ1_A, MALE), (EJ1_B, FEMALE), (EJ1_C, MALE)]
    if n == 2:
        return [(EJ2, MALE)]
    return [(INTRO3, MALE)] + [
        (texto, MALE if i % 2 == 0 else FEMALE) for i, texto in enumerate(MENSAJES)
    ]


async def synthesize(
    items: list[tuple[str, str]],
    directory: Path,
    cache: dict[tuple[str, str], Path],
) -> list[Path]:
    paths: list[Path] = []
    for texto, voz in items:
        key = (texto, voz)
        if key not in cache:
            digest = hashlib.sha1(f"{voz}|{texto}".encode("utf-8")).hexdigest()[:12]
            path = directory / f"{digest}.mp3"
            for intento in range(6):
                try:
                    await edge_tts.Communicate(texto, voz, rate=RATE).save(str(path))
                    break
                except Exception:
                    if intento == 5:
                        raise
                    await asyncio.sleep(2 ** intento)
            cache[key] = path
            await asyncio.sleep(1)
        paths.append(cache[key])
    return paths


def concat(paths: list[Path], destino: Path) -> None:
    silence = destino.parent / "silence-tmp.mp3"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
         "-t", "1.2", "-q:a", "9", str(silence)],
        check=True,
    )
    listfile = destino.parent / "concat-tmp.txt"
    entries: list[Path] = []
    for _ in range(2):
        entries.extend(paths)
        entries.append(silence)
    listfile.write_text(
        "".join(f"file '{path}'\n" for path in entries),
        encoding="utf-8",
    )
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listfile),
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "24000", "-ac", "1", "-b:a", "96k",
         str(destino)],
        check=True,
    )
    silence.unlink(missing_ok=True)
    listfile.unlink(missing_ok=True)


def update_exam() -> None:
    data = json.loads(EXAMS.read_text(encoding="utf-8"))
    for task in data["tareas"]:
        audio = task.get("audio", "")
        if "general-ej" in audio:
            numero = int(audio.split("general-ej")[1][0])
            task["audio"] = f"content/audio/general-ej{numero}-voz-femenina.mp3"
            task["transcripcion_nota"] = NOTA
    EXAMS.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    AUDIO.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        cache: dict[tuple[str, str], Path] = {}
        for n in range(1, 4):
            for voz in ("femenina", "masculina"):
                destino = AUDIO / f"general-ej{n}-voz-{voz}.mp3"
                paths = asyncio.run(synthesize(segments(n, voz), directory, cache))
                concat(paths, destino)
                print(f"{destino.name}: {destino.stat().st_size} bytes")
    update_exam()


if __name__ == "__main__":
    main()
