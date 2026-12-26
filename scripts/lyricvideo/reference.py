"""Letra publicada en internet (LRCLIB): corrige lo mal oído y trae el tiempo de cada frase."""
import json
import re
import subprocess
from collections.abc import Callable
from difflib import SequenceMatcher
from statistics import median

from .text import normalize
from .timing import Timed

API = "https://lrclib.net/api/search"
MIN_SIMILARITY = 0.6        # menos que esto es otra canción
PHRASE_OFF = 0.9            # una frase más lejos que esto de la publicada está mal puesta
MIN_HEARD = 0.25
WELL_HEARD = 0.5            # con esta confianza en todas sus palabras, una frase no se mueve
MAX_SPREAD = 1.0            # más que esto, las frases son de otra versión
STAMP = re.compile(r"\[(\d+):(\d+(?:\.\d+)?)\]")
LABELS = r"official|oficial|visuali[sz]er|lyrics?|letra|audio|video|hd|4k|remaster(?:ed|izado)?"


def guess_song(title: str) -> tuple[str, str]:
    title = re.sub(rf"\s*[(\[][^)\]]*\b(?:{LABELS})\b[^)\]]*[)\]]", "", title, flags=re.IGNORECASE)
    artist, dash, track = re.sub(r"\s+", " ", title).strip().partition(" - ")
    if not dash:
        artist, dash, track = title.strip().partition(" – ")
    return (artist.strip(), track.strip()) if dash else ("", artist.strip())


def _fetch(params: dict) -> list[dict]:
    fields = [part for k, v in params.items() for part in ("--data-urlencode", f"{k}={v}")]
    result = subprocess.run(["curl", "-sSf", "-m", "20", "-A", "music-to-lyric-video", "-G", API, *fields],
                            capture_output=True, text=True)
    if result.returncode != 0:
        raise OSError(result.stderr.strip() or "LRCLIB no respondió")
    return json.loads(result.stdout)


def search(artist: str, track: str, fetch: Callable[[dict], list[dict]] = _fetch) -> list[dict]:
    """Solo salen de la computadora el artista y el título."""
    found: dict = {}
    if artist:
        for item in fetch({"artist_name": artist, "track_name": track}):
            found[item["id"]] = item
    if not found:
        for item in fetch({"q": f"{artist} {track}".strip()}):
            found[item["id"]] = item
    return list(found.values())


def parse_lrc(text: str, duration: float) -> list[dict]:
    rows = []
    for row in text.splitlines():
        stamps = STAMP.findall(row)
        words = STAMP.sub("", row).strip()
        rows += [(int(m) * 60 + float(s), words) for m, s in stamps]
    rows.sort(key=lambda r: r[0])
    ends = [start for start, _ in rows[1:]] + [duration]
    return [{"start": start, "end": max(start, end), "text": words}
            for (start, words), end in zip(rows, ends) if normalize(words)]


def _tokens(lines: list[dict]) -> tuple[list[str], list[str], dict[int, int]]:
    shown, plain, first = [], [], {}
    for n, line in enumerate(lines):
        first[len(plain)] = n
        for word in line["text"].split():
            if normalize(word):
                shown.append(word)
                plain.append(normalize(word))
    return shown, plain, first


def _match(lines: list[dict], heard: list[Timed]) -> SequenceMatcher:
    return SequenceMatcher(None, [normalize(w.text) for w in heard], _tokens(lines)[1], autojunk=False)


def fit(lines: list[dict], heard: list[Timed]) -> tuple[float, float]:
    """Cuánto hay que mover las frases para que caigan en esta grabación, y qué tanto varían."""
    first = _tokens(lines)[2]
    deltas = [heard[a + i].start - lines[first[b + i]]["start"]
              for a, b, size in _match(lines, heard).get_matching_blocks() for i in range(size) if b + i in first]
    if not deltas:
        return 0.0, float("inf")
    offset = median(deltas)
    return offset, median(abs(d - offset) for d in deltas)


