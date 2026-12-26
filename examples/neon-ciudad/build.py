"""La ventana encendida + cena para dos. Correr: music-to-lyric-video art PROYECTO"""
from pathlib import Path

from lyricvideo.neon import *
from lyricvideo.neon import _person
from lyricvideo.rhythm import hits

ROOT = Path(__file__).resolve().parents[2]
SONG = next((ROOT / "audio").glob("song.*"))
BEAT = .488
scenes = []


def scene(*a):
    s = Scene(*a); scenes.append(s); return s


def put(s, inner, x=0, y=0, scale=1, tag="g"):
    i, g = s.group(inner, x, y, scale, tag=tag); s.add(g); return i


def beats(s, a=None, b=None, gap=.24):
    return hits(SONG, a or s.start, b or s.end, gap)


def fade_in(s, dur=.5):
    i = put(s, f'<rect x="-60" y="-60" width="2040" height="1200" fill="{SHADE}"/>', tag="veil")
    s.anim(i, {"opacity": 1}, {"opacity": 0}, 0, dur)


def fade_out(s, at, dur):
    i = put(s, f'<rect x="-60" y="-60" width="2040" height="1200" fill="{SHADE}"/>', tag="veil")
    s.anim(i, {"opacity": 0}, {"opacity": 1}, s.t(at), dur)


def shade_top(s, power=.82):
    """Baja la ciudad detrás de la letra."""
    s.add(sky(s, (0, NIGHT, power), (.62, NIGHT, power * .85), (.82, NIGHT, 0)))


def street(s, y=1000):
    s.add(f'<rect x="-60" y="{y}" width="2040" height="200" fill="#080715"/><rect x="-60" y="{y-3}" width="2040" height="5" fill="{PINK}" opacity=".55"/>')


def lit_city(s, y, low, high, times, **k):
    """La misma fila de edificios: muros quietos y dos juegos de luces que laten alternados."""
    state = s.rng.getstate(); s.add(f'<g transform="translate(0 0)">{skyline(s, y, low, high, part="wall", **k)}</g>')
    for n, lights in enumerate(((WARM, "#ffe2a8"), (CYAN, PINK))):
        s.rng.setstate(state)
        i = put(s, skyline(s, y, low, high, part="lights", lights=lights, lit=.24, **{q: v for q, v in k.items() if q not in ("fill", "edge")}))
        pulse(s, i, times[n::2], .6, 1, .42)


# ---------- 1. La fachada: una sola ventana despierta ----------
s = scene("fachada", 0, 10.9, NIGHT, "none")
city = sky(s, (0, "#07061a"), (.6, DUSK), (1, "#5a1f5e")) + f'<g opacity=".55">{skyline(s, 1090, 260, 560, fill="#13112f", lit=.05)}</g>'
house = f'<rect x="1120" y="300" width="560" height="900" fill="#17142f" stroke="{VIOLET}" stroke-opacity=".4" stroke-width="4"/><path d="M1090 300H1710V276H1090Z" fill="#231d45"/>'
for r in range(3):
    for c in range(3):
        if (r, c) != (1, 1):
            house += f'<rect x="{1180+c*165}" y="{370+r*230}" width="110" height="140" fill="#0d0b20" stroke="#2c2852" stroke-width="5"/>'
light, win = window(s, 118, 150)
cam = put(s, city + house + f'<g transform="translate(1400 675)">{win}</g>', tag="cam")
s.anim(cam, {"scale": 1}, {"scale": 1.12}, 0, 8.6, "sine.inOut", "1400 675")
s.to(cam, {"scale": 11}, 8.6, 2.25, "power3.in")
title = ""
for text, y, size, color in (("LAS LUCES", 330, 150, PINK), ("DE ESTA CIUDAD", 470, 96, CYAN), ("DIVISIÓN MINÚSCULA", 590, 44, WARM)):
    t = "".join(f'<text x="560" y="{y}" text-anchor="middle" font-size="{size}" textLength="{820 if size > 50 else 620}" style="font-family:\'Nunito\',sans-serif;font-weight:900" fill="{f}" stroke="{st}" stroke-opacity="{o}" stroke-width="{w}" stroke-linejoin="round"{x}>{text}</text>'
                for f, st, o, w, x in (("none", color, .16, size * .26, " data-layout-ignore"), ("none", color, .3, size * .14, " data-layout-ignore"), (PALE, color, 1, size * .045, "")))
    i = put(s, t, tag="title"); at = {330: 1.4, 470: 2.6, 590: 3.8}[y]
    s.anim(i, {"opacity": 0}, {"opacity": 1}, at, .05)
    for k, o in enumerate((.15, 1, .3, 1)):         # el tubo parpadea al encender
        s.to(i, {"opacity": o}, at + .1 + k * .09, .05)
    s.to(i, {"opacity": 0}, 8.3, .4)
