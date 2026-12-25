"""Ciudad de noche con neón: edificios hechos de cubiertos y vasos, siluetas y luces. Ver references/art.md."""
import math

from .paper import H, W, Scene, canvas, publish  # noqa: F401

NIGHT, DUSK, TOWER, SHADE = "#0b0a1f", "#1d1440", "#1c1a45", "#07060f"
PINK, CYAN, WARM, VIOLET, PALE = "#ff3d81", "#2de2e6", "#ffb454", "#8b5cff", "#fff4fa"
KINDS = ("bottle", "glass", "shaker", "fork", "knife", "box")


def glow(sc, color, r, x=0, y=0, power=.6):
    """Halo suave sin filtros: barato de renderizar."""
    ref = f"{sc.name}-halo{color[1:]}{int(power * 100)}"
    defs = ""
    if ref not in sc.__dict__.setdefault("halos", set()):
        sc.halos.add(ref)
        defs = (f'<radialGradient id="{ref}"><stop offset="0" stop-color="{color}" stop-opacity="{power}"/>'
                f'<stop offset=".45" stop-color="{color}" stop-opacity="{power * .3:.3f}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    return f'{defs}<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{ref})"/>'


def sky(sc, *stops, y0=-60, y1=1140):
    """Degradado vertical a cuadro completo: sky(s, (0, "#000"), (1, "#408"))."""
    i = sc.id("sky")
    marks = "".join(f'<stop offset="{at}" stop-color="{c}" stop-opacity="{a[0] if a else 1}"/>' for at, c, *a in stops)
    return (f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="{y0}" x2="0" y2="{y1}">{marks}</linearGradient>'
            f'<rect x="-60" y="-60" width="{W + 120}" height="{H + 120}" fill="url(#{i})"/>')


def tube(d, color, w=8):
    """Trazo de neón."""
    return "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-opacity="{o}" stroke-width="{w * k:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
                   for c, o, k in ((color, .12, 5), (color, .25, 2.6), (color, 1, 1), (PALE, .9, .35)))


def sign(text, color, size=54, vertical=False):
    """Letrero de neón corto. Es decorado: no compite con la letra."""
    a = f'text-anchor="middle" font-size="{size}" style="font-family:\'Nunito\',sans-serif;font-weight:900" data-layout-ignore'
    rows = list(text) if vertical else [text]
    wide = size * (1.15 if vertical else .72 * len(text) + .6)
    tall = size * (1.02 * len(rows) + .45)
    r = f"M{-wide/2:.0f} {-tall/2:.0f}H{wide/2:.0f}V{tall/2:.0f}H{-wide/2:.0f}Z"
    out = f'<path d="{r}" fill="{SHADE}" opacity=".85"/>' + tube(r, color, size * .07)
    for n, row in enumerate(rows):
        y = -tall / 2 + size * (1.02 * n + 1.05)
        out += f'<text {a} y="{y:.0f}" fill="none" stroke="{color}" stroke-opacity=".3" stroke-width="{size*.16:.1f}">{row}</text><text {a} y="{y:.0f}" fill="{PALE}">{row}</text>'
    return out


def _outline(kind, w, h):
    """Silueta parada en y=0 y las zonas donde caben ventanas (x0, x1, y0, y1)."""
    a = w / 2
    if kind == "bottle":
        n = w * .17
        return (f"M{-a} 0V{-h*.55:.0f}C{-a} {-h*.68:.0f} {-n} {-h*.68:.0f} {-n} {-h*.78:.0f}V{-h}H{n}V{-h*.78:.0f}C{n} {-h*.68:.0f} {a} {-h*.68:.0f} {a} {-h*.55:.0f}V0Z",
                [(-a, a, -h * .55, 0), (-n, n, -h * .95, -h * .74)])
    if kind == "glass":
        n = w * .07
        return (f"M{-a*.7:.0f} 0Q{-n} {-h*.02:.0f} {-n} {-h*.08:.0f}V{-h*.4:.0f}C{-a*1.1:.0f} {-h*.46:.0f} {-a*1.1:.0f} {-h*.75:.0f} {-a*.8:.0f} {-h}H{a*.8:.0f}C{a*1.1:.0f} {-h*.75:.0f} {a*1.1:.0f} {-h*.46:.0f} {n} {-h*.4:.0f}V{-h*.08:.0f}Q{n} {-h*.02:.0f} {a*.7:.0f} 0Z",
                [(-a * .72, a * .72, -h * .95, -h * .52)])
    if kind == "shaker":
        return (f"M{-a} 0L{-a*.72:.0f} {-h*.76:.0f}C{-a*.72:.0f} {-h*1.04:.0f} {a*.72:.0f} {-h*1.04:.0f} {a*.72:.0f} {-h*.76:.0f}L{a} 0Z",
                [(-a * .72, a * .72, -h * .74, 0)])
    if kind == "fork":
        n, d = w * .15, f"M{-w*.15:.1f} 0V{-h*.55:.0f}C{-a} {-h*.6:.0f} {-a} {-h*.66:.0f} {-a} {-h}"
        step = w / 7
        for k in range(1, 7):
            x = -a + k * step
            d += f"H{x:.1f}V{-h*.74:.0f}" if k % 2 else f"H{x:.1f}V{-h}"
        return d + f"H{a}C{a} {-h*.66:.0f} {a} {-h*.6:.0f} {n:.1f} {-h*.55:.0f}V0Z", [(-n, n, -h * .54, 0)]
    if kind == "knife":
        return (f"M{-a*.6:.0f} 0V{-h*.38:.0f}H{-a}V{-h*.8:.0f}Q{-a} {-h*.96:.0f} {a*.6:.0f} {-h}V0Z", [(-a * .6, a * .55, -h * .36, 0), (-a, a * .55, -h * .8, -h * .42)])
    return f"M{-a} 0V{-h}H{-a*.1:.0f}V{-h*1.1:.0f}H{a*.1:.0f}V{-h}H{a}V0Z", [(-a, a, -h, 0)]


