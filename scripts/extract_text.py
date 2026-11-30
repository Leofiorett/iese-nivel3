#!/usr/bin/env python3
"""Extract searchable text from the downloaded PDFs using pdftotext."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "content" / "raw"
OUT = RAW / "txt"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for pdf in sorted(RAW.glob("*.pdf")):
        text = subprocess.run(
            ["pdftotext", "-layout", str(pdf), "-"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        target = OUT / f"{pdf.stem}.txt"
        target.write_text(text, encoding="utf-8")
        print(f"{target.name}: {len(text)} chars")


if __name__ == "__main__":
    main()