fade_in(s, 1.6)

# ---------- 2. La cena: él de rodillas ----------
s = scene("cena", 10.8, 25.9, "#1a0f1f", "none")
s.add(sky(s, (0, "#160d1f"), (.75, "#3a1a2b"), (1, "#24101f")))
s.add(f'<rect x="1500" y="250" width="270" height="380" fill="#0d0b24" stroke="#4a2a3c" stroke-width="14"/><g opacity=".7" transform="translate(1500 0)">' +
      "".join(f'<g transform="translate({40+k*62} 622) scale(.42)">{tower(s.rng, kd, 120, 420 + k * 70)}</g>' for k, kd in enumerate(("bottle", "fork", "box", "shaker"))) + "</g>")
neon = put(s, glow(s, PINK, 420, 0, 0, .45), 1640, 440); pulse(s, neon, beats(s, gap=.9), .1, 1, .8)
s.add(f'<rect x="-60" y="978" width="2040" height="160" fill="#130a17"/><rect x="-60" y="975" width="2040" height="4" fill="{WARM}" opacity=".35"/>')
s.add(f'<g transform="translate(1310 850) scale(1.05)">{seated()}</g>')
s.add(f'<path d="M800 812H1200V832H1140L1150 978H1128L1116 832H884L872 978H850L860 832H800Z" fill="#0d0711" stroke="{WARM}" stroke-opacity=".6" stroke-width="3"/>')
s.add(f'<ellipse cx="880" cy="809" rx="52" ry="7" fill="{PALE}" opacity=".85"/><ellipse cx="1120" cy="809" rx="52" ry="7" fill="{PALE}" opacity=".85"/>')
s.add(f'<g transform="translate(950 811)">{tower(s.rng, "glass", 34, 74, fill="#6b2140", edge=PALE, lit=0)}</g><g transform="translate(1062 811)">{tower(s.rng, "glass", 34, 74, fill="#6b2140", edge=PALE, lit=0)}</g>')
wax, flame, g = candle(s, 74, 9); put(s, g, 1005, 811, tag="candle")
kneel = put(s, kneeling(WARM), 600, 978, 1.12, "kneel")
s.sway(kneel, {"rotation": 0}, {"rotation": 3}, 2.4, "0 0")
s.to(kneel, {"opacity": 0}, s.t(21.7), .3)
man, g = walker(s, WARM, BEAT)
out = put(s, g, tag="out")
s.anim(out, {"x": 590, "y": 846, "scaleX": -0.88, "scaleY": 0.88, "opacity": 0}, {"opacity": 1}, s.t(21.7), .3)
s.to(out, {"x": -260}, s.t(22.1), 3.6, "power1.in")
fade_in(s, .7)

# ---------- 3. La mesa se vuelve ciudad ----------
s = scene("crece", 25.7, 42.7, NIGHT, "none")
s.add(sky(s, (0, "#07061a"), (.55, "#2a1552"), (.82, "#a02a6c"), (1, "#ff7a59")))
strong = beats(s, gap=.42)
halo = put(s, glow(s, PINK, 900, 0, 0, .5), 960, 900); pulse(s, halo, strong, .35, 1, .4)
row = [("fork", 110, 760, 190), ("shaker", 190, 470, 380), ("bottle", 210, 800, 600), ("glass", 210, 560, 800), ("box", 230, 640, 1010),
       ("knife", 120, 850, 1200), ("glass", 220, 640, 1370), ("shaker", 200, 540, 1570), ("bottle", 190, 720, 1760), ("fork", 110, 560, 40), ("fork", 100, 700, 1890)]
