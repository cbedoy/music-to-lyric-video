"""Película continua en un solo lienzo: la línea se mueve con el sonido real y las figuras caminan y bailan. Ver references/art.md."""
import base64
import html
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np

from .paper import Scene, publish  # noqa: F401

FPS, RATE, BANDS = 30, 22050, 10
ENGINE = Path(__file__).with_name("lienzo.js")


def sound(path: Path, duration: float) -> np.ndarray:
    """Energía de 10 bandas, de graves a agudos, por cuadro. Sube rápido y baja lento, como una cuerda."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio, window = np.pad(np.frombuffer(raw, dtype=np.float32), 1024), np.hanning(2048)
    edges, rows = np.geomspace(3, 420, BANDS + 1).astype(int), []
    for n in range(int(duration * FPS) + 2):
        piece = audio[int(n * RATE / FPS):][:2048]
        level = np.abs(np.fft.rfft(np.pad(piece, (0, 2048 - len(piece))) * window))
        rows.append([level[a:max(b, a + 1)].mean() for a, b in zip(edges, edges[1:])])
    x = np.log1p(np.array(rows))
    x /= np.percentile(x, 99.5, axis=0) + 1e-6
    for n in range(1, len(x)):
        x[n] = np.maximum(x[n], x[n - 1] * .86)
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


class World(Scene):
    """Una escena que dura lo que la canción (o un tramo). `movie` es un .js con `escena(t)` y `dibuja(t)`,
    donde t es el segundo de la canción. `titles`: textos con text, top, size, in, out y opcionales color, spacing y font."""

    def __init__(self, name, start, end, movie, titles=(), size=(1920, 1080)):
        super().__init__(name, start, end, "none", "none")
        self.movie, self.titles, self.size = Path(movie), titles, size
        self.shift, self.css, self.extra = 0, "", ""      # shift: segundo de la canción en que arranca una muestra

    def script(self, root):
        return self.movie.read_text(encoding="utf-8")

    def root(self, folder):
        return Path(folder).resolve().parent

    def write(self, folder):
        root, (w, h), name, begin = self.root(folder), self.size, self.name, self.start + self.shift
        pack = lambda p: base64.b64encode(sound(p, self.end + self.shift).tobytes()).decode()  # noqa: E731
        song = next((root / "audio").glob("song.*"))
        voice = root / "audio/vocals.wav"
        data = json.dumps({"fps": FPS, "bands": BANDS, "mix": pack(song), "voice": pack(voice if voice.exists() else song)})
        divs, moves = "", ""
        for n, one in enumerate(self.titles, 1):
            divs += (f'<div id="{name}-t{n}" style="position:absolute;left:0;width:{w}px;text-align:center;opacity:0;font-family:\'{one.get("font", "Archivo Black")}\',sans-serif;'
                     f'top:{one["top"]}px;font-size:{one["size"]}px;letter-spacing:{one.get("spacing", 4)}px;color:{one.get("color", "#fbf0dc")}">{html.escape(one["text"])}</div>\n    ')
            moves += (f'tl.fromTo("#{name}-t{n}", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, {one["in"] - self.start});\n    '
                      f'tl.to("#{name}-t{n}", {{ opacity: 0, y: -30, duration: 0.5, ease: "power2.in" }}, {one["out"] - self.start});\n    ')
        page = Path(folder) / f"compositions/{name}.html"
        page.write_text(f"""<!-- Generado por arte/build.py; se edita ahí -->
<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    #{name}-lienzo {{ position: absolute; left: 0; top: 0; width: {w}px; height: {h}px; }}{self.css}
  </style>
  <div id="root" data-composition-id="{name}" data-width="{w}" data-height="{h}">
    <canvas id="{name}-lienzo" width="{w}" height="{h}"></canvas>
    {self.extra}{divs}
  </div>
  <script>
  {{
    const AUDIO = {data};
    const LIENZO = "{name}-lienzo", TALLA = [{w}, {h}];
    /* piezas */
{ENGINE.read_text(encoding="utf-8")}
    /* película */
{self.script(root)}
    /* reloj */
    const tl = gsap.timeline({{ paused: true }}), reloj = {{ t: {begin} }};
    tl.fromTo(reloj, {{ t: {begin} }}, {{ t: {begin + self.dur}, duration: {self.dur}, ease: "none", onUpdate: () => dibuja(reloj.t) }}, 0);
    {moves}dibuja({begin});
    window.__timelines["{name}"] = tl;
  }}
  </script>