def choose(candidates: list[dict], heard: list[Timed], duration: float) -> dict | None:
    best = None
    for item in candidates:
        synced = parse_lrc(item.get("syncedLyrics") or "", item.get("duration") or duration)
        lines = synced or [{"text": row.strip()} for row in (item.get("plainLyrics") or "").splitlines() if normalize(row)]
        if not lines:
            continue
        similarity = _match(lines, heard).ratio()
        if similarity < MIN_SIMILARITY:
            continue
        offset, spread = fit(lines, heard) if synced else (0.0, float("inf"))
        score = similarity - .1 * min(spread, 2)
        if best is None or score > best[0]:
            timed = spread <= MAX_SPREAD
            if timed:
                lines = [{"text": l["text"], "start": round(l["start"] + offset, 2),
                          "end": round(min(duration, l["end"] + offset), 2)} for l in lines]
            else:
                lines = [{"text": l["text"]} for l in lines]
            best = score, {"source": "lrclib.net", "id": item["id"], "artist": item.get("artistName"),
                           "track": item.get("trackName"), "similarity": round(similarity, 3), "timed": timed,
                           "offset": round(offset, 2) if timed else None, "lines": lines}
    return best[1] if best else None


def differences(heard: list[Timed], lines: list[dict]) -> list[dict]:
    shown = _tokens(lines)[0]
    return [{"at": heard[min(a, len(heard) - 1)].start, "heard": " ".join(w.text for w in heard[a:b]),
             "reference": " ".join(shown[c:d])}
            for kind, a, b, c, d in _match(lines, heard).get_opcodes() if kind != "equal"]


def _shift(deltas: list[float], n: int) -> float:
    """Cuánto va corrida esta parte de la canción (coro extra, versión en vivo), según las frases vecinas."""
    near = deltas[max(0, n - 2):n] + deltas[n + 1:n + 3]
    if len(near) < 2:            # con una sola vecina no se sabe cuál de las dos está mal
        return 0.0
    closest = min(near, key=lambda d: abs(d - deltas[n]))
    return closest if abs(closest - deltas[n]) <= PHRASE_OFF else median(near)


def pairs(doc: dict, reference: dict | None) -> list[tuple[dict, dict]]:
    """Cada línea nuestra con su frase publicada, ya corrida a este tramo de la grabación."""
    if not reference or not reference["timed"]:
        return []
    ours, theirs = doc["lines"], reference["lines"]
    blocks = SequenceMatcher(None, [normalize(l["text"]) for l in ours], [normalize(l["text"]) for l in theirs],
                             autojunk=False).get_matching_blocks()
    found = [(ours[a + i], theirs[b + i]) for a, b, size in blocks for i in range(size)]
    deltas = [line["start"] - phrase["start"] for line, phrase in found]
    result = []
    for n, (line, phrase) in enumerate(found):
        move = _shift(deltas, n)
        move = move if abs(move) > PHRASE_OFF else 0.0
        result.append((line, {**phrase, "start": phrase["start"] + move, "end": phrase["end"] + move}))
    return result


def retime(doc: dict, reference: dict, align: Callable[[str, float, float], list[Timed]],
           onset: Callable[[float, float], float | None] | None = None) -> dict:
    """Vuelve a alinear, dentro de su momento publicado, cada frase que quedó lejos de él."""
    lines = doc["lines"]
    for line, phrase in pairs(doc, reference):
        if abs(line["start"] - phrase["start"]) <= PHRASE_OFF or min(w["confidence"] for w in line["words"]) >= WELL_HEARD:
            continue
        n = lines.index(line)
        heard = align(line["text"], max(0, phrase["start"] - .6), min(doc["duration"], phrase["end"] + .3))
        before = lines[n - 1]["end"] if n else 0
        after = lines[n + 1]["start"] if n + 1 < len(lines) else doc["duration"]
        fits = not (
            [normalize(w.text) for w in heard] != [normalize(w["text"]) for w in line["words"]]
                or sum(w.confidence for w in heard) / len(heard) < MIN_HEARD
                or heard[0].start < before - .1 or heard[-1].end > after + .1)
        if not fits:
            # No se reconoce, pero si ahí hay voz es mejor lugar que el que tenía. Confianza 0: sigue marcada.
            start = onset(max(before, phrase["start"] - .6), min(after, phrase["end"])) if onset else None
            end = min(after, phrase["end"])
            if start is None or end - start < .2 * len(line["words"]):
                continue
            sizes = [len(normalize(w["text"])) + 1 for w in line["words"]]
            step, heard = (end - start) / sum(sizes), []
            for word, size in zip(line["words"], sizes):
                heard.append(Timed(word["text"], start, start + size * step, 0.0))
                start += size * step
        for word, w in zip(line["words"], heard):
            word.update(start=round(w.start, 3), end=round(w.end, 3), confidence=round(w.confidence, 3))
        line.update(start=line["words"][0]["start"], end=line["words"][-1]["end"])
    for section in doc["sections"]:
        mine = [l for l in lines if l["section"] == section["id"]]
        if mine:
            section.update(start=mine[0]["start"], end=mine[-1]["end"])
    return doc
