"""Convierte lyrics.json en la capa de letra de un proyecto HyperFrames: cinética o karaoke."""
import json
import math
from html import escape
from pathlib import Path

from .kinetic import build_kinetic
from .project import Project, UserError

# modo "art": la letra la dibuja el estilo elegido dentro de sus escenas
EMPTY = """<!-- Este estilo dibuja la letra dentro del arte: ver arte/mundo.js -->
<template>
  <div id="root" data-composition-id="captions" data-width="{width}" data-height="{height}"></div>
  <script>window.__timelines["captions"] = gsap.timeline({{ paused: true }});</script>
</template>
"""
LEAD_IN = 0.3
LINGER = 0.8
PREVIEW_GAP = 4.0
MIN_FILL = 0.08
FADE = 0.18
STYLE_FILE = "captions.style.json"
# "sections" acepta cualquier valor de aquí por sección: {"s02": {"sung": "#ffcc00", "y": 50}}
DEFAULT_STYLE = {
    "mode": "kinetic", "font": "Archivo Black", "weight": 400, "sung": "#ffffff", "sections": {},
    # kinetic: color de palabras clave, sombra, giro de entrada, irregularidad de las letras,
    # giro del mundo entre frases, palabras clave extra y cortes de frase (ids de lyrics.json)
    "accent": "#ffffff", "under": "rgba(0,0,0,0.45)", "spin": 70, "cut": 2.0, "turn": True, "strong": [], "breaks": [],
    "glow": [],                     # letrero de neón: [color normal, color de palabra clave]
    "area": [0, 0, 100, 100],       # zona de la letra en % del cuadro: izquierda, arriba, derecha, abajo
    # karaoke
    "size": 84, "color": "rgba(255,255,255,0.62)", "shadow": "0 2px 14px rgba(0,0,0,0.6)", "align": "center",
    "y": 80, "uppercase": False,
}


def line_windows(doc: dict) -> list[dict]:
    windows: list[dict] = []
    lines = doc["lines"]
    for i, line in enumerate(lines):
        active = line["words"][0]["start"]
        enter, preview = max(0.1, active - LEAD_IN), None
        if i:
            before = lines[i - 1]
            enter = max(enter, before["end"])
        enter = round(min(enter, active), 3)
        if i:
            windows[-1]["exit"] = min(windows[-1]["exit"], enter)
            if active - before["end"] < PREVIEW_GAP:
                preview = windows[-1]["enter"]
        windows.append({"id": line["id"], "enter": enter, "active": active,
                        "exit": round(line["end"] + LINGER, 3), "preview": preview})
    if windows:
        windows[-1]["exit"] = min(windows[-1]["exit"], doc["duration"])
    return windows


def _font_size(text: str, style: dict, width: int) -> float:
    """El tamaño que deja la línea en dos renglones como máximo."""
    per_letter = 0.66 if style["uppercase"] else 0.58
    room = width * 0.8 * 1.85           # dos renglones, menos lo que se pierde al partir
    size = min(style["size"], room / max(1, len(text)) / per_letter)
    return round(max(size, 40), 1)


def _word(word: dict, filled: bool) -> str:
    text = escape(f"({word['text']})" if word["backing"] else word["text"])
    kind = "w back" if word["backing"] else "w"
    fill = f'<span class="fill" id="f-{word["id"]}" aria-hidden="true" data-layout-allow-overlap><span>{text}</span></span>'
    return f'<span class="{kind}">{text}{fill if filled else ""}</span>'


