"""Piezas de papel recortado para arte/build.py de cada canción. Ver references/art.md."""
import json, math, random, re
from pathlib import Path

INK, NIGHT, BLUE, SLATE, MIST = "#111a3a", "#1b2750", "#2a3d70", "#3f5a94", "#7f9bc8"
CREAM, AMBER, CORAL, SKIN = "#fbf3e2", "#ffc95c", "#d9604f", "#f0c9a4"
W, H = 1920, 1080


class Scene:
    def __init__(self, name, start, end, bg, enter):
        self.name, self.start, self.end, self.bg, self.enter = name, start, end, bg, enter
        self.dur, self.n, self.svg, self.js = round(end - start, 3), 0, [], []
        self.origins = {}              # se fija una sola vez, antes de mover nada
        self.rng = random.Random(name)

    def id(self, tag="e"):
        self.n += 1
        return f"{self.name}-{tag}{self.n}"

    def t(self, song):                     # segundo de la canción -> segundo de la escena
        return round(song - self.start, 3)

    def add(self, markup):
        self.svg.append(markup)

    def group(self, inner, x=0, y=0, s=1, r=0, tag="g", extra=""):
        """Grupo colocado por fuera y animable por dentro."""
        i = self.id(tag)
        return i, f'<g transform="translate({x:.1f} {y:.1f}) rotate({r}) scale({s})"><g id="{i}" {extra}>{inner}</g></g>'

    def anim(self, i, a, b, at, dur, ease="none", origin=None, **more):
        self.origins.setdefault(i, origin or "0 0")
        at, now = max(0, at), more.pop("now", True)
        self.js.append(f'tl.fromTo("#{i}",{json.dumps(a)},{json.dumps({**b, "duration": round(dur, 3), "ease": ease, "immediateRender": at == 0 or now, **more})},{round(at, 3)});')

    def to(self, i, b, at, dur, ease="none", origin=None):
        # el origen ya quedó fijo en el primer movimiento; repetirlo desplaza la figura
        self.js.append(f'tl.to("#{i}",{json.dumps({**b, "duration": round(dur, 3), "ease": ease})},{round(max(0, at), 3)});')

    def sway(self, i, a, b, period, origin=None):
        n = max(1, math.ceil(self.dur / period))
        self.anim(i, a, b, 0, period, "sine.inOut", origin, repeat=n, yoyo=True)

    def write(self, folder):
        edge = {"right": (60, 0), "bottom": (0, 60), "top": (0, -60), "none": (0, 0)}[self.enter]
        rng, jag = random.Random(self.name + "x"), []
        # hoja con borde rasgado del lado por el que entra
        if self.enter == "right":
            pts = [(-20 - rng.random() * 34, y) for y in range(-60, H + 61, 22)]
            page = "M" + " L".join(f"{x:.0f} {y}" for x, y in pts) + f" L{W+80} {H+60} L{W+80} -60Z"
        elif self.enter in ("bottom", "top"):
            y0 = -20 if self.enter == "bottom" else H + 20
            sg = -1 if self.enter == "bottom" else 1
            pts = [(x, y0 + sg * rng.random() * 34) for x in range(-60, W + 61, 22)]
            far = H + 80 if self.enter == "bottom" else -80
            page = "M" + " L".join(f"{x} {y:.0f}" for x, y in pts) + f" L{W+60} {far} L-60 {far}Z"
        else:
            page = f"M-60 -60H{W+60}V{H+60}H-60Z"
        shift = {"right": ("xPercent", 106), "bottom": ("yPercent", 108), "top": ("yPercent", -108)}.get(self.enter)
        enter = ""
        if shift:
            enter = f'tl.fromTo("#{self.name}-page",{{{shift[0]}:{shift[1]}}},{{{shift[0]}:0,duration:0.8,ease:"power3.inOut"}},0);'
        doc = f"""<!-- Generado por arte/build.py; se edita ahí -->
<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; }}
    #{self.name}-page {{ position: absolute; inset: 0; }}
    #{self.name}-page svg {{ position: absolute; left: 0; top: 0; width: 100%; height: 100%; overflow: visible; }}
  </style>
  <div id="root" data-composition-id="{self.name}" data-width="{W}" data-height="{H}">
    <div id="{self.name}-page" data-layout-allow-overflow>
      <svg viewBox="0 0 {W} {H}" aria-hidden="true">
        <defs><clipPath id="{self.name}-clip"><path d="{page}"/></clipPath></defs>
        <path d="{page}" transform="translate({-edge[0]*.4} {-edge[1]*.4})" fill="#0a1026" opacity=".45"/>
        <path d="{page}" fill="{CREAM}" transform="translate({-edge[0]*.12} {-edge[1]*.12})"/>
        <g clip-path="url(#{self.name}-clip)">
          <path d="{page}" fill="{self.bg}"/>
          {(chr(10)+'          ').join(self.svg)}
        </g>
      </svg>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    for (const [id, svgOrigin] of Object.entries({json.dumps(self.origins)})) gsap.set("#" + id, {{ svgOrigin }});
    {enter}
    {(chr(10)+'    ').join(self.js)}
    window.__timelines["{self.name}"] = tl;
  </script>
</template>
"""
        (Path(folder) / f"compositions/{self.name}.html").write_text(doc, encoding="utf-8")


