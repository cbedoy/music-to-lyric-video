"""Página local para revisar la letra oyendo la canción y marcar la sincronía."""
import html
import json
from pathlib import Path

import numpy as np

from .check import sample_words
from .loudness import Loudness
from .project import Project

WINDOW = 2.0
BINS = 400
TEMPLATE = Path(__file__).with_name("review.html")


def _sample(word: dict, line: dict, audio: Loudness, n: int) -> dict:
    # El inicio cae en un punto distinto de cada ventana, para no delatar la respuesta.
    offset = 0.5 + (n * 7 % 10) / 10
    start = max(0.0, word["start"] - offset)
    first = int(start * audio.rate)
    part = np.abs(audio.samples[first:first + int(WINDOW * audio.rate)])
    part = np.pad(part, (0, int(WINDOW * audio.rate) - len(part)))
    peaks = [round(float(chunk.max()), 3) for chunk in np.array_split(part, BINS)]
    return {"word": word["id"], "line": line["id"], "from": round(start, 3), "peaks": peaks}


def write_review(project: Project, doc: dict, issues: list[dict]) -> Path:
    audio = Loudness(project.vocals)
    words = {w["id"]: (w, line) for line in doc["lines"] for w in line["words"]}
    data = {
        "song": f"audio/{project.song.name}", "vocals": "audio/vocals.wav", "window": WINDOW,
        "sections": doc["sections"], "lines": doc["lines"], "issues": issues,
        "samples": [_sample(*words[i], audio, n) for n, i in enumerate(sample_words(doc))],
    }
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = TEMPLATE.read_text(encoding="utf-8")
    page = page.replace("{{TITLE}}", html.escape(project.data["title"])).replace("{{DATA}}", payload)
    path = project.root / "review.html"
    path.write_text(page, encoding="utf-8")
    return path