def tower(rng, kind, w, h, fill=TOWER, edge=VIOLET, lit=.4, lights=(WARM, "#ffe2a8", CYAN), part="all"):
    """Un edificio con forma de cubierto, botella o vaso. part: "wall" solo el cuerpo, "lights" solo las ventanas."""
    d, zones = _outline(kind, w, h)
    wall = f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-opacity=".55" stroke-width="3" stroke-linejoin="round"/>'
    rows = {c: "" for c in lights}
    for x0, x1, y0, y1 in zones:
        cols = max(1, int((x1 - x0 - 10) // 24))
        pad = (x1 - x0 - cols * 24 + 10) / 2
        for c in range(cols):
            for r in range(int((y1 - y0 - 24) // 32)):
                if rng.random() < lit:
                    rows[rng.choice(lights)] += f"M{x0+pad+c*24:.0f} {y0+16+r*32:.0f}h14v18h-14z"
    lamps = "".join(f'<path d="{p}" fill="{c}" opacity=".85"/>' for c, p in rows.items() if p)
    return {"all": wall + lamps, "wall": wall, "lights": lamps}[part]


def skyline(sc, y, low=180, high=520, x0=-40, x1=W + 40, **look):
    """Fila de edificios-cubierto a todo lo ancho, parados en y."""
    out, x, last = "", x0, None
    while x < x1:
        kind = sc.rng.choice([k for k in KINDS if k != last]); last = kind
        w = sc.rng.uniform(70, 110) if kind in ("fork", "knife") else sc.rng.uniform(120, 210)
        out += f'<g transform="translate({x + w/2:.0f} {y})">{tower(sc.rng, kind, round(w), round(sc.rng.uniform(low, high)), **look)}</g>'
        x += w + sc.rng.uniform(-6, 26)
    return out


def pulse(sc, i, times, low=.35, high=1, fall=.3):
    """Enciende el elemento en cada golpe (segundos de la canción) y lo deja bajar."""
    first = True
    for t in times:
        if sc.start <= t < sc.end - fall:
            sc.anim(i, {"opacity": high}, {"opacity": low}, sc.t(t), fall, "power1.out", now=first)
            first = False


def _person(d, rim):
    return f'<path d="{d}" fill="{SHADE}" stroke="{rim}" stroke-width="3" stroke-opacity=".9" stroke-linejoin="round"/>'


HEAD = "M-6 -146V-160C-30 -172 -30 -206 0 -212C24 -214 34 -200 32 -186L38 -176L31 -174Q30 -158 14 -160V-146Z"
COAT = "M-32 -126Q-34 -148 -8 -150H14Q34 -146 34 -122L30 14H-32Z"


def walker(sc, rim=PINK, step=.44, walking=True):
    """Él, de perfil y hacia la derecha; la cadera en 0,0 y los pies en y=150."""
    def limb(a, b, bend_a, bend_b):
        shin, g = sc.group(_person("M-14 -6H14L12 62L32 70V76H-13Z", rim), 0, 74, tag="shin")
        thigh, out = sc.group(_person("M-22 -8H22L15 80H-15Z", rim) + g, tag="leg")
        if walking:
            sc.sway(thigh, {"rotation": a}, {"rotation": b}, step, "0 0")
            sc.sway(shin, {"rotation": bend_a}, {"rotation": bend_b}, step, "0 0")
        return out

    def arm(a, b):
        i, g = sc.group(_person("M-10 -4H10L9 60L20 104H4L-10 62Z", rim), 0, -128, tag="arm")
        if walking:
            sc.sway(i, {"rotation": a}, {"rotation": b}, step, "0 0")
        return g
    body = arm(-22, 24) + limb(26, -26, 34, 4) + limb(-26, 26, 4, 34) + _person(HEAD, rim) + _person(COAT, rim) + arm(24, -22)
    return sc.group(body, tag="man")


def kneeling(rim=PINK):
    """Él de rodillas, hacia la derecha; las rodillas en y=0."""
    return (_person("M22 -88L20 0H-96V-20H-20L-26 -88Z", rim) +
            f'<g transform="translate(-4 -84) rotate(10)">{_person("M2 -140V-154C-20 -166 -20 -198 8 -204C32 -206 42 -192 40 -178L46 -168L39 -166Q38 -150 22 -152V-140Z", rim)}{_person("M-28 -120Q-30 -142 -4 -144H18Q38 -140 36 -116L28 8H-32Z", rim)}'
            f'{_person("M-4 -122H16L30 -66L70 -46L64 -32L14 -52Z", rim)}</g>')


def seated(rim=WARM):
    """Ella, sentada hacia la izquierda; el asiento en y=0 y los pies en y=120."""
    chair = f'<path d="M-40 6H52V-150M-34 6V120M48 6V120" fill="none" stroke="{SHADE}" stroke-width="13" stroke-linecap="round"/><path d="M-40 1H46V-150" fill="none" stroke="{rim}" stroke-opacity=".5" stroke-width="3"/>'
    return (chair + _person("M26 -146C52 -156 62 -110 50 -72C38 -60 16 -70 10 -92Z", rim) +
            _person("M34 -92Q40 -20 38 2H-64L-70 108H-94L-92 -26Q-60 -32 -12 -30L-8 -84Q10 -104 34 -92Z", rim) +
            _person("M14 -98l2 -16a27 27 0 1 1 20 0l-2 18z", rim) + _person("M4 -82L-34 -38L-84 -46L-86 -58L-40 -58L0 -100Z", rim))


def candle(sc, tall, r=15):
    """Vela con llama viva; la base en 0,0. Devuelve (id de la cera, id de la llama, dibujo)."""
    flame, fg = sc.group(glow(sc, WARM, 330, 0, -26, .5) + f'<path d="M0 -66C16 -38 17 -22 0 -8C-17 -22 -16 -38 0 -66Z" fill="{WARM}"/><path d="M0 -44C8 -28 8 -20 0 -12C-8 -20 -8 -28 0 -44Z" fill="{PALE}"/>', 0, 0, tag="flame")
    sc.sway(flame, {"scaleX": .92, "rotation": -4}, {"scaleX": 1.08, "rotation": 5}, .37, "0 0")
    wax, wg = sc.group(f'<path d="M{-r} 0V{-tall}H{r}V0Z" fill="#f7e6cf"/><path d="M{-r} {-tall}q{r*.3:.0f} {tall*.4:.0f} {r*.6:.0f} 0" fill="#d8b98f"/>', tag="wax")
    return wax, flame, f'<ellipse rx="{r*2.4}" ry="7" fill="#c98f4a"/>{wg}<g transform="translate(0 {-tall})">{fg}</g>'


def window(sc, w=150, h=190, someone=True):
    """La ventana de la casa. Devuelve (id de la luz, dibujo)."""
    a, b = w / 2, h / 2
    who = f'<g transform="translate({w*.16:.0f} {b*.5:.0f}) scale({w/330:.2f})">{seated("#7a3d12")}</g><rect x="{-a}" y="{b*.52:.0f}" width="{w*.5:.0f}" height="6" fill="{SHADE}"/>' if someone else ""
    light, g = sc.group(glow(sc, WARM, w * 2.1, 0, 0, .55) + f'<rect x="{-a}" y="{-b}" width="{w}" height="{h}" fill="{WARM}"/><rect x="{-a}" y="{-b}" width="{w}" height="{h*.45:.0f}" fill="#ffd694"/>{who}', tag="light")
    dark = f'<rect x="{-a}" y="{-b}" width="{w}" height="{h}" fill="#15122e"/>'
    frame = f'<path d="M{-a} {-b}H{a}V{b}H{-a}ZM0 {-b}V{b}M{-a} {-b*.1:.0f}H{a}" fill="none" stroke="#2c1a2e" stroke-width="{max(4, w*.05):.0f}"/><rect x="{-a-10}" y="{b}" width="{w+20}" height="{max(6, w*.07):.0f}" fill="#4a3150"/>'
    return light, dark + g + frame


def traffic(sc, y, n, t0=0, colors=(PINK, WARM, CYAN), speed=(1.0, 2.2)):
    """Luces de coches que cruzan el cuadro."""
    for _ in range(n):
        c, long, way = sc.rng.choice(colors), sc.rng.uniform(120, 340), sc.rng.choice((1, -1))
        i, g = sc.group(f'<rect x="{-long/2:.0f}" y="-9" width="{long:.0f}" height="18" rx="9" fill="{c}" opacity=".22"/><rect x="{-long/2:.0f}" y="-3" width="{long:.0f}" height="6" rx="3" fill="{c}"/>', 0, y + sc.rng.uniform(-16, 34), tag="car")
        sc.add(g)
        dur, at = sc.rng.uniform(*speed), t0 + sc.rng.uniform(0, 1.6)
        sc.anim(i, {"x": -400 if way > 0 else W + 400}, {"x": W + 400 if way > 0 else -400}, at, dur, repeat=max(0, int((sc.dur - at) / dur)))
