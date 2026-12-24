"""Busca tiempos dudosos y mide la sincronía contra marcas hechas a oído."""
import csv
from collections.abc import Callable
from pathlib import Path
from statistics import median

from .coverage import voiced_gaps
from .loudness import SILENCE_DB
from .project import UserError

MIN_CONFIDENCE = 0.4
MIN_WORD = 0.04
MAX_WORD = 6.0
TARGET = 0.150


def find_issues(doc: dict, vocal_db: Callable[[float, float], float]) -> list[dict]:
    issues = []
    previous = 0.0
    for line in doc["lines"]:
        doubtful = set()

        def add(word, code, message):
            doubtful.add(word["id"])
            issues.append({"line": line["id"], "word": word["id"], "code": code,
                           "message": f"«{word['text']}»: {message}"})

        for word in line["words"]:
            length = word["end"] - word["start"]
            if word["confidence"] < MIN_CONFIDENCE:
                add(word, "low_confidence", "no se reconoce bien en el audio")
            if length < MIN_WORD:
                add(word, "too_short", "dura casi nada; quizá no se canta aquí")
            elif length > MAX_WORD:
                add(word, "too_long", f"dura {length:.1f} s; quizá el tiempo está mal")
            if word["start"] < previous - 0.01:
                add(word, "out_of_order", "empieza antes que la palabra anterior")
            if length >= MIN_WORD and vocal_db(word["start"], word["end"]) < SILENCE_DB:
                add(word, "silent", "cae donde no hay voz")
            previous = max(previous, word["start"])
        if len(line["words"]) > 1 and len(doubtful) * 2 >= len(line["words"]) or \
                all(w["confidence"] == 0 for w in line["words"]):
            issues.append({"line": line["id"], "word": None, "code": "unmatched_line",
                           "message": "La línea no coincide con lo que se oye"})
    words = [(w["start"], w["end"]) for line in doc["lines"] for w in line["words"]]
    for start, end in voiced_gaps(words, vocal_db, doc["duration"]):
        issues.append({"line": None, "word": None, "code": "missing_lyrics", "start": start, "end": end,
                       "message": "Se oye voz, pero no hay letra"})
    return issues


def sample_words(doc: dict, n: int = 30) -> list[str]:
    ids = [w["id"] for line in doc["lines"] for w in line["words"] if not w["backing"]]
    if len(ids) <= n:
        return ids
    return [ids[int((i + 0.5) * len(ids) / n)] for i in range(n)]


def load_marks(path: Path) -> dict[str, float]:
    try:
        with open(Path(path).expanduser(), newline="", encoding="utf-8-sig") as f:
            marks = {row["word_id"]: float(row["seconds"]) for row in csv.DictReader(f)}
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise UserError(f"No pude leer las marcas de {path}. Descárgalas otra vez desde review.html.") from error
    if not marks:
        raise UserError("El archivo de marcas está vacío. Marca las palabras en review.html y descárgalo.")
    return marks


def measure(doc: dict, marks: dict[str, float]) -> dict:
    words = {w["id"]: w for line in doc["lines"] for w in line["words"]}
    if not marks.keys() <= words.keys():
        raise UserError("Las marcas son de otra versión de la letra. Vuelve a marcar en el review.html actual.")
    errors = [{"word": i, "text": words[i]["text"], "error_ms": round((words[i]["start"] - t) * 1000)}
              for i, t in marks.items()]
    sizes = [abs(words[i]["start"] - t) for i, t in marks.items()]
    return {
        "count": len(marks),
        "within_150ms": sum(s < TARGET for s in sizes) / len(sizes),
        "median_ms": median(sizes) * 1000,
        "worst": sorted(errors, key=lambda e: -abs(e["error_ms"]))[:10],
    }