order = [4, 3, 5, 2, 6, 1, 7, 0, 8, 9, 10]
ground = ""
for n, k in enumerate(order):
    kind, w, h, x = row[k]
    st = s.rng.getstate(); wall = tower(s.rng, kind, w, h, part="wall", edge=PINK if n % 2 else VIOLET); s.rng.setstate(st)
    li, lg = s.group(tower(s.rng, kind, w, h, part="lights", lit=.55), tag="lamps")
    grow, g = s.group(wall + lg, x, 1000, tag="grow"); ground += g
    at = min(strong, key=lambda t: abs(t - (26.6 + n * BEAT * 2)))
    s.anim(grow, {"scale": .16}, {"scale": .42}, s.t(at), .4, "back.out(2)", "0 0")
    s.to(grow, {"scale": 1}, s.t(at) + BEAT * 4, 1.1, "back.out(1.3)")
    s.anim(li, {"opacity": 0}, {"opacity": 1}, s.t(at) + BEAT * 6.5, .15)
cam = put(s, ground, tag="cam"); s.anim(cam, {"scale": 1.5}, {"scale": 1}, 0, 11, "sine.inOut", "1010 1000")
street(s)
for text, c, x, y, t, v in (("TACOS", PINK, 640, 560, 37.0, 0), ("BAR", CYAN, 1220, 470, 38.0, 1), ("24 H", WARM, 1010, 700, 39.0, 0), ("HOTEL", VIOLET, 1575, 760, 40.0, 1), ("CINE", CYAN, 385, 800, 40.9, 0)):
    i = put(s, sign(text, c, 50, bool(v)), x, y, tag="sign")
    s.anim(i, {"opacity": 0}, {"opacity": 1}, s.t(t), .06); s.to(i, {"opacity": .25}, s.t(t) + .12, .05); s.to(i, {"opacity": 1}, s.t(t) + .2, .06)
traffic(s, 1030, 7, 8)
fade_in(s, .4)

# ---------- 4. Los pasos ----------
s = scene("pasos", 42.5, 57.3, NIGHT, "none")
s.add(sky(s, (0, "#07061a"), (.7, DUSK), (1, "#6b2263")))
far = put(s, f'<g opacity=".6">{skyline(s, 1000, 200, 430, x0=-40, x1=2500, fill="#15133a", lit=.22)}</g>'); s.anim(far, {"x": 0}, {"x": -520}, 0, s.dur)
light, g = window(s, 90, 115); w = put(s, g, 0, 0, tag="home"); s.anim(w, {"x": 1010, "y": 800}, {"x": -260, "y": 800}, 0, s.dur)
near = put(s, "".join(f'<g transform="translate({k*760+300} 1000)"><path d="M0 0V-300Q0 -330 40 -330H90" fill="none" stroke="#2f2a5c" stroke-width="11"/>{glow(s, WARM, 210, 92, -318, .5)}<rect x="70" y="-330" width="46" height="12" rx="6" fill="{PALE}"/></g>' for k in range(9)))
s.anim(near, {"x": 0}, {"x": -4300}, 0, s.dur)
street(s)
man, g = walker(s, PINK, BEAT); m = put(s, g, 720, 856, .96); s.sway(m, {"y": 0}, {"y": -7}, BEAT / 2)
s.add(f'<g opacity=".22" transform="translate(720 1106) scale(.96 -.7)">{walker(s, PINK, BEAT)[1]}</g>')
shade_top(s, .5)


# ---------- 5 y 10. La ventana ----------
def home(name, a, b, wax_h, size, far_away):
    s = scene(name, a, b, NIGHT, "none")
    s.add(sky(s, (0, "#07061a"), (.7, "#140f33"), (1, "#3b1747")))
    behind = put(s, f'<g opacity=".5">{skyline(s, 1090, 160, 420, fill="#121031", lit=.12)}</g>')
    s.anim(behind, {"scale": 1.25}, {"scale": 1}, 0, s.dur, "sine.inOut", "960 1090")
    light, g = window(s, 330, 300)
    wax, flame, c = candle(s, wax_h, 6)
    i = put(s, g + f'<g transform="translate(-95 77)">{c}</g>', 0, 0, tag="home")
    s.anim(i, {"x": 960, "y": 850, "scale": size}, {"x": 960, "y": 890, "scale": far_away}, 0, s.dur, "power1.in")
    pulse(s, light, [a + k * 1.952 for k in range(8)], .82, 1, 1.4)
    fade_in(s, .35)


home("escucha", 57.2, 65.55, 46, 1.12, .45)


# ---------- Los coros: la ciudad manda ----------
SIGNS = [("TACOS", PINK, 190, 850, 0), ("BAR", CYAN, 470, 760, 1), ("24 H", WARM, 740, 890, 0), ("HOTEL", VIOLET, 1130, 780, 1), ("CINE", CYAN, 1400, 850, 0),
         ("BAILE", PINK, 1660, 790, 0), ("ABIERTO", WARM, 330, 930, 0), ("CAFÉ", CYAN, 950, 800, 0), ("AMOR", PINK, 1840, 880, 0)]