def build_captions(doc: dict, style: dict, size: tuple[int, int]) -> str:
    width, height = size
    body, fills, lines_in = [], [], []
    for line, window in zip(doc["lines"], line_windows(doc)):
        look = {**DEFAULT_STYLE, **style, **style.get("sections", {}).get(line["section"], {})}
        px = _font_size(line["text"], look, width)
        css = (f"font-size:{px}px;font-family:'{look['font']}',sans-serif;font-weight:{look['weight']};"
               f"color:{look['color']};--sung:{look['sung']};text-shadow:{look['shadow']};text-align:{look['align']};"
               f"text-transform:{'uppercase' if look['uppercase'] else 'none'};")
        css = escape(css)
        if window["exit"] - window["enter"] > 0.01:
            words = " ".join(_word(w, True) for w in line["words"])
            body.append(
                f'<div id="cap-{line["id"]}" class="clip line" data-start="{window["enter"]}" '
                f'data-duration="{round(window["exit"] - window["enter"], 3)}" data-track-index="50" '
                f'style="{css}bottom:{100 - look["y"]}%"><div id="in-{line["id"]}">{words}</div></div>')
            lines_in.append([f"in-{line['id']}", window["enter"], window["exit"]])
            fills += [[w["id"], w["start"], round(max(MIN_FILL, w["end"] - w["start"]), 3)] for w in line["words"]]
        if window["preview"] is not None and window["enter"] - window["preview"] > 0.3:
            words = " ".join(_word(w, False) for w in line["words"])
            small = css.replace(f"font-size:{px}px", f"font-size:{max(34, round(px * .55, 1))}px")
            body.append(
                f'<div id="next-{line["id"]}" class="clip line next" data-start="{window["preview"]}" '
                f'data-duration="{round(window["enter"] - window["preview"], 3)}" data-track-index="51" '
                f'style="{small}top:{look["y"] + 2.5}%"><div id="nin-{line["id"]}">{words}</div></div>')
            lines_in.append([f"nin-{line['id']}", window["preview"], window["enter"]])
    newline = "\n    "
    return f"""<!-- Generado por `music-to-lyric-video captions`; los cambios de aspecto van en {STYLE_FILE} -->
<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    .line {{ position: absolute; left: 10%; width: 80%; line-height: 1.18; }}
    .w {{ position: relative; display: inline-block; white-space: pre; }}
    .back {{ font-style: italic; opacity: 0.8; }}
    /* La ventana avanza y el texto retrocede lo mismo: se descubre sin moverse. */
    .fill {{ position: absolute; inset: -0.2em 0; overflow: hidden; color: var(--sung); }}
    .fill > span {{ display: block; padding: 0.2em 0; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{width}" data-height="{height}">
    {newline.join(body)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    // [elemento, entra, sale]
    const lines = {json.dumps(lines_in)};
    for (const [id, start, end] of lines) {{
      const fade = Math.min({FADE}, (end - start) / 3);
      tl.fromTo("#" + id, {{ opacity: 0 }}, {{ opacity: 1, duration: fade, ease: "power1.out" }}, start);
      tl.to("#" + id, {{ opacity: 0, duration: fade, ease: "power1.in" }}, end - fade);
    }}
    // [palabra, empieza a cantarse, dura]
    const words = {json.dumps(fills)};
    for (const [id, start, duration] of words) {{
      tl.fromTo("#f-" + id, {{ xPercent: -100 }}, {{ xPercent: 0, duration, ease: "none" }}, start);
      tl.fromTo("#f-" + id + " > span", {{ xPercent: 100 }}, {{ xPercent: 0, duration, ease: "none" }}, start);
    }}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


def video_folder(project: Project, vertical: bool) -> Path:
    return project.root / ("video-vertical" if vertical else "video")


def write_captions(project: Project, vertical: bool) -> Path:
    folder = video_folder(project, vertical)
    if not folder.is_dir():
        raise UserError(f"Falta el proyecto de video. Corre primero: music-to-lyric-video video {project.root}")
    doc = json.loads(project.lyrics_json.read_text(encoding="utf-8"))
    try:
        style = {**DEFAULT_STYLE, **json.loads((folder / STYLE_FILE).read_text(encoding="utf-8"))}
    except ValueError as error:
        raise UserError(f"{STYLE_FILE} tiene un error de formato: {error}") from error
    modes = {"kinetic": build_kinetic, "karaoke": build_captions, "art": lambda doc, style, size: EMPTY.format(width=size[0], height=size[1])}
    if style["mode"] not in modes:
        raise UserError(f'{STYLE_FILE}: "mode" debe ser kinetic, karaoke o art, no {style["mode"]!r}')
    path = folder / "compositions/captions.html"
    path.write_text(modes[style["mode"]](doc, style, (1080, 1920) if vertical else (1920, 1080)), encoding="utf-8")
    return path