# ---------- piezas de papel ----------
def cut(d, fill, dx=8, dy=12, shade=.3, light=.16):
    """Un recorte: sombra corrida, papel y canto claro."""
    return (f'<path d="{d}" transform="translate({dx} {dy})" fill="#070c20" opacity="{shade}"/>'
            f'<path d="{d}" fill="{fill}" stroke="#fff" stroke-opacity="{light}" stroke-width="2.5"/>')


def cloud(rng, w, h, fill, **k):
    n = max(4, int(w / 130))
    d, x = f"M0 0", 0
    step = w / n
    d = f"M{-w/2:.0f} 0"
    for i in range(n):
        lift = h * (.45 + .55 * math.sin(math.pi * (i + .5) / n)) * (.85 + rng.random() * .3)
        r = step * .62
        y = -lift
        d += f" L{-w/2+i*step:.0f} {y:.0f}" if i == 0 else ""
        nxt = -h * (.45 + .55 * math.sin(math.pi * min(1, (i + 1.5) / n))) if i < n - 1 else 0
        d += f" A{r:.0f} {r:.0f} 0 0 1 {-w/2+(i+1)*step:.0f} {nxt:.0f}"
    d += f" Q{w/2+20:.0f} {h*.16:.0f} {w/2-30:.0f} {h*.18:.0f} L{-w/2+30:.0f} {h*.18:.0f} Q{-w/2-20:.0f} {h*.16:.0f} {-w/2:.0f} 0Z"
    return cut(d, fill, **k)


def bank(rng, y, amp, fill, bumps=9, **k):
    """Orilla de nubes a todo lo ancho, que baja hasta el fondo."""
    w = 2400; step = w / bumps
    d = f"M-240 {H+200} L-240 {y}"
    for i in range(bumps):
        r = step * .58
        d += f" A{r:.0f} {r*(.8+rng.random()*.3):.0f} 0 0 1 {-240+(i+1)*step:.0f} {y+(rng.random()-.5)*amp:.0f}"
    return cut(d + f" L{W+240} {H+200}Z", fill, **{"dx": 0, "dy": -12, **k})


def wave(y, amp, length, fill, phase=0, **k):
    d, x = f"M-1500 {H+300} L-1500 {y}", -1500 + phase
    while x < W + 1500:
        d += f" Q{x+length*.42:.0f} {y-amp*1.7:.0f} {x+length*.72:.0f} {y-amp*.5:.0f} Q{x+length*.78:.0f} {y+amp*.35:.0f} {x+length:.0f} {y:.0f}"
        x += length
    return cut(d + f" L{W+1500} {H+300}Z", fill, **{"dx": 0, "dy": -12, **k})