def chorus(name, a, b, level, flips, win, ride=False):
    """level 1..3: cuánta ciudad hay. flips: tramos donde el mundo queda al revés."""
    s = scene(name, a, b, NIGHT, "none")
    hot = {1: "#7a2468", 2: "#b02c6b", 3: "#ff4f6d"}[level]
    s.add(sky(s, (0, "#07061a"), (.55, "#22124a"), (.85, hot), (1, "#ff8a5c" if level == 3 else hot)))
    times, strong = beats(s), beats(s, gap=.42)
    halo = put(s, glow(s, [CYAN, PINK, WARM][level - 1], 1000, 0, 0, .5), 960, 980); pulse(s, halo, strong, .45, 1, .4)
    for k in range(level * 2):               # reflectores
        i = put(s, f'<path d="M0 0L-90 -1300H90Z" fill="{[CYAN, PINK, VIOLET][k % 3]}" opacity=".10"/>', 200 + k * 1500 / max(1, level * 2 - 1), 1000)
        s.sway(i, {"rotation": -32 + 9 * k}, {"rotation": 26 - 7 * k}, 2.93 + .4 * k, "0 0")
    low = put(s, "", tag="none")
    keep = len(s.svg)
    lit_city(s, 1000, 150 + 50 * level, 330 + 90 * level, times)
    light, g = window(s, 70, 88); s.add(f'<g transform="translate({win[0]} {win[1]})">{g}</g>')
    down = "".join(s.svg[keep:]); del s.svg[keep:]
    floor = put(s, down, tag="city")
    drift_x = 46 if ride else 0
    if ride:
        s.anim(floor, {"x": drift_x, "scale": 1.06}, {"x": -drift_x}, 0, s.dur, "none", "960 1000")
    roof = put(s, f'<g transform="scale(1 -1)">{skyline(s, 0, 170, 330, fill="#191645", edge=CYAN, lit=.6, lights=(CYAN, PINK, WARM))}</g>', 0, -10, tag="roof")
    s.anim(roof, {"y": -480}, {"y": -470}, 0, .1)
    for f0, f1 in flips:
        s.to(floor, {"y": 330}, s.t(f0), .5, "power3.inOut"); s.to(roof, {"y": 0}, s.t(f0), .5, "back.out(1.2)")
        s.to(floor, {"y": 0}, s.t(f1), .45, "power3.inOut"); s.to(roof, {"y": -480}, s.t(f1), .45, "power3.in")
    shade_top(s, .38)
    for n, (text, c, x, y, v) in enumerate(SIGNS[:3 * level]):
        i = put(s, sign(text, c, 40, bool(v)), x, y, tag="sign"); pulse(s, i, strong[n % 3::3], .7, 1, .8)
        for f0, f1 in flips:
            s.to(i, {"y": 330}, s.t(f0), .5, "power3.inOut"); s.to(i, {"y": 0}, s.t(f1), .45, "power3.inOut")
    street(s); traffic(s, 1030, 3 + 3 * level)
    flash = put(s, f'<rect x="-60" y="-60" width="2040" height="1200" fill="{PALE}"/>'); s.anim(flash, {"opacity": .75}, {"opacity": 0}, 0, .35)
    return s


chorus("coro-uno", 65.4, 89.75, 1, [(71.4, 73.7)], (840, 935))

# ---------- 7. El plato: cena y desayuno ----------
s = scene("plato", 89.6, 97.7, "#24101f", "none")
s.add(sky(s, (0, "#1a0d22"), (1, "#40203a")))
dawn = put(s, sky(s, (0, "#ff9d6b"), (1, "#ffd9a0"))); s.anim(dawn, {"opacity": 0}, {"opacity": .85}, s.t(92.5), 1.6, "sine.inOut")
plate = glow(s, WARM, 620, 0, 0, .4) + '<circle r="430" fill="#d9cfe0"/><circle r="418" fill="#f6eef8"/><circle r="292" fill="none" stroke="#c9b9d4" stroke-width="7"/>'
plate += "".join(f'<rect x="-4" y="-402" width="8" height="{44 if k%3==0 else 22}" fill="#7d6a90" transform="rotate({k*30})"/>' for k in range(12))
put(s, plate, 960, 1010, tag="plate")
for kind, wd, h, a0, a1, col in (("fork", 66, 330, -40, 320, "#5d4f78"), ("knife", 50, 392, 60, 60 + 360 * 4, "#3f3560")):   # cubiertos: manecillas del reloj
    i = put(s, tower(s.rng, kind, wd, h, fill=col, edge=SHADE, lit=0), 960, 1010, tag="hand"); s.anim(i, {"rotation": a0}, {"rotation": a1}, 0, s.dur, "power1.inOut", "0 0")