</template>
""", encoding="utf-8")
        for one in jumps(page, self.end + self.shift, begin):
            print(f"Brinco en {int(one['at'] // 60)}:{one['at'] % 60:05.2f}: {one['what']} cambia {one['by']:.2f} de un cuadro a otro")


PROBE = r"""
const fs = require("fs"), [page, a, z] = process.argv.slice(1), text = fs.readFileSync(page, "utf8");
const fake = new Proxy({}, { get: (o, k) => k in o ? o[k] : () => ({ addColorStop() {}, data: [] }), set: (o, k, v) => (o[k] = v, true) });
const document = { getElementById: () => ({ getContext: () => fake }), createElement: () => ({ getContext: () => fake }) };
for (const k of ["Path2D", "DOMMatrix", "ImageData", "OffscreenCanvas", "Image"]) globalThis[k] ||= class { constructor() { return new Proxy({}, { get: (o, q) => q in o ? o[q] : q === "getContext" ? () => fake : q === "data" ? [] : () => {}, set: (o, q, v) => (o[q] = v, true) }); } };
const code = text.slice(text.indexOf("const AUDIO"), text.indexOf("/* reloj */"));
const { escena, dibuja } = new Function("document", code + "; return { escena, dibuja: typeof dibuja === 'function' ? dibuja : null };")(document);
// Un error al dibujar deja el video congelado sin avisar: se ensaya cada medio segundo.
if (dibuja) for (let n = Math.ceil(a * 2); n < z * 2; n++) try { dibuja(n / 2); } catch (e) { console.error(`en el segundo ${n / 2} no se puede dibujar: ${e.message}`); process.exit(1); }
const flat = (o, p = "") => Object.entries(o).flatMap(([k, v]) => v && typeof v === "object" ? flat(v, p + k + ".") : typeof v === "number" ? [[p + k, v]] : []);
let before; const last = {}, out = [], frames = [], range = {};
for (let n = Math.ceil(a * 30); n < z * 30; n++) frames.push([n / 30, Object.fromEntries(flat(escena(n / 30)))]);
for (const [, now] of frames) for (const k in now) { const r = range[k] ||= [Infinity, -Infinity]; r[0] = Math.min(r[0], now[k]); r[1] = Math.max(r[1], now[k]); }
for (const [t, now] of frames) {
  for (const k in now) {
    if (!before || !(k in before) || ["t", "b", "scroll"].includes(k) || k.startsWith("_")) continue;
    const by = Math.abs(now[k] - before[k]), joint = k.includes(".");
    if (Number.isFinite(by) && by <= (joint ? (k.endsWith(".d") ? .7 : .1) : Math.max(.3, (range[k][1] - range[k][0]) * .08))) continue;
    if (!(k in last) || t - last[k] > .5) out.push({ at: t, what: k, by: Number.isFinite(by) ? by : -1 });
    last[k] = t;
  }
  before = now;
}
console.log(JSON.stringify(out));
"""


def jumps(page: Path, end: float, start: float = 0) -> list[dict]:
    """Valores de escena(t) que brincan entre dos cuadros: figuras que se teletransportan. by = -1 es un número inválido."""
    if not shutil.which("node"):
        return []
    run = subprocess.run(["node", "-e", PROBE, str(page), str(start), str(end)], capture_output=True, text=True)
    if run.returncode:
        raise SystemExit("La película tiene un error de JavaScript:\n" + run.stderr.strip()[-600:])
    return json.loads(run.stdout)
