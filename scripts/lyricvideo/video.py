"""Crea el proyecto HyperFrames de una canción. Nunca toca escenas que ya existen."""
import json
import shutil
import subprocess
import tempfile
from html import escape
from pathlib import Path

from .captions import DEFAULT_STYLE, STYLE_FILE, video_folder, write_captions
from .project import Project, UserError
from .signature import write_signature
from .styles import HAND, chosen, starter

COMMAND = Path(__file__).resolve().parents[1] / "music-to-lyric-video"

INDEX = """<!doctype html>
<html lang="{language}" data-resolution="{resolution}">
  <head>
    <meta charset="UTF-8" />
    <title>{title}</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: #111; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
      #captions {{ position: absolute; inset: 0; z-index: 50; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-motion-blur="on" data-start="0" data-duration="{duration}" data-width="{width}" data-height="{height}">
      <!-- escenas: una por sección, en compositions/, con z-index menor que 50 -->
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{duration}" data-track-index="50" data-track-kind="captions" data-width="{width}" data-height="{height}"></div>
      <audio id="song" src="assets/{song}" data-start="0" data-duration="{duration}" data-track-index="60"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def scaffold(project: Project, folder: Path, vertical: bool, song: Path, run=subprocess.run) -> None:
    """Proyecto HyperFrames vacío con su canción, la capa de letra y la marca donde van las escenas."""
    with tempfile.TemporaryDirectory(prefix=".video-", dir=project.root) as temp:
        resolution = "portrait" if vertical else "landscape"
        result = run([str(COMMAND), "hf", "init", "video", "--non-interactive", "--skip-transcribe",
                      "--skip-skills", "--resolution", resolution],
                     cwd=temp, capture_output=True, text=True)
        made = Path(temp) / "video"
        if result.returncode != 0 or not made.is_dir():
            raise UserError("HyperFrames no pudo crear el proyecto: " + (result.stderr or result.stdout).strip()[-300:])
        (made / "assets").mkdir(exist_ok=True)
        (made / "compositions").mkdir(exist_ok=True)
        shutil.copyfile(song, made / "assets" / song.name)
        own = chosen(project) != HAND
        (made / STYLE_FILE).write_text(json.dumps({**DEFAULT_STYLE, **({"mode": "art"} if own else {})}, ensure_ascii=False, indent=2), encoding="utf-8")
        width, height = (1080, 1920) if vertical else (1920, 1080)
        (made / "index.html").write_text(INDEX.format(
            language=project.data.get("language", "es"), resolution=resolution, title=escape(project.data["title"]),
            width=width, height=height, duration=round(project.data["duration"], 3), song=song.name,
        ), encoding="utf-8")
        made.rename(folder)


def create_video(project: Project, vertical: bool, run=subprocess.run) -> Path:
    folder = video_folder(project, vertical)
    if not project.lyrics_json.exists():
        raise UserError(f"Falta la letra con tiempos. Corre primero: music-to-lyric-video lyrics {project.root}")
    if not folder.exists():
        style = chosen(project)
        if style == "propio" and not project.data.get("sketch"):
            raise UserError(f"Falta elegir el arte de esta canción: propón ideas con `music-to-lyric-video sketch {project.root} NOMBRE`, "
                            "o elige un estilo existente con `style`")
        project.data["style"] = style                  # queda escrito: desde aquí ya no depende del default
        scaffold(project, folder, vertical, project.song, run)
        starter(project, folder, style)
        project.save()
    write_captions(project, vertical)
    write_signature(project, folder, (1080, 1920) if vertical else (1920, 1080))
    return folder
