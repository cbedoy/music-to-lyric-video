"""Firma visible en el video y datos del autor dentro del MP4. Se editan en signature.json."""
import json
import re
import subprocess
from html import escape
from pathlib import Path

from .project import Project, UserError
from .reference import guess_song

SKILL = Path(__file__).resolve().parents[2]
OWN = Path.home() / ".config/music-to-lyric-video/signature.json"      # la firma de cada persona; sobrevive a las actualizaciones
COMMAND = SKILL / "scripts/music-to-lyric-video"
HOST = '<div id="signature"'
AUTHOR = "Carlos Cervantes Bedoy"             # autor de la skill
CREDIT = "Skill made by Bedoy 🌶️ 🇲🇽"                  # junto a la firma de cualquier otra persona
MADE_WITH = f"Made with music-to-lyric-video, a Claude Code skill by {AUTHOR}: https://music-to-lyric-video.vercel.app"
CARD = 7.0                  # la firma grande ocupa el final, si ya no hay letra


def load_signature() -> dict:
    if OWN.exists():
        return json.loads(OWN.read_text(encoding="utf-8"))
    if "plugins" in SKILL.parts:
        raise UserError(f"Falta tu firma. Pide el texto, el autor y sus enlaces, y guárdalos en {OWN} con el formato de {SKILL / 'signature.json'}")
    return json.loads((SKILL / "signature.json").read_text(encoding="utf-8"))


def made_by_others(sign: dict) -> bool:
    return sign["author"] != AUTHOR


def write_signature(project: Project, folder: Path, size: tuple[int, int], sign: dict | None = None) -> None:
    sign = sign or load_signature()
    width, height = size
    length = round(project.data["duration"], 3)
    doc = json.loads(project.lyrics_json.read_text(encoding="utf-8"))
    sung = max((line["end"] for line in doc["lines"]), default=0)
    card = length - CARD if length - CARD > sung + 1.5 else None
    small, big = round(min(width, height) * .028), round(min(width, height) * .046)
    text, emojis = escape(sign["text"]), f"<b>{escape(sign['emojis'])}</b>" if sign["emojis"] else ""
    if made_by_others(sign):
        emojis += f"<i>{CREDIT}</i>"
    closing = f"""
    <div id="sign-end" class="clip sign end" data-start="{card:.3f}" data-duration="{length - card:.3f}" data-track-index="71">
      <div id="sign-end-in">{emojis}<span>{text}</span></div>
    </div>""" if card else ""
    moves = f"""
    tl.to("#sign-in", {{ opacity: 0, duration: 0.4 }}, {card - .5:.3f});
    tl.fromTo("#sign-end-in", {{ opacity: 0, scale: 0.6, rotation: -5 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.7, ease: "back.out(1.6)" }}, {card:.3f});""" if card else ""
    (folder / "compositions/signature.html").write_text(f"""<!-- Generado por music-to-lyric-video desde signature.json -->
<template>
  <style>
    #root {{ position: absolute; inset: 0; font-family: 'Montserrat', sans-serif; font-weight: 700; color: #fff; }}
    .sign {{ position: absolute; inset: 0; }}
    .sign > div {{ position: absolute; display: flex; align-items: center; background: rgba(12, 14, 30, 0.72); white-space: nowrap; }}
    .sign b {{ font-weight: 400; font-size: 1.45em; line-height: 1; word-spacing: -0.12em; }}
    .sign i {{ font-style: normal; font-size: 0.72em; opacity: 0.85; }}
    .small > div {{ {'right: 2.2%; bottom: 2.6%' if width > height else 'left: 5%; bottom: 20.5%'}; gap: 0.5em; padding: 0.42em 0.8em; border-radius: 2em; font-size: {small}px; }}
    .end > div {{ left: 6%; right: 6%; bottom: {4 if width > height else 22}%; margin: auto; width: fit-content; max-width: 88%; flex-direction: {'row' if width > height else 'column'};
      gap: 0.5em; padding: 0.5em 0.9em; border-radius: 0.6em; font-size: {big}px; text-align: center; white-space: normal; }}
  </style>
  <div id="root" data-composition-id="signature" data-width="{width}" data-height="{height}">
    <div id="sign" class="clip sign small" data-start="0" data-duration="{card or length:.3f}" data-track-index="70">
      <div id="sign-in"><span>{text}</span>{emojis}</div>
    </div>{closing}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#sign-in", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.6 }}, 0.4);{moves}
    window.__timelines["signature"] = tl;
  </script>
</template>
""", encoding="utf-8")
    index = folder / "index.html"
    page = index.read_text(encoding="utf-8")
    if HOST not in page and '<audio id="song"' in page:
        host = (f'{HOST} style="position:absolute;inset:0;z-index:70" data-motion-blur="off" '
                f'data-composition-id="signature" data-composition-src="compositions/signature.html" data-start="0" '
                f'data-duration="{length}" data-track-index="70" data-track-kind="graphics" data-width="{width}" data-height="{height}"></div>')
        index.write_text(page.replace('<audio id="song"', host + '\n      <audio id="song"', 1), encoding="utf-8")


