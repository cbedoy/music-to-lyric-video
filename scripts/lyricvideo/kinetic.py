"""Letra cinética: cada palabra llega al cantarse, arma un bloque y la cámara la sigue."""
import json
import math
from html import escape
from itertools import combinations
from statistics import median

JOIN_GAP = 0.5          # una línea partida a media frase sigue en el mismo bloque
SHOT_GAP = 1.6          # más silencio que esto limpia la pantalla
MAX_WORDS = 9
BLOCK = {"wide": (1400, 0.52), "tall": (900, 1.05)}      # ancho y proporción buscada
LAND = 0.34             # lo que tarda una palabra en llegar
EARLY = 0.14            # cuánto antes de su inicio arranca
CAMERA = 0.7
EXIT = 0.32
TURNS = (90, -90, 180)
WIDTHS = {**dict.fromkeys("IÍ.,;:!¡'’|", .40), **dict.fromkeys("JLFT", .66), **dict.fromkeys("EÉSZ", .70),
          **dict.fromkeys("MW", 1.0), " ": .3}
FONT_WIDTH = {"League Gothic": .5, "Nunito": .9, "Oswald": .68, "Montserrat": .95, "EB Garamond": .88, "Playfair Display": .95}


def phrases(doc: dict, style: dict) -> list[list[dict]]:
    forced = set(style.get("breaks", []))
    groups: list[list[dict]] = []
    for line in doc["lines"]:
        words = [{**w, "section": line["section"]} for w in line["words"]]
        last = groups[-1] if groups else None
        if (last and last[-1]["section"] == line["section"] and words[0]["start"] - last[-1]["end"] <= JOIN_GAP
                and len(last) + len(words) <= MAX_WORDS):
            last.extend(words)
        else:
            groups.append(words)
    return [part for group in groups for part in _split(group, forced)]


def _split(words: list[dict], forced: set) -> list[list[dict]]:
    for i, w in enumerate(words[1:], 1):
        if w["id"] in forced:
            return _split(words[:i], forced) + _split(words[i:], forced)
    if len(words) <= MAX_WORDS:
        return [words]
    middle = len(words) / 2
    cuts = range(2, len(words) - 1)
    at = max(cuts, key=lambda i: words[i]["start"] - words[i - 1]["end"] - .05 * abs(i - middle))
    return _split(words[:at], forced) + _split(words[at:], forced)


def _show(word: dict) -> str:
    text = word["text"].strip(".,;:\"“”«»").upper() or word["text"]
    return f"({text})" if word["backing"] else text


def _ems(text: str, font: str) -> float:
    return sum(WIDTHS.get(c, .78) for c in text) * FONT_WIDTH.get(font, 1)


def _rows(texts: list[str], strong: list[bool], style: dict, shape: tuple) -> list[tuple[list[int], float]]:
    """Renglones justificados al mismo ancho. Prueba todas las particiones: son 9 palabras como máximo."""
    width, aspect = shape
    ems = [_ems(t, style["font"]) for t in texts]
    top = width * .42
    best = None
    for n in range(min(5, len(texts))):
        for cuts in combinations(range(1, len(texts)), n):
            edges = (0, *cuts, len(texts))
            rows = [list(range(a, b)) for a, b in zip(edges, edges[1:])]
            sizes = [min(top, width / (sum(ems[i] for i in r) + .3 * (len(r) - 1))) for r in rows]
            loud = [size for r, size in zip(rows, sizes) if any(strong[i] for i in r)]
            cost = 1.2 * math.log(max(sizes) / max(loud)) if loud else 0      # nada debe pesar más que la palabra clave
            cost += abs(math.log(sum(sizes) * .9 / (width * aspect))) * 1.5
            cost += .5 * math.log(max(sizes) / min(sizes)) ** 2
            cost += sum(1.2 for r in rows if len(r) > 1 and any(strong[i] for i in r))
            cost += sum(.8 for r in rows if len(r) == 1 and len(texts[r[0]]) <= 2)
            if best is None or cost < best[0]:
                best = cost, list(zip(rows, sizes))
    return best[1]


