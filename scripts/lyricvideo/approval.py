"""La letra se aprueba antes de hacer el video; cualquier cambio pide aprobarla otra vez."""
import hashlib
import json

from .lyrics import text_hash
from .project import Project, UserError


def _same_text(project: Project) -> None:
    timed = project.data["steps"].get("lyrics_text")
    if timed and project.lyrics_txt.exists() and text_hash(project.lyrics_txt.read_text(encoding="utf-8")) != timed:
        raise UserError(f"lyrics.txt cambió y sus tiempos no. Corre primero: music-to-lyric-video lyrics {project.root}")


def _fingerprint(project: Project) -> str:
    doc = json.loads(project.lyrics_json.read_text(encoding="utf-8"))
    text = "\n".join(" ".join(w["text"] for w in line["words"]) for line in doc["lines"])
    return hashlib.sha256(text.encode()).hexdigest()


def approve(project: Project) -> None:
    if not project.lyrics_json.exists():
        raise UserError(f"Falta la letra con tiempos. Corre primero: music-to-lyric-video lyrics {project.root}")
    _same_text(project)
    project.mark("approved", _fingerprint(project))
    project.save()


def require_approved(project: Project) -> None:
    _same_text(project)
    if project.lyrics_json.exists() and not project.is_fresh("approved", _fingerprint(project)):
        raise UserError("La letra no está aprobada (o cambió desde entonces). Revísala con `music-to-lyric-video check` "
                        f"y, cuando la persona la dé por buena, corre: music-to-lyric-video approve {project.root}")