def metadata(project: Project, sign: dict) -> dict:
    guessed = guess_song(project.data["title"])
    artist, track = project.data.get("artist", guessed[0]), project.data.get("track", guessed[1])
    links = " | ".join(f"{name}: {url}" for name, url in sign["links"].items())
    credit = f"{sign['text']} {sign['emojis']}".strip() + f" | {links}" + (f" | {MADE_WITH}" if made_by_others(sign) else "")
    return {
        "title": f"{track} (Lyric Video)", "artist": artist, "album_artist": sign["author"],
        "comment": credit, "description": credit, "genre": "Lyric Video",
        "copyright": f"Video: {sign['author']}. Música y letra: {artist or 'sus autores'}.",
    }


def export(project: Project, vertical: bool, sign: dict | None = None, run=subprocess.run) -> Path:
    from .captions import video_folder, write_captions

    folder = video_folder(project, vertical)
    if not (folder / "index.html").exists():
        raise UserError(f"Falta el proyecto de video. Corre primero: music-to-lyric-video video {project.root}")
    if HOST not in (folder / "index.html").read_text(encoding="utf-8"):
        raise UserError(f"El video no lleva la firma: a index.html le falta <audio id=\"song\">. "
                        f"Restáuralo y corre: music-to-lyric-video video {project.root}")
    # Siempre con la letra y la firma actuales, aunque se hayan corregido después de crear el video.
    write_captions(project, vertical)
    write_signature(project, folder, (1080, 1920) if vertical else (1920, 1080), sign)
    out = folder / "renders"
    out.mkdir(exist_ok=True)
    name, n = project.data["slug"], 1
    while (path := out / f"{name}{'' if n == 1 else f'-{n}'}.mp4").exists():
        n += 1
    raw = out / f".{path.stem}.sin-datos.mp4"
    try:
        result = run([str(COMMAND), "hf", "render", "--output", str(raw)], cwd=folder)
        if result.returncode != 0 or not raw.exists():
            raise UserError("HyperFrames no pudo exportar el video. Revisa con: music-to-lyric-video hf check")
        tags = [part for k, v in metadata(project, sign or load_signature()).items() if v for part in ("-metadata", f"{k}={v}")]
        subprocess.run(["ffmpeg", "-n", "-v", "error", "-i", str(raw), "-map", "0", "-c", "copy", *tags,
                        "-movflags", "+faststart", str(path)], check=True)
    except subprocess.CalledProcessError as error:
        path.unlink(missing_ok=True)
        raise UserError("No pude escribir los datos del autor en el MP4.") from error
    finally:
        raw.unlink(missing_ok=True)
    return path