def _block(words: list[dict], strong: list[bool], style: dict, shape: tuple) -> tuple[list[dict], float, float]:
    boxes, y = [], 0.0
    for row, size in _rows([_show(w) for w in words], strong, style, shape):
        ems = [_ems(_show(words[i]), style["font"]) for i in row]
        total = size * (sum(ems) + .3 * (len(row) - 1))
        accents = any(c in "ÁÉÍÓÚÑÜ" for i in row for c in _show(words[i]))
        up, height = size * (.17 if accents else 0), size * .86
        x = -total / 2
        for i, em in zip(row, ems):
            w = size * em
            boxes.append({**words[i], "show": _show(words[i]), "strong": strong[i], "size": size,
                          "w": w, "h": height + up, "up": up, "lx": x + w / 2, "ly": y + (height + up) / 2})
            x += w + size * .3
        y += height + up
    for b in boxes:
        b["ly"] -= y / 2
    return boxes, shape[0], y


FULL, TALL_AREA = [0, 0, 100, 100], [0, 8, 100, 78]      # en vertical, abajo van la firma y los botones de Shorts, Reels y TikTok


def plan(doc: dict, style: dict, size: tuple[int, int]) -> list[dict]:
    """Tomas: cada una trae bloques que comparten espacio y cámara."""
    style = {"font": "Archivo Black", **style}
    shape = BLOCK["tall" if size[1] > size[0] else "wide"]
    groups = phrases(doc, style)
    if not groups:
        return []
    typical = median(w["end"] - w["start"] for g in groups for w in g)
    chosen = set(style.get("strong", []))
    shots: list[dict] = []
    for group in groups:
        strong = [w["id"] in chosen for w in group]
        if not any(strong):             # sin elección a mano, la nota más larga de la frase
            held = [w["end"] - w["start"] if len(w["text"]) > 2 else 0 for w in group]
            strong[held.index(max(held))] = max(held) > max(.9, 1.6 * typical)
        look = {**style, **style.get("sections", {}).get(group[0]["section"], {})}
        area = look.get("area", FULL)
        if area == FULL and size[1] > size[0]:
            area = TALL_AREA
        block, width, height = _block(group, strong, look, shape)
        shot = shots[-1] if shots else None
        gap = group[0]["start"] - shot["words"][-1]["end"] if shot else SHOT_GAP
        # Una frase partida solo por larga no cambia de toma a la mitad.
        same_line = shot and group[0]["id"][:4] == shot["words"][-1]["id"][:4]
        same_area = shot and shot["area"] == area
        if same_area and gap < SHOT_GAP and (len(shot["blocks"]) < 2 or same_line and len(shot["blocks"]) < 4):
            before = shot["frame"]
            turn = TURNS[len(shots) % len(TURNS)] if look.get("turn", True) else 0
            reach = before["w"] / 2 if turn % 180 else before["h"] / 2
            far, angle = reach + height / 2 + 60, before["angle"] + turn
            frame = {"x": before["x"] - far * math.sin(math.radians(angle)),
                     "y": before["y"] + far * math.cos(math.radians(angle)), "angle": angle, "w": width, "h": height}
        else:
            frame = {"x": 0, "y": 0, "angle": 0, "w": width, "h": height}
            shot = {"blocks": [], "words": [], "area": area}
            shots.append(shot)
        cos, sin = math.cos(math.radians(frame["angle"])), math.sin(math.radians(frame["angle"]))
        for b in block:
            b |= {"angle": frame["angle"], "x": frame["x"] + b["lx"] * cos - b["ly"] * sin,
                  "y": frame["y"] + b["lx"] * sin + b["ly"] * cos}
        shot["frame"] = frame
        shot["frames"] = shot.get("frames", []) + [frame]
        shot["blocks"].append(block)
        shot["words"] += block
    for i, shot in enumerate(shots):
        first, last = shot["words"][0], shot["words"][-1]
        shot["enter"] = round(max(0.05 if first["start"] > .05 else 0, first["start"] - .3), 3)
        leave = max(last["end"] + .9, last["start"] + .25 + EXIT)
        if i + 1 < len(shots):
            leave = min(leave, shots[i + 1]["words"][0]["start"] + .12)
        shot["exit"] = round(min(doc["duration"], leave), 3)
        shot["leaving"] = round(max(.08, min(EXIT, (shot["exit"] - last["start"]) / 2)), 3)
    return shots