def feather(length, fill, w=.24):
    a = length; b = length * w
    d = f"M0 0 C{a*.2:.0f} {-b:.0f} {a*.75:.0f} {-b:.0f} {a:.0f} 0 C{a*.8:.0f} {b*.75:.0f} {a*.3:.0f} {b*.8:.0f} 0 0Z"
    return cut(d, fill, 4, 6, .28, .3) + f'<path d="M{a*.06:.0f} 0 Q{a*.5:.0f} {-b*.15:.0f} {a*.9:.0f} 0" stroke="#17224a" stroke-opacity=".28" stroke-width="3" fill="none"/>'


def drop(s, fill):
    return cut(f"M0 {-s*1.5:.0f} C{s*.25:.0f} {-s*.6:.0f} {s*.75:.0f} {-s*.2:.0f} {s*.75:.0f} {s*.3:.0f} A{s*.75:.0f} {s*.75:.0f} 0 0 1 {-s*.75:.0f} {s*.3:.0f} C{-s*.75:.0f} {-s*.2:.0f} {-s*.25:.0f} {-s*.6:.0f} 0 {-s*1.5:.0f}Z", fill, 4, 6, .3, .3)


def star(s, fill=AMBER):
    p = [(s * (1 if i % 2 == 0 else .42) * math.sin(math.pi * i / 5), -s * (1 if i % 2 == 0 else .42) * math.cos(math.pi * i / 5)) for i in range(10)]
    return cut("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in p) + "Z", fill, 3, 5, .3, .3)


def wing(sc, feathers, base, spread, length, flap):
    """Ala: abanico de plumas; devuelve markup y los ids de cada pluma."""
    ids, inner = [], ""
    for k in range(feathers):
        f = k / max(1, feathers - 1)
        i, g = sc.group(feather(length * (.62 + .38 * math.sin(math.pi * (.25 + .6 * f))), CREAM if k % 2 else "#e9dcc2"), r=round(base + spread * f, 1), tag="f")
        ids.append(i); inner += g
    wid, g = sc.group(inner, tag="wing")
    if flap: sc.sway(wid, {"rotation": -flap}, {"rotation": flap}, 1.15, "0 0")
    return g, ids


def girl(sc, wings=7, flap=10, asleep=False):
    """La muchacha del cuento, de papel y sin rostro. Mira a la derecha."""
    back, f1 = wing(sc, wings, -150, 62, 250, flap * .8)
    front, f2 = wing(sc, wings, -172, 74, 290, flap)
    hair, hg = sc.group(cut("M58 -62 C20 -92 -40 -78 -78 -38 C-120 -6 -160 -22 -196 4 C-150 18 -112 26 -74 10 C-40 22 0 10 30 -14Z", "#5a2f3d", 5, 8))
    sc.sway(hair, {"rotation": -4}, {"rotation": 5}, 1.7, "50 -40")
    legs = cut("M-150 40 L-318 58 Q-338 66 -318 76 L-146 72Z", SKIN, 4, 7) + cut("M-140 58 L-290 98 Q-308 110 -286 114 L-130 88Z", SKIN, 4, 7)
    skirt, sg = sc.group(cut("M0 -20 C-50 -30 -110 -8 -210 4 C-188 34 -206 64 -186 104 C-140 92 -112 112 -76 96 C-40 84 0 50 30 22Z", CORAL, 6, 9) +
                         '<path d="M-20 6 Q-100 22 -190 30 M-14 26 Q-90 52 -186 70" stroke="#8d3430" stroke-opacity=".5" stroke-width="4" fill="none"/>')
    sc.sway(skirt, {"rotation": -2}, {"rotation": 3}, 1.4, "0 0")
    arm = cut("M14 0 C70 10 110 26 158 14 Q176 18 160 30 C110 48 50 40 4 24Z", SKIN, 4, 7)
    if asleep: arm = cut("M14 6 C40 34 76 40 104 8 Q118 6 112 22 C86 64 30 56 0 26Z", SKIN, 4, 7)
    head = cut("M40 -44 m-34 0 a34 34 0 1 0 68 0 a34 34 0 1 0 -68 0", SKIN, 4, 7) + cut("M6 -46 C6 -92 70 -98 78 -54 C54 -64 34 -58 22 -30 C14 -30 6 -36 6 -46Z", "#5a2f3d", 2, 3, .15)
    if asleep: head += '<path d="M50 -38 q9 8 18 1" stroke="#5a2f3d" stroke-width="4" fill="none" stroke-linecap="round"/>'
    return back + legs + hg + sg + head + arm + front, f1 + f2


def rain(sc, n, t0, t1, fills, size=(14, 26), threads=False, speed=(1.7, 2.8), x=(0, W)):
    for k in range(n):
        s = sc.rng.uniform(*size); px = sc.rng.uniform(*x); dur = sc.rng.uniform(*speed)
        body = (f'<path d="M0 -1300V{-s*1.5:.0f}" stroke="{CREAM}" stroke-opacity=".22" stroke-width="2"/>' if threads else "") + drop(s, sc.rng.choice(fills))
        i, g = sc.group(body, px, 0, tag="r")
        sc.add(g)
        begin = t0 + sc.rng.random() * min(dur, 2.5)
        sc.anim(i, {"y": -80}, {"y": H + 90}, begin, dur, "none", repeat=max(0, int((t1 - begin) / dur) - 1))


def drift(sc, markup, x0, y0, x1, y1, scale=1, ease="none"):
    i, g = sc.group(markup, tag="d", s=1)
    sc.add(g); sc.anim(i, {"x": x0, "y": y0, "scale": scale}, {"x": x1, "y": y1, "scale": scale}, 0, sc.dur, ease)
    return i


def stars(sc, n, ymax=600):
    for _ in range(n):
        i, g = sc.group(star(sc.rng.uniform(7, 17), sc.rng.choice([AMBER, CREAM])), sc.rng.uniform(40, W - 40), sc.rng.uniform(40, ymax))
        sc.add(g); sc.sway(i, {"scale": .6, "rotation": -10}, {"scale": 1.1, "rotation": 14}, sc.rng.uniform(1.6, 3.2), "0 0")


def moon(s): return cut(f"M{s*.3:.0f} {-s:.0f} A{s} {s} 0 1 0 {s*.9:.0f} {s*.55:.0f} A{s*.8:.0f} {s*.8:.0f} 0 0 1 {s*.3:.0f} {-s:.0f}Z", AMBER)


def letters(text, size, fill, spacing=0, cls="t"):
    turn = " ".join(f"{2.5*math.sin(i*7.1+size):.1f}" for i in range(len(text)))
    a = f'text-anchor="middle" font-size="{size}" letter-spacing="{spacing}" rotate="{turn}" style="font-family:\'Archivo Black\',sans-serif"'
    return f'<text {a} x="{size*.03:.1f}" y="{size*.05:.1f}" fill="#070c20" opacity=".5" data-layout-ignore>{text}</text><text {a} fill="{fill}">{text}</text>'


def canvas(width, height):
    """Tamaño del cuadro; para vertical, llamar antes de crear escenas: canvas(1080, 1920)."""
    global W, H
    W, H = width, height


def publish(folder, scenes):
    """Escribe las escenas y las monta en index.html, debajo de la letra. No toca nada más de la página."""
    folder = Path(folder)
    for one in scenes:
        one.write(folder)
    hosts = "\n".join(
        f'      <div id="{x.name}" class="scene" style="z-index:{k}" data-motion-blur="off" data-composition-id="{x.name}" '
        f'data-composition-src="compositions/{x.name}.html" data-start="{x.start}" data-duration="{x.dur}" '
        f'data-track-index="{1 + k % 2}" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>'
        for k, x in enumerate(scenes, 1))
    index = folder / "index.html"
    page = index.read_text(encoding="utf-8")
    block = f"<!-- escenas -->\n{hosts}\n      <!-- /escenas -->"
    page, found = re.subn(r"<!-- escenas -->.*?<!-- /escenas -->|<!-- escenas: .*?-->", lambda m: block, page, count=1, flags=re.S)
    if not found:
        raise SystemExit(f"{index} no tiene la marca <!-- escenas --> donde van las escenas")
    if ".scene {" not in page:
        page = page.replace("#captions {", ".scene { position: absolute; inset: 0; }\n      #captions {", 1)
    index.write_text(page, encoding="utf-8")
