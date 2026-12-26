"""Tiempos corregidos a mano. Se guardan en project.json y se vuelven a poner cada vez que se alinea la letra."""
import json

from .project import Project, UserError


def apply_moves(doc: dict, moves: dict) -> None:
    for line in doc["lines"]:
        move = moves.get(line["id"])
        if not move or move["text"] != line["text"]:        # la frase cambió: esa corrección ya no aplica
            continue
        old, length = line["start"], max(line["end"] - line["start"], .01)
        rate = (move["end"] - move["start"]) / length if move["end"] else 1
        for word in line["words"]:
            word["start"], word["end"] = (round(move["start"] + (word[k] - old) * rate, 3) for k in ("start", "end"))
        line["start"], line["end"] = line["words"][0]["start"], line["words"][-1]["end"]
    for section in doc["sections"]:
        mine = [line for line in doc["lines"] if line["section"] == section["id"]]
        if mine:
            section["start"], section["end"] = min(x["start"] for x in mine), max(x["end"] for x in mine)


def move_line(project: Project, line_id: str, start: float, end: float | None) -> dict:
    if not project.lyrics_json.exists():
        raise UserError(f"Falta la letra con tiempos. Corre primero: music-to-lyric-video lyrics {project.root}")
    doc = json.loads(project.lyrics_json.read_text(encoding="utf-8"))
    line = next((x for x in doc["lines"] if x["id"] == line_id), None)
    if not line:
        raise UserError(f"No existe la frase {line_id}. Los ids están en lyrics.json, de l001 a {doc['lines'][-1]['id']}")
    last = end if end is not None else start + line["end"] - line["start"]
    if not 0 <= start < last <= doc["duration"]:
        raise UserError(f"Ese tiempo no cabe: la canción va de 0 a {doc['duration']:.1f} s y el final va después del inicio")
    move = {"text": line["text"], "start": start, "end": end}
    apply_moves(doc, {line_id: move})
    project.data.setdefault("moves", {})[line_id] = {**move, "end": last}
    project.lyrics_json.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    project.save()
    return line