def camera_path(shot: dict, size: tuple[int, int]) -> list[dict]:
    """Paradas de la cámara: encuadra lo cantado hasta ahora, siempre derecho."""
    x0, y0, x1, y1 = shot["area"]
    room = ((x1 - x0) / 100 * size[0], (y1 - y0) / 100 * size[1])
    aside = ((x0 + x1) / 200 * size[0] - size[0] / 2, (y0 + y1) / 200 * size[1] - size[1] / 2)
    stops = []
    for frame, block in zip(shot["frames"], shot["blocks"]):
        for i, word in enumerate(block):
            seen = block[:i + 1]
            left, right = min(b["lx"] - b["w"] / 2 for b in seen), max(b["lx"] + b["w"] / 2 for b in seen)
            top, bottom = min(b["ly"] - b["h"] / 2 for b in seen), max(b["ly"] + b["h"] / 2 for b in seen)
            scale = min(.80 * room[0] / (right - left), .78 * room[1] / (bottom - top),
                        .42 * min(room[1], room[0] * .8) / max(b["size"] for b in seen))
            cx, cy = (left + right) / 2 - aside[0] / scale, (top + bottom) / 2 - aside[1] / scale
            cos, sin = math.cos(math.radians(frame["angle"])), math.sin(math.radians(frame["angle"]))
            stop = {"t": word["start"] - EARLY - .04, "x": frame["x"] + cx * cos - cy * sin,
                    "y": frame["y"] + cx * sin + cy * cos, "s": scale, "r": -frame["angle"]}
            # palabras casi pegadas comparten un solo movimiento, el de la última
            if stops and stop["t"] - stops[-1]["t"] < .22 and stops[-1]["r"] == stop["r"]:
                stop["t"] = stops[-1]["t"]
                stops.pop()
            stops.append(stop)
    stops[0]["t"] = min(stops[0]["t"], shot["enter"])
    for a, b in zip(stops, stops[1:] + [None]):
        a["d"] = CAMERA if b is None else min(CAMERA, b["t"] - a["t"])
    stops[0]["d"] = 0
    return [{k: round(v, 4) for k, v in stop.items()} for stop in stops]


def _jitter(word_id: str, n: int, amount: float) -> float:
    """Irregularidad de recorte hecho a mano, igual en cada render."""
    seed = sum((i + 3) * ord(c) for i, c in enumerate(word_id)) + 37 * n
    return round(math.sin(seed * 12.9898) * amount, 2)


def _font_class(look: dict) -> str:
    return "f-" + "".join(c if c.isalnum() else "-" for c in f"{look['font']}-{look['weight']}").lower()


def _word_html(word: dict, look: dict) -> str:
    size, text = word["size"], escape(word["show"])
    turns = " ".join(str(_jitter(word["id"], n, look["cut"])) for n in range(len(word["show"])))
    base = word["up"] + size * .79
    common = (f'x="{size * .02:.1f}" textLength="{word["w"] - size * .04:.1f}" lengthAdjust="spacingAndGlyphs" '
              f'rotate="{turns}"')
    color = look["accent"] if word["strong"] else look["sung"]
    drop = size * .045
    neon = ""
    if look["glow"]:
        tint = look["glow"][-1 if word["strong"] else 0]
        neon = "".join(f'<text {common} y="{base:.1f}" fill="none" stroke="{tint}" stroke-opacity="{o}" stroke-width="{size * k:.1f}" '
                       f'stroke-linejoin="round" aria-hidden="true" data-layout-ignore>{text}</text>' for o, k in ((.16, .26), (.3, .15), (1, .065)))
    return (f'<div class="at" style="left:{word["x"] - word["w"] / 2:.1f}px;top:{word["y"] - word["h"] / 2:.1f}px;'
            f'width:{word["w"]:.1f}px;height:{word["h"]:.1f}px;transform:rotate({word["angle"]}deg)">'
            f'<div class="word" id="k-{word["id"]}"><svg width="{word["w"]:.1f}" height="{word["h"]:.1f}" '
            f'class="{_font_class(look)}" font-size="{size:.1f}"'
            f'{" font-style=\"italic\" opacity=\".85\"" if word["backing"] else ""}>'
            f'<text {common} y="{base + drop:.1f}" dx="{drop * .7:.1f}" fill="{look["under"]}" aria-hidden="true" data-layout-ignore>{text}</text>'
            f'{neon}<text {common} y="{base:.1f}" fill="{color}">{text}</text></svg></div></div>')