s.add(f'<circle cx="960" cy="1010" r="17" fill="{PINK}"/>')
s.add(sky(s, (0, "#1a0d22", .75), (.45, "#1a0d22", .6), (.66, "#1a0d22", 0)))
fade_in(s, .25)

# ---------- 8. Las luces lo abrazan ----------
s = scene("amante", 97.5, 105.5, NIGHT, "none")
s.add(sky(s, (0, "#0b0626"), (.6, "#4a1a63"), (1, "#c2366f")))
for k in range(46):
    c = s.rng.choice([PINK, WARM, CYAN, VIOLET, PALE]); r = s.rng.uniform(26, 92)
    x, y = s.rng.uniform(-40, 1960), s.rng.uniform(80, 1040)
    i = put(s, f'<circle r="{r:.0f}" fill="{c}" opacity=".16"/><circle r="{r:.0f}" fill="none" stroke="{c}" stroke-opacity=".5" stroke-width="3"/>', x, y, tag="bokeh")
    s.anim(i, {"x": 0, "y": 0, "scale": .5}, {"x": (900 - x) * .3, "y": (860 - y) * .3, "scale": 1.25}, 0, s.dur, "sine.inOut", "0 0")
near = put(s, glow(s, WARM, 640, 0, 0, .7), 900, 830); s.anim(near, {"scale": .4}, {"scale": 1.25}, 0, 7, "sine.out", "0 0")
s.add(sky(s, (0, NIGHT, .55), (.6, NIGHT, .45), (.8, NIGHT, 0)))
street(s)
arms = "".join(_person(f"M{q*18} -128L{q*96} -196L{q*150} -262L{q*166} -250L{q*116} -176L{q*30} -92Z", WARM) for q in (-1, 1))
back = arms + _person("M-34 -130Q-38 -150 -10 -152H10Q38 -150 34 -130L30 -30L36 34H-36L-30 -30Z", WARM) + _person("M-28 20L-32 150H-8L0 40L8 150H32L28 20Z", WARM) + _person("M-9 -150V-164a27 27 0 1 1 18 0V-150Z", WARM)
i = put(s, back, 900, 868, .88, "him"); s.anim(i, {"scale": .92, "rotation": -2}, {"scale": 1.04, "rotation": 2}, 0, s.dur, "sine.inOut", "0 0")
fade_in(s, .25)

# ---------- 9. El reflejo en el charco ----------
s = scene("reflejo", 105.4, 120.2, NIGHT, "none")
s.add(sky(s, (0, "#07061a"), (.55, "#1c1346"), (.74, "#5c1f60"), (.75, "#0a0920"), (1, "#1a1245")))
s.add(f'<g opacity=".7">{skyline(s, 800, 150, 340, fill="#15133a", lit=.2)}</g>')
s.add(f'<ellipse cx="760" cy="960" rx="700" ry="112" fill="#2b1a5e"/><ellipse cx="760" cy="960" rx="700" ry="112" fill="none" stroke="{CYAN}" stroke-opacity=".55" stroke-width="4"/>')
s.add(f'<g opacity=".5" transform="translate(0 1640) scale(1 -.85)">' + "".join(f'<rect x="{x}" y="{y}" width="9" height="{h}" fill="{c}" opacity=".6"/>' for x, y, h, c in ((300, 750, 110, PINK), (470, 760, 130, CYAN), (1080, 745, 120, WARM), (1240, 760, 90, PINK))) + "</g>")
man, g = walker(s, PINK, BEAT, walking=False); i = put(s, g, 760, 838, .82, "him")
man, g = walker(s, CYAN, BEAT, walking=False); r = put(s, f'<g transform="scale(1 -.72)" opacity=".75">{g}</g>', 760, 1050, .82, "mirror")
s.anim(i, {"scaleX": 1}, {"scaleX": -1}, s.t(113.0), .45, "power2.inOut", "0 0")       # él se voltea; su reflejo no
s.sway(r, {"skewX": -2}, {"skewX": 3}, 1.4, "0 0")
for k in range(16):
    i = put(s, f'<ellipse rx="70" ry="15" fill="none" stroke="{PALE}" stroke-width="3"/>', s.rng.uniform(180, 1330), s.rng.uniform(900, 1015), tag="ring")
    dur = s.rng.uniform(1.1, 1.8); at = s.rng.uniform(0, 1.6)
    s.anim(i, {"scale": .05, "opacity": .8}, {"scale": 1.3, "opacity": 0}, at, dur, "power1.out", "0 0", repeat=int((s.dur - at) / dur))
