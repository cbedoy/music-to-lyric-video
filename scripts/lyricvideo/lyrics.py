"""Paso `lyrics`: separa la voz, detecta o alinea la letra y guarda los tiempos."""
import hashlib
import json
from pathlib import Path

from .project import Project, UserError
from .text import format_lyrics, parse_lyrics
from .timing import assign


def _key(text: str, model: str, language: str) -> str:
    return hashlib.sha256("\0".join([text, model, language]).encode()).hexdigest()


def _separate(project: Project, engine) -> None:
    key = project.data["audio_hash"]
    if project.is_fresh("separate", key) and project.vocals.exists():
        return
    partial = project.vocals.with_name("vocals.partial.wav")
    try:
        engine.separate(project.song, partial)
        partial.replace(project.vocals)
    finally:
        partial.unlink(missing_ok=True)
    project.mark("separate", key)
    project.save()


def _use_file(project: Project, lyrics_file: Path) -> None:
    path = Path(lyrics_file).expanduser()
    if not path.is_file():
        raise UserError(f"No encontré la letra: {path}")
    text = path.read_text(encoding="utf-8-sig")
    parse_lyrics(text)  # valida antes de reemplazar la que ya había
    current = project.lyrics_txt
    if current.exists() and current.read_text(encoding="utf-8") != text:
        current.replace(project.root / "lyrics.anterior.txt")
    current.write_text(text, encoding="utf-8")
    project.data["lyrics_source"] = "provided"
    project.save()


def run_lyrics(project: Project, engine, lyrics_file: Path | None, language: str | None,
               detect: bool = False) -> dict:
    if lyrics_file:
        _use_file(project, lyrics_file)
    elif detect and project.lyrics_txt.exists():
        project.lyrics_txt.replace(project.root / "lyrics.anterior.txt")
    language = language or project.data.get("language")
    duration = project.data["duration"]

    if project.lyrics_txt.exists():
        text = project.lyrics_txt.read_text(encoding="utf-8")
        lines = parse_lyrics(text)
        fresh = language and project.is_fresh("lyrics", _key(text, engine.model, language))
        if fresh and project.lyrics_json.exists():
            return json.loads(project.lyrics_json.read_text(encoding="utf-8"))
        _separate(project, engine)
        language, timed = engine.align(project.vocals, lines, language)
        source = project.data.get("lyrics_source", "provided")
        doc = assign(lines, timed, language, duration, source)
    else:
        _separate(project, engine)
        language, lines, timed = engine.transcribe(project.vocals, language)
        if not lines:
            raise UserError("No detecté voz cantada: parece instrumental. "
                            "Si sí tiene letra, pásamela; si no, puedo hacer un video sin letra.")
        source = "detected"
        doc = assign(lines, timed, language, duration, source)
        text = format_lyrics(doc)
        project.lyrics_txt.write_text(text, encoding="utf-8")

    project.lyrics_json.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    project.data.update(language=language, lyrics_source=source)
    project.mark("lyrics", _key(text, engine.model, language))
    project.save()
    return doc
