"""Une la letra que se muestra con los tiempos que entrega el alineador."""
from dataclasses import dataclass
from difflib import SequenceMatcher

from .text import Line, normalize

SECTION_GAP = 4.0


@dataclass
class Timed:
    text: str
    start: float
    end: float
    confidence: float


def _characters(timed: list[Timed]) -> tuple[str, list[tuple[float, float, float]]]:
    """Reparte el tiempo de cada pieza entre sus letras."""
    text, spans = "", []
    for piece in timed:
        chars = normalize(piece.text)
        step = (piece.end - piece.start) / len(chars) if chars else 0
        for i in range(len(chars)):
            end = piece.end if i == len(chars) - 1 else piece.start + step * (i + 1)
            spans.append((piece.start + step * i, end, piece.confidence))
        text += chars
    return text, spans


def assign(lines: list[Line], timed: list[Timed], language: str, duration: float, source: str) -> dict:
    heard, spans = _characters(timed)
    shown = "".join(normalize(word) for line in lines for word, _ in line.words)
    # Comparar letras y no palabras: cada quien separa las palabras a su manera.
    matched: dict[int, int] = {}
    if shown == heard:
        matched = {i: i for i in range(len(shown))}
    else:
        for a, b, size in SequenceMatcher(None, shown, heard, autojunk=False).get_matching_blocks():
            matched.update((a + i, b + i) for i in range(size))

    cursor, last_end = 0, 0.0
    out_lines = []
    for n, line in enumerate(lines, 1):
        words = []
        for m, (word, backing) in enumerate(line.words, 1):
            size = len(normalize(word))
            found = [spans[matched[i]] for i in range(cursor, cursor + size) if i in matched]
            cursor += size
            # Una coincidencia suelta de pocas letras no prueba que la palabra se cantó.
            if found and len(found) * 2 >= size:
                start, end, confidence = found[0][0], found[-1][1], min(f[2] for f in found)
                last_end = end
            else:
                start, end, confidence = last_end, last_end, 0
            words.append({
                "id": f"l{n:03d}w{m:02d}", "text": word, "start": round(start, 3),
                "end": round(end, 3), "confidence": round(confidence, 3), "backing": backing,
            })
        out_lines.append({
            "id": f"l{n:03d}", "section": None, "text": line.text,
            "start": words[0]["start"], "end": words[-1]["end"], "words": words,
        })

    sections = _sections(lines, out_lines)
    return {"version": 1, "language": language, "duration": duration, "source": source,
            "sections": sections, "lines": out_lines}


def _sections(lines: list[Line], out_lines: list[dict]) -> list[dict]:
    sections: list[dict] = []
    unnamed, previous = 0, object()
    for line, out in zip(lines, out_lines):
        gap = sections and line.section is None and out["start"] - sections[-1]["end"] > SECTION_GAP
        if line.section != previous or gap:
            if line.section is None:
                unnamed += 1
            sections.append({"id": f"s{len(sections) + 1:02d}", "label": line.section or f"Parte {unnamed}",
                             "start": out["start"], "end": out["end"]})
            previous = line.section
        sections[-1]["end"] = out["end"]
        out["section"] = sections[-1]["id"]
    return sections


def realign(lines: list[Line], heard: list[Timed], duration: float, align_clip) -> list[Timed]:
    """Conserva los tiempos de lo que se oyó igual y alinea el resto entre sus vecinos.

    Alinear la canción entera de una vez puede atorarse y arrastrar todo lo que sigue.
    """
    rough = assign(lines, heard, "", duration, "")["lines"]
    good = [all(w["confidence"] > 0 for w in line["words"]) for line in rough]
    timed: list[Timed] = []
    n = 0
    while n < len(lines):
        if good[n]:
            timed.extend(Timed(w["text"], w["start"], w["end"], w["confidence"]) for w in rough[n]["words"])
            n += 1
            continue
        last = n
        while last < len(lines) and not good[last]:
            last += 1
        start = rough[n - 1]["end"] if n else 0
        end = rough[last]["start"] if last < len(lines) else duration
        if end - start >= 0.3:
            timed.extend(align_clip(lines[n:last], start, end))
        n = last
    return timed