for k in range(34):
    i = put(s, f'<path d="M0 0L-10 74" stroke="#9fb4ff" stroke-opacity=".35" stroke-width="3"/>', s.rng.uniform(0, 1950), 0, tag="rain")
    dur = s.rng.uniform(.5, .8); s.anim(i, {"y": -120}, {"y": 1120}, s.rng.uniform(0, .7), dur, repeat=int(s.dur / dur))
shade_top(s, .45); fade_in(s, .25)

home("escucha-dos", 120.0, 128.55, 26, .85, .3)
chorus("coro-dos", 128.4, 152.55, 2, [(134.2, 136.4), (149.8, 152.4)], (610, 925))


# ---------- 12. La azotea ----------
def rooftop(name, a, b, turn_at, off_at=None):
    s = scene(name, a, b, NIGHT, "none")
    s.add(sky(s, (0, "#07061a"), (.5, "#25124d"), (.9, "#a32c69"), (1, "#ff7a59")))
    lit_city(s, 1090, 200, 420, beats(s, gap=.42))
    shade_top(s, .5)
    light, g = window(s, 120, 150); s.add(f'<g transform="translate(1300 860)">{g}</g>')
    s.add(f'<path d="M-60 940H760V1140H-60Z" fill="#0c0a1f"/><path d="M-60 938H770" stroke="{PINK}" stroke-width="6" opacity=".8"/><g transform="translate(130 940)">{tower(s.rng, "shaker", 120, 150, fill="#141031", lit=0)}</g>')
    stand, g = s.group(walker(s, PINK, BEAT, walking=False)[1])
    i = put(s, g, 560, 805, .9, "him")
    s.anim(i, {"scaleX": 1}, {"scaleX": -1}, s.t(turn_at), .3, "power2.inOut", "0 0")
    if off_at:
        s.to(i, {"opacity": 0}, s.t(turn_at) + .5, .12)
        w = put(s, walker(s, PINK, BEAT)[1], tag="leave"); s.anim(w, {"x": 560, "y": 805, "scaleX": -0.9, "scaleY": 0.9, "opacity": 0}, {"opacity": 1}, s.t(turn_at) + .5, .12)
        s.to(w, {"x": -240}, s.t(turn_at) + .6, 3.4)
        s.to(light, {"opacity": .25}, s.t(off_at), .05); s.to(light, {"opacity": .8}, s.t(off_at) + .12, .05); s.to(light, {"opacity": 0}, s.t(off_at) + .28, .08)
    fade_in(s, .25)
    return s


rooftop("azotea", 152.4, 161.3, 159.0)

# ---------- 13. El solo: la carretera de luces ----------
s = scene("carretera", 161.15, 178.6, NIGHT, "none")
s.add(sky(s, (0, "#07061a"), (.4, "#2a1258"), (.5, "#ff4f6d"), (.505, "#0a0819"), (1, "#0f0b26")))
cool = put(s, sky(s, (0, "#04121f"), (.4, "#0d3a6b"), (.5, CYAN), (.505, "#0a0819"), (1, "#0f0b26"))); s.anim(cool, {"opacity": 0}, {"opacity": 1}, s.t(169.9), .25)
strong = beats(s, gap=.42)
sun = put(s, glow(s, PINK, 760, 0, 0, .7), 960, 540); pulse(s, sun, strong, .4, 1, .4)
s.add(f'<g opacity=".9">{skyline(s, 545, 40, 120, fill="#120f2f", lit=.1)}</g>')
s.add(f'<path d="M930 543H990L2300 1300H-380Z" fill="#0b091c"/>' + tube("M930 543L-380 1300M990 543L2300 1300", PINK, 7))
def toward(inner, at, dur, reps):
    i = put(s, inner, 960, 543, tag="fly"); s.anim(i, {"scale": .012, "opacity": 1}, {"scale": 5}, at, dur, "power3.in", "0 0", repeat=reps)
