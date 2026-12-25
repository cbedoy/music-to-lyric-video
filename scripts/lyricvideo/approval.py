"""La letra se aprueba antes de hacer el video; cualquier cambio pide aprobarla otra vez."""
import hashlib
import json

from .project import Project, UserError


def _fingerprint(project: Project) -> str:
    doc = json.loads(project.lyrics_json.read_text(encoding="utf-8"))
    text = "\n".join(" ".join(w["text"] for w in line["words"]) for line in doc["lines"])
    return hashlib.sha256(text.encode()).hexdigest()


def approve(project: Project) -> None:
    if not project.lyrics_json.exists():
        raise UserError(f"Falta la letra con tiempos. Corre primero: lyric-video lyrics {project.root}")
    project.mark("approved", _fingerprint(project))
    project.save()


def require_approved(project: Project) -> None:
    if project.lyrics_json.exists() and not project.is_fresh("approved", _fingerprint(project)):
        raise UserError("La letra no está aprobada (o cambió desde entonces). Revísala con `lyric-video check` "
                        f"y, cuando la persona la dé por buena, corre: lyric-video approve {project.root}")