def build_kinetic(doc: dict, style: dict, size: tuple[int, int]) -> str:
    from .captions import DEFAULT_STYLE, STYLE_FILE

    style = {**DEFAULT_STYLE, **style}
    body, enters, cameras, exits, dims, fonts = [], [], [], [], [], {}
    for n, shot in enumerate(plan(doc, style, size), 1):
        words = []
        for word in shot["words"]:
            look = {**style, **style["sections"].get(word["section"], {})}
            words.append(_word_html(word, look))
            fonts[_font_class(look)] = f"font-family: '{look['font']}', sans-serif; font-weight: {look['weight']};"
            start = round(max(0, word["start"] - EARLY), 3)
            spin = look["spin"] * (1 if _jitter(word["id"], 99, 1) > 0 else -1)
            held = round(word["end"] - word["start"], 3) if word["end"] - word["start"] > 1.1 else 0
            enters.append([word["id"], start, LAND, spin, _jitter(word["id"], 50, look["cut"] * .6), held])
        body.append(
            f'<div id="shot-{n}" class="clip shot" data-start="{shot["enter"]}" data-duration="{round(shot["exit"] - shot["enter"], 3)}" '
            f'data-track-index="{50 + n % 2}" style="z-index:{n}" data-layout-allow-overflow data-layout-allow-overlap>'
            f'<div class="out" id="out-{n}"><div class="cam" id="cam-{n}"><div class="pan" id="pan-{n}">\n      '
            + "\n      ".join(words) + "\n    </div></div></div></div>")
        cameras += [[n, c["t"], c["d"], c["x"], c["y"], c["s"], c["r"]] for c in camera_path(shot, size)]
        exits.append([n, round(shot["exit"] - shot["leaving"], 3), 1 if n % 2 else -1, shot["leaving"]])
        for old, new in zip(shot["blocks"], shot["blocks"][1:]):
            dims.append([[f"#k-{w['id']}" for w in old], round(new[0]["start"] - EARLY, 3)])
    return f"""<!-- Generado por `music-to-lyric-video captions`; los cambios de aspecto van en {STYLE_FILE} -->
<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    .shot, .out {{ position: absolute; inset: 0; }}
    .cam, .pan {{ position: absolute; left: 0; top: 0; width: 0; height: 0; }}
    .cam {{ left: 50%; top: 50%; }}
    .at, .word {{ position: absolute; }}
    .word {{ inset: 0; }}
    .word svg {{ overflow: visible; display: block; }}
    {(chr(10) + "    ").join(f".{name} {{ {css} }}" for name, css in fonts.items())}
  </style>
  <div id="root" data-composition-id="captions" data-width="{size[0]}" data-height="{size[1]}">
    {(chr(10) + "    ").join(body)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    // [toma, empieza, dura, x, y, zoom, giro]
    const cameras = {json.dumps(cameras)};
    for (const [n, at, duration, x, y, scale, rotation] of cameras) {{
      const move = {{ duration, ease: "power2.out" }};
      if (!duration) {{
        gsap.set("#cam-" + n, {{ scale, rotation, transformOrigin: "0 0" }});
        gsap.set("#pan-" + n, {{ x: -x, y: -y }});
      }} else {{
        tl.to("#cam-" + n, {{ scale, rotation, ...move }}, at);
        tl.to("#pan-" + n, {{ x: -x, y: -y, ...move }}, at);
      }}
    }}
    // [palabra, arranca, tarda en llegar, giro de entrada, giro final, nota larga]
    const words = {json.dumps(enters)};
    for (const [id, at, duration, spin, rest, held] of words) {{
      const el = "#k-" + id;
      tl.fromTo(el, {{ scale: 0.3, rotation: spin, yPercent: 45 }}, {{ scale: 1, rotation: rest, yPercent: 0, duration, ease: "power3.out" }}, at);
      tl.fromTo(el, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.1, ease: "none" }}, at);
      if (held) tl.to(el, {{ scale: 1.06, duration: held - 0.3, ease: "sine.out" }}, at + duration);
    }}
    // la frase anterior se apaga cuando el mundo gira
    for (const [ids, at] of {json.dumps(dims)}) tl.to(ids, {{ opacity: 0.4, duration: 0.4, ease: "none" }}, at);
    for (const [n, at, side, duration] of {json.dumps(exits)}) {{
      tl.to("#out-" + n, {{ scale: 1.7, rotation: 14 * side, duration, ease: "power3.in" }}, at);
      tl.to("#out-" + n, {{ opacity: 0, duration: duration * 0.6, ease: "none" }}, at + duration * 0.38);
    }}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