for k in range(8):
    toward(f'<path d="M-9 34H9L12 62H-12Z" fill="{WARM}"/>', k * .244, 1.952, 7)
kinds = ["bottle", "fork", "glass", "shaker", "knife", "box"]
for k in range(12):
    side = 1 if k % 2 else -1
    toward(f'<g transform="translate({side*250} 60)">{tower(s.rng, kinds[k % 6], 120, 420, edge=[PINK, CYAN, VIOLET][k % 3], lit=.6)}</g>', k * .325, 3.904, 3)
for k, (text, c) in enumerate((("TACOS", PINK), ("BAR", CYAN), ("CINE", WARM), ("HOTEL", VIOLET), ("BAILE", PINK), ("24 H", CYAN))):
    toward(f'<g transform="translate({(-1 if k % 2 else 1)*150} -70)">{sign(text, c, 34)}</g>', .4 + k * .651, 3.904, 3)
flash = put(s, f'<rect x="-60" y="-60" width="2040" height="1200" fill="{PALE}"/>'); s.anim(flash, {"opacity": .8}, {"opacity": 0}, 0, .4)

# ---------- 14. La mesa vista desde el cielo ----------
s = scene("mapa", 178.45, 193.4, NIGHT, "none")
s.add(sky(s, (0, "#0a0822"), (1, "#160d38")))
grid = "".join(tube(f"M-1500 {k*230}H1500", VIOLET if k % 2 else PINK, 5) + tube(f"M{k*230} -1500V1500", CYAN if k % 2 else VIOLET, 5) for k in range(-6, 7))
for gx in range(-6, 6):
    for gy in range(-6, 6):
        x, y = gx * 230 + 115, gy * 230 + 115
        if s.rng.random() < .3:         # plazas que son platos
            c = s.rng.choice([WARM, PINK, CYAN])
            grid += f'<g transform="translate({x} {y})">{glow(s, c, 120, 0, 0, .45)}<circle r="78" fill="#efe6f5"/><circle r="52" fill="none" stroke="#b9a6cc" stroke-width="5"/><circle r="16" fill="{c}"/></g>'
        else:
            grid += "".join(f'<rect x="{x-78+a*82}" y="{y-78+b*82}" width="70" height="70" rx="6" fill="{TOWER}" stroke="{VIOLET}" stroke-opacity=".5" stroke-width="3"/><rect x="{x-60+a*82}" y="{y-60+b*82}" width="14" height="14" fill="{s.rng.choice([WARM, CYAN, "#1c1a45"])}"/>' for a in (0, 1) for b in (0, 1))
grid += f'<g transform="translate(-345 115) rotate(24)">{tower(s.rng, "fork", 90, 400, fill="#4b3f78", edge=PALE, lit=0)}</g><g transform="translate(575 345) rotate(-32)">{tower(s.rng, "knife", 70, 460, fill="#4b3f78", edge=PALE, lit=0)}</g>'
cars = ""
for k in range(26):
    across, lane = k % 2, s.rng.randint(-5, 5) * 230 + s.rng.choice((-12, 12))
    i, g = s.group(f'<circle r="24" fill="{WARM}" opacity=".25"/><circle r="9" fill="{PALE}"/>', *((0, lane) if across else (lane, 0)), tag="car"); cars += g
    way = s.rng.choice((-1, 1)); dur = s.rng.uniform(4, 7); ax = "x" if across else "y"
    s.anim(i, {ax: -1500 * way}, {ax: 1500 * way}, 0, dur, repeat=int(s.dur / dur))
light, g = window(s, 70, 88)
cam = put(s, grid + cars + f'<g transform="translate(115 115)">{glow(s, WARM, 230, 0, 0, .8)}<rect x="-80" y="-80" width="160" height="160" fill="#3a1d2c"/>{g}</g>', 960, 540, tag="cam")
s.anim(cam, {"scale": 2.6, "rotation": -18}, {"scale": .85, "rotation": 22}, 0, s.dur, "sine.inOut", "0 0")
fade_in(s, .3); fade_out(s, 192.4, .95)

# ---------- 15. De rodillas otra vez, bajo un farol ----------
s = scene("farol", 193.2, 213.95, SHADE, "none")
s.add(sky(s, (0, "#04030d"), (1, "#130d2b")))
s.add(f'<g opacity=".35">{skyline(s, 1000, 120, 300, fill="#0e0c24", lit=.06)}</g>')
light, g = window(s, 46, 58); s.add(f'<g transform="translate(1500 850)">{g}</g>')
street(s)
cone = put(s, f'<path d="M620 700L380 1000H880Z" fill="{WARM}" opacity=".2"/>{glow(s, WARM, 420, 620, 720, .5)}<ellipse cx="630" cy="1003" rx="260" ry="16" fill="{WARM}" opacity=".35"/>', tag="cone")
s.anim(cone, {"opacity": 0}, {"opacity": 1}, 1.6, .08)
for at, o in ((1.8, .2), (1.95, 1), (12.4, .3), (12.5, 1), (17.6, .2), (17.75, .9), (19.2, .15), (19.4, .7), (20.2, .1)):
    s.to(cone, {"opacity": o}, at, .06)
s.add('<path d="M330 1000V728Q330 690 372 690H620" fill="none" stroke="#2f2a5c" stroke-width="12"/><rect x="580" y="684" width="78" height="16" rx="8" fill="#fff4fa"/>')
k = put(s, kneeling(WARM), 640, 1000, .84, "kneel"); s.sway(k, {"rotation": 0}, {"rotation": 4}, 3, "0 0")
fade_in(s, 1.5)

# ---------- 16-17. Último coro ----------
chorus("coro-tres", 213.8, 234.95, 3, [(225.0, 227.2)], (560, 915))
chorus("coro-cuatro", 234.8, 246.4, 3, [(240.6, 242.8)], (1265, 930), ride=True)

# ---------- 18. Calma ----------
rooftop("hoy-no", 246.25, 257.0, 250.5, 254.45)

# ---------- 19. Amanece ----------
s = scene("amanece", 256.8, 276.608, NIGHT, "none")
s.add(sky(s, (0, "#0b0a24"), (.6, "#3a1a56"), (1, "#a32c69")))
dawn = put(s, sky(s, (0, "#40356e"), (.55, "#e0788a"), (1, "#ffd39a"))); s.anim(dawn, {"opacity": 0}, {"opacity": 1}, 1, 15, "sine.inOut")
sunrise = put(s, glow(s, "#fff0c4", 620, 0, 0, .9), 620, 1080); s.anim(sunrise, {"y": 260, "opacity": 0}, {"y": -60, "opacity": 1}, 4, 14, "sine.out")
st = s.rng.getstate(); s.add(skyline(s, 1110, 300, 560, part="wall", fill="#1b1740"))
for n in range(3):                       # la ciudad se apaga por partes
    s.rng.setstate(st)
    i = put(s, skyline(s, 1110, 300, 560, part="lights", lights=((WARM,), (CYAN,), (PINK,))[n], lit=.2)); s.to(i, {"opacity": 0}, 2.5 + n * 2.6, 1.2)
for n, (text, c, x, y, v) in enumerate(SIGNS[:6]):
    i = put(s, sign(text, c, 46, bool(v)), x, y - 90, tag="sign"); at = 1.6 + n * 1.35
    s.anim(i, {"opacity": 1}, {"opacity": .3}, at, .05); s.to(i, {"opacity": 1}, at + .1, .05); s.to(i, {"opacity": 0}, at + .25, .1)
light, g = window(s, 130, 164, someone=False); s.to(light, {"opacity": 0}, 0, .02)
s.add(f'<g transform="translate(960 690)"><rect x="-150" y="-170" width="300" height="640" fill="#17132f" stroke="{VIOLET}" stroke-opacity=".4" stroke-width="4"/>{g}</g>')
for k in range(3):                       # humo de la vela
    i = put(s, f'<path d="M0 0C-26 -40 26 -76 0 -120C-22 -156 18 -186 0 -226" fill="none" stroke="{PALE}" stroke-opacity=".55" stroke-width="6" stroke-linecap="round"/>', 960, 640, tag="smoke")
    s.anim(i, {"y": 30, "scaleY": .2, "opacity": 0}, {"y": -60, "scaleY": 1, "opacity": .7}, 1 + k * 4.6, 2.4, "sine.out", "0 0"); s.to(i, {"y": -170, "opacity": 0}, 3.4 + k * 4.6, 2.6, "sine.in")
fade_in(s, .4); fade_out(s, 274.6, 1.9)

publish(ROOT / "video", scenes)
