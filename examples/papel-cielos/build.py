"""El cuento de papel. Correr: music-to-lyric-video art PROYECTO"""
import math
import random
from pathlib import Path

from lyricvideo.paper import *

scenes = []
def scene(*a):
    s = Scene(*a); scenes.append(s); return s


# ---------- 1. La portada y el libro que se abre ----------
s = scene("portada", 0, 16.2, "#2b2036", "none")
s.add(f'<ellipse cx="960" cy="560" rx="1050" ry="640" fill="#4a3350" opacity=".55"/><ellipse cx="960" cy="540" rx="680" ry="430" fill="#7b5158" opacity=".35"/>')
pages = "".join(cut(f"M{-2+k*5} {-300+k*4} H{452+k*5} V{318+k*4} H{-2+k*5}Z", c, 4, 6, .2) for k, c in enumerate(["#d8c7a5", "#e6d8b9", CREAM]))
inside = pages + f'<g transform="translate(232 0)">' + cloud(s.rng, 360, 110, MIST) + '</g>'
cover = cut("M0 -322 H470 Q486 -322 486 -306 V326 Q486 342 470 342 H0Z", BLUE, 14, 18, .4) + f'<path d="M26 -296H460V316H26Z" fill="none" stroke="{AMBER}" stroke-width="5" stroke-dasharray="14 10"/>'
cover += f'<g transform="translate(243 -150)">{letters("CIELOS", 78, CREAM)}</g><g transform="translate(243 -92)">{letters("QUE", 44, AMBER)}</g><g transform="translate(243 -14)">{letters("LLORAN", 72, CREAM)}</g><g transform="translate(243 268)">{letters("INSITE", 34, AMBER, 6)}</g>'
wl, wlf = wing(s, 5, 200, 50, 110, 5); wr, wrf = wing(s, 5, -20, -50, 110, 5)
cover += f'<g transform="translate(243 138)">{wl}{wr}{drop(26, CORAL)}</g>'
back = cut("M0 -322 H-470 Q-486 -322 -486 -306 V326 Q-486 342 -470 342 H0Z", BLUE, 6, 18, .4) + cut("M0 -300 H-452 V318 H0Z", CREAM, 0, 0, 0)
cid, cg = s.group(cover, tag="cover"); bid, bg = s.group(back, tag="back")
book, g = s.group(cut("M-6 -322 H470 Q486 -322 486 -306 V326 Q486 342 470 342 H-6Z", "#1f2f5c", 20, 26, .45) + inside + bg + cg, 960, 530, tag="book")
s.add(g)
s.anim(book, {"x": -243, "scale": .86, "rotation": -5}, {"x": -243, "scale": 1.12, "rotation": 1}, 0, 9.3, "sine.inOut", "0 0")
s.anim(cid, {"scaleX": 1}, {"scaleX": 0}, 9.4, .75, "power2.in", "0 0")
s.anim(bid, {"scaleX": 0}, {"scaleX": 1}, 10.15, .85, "power2.out", "0 0")
s.to(book, {"x": -40, "rotation": 0}, 9.4, 1.7, "power2.inOut", "0 0")
for k in range(9):          # las nubes saltan del libro
    i, g = s.group(cloud(s.rng, s.rng.uniform(300, 720), s.rng.uniform(90, 200), s.rng.choice([SLATE, MIST, BLUE, NIGHT])), 960 + s.rng.uniform(-640, 640), 560 + s.rng.uniform(-380, 420))
    s.add(g); s.anim(i, {"scale": 0, "y": 160, "rotation": s.rng.uniform(-30, 30)}, {"scale": 1, "y": 0, "rotation": 0}, 11.0 + k * .28, .9, "back.out(1.5)", "0 0")
s.to(book, {"scale": 3.4}, 13.2, 2.9, "power2.in", "0 0")
for k in range(5):
    i, g = s.group(feather(s.rng.uniform(70, 120), CREAM), tag="fl"); s.add(g)
    s.anim(i, {"x": 150 + k * 400, "y": -120, "rotation": -40}, {"x": 40 + k * 430, "y": 1200, "rotation": 160}, k * 1.5, 8.5, "sine.inOut")

# ---------- 2. El vuelo y el sol ----------
s = scene("vuelo", 15.4, 36.3, BLUE, "bottom")
s.add(f'<path d="M-60 -60H1980V420Q960 640 -60 420Z" fill="{NIGHT}" opacity=".7"/>')
rays = "".join(f'<g transform="rotate({k*22.5})">{cut("M-34 -190 L0 -"+str(330 if k%2 else 400)+" L34 -190Z", CORAL if k%2 else "#f08a4b", 4, 6, .2)}</g>' for k in range(16))
ray, rg = s.group(rays, tag="rays")
sun, g = s.group(rg + cut("M-210 0a210 210 0 1 0 420 0a210 210 0 1 0 -420 0", AMBER) + '<path d="M-150 0a150 150 0 1 0 300 0a150 150 0 1 0 -300 0" fill="none" stroke="#e79a35" stroke-width="7" stroke-dasharray="26 18"/>', 1800, 110, tag="sun")
s.add(g); s.sway(ray, {"rotation": 0}, {"rotation": 150}, 21, "0 0")
s.anim(sun, {"y": -760, "scale": .7}, {"y": -330, "scale": .8}, s.t(24.0), 4.2, "power2.out", "0 0")
s.to(sun, {"y": -40, "scale": 1.25}, s.t(30.6), 1.6, "power3.inOut", "0 0")
drift(s, cloud(s.rng, 900, 210, SLATE), 1500, 420, 700, 440); drift(s, cloud(s.rng, 620, 150, SLATE), 520, 260, -200, 250)
fig, plumes = girl(s)
fly, fg = s.group(fig, tag="fly")
path, g = s.group(fg, tag="path"); s.add(g)
s.sway(fly, {"y": -22, "rotation": -5}, {"y": 26, "rotation": 5}, 1.9, "0 0")
s.anim(path, {"x": -420, "y": 900, "scale": .62, "rotation": -4}, {"x": 1500, "y": 850, "scale": .62, "rotation": -8}, .2, 7.6, "none", "0 0")
s.to(path, {"x": 2350, "y": 560, "scale": .8, "rotation": -20}, s.t(23.8), 1.3, "power1.in", "0 0")
fig, plumes = girl(s)
fly, fg = s.group(fig, tag="fly"); path, g = s.group(fg, tag="path"); s.add(g)
s.sway(fly, {"y": -22, "rotation": -5}, {"y": 26, "rotation": 5}, 1.9, "0 0")
s.anim(path, {"x": -560, "y": 560, "scale": 1.25, "rotation": -8}, {"x": 420, "y": 880, "scale": .8, "rotation": -4}, s.t(24.6), 2.0, "power1.out", "0 0")
s.to(path, {"x": 1240, "y": 900, "scale": .8, "rotation": -10}, s.t(26.7), 3.6, "sine.inOut", "0 0")
s.to(path, {"x": 1600, "y": 830, "scale": .85, "rotation": -34}, s.t(30.3), 2.6, "power1.inOut", "0 0")
for k, i in enumerate(plumes):       # el sol deshace las alas, pluma por pluma
    s.to(i, {"x": s.rng.uniform(-420, 200), "y": s.rng.uniform(500, 1000), "rotation": s.rng.uniform(-260, 260), "opacity": 1}, s.t(32.0) + k * .16, 2.6, "power1.in")
s.to(path, {"y": 1700, "x": 1380, "rotation": 130}, s.t(34.2), 1.9, "power2.in", "0 0")
s.add(bank(s.rng, 960, 60, SLATE, 8)); 
i, g = s.group(bank(s.rng, 1035, 50, MIST, 10), tag="b"); s.add(g); s.sway(i, {"x": -80}, {"x": 90}, 9)
drift(s, cloud(s.rng, 760, 120, MIST), 2100, 1050, -200, 1040)

# ---------- 3. La caída entre las páginas ----------
s = scene("caida", 35.8, 46.7, INK, "bottom")
tones = [NIGHT, BLUE, SLATE, MIST, CREAM, "#c9b894"]
n, life = 13, 5.2
for k in range(n):
    pts = [(math.cos(a) * (430 + s.rng.uniform(-45, 45)) * 1.5, math.sin(a) * (430 + s.rng.uniform(-45, 45))) for a in [2 * math.pi * j / 34 for j in range(34)]]
    hole = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts) + "Z"
    d = "M-1500 -1100H1500V1100H-1500Z " + hole
    fill = [BLUE, "#34497f", NIGHT, "#4a3350", BLUE, SLATE, "#5b3f5e"][k % 7]
    i, g = s.group(f'<path d="{d}" fill-rule="evenodd" transform="translate(0 16)" fill="#050918" opacity=".4"/><path d="{d}" fill-rule="evenodd" fill="{fill}" stroke="#fff" stroke-opacity=".25" stroke-width="3"/>', 960, 540, tag="hole")
    s.svg.insert(0, g)               # las nuevas quedan detrás
    at = -3.6 + k * 1.05
    a0 = .12; full = 3.1
    if at < 0:
        f = -at / life; now = a0 * (full / a0) ** f
        s.anim(i, {"scale": now, "rotation": -9 * (1 - f)}, {"scale": full, "rotation": 9}, 0, life + at, "power2.in" if f < .3 else "power1.in", "0 0")
    else:
        s.anim(i, {"scale": a0, "rotation": -9}, {"scale": full, "rotation": 9}, at, life, "power2.in", "0 0")
fig, _ = girl(s, wings=3, flap=16)
i, g = s.group(fig, tag="fall"); s.add(g)
s.anim(i, {"x": 1640, "y": -260, "scale": .8, "rotation": 100}, {"x": 1560, "y": 830, "scale": .7, "rotation": 235}, .5, 5.2, "sine.out", "0 0")
s.to(i, {"x": 1420, "y": 900, "scale": .12, "rotation": 420}, 5.7, 5.0, "sine.in", "0 0")
for k in range(12):
    i, g = s.group(feather(s.rng.uniform(80, 170), CREAM), tag="fl"); s.add(g); x = s.rng.choice([s.rng.uniform(40, 380), s.rng.uniform(1500, 1880)])
    s.anim(i, {"x": x, "y": 1200, "rotation": 0}, {"x": x + s.rng.uniform(-90, 90), "y": -200, "rotation": s.rng.uniform(-300, 300)}, k * .75, s.rng.uniform(2.2, 3.6), "none")


# ---------- 4 y 7. La cama de nubes; vuelve más llena de lluvia ----------
def bed(name, start, end, storm, enter):
    s = scene(name, start, end, NIGHT if not storm else "#161f45", enter)
    stars(s, 16 if not storm else 5, 420)
    m, g = s.group(moon(120), 1610, 215, tag="moon"); s.add(g)
    s.sway(m, {"rotation": -7, "y": -8}, {"rotation": 6, "y": 10}, 4.2, "0 0")
    for k, (x, y, w) in enumerate([(230, 150, 620), (980, 70, 820), (1700, 330 if storm else 420, 520)][:3 if storm else 2]):
        i, g = s.group(cloud(s.rng, w, w * .23, BLUE if k % 2 else SLATE), x, y, tag="c"); s.add(g); s.sway(i, {"x": -35}, {"x": 45}, 5 + k)
    rain(s, 20 if not storm else 42, 1.0, s.dur - .3, [MIST, SLATE, "#a9c2e6"], (11, 20) if not storm else (13, 27), True, (2.4, 3.8) if not storm else (1.3, 2.3))
    s.add(bank(s.rng, 930, 60, BLUE, 8))
    fig, _ = girl(s, wings=2, flap=2, asleep=True)
    i, g = s.group(cloud(s.rng, 900, 120, "#b9cae6") + f'<g transform="translate(150 -98) scale(.86) rotate(4)">{fig}</g>' + f'<g transform="translate(0 28)">{cloud(s.rng, 980, 74, MIST)}</g>', 1290 if not storm else 700, 1010, tag="bed", s=.95)
    s.add(g); s.sway(i, {"y": 0, "rotation": -1}, {"y": -16, "rotation": 1.4}, 2.9 if not storm else 1.9, "0 0")
    if storm:                        # el agua sube
        for k, c in enumerate([SLATE, MIST]):
            w, g = s.group(wave(1035 + k * 34, 26, 380, c, k * 170), tag="w"); s.add(g)
            s.anim(w, {"y": 190, "x": 0}, {"y": -20, "x": -760 + k * 1100}, 0, s.dur, "none")
    else:
        i, g = s.group(bank(s.rng, 1020, 60, SLATE, 9), tag="b"); s.add(g); s.sway(i, {"x": -70}, {"x": 70}, 8)
    return s
bed("cama", 46.1, 67.5, False, "top")

# ---------- 5. Instrumental: el barquito en el mar de papel ----------
s = scene("mar", 66.9, 80.0, NIGHT, "right")
s.add(f'<path d="M-60 -60H1980V520Q960 380 -60 520Z" fill="{INK}" opacity=".6"/>')
for k, (x, y, w) in enumerate([(260, 210, 700), (1120, 150, 900), (1760, 270, 620)]):
    i, g = s.group(cloud(s.rng, w, w * .25, [BLUE, SLATE, BLUE][k]), x, y, tag="c"); s.add(g); s.sway(i, {"x": 60}, {"x": -110}, 7 + k)
bolt = cut("M20 -20 L-60 190 L0 180 L-50 390 L90 130 L26 140 L90 -20Z", AMBER)
for at, x, sc_ in ((70.1, 620, 1.1), (73.4, 1420, 1.35), (76.6, 980, 1.5)):
    fl = s.id("flash"); s.add(f'<rect id="{fl}" x="-60" y="-60" width="2040" height="1200" fill="#c7d6f2" opacity="0"/>')
    s.anim(fl, {"opacity": .5}, {"opacity": 0}, s.t(at), .5, "power2.out", now=False)
    i, g = s.group(bolt, x, 210, sc_, tag="bolt"); s.add(g)
    s.anim(i, {"scaleY": 0, "opacity": 1}, {"scaleY": 1, "opacity": 1}, s.t(at), .14, "power3.out", "0 0"); s.to(i, {"opacity": 0}, s.t(at) + .55, .2)
rain(s, 30, .4, 12.8, [MIST, SLATE], (11, 20), False, (1.1, 1.8))
def sea(k, y, amp, ln, c, dirn):
    i, g = s.group(wave(y, amp, ln, c), tag="w"); s.add(g); s.anim(i, {"x": 0}, {"x": dirn * ln * 2}, 0, s.dur, "none")
    j = s.id("h"); s.svg[-1] = f'<g id="{j}">{s.svg[-1]}</g>'; s.sway(j, {"y": -24}, {"y": 26}, 2.1 + k * .4)
sea(0, 660, 70, 420, BLUE, 1); sea(1, 745, 80, 470, SLATE, -1)
fig, _ = girl(s, wings=2, flap=2, asleep=True)
boat = f'<g transform="translate(40 -120) scale(.7)">{fig}</g>' + cut("M-330 -110 L330 -110 L210 60 L-210 60Z", CREAM) + cut("M-330 -110 L-60 60 L-210 60Z", "#e0d2b4", 0, 0, 0) + cut("M330 -110 L60 60 L210 60Z", "#eee2c8", 0, 0, 0)
rock, g = s.group(boat, tag="rock"); s.sway(rock, {"rotation": -9, "y": 14}, {"rotation": 8, "y": -30}, 1.75, "0 60")
i, g = s.group(g, tag="boat"); s.add(g); s.anim(i, {"x": -420, "y": 720, "scale": 1}, {"x": 1240, "y": 700, "scale": 1.2}, .3, 8.6, "sine.inOut", "0 0"); s.to(i, {"x": 1420, "y": 890, "scale": 0.95}, s.t(75.9), 1.3, "sine.inOut")
sea(2, 850, 88, 520, MIST, 1); sea(3, 960, 70, 460, SLATE, -1)

# ---------- 6. La casa encendida ----------
s = scene("casa", 79.3, 97.5, "#1a2449", "bottom")
stars(s, 20, 520)
m, g = s.group(moon(150), 1500, 250, tag="moon"); s.add(g); s.sway(m, {"rotation": -5}, {"rotation": 6}, 4, "0 0")
for side in (-1, 1):                 # el cielo se cierra
    i, g = s.group(cloud(s.rng, 1100, 260, SLATE if side < 0 else BLUE), 1500 + side * 260, 330 + side * 30, tag="door"); s.add(g)
    s.anim(i, {"x": side * 1400}, {"x": 0}, s.t(81.7), 3.6, "power2.inOut")
hill = lambda y, c, a, b: cut(f"M-100 {H+100} L-100 {y} C400 {y-a} 700 {y+b} 1100 {y-20} S1700 {y-a} {W+100} {y+20} L{W+100} {H+100}Z", c, 0, -12)
def pop(markup, x, y, at, sc_=1, o="0 0"):
    i, g = s.group(markup, x, y, sc_, tag="pop"); s.add(g)
    s.anim(i, {"scaleY": 0, "skewX": 22}, {"scaleY": 1, "skewX": 0}, at, .9, "back.out(1.6)", o); return i
s.add(hill(880, BLUE, 70, 40))
tree = cut("M-12 0V-60H12V0Z", "#4b3440", 4, 5) + cut("M-80 -50 L0 -160 L80 -50Z", "#2f6a63") + cut("M-64 -110 L0 -220 L64 -110Z", "#3b7f74") + cut("M-46 -172 L0 -270 L46 -172Z", "#4a9487")
for k, (x, y, z) in enumerate([(90, 900, 1), (250, 915, .7), (1130, 920, .55), (1845, 915, 1.05), (1300, 925, .5)]): pop(tree, x, y, 1.0 + k * .16, z)
house = cut("M-190 0V-210H190V0Z", "#7a5872") + cut("M-230 -200 L0 -370 L230 -200Z", CORAL) + cut("M90 -300V-390H134V-268Z", "#a9483f") + cut("M-150 0V-140H-60V0Z", "#5a2f3d", 3, 4)
win = f'<path d="M10 -170H150V-60H10Z" fill="{AMBER}" stroke="#5a2f3d" stroke-width="8"/><path d="M80 -170V-60M10 -115H150" stroke="#5a2f3d" stroke-width="6"/>'
glow = s.id("glow"); s_house = f'<circle id="{glow}" cx="80" cy="-115" r="230" fill="{AMBER}" opacity=".18"/>' + house + win
pop(s_house, 1590, 950, 1.5, .82); s.sway(glow, {"opacity": .1}, {"opacity": .3}, 2.3)
s.add(hill(975, SLATE, 40, 30))
stool = cut("M-70 0H70V16H-70Z", "#8a5a44") + cut("M-52 16 L-62 90 H-46 L-36 16Z M52 16 L62 90 H46 L36 16Z", "#6f4636", 3, 4)
pop(stool, 560, 985, s.t(87.0)); pop(stool, 760, 990, s.t(87.5))
fig = cut("M-46 0 C-52 -96 -30 -128 0 -130 C30 -128 52 -96 46 0Z", CORAL) + cut("M0 -166m-34 0a34 34 0 1 0 68 0a34 34 0 1 0 -68 0", SKIN) + cut("M-40 -150 C-52 -214 50 -220 38 -158 C10 -186 -14 -182 -24 -140 C-28 -110 -44 -100 -52 -84 C-62 -110 -46 -124 -40 -150Z", "#5a2f3d", 2, 3)
pop(fig, 560, 984, s.t(88.4), 1.05)
fig2 = cut("M-52 0 C-58 -110 -34 -146 0 -148 C34 -146 58 -110 52 0Z", "#33507f") + cut("M0 -184m-36 0a36 36 0 1 0 72 0a36 36 0 1 0 -72 0", SKIN) + cut("M-38 -190 C-36 -236 44 -236 40 -186 C16 -206 -16 -206 -38 -190Z", "#2a2030", 2, 3)
pop(fig2, 760, 990, s.t(89.0), 1.05)
i, g = s.group(bank(s.rng, 1062, 20, BLUE, 14), tag="b"); s.add(g)

# ---------- 6b. Páginas que pasan ----------
s = scene("cuento", 96.9, 107.0, "#241c3a", "right")
s.add('<ellipse cx="960" cy="600" rx="1100" ry="560" fill="#4a3350" opacity=".5"/>')
s.add(cut("M960 150 C760 90 420 90 120 150 V950 C420 890 760 890 960 950 C1160 890 1500 890 1800 950 V150 C1500 90 1160 90 960 150Z", "#263a6e", 14, 22, .45))
s.add(cut("M960 170 C760 112 430 112 150 170 V925 C430 868 760 868 960 925Z", "#31497f", 0, 0, 0) + cut("M960 170 C1160 112 1490 112 1770 170 V925 C1490 868 1160 868 960 925Z", "#2c4275", 0, 0, 0))
s.add('<path d="M960 160V935" stroke="#0c1330" stroke-opacity=".6" stroke-width="10"/>')
def page_art(k):
    if k == 0: return f'<g transform="translate(400 330) scale(.8)">{moon(110)}</g><g transform="translate(400 700)">{cloud(s.rng, 520, 130, MIST)}</g>'
    if k == 1:
        f, _ = girl(s, 6, 9); return f'<g transform="translate(520 800) scale(.62) rotate(-8)">{f}</g>'
    if k == 2: return "".join(f'<g transform="translate({s.rng.uniform(80,720):.0f} {s.rng.uniform(230,840):.0f})">{star(s.rng.uniform(14,40))}</g>' for _ in range(12))
    return f'<g transform="translate(400 520)">{drop(110, MIST)}</g>'
for k, at in reversed(list(enumerate((98.6, 100.8, 102.6, 104.6)))):
    leaf = cut("M0 170 C200 112 530 112 810 170 V925 C530 868 200 868 0 925Z", ["#31497f", "#3a548d", "#2c4275", "#35508a"][k], 6, 8, .25)
    i, g = s.group(leaf + page_art(k), 960, 0, tag="leaf"); s.add(g)
    s.anim(i, {"scaleX": 1}, {"scaleX": 0}, s.t(at), .5, "power2.in", "0 0")
for k in range(16):
    i, g = s.group(star(s.rng.uniform(12, 26), s.rng.choice([AMBER, CREAM, CORAL])), tag="sp"); s.add(g)
    x = 960 + s.rng.uniform(-860, 860)
    s.anim(i, {"x": 960, "y": 900, "scale": 0, "rotation": 0}, {"x": x, "y": -90, "scale": 1.3, "rotation": 260}, .8 + k * .52, 3.4, "power1.out", "0 0")

bed("diluvio", 106.4, 132.7, True, "top")

# ---------- 8. La historia termina: la página se rasga y amanece ----------
s = scene("rasgadura", 132.1, 149.6, "#b8503f", "right")
s.add('<path d="M-60 560H1980V1140H-60Z" fill="#963a45"/><path d="M-60 760H1980V1140H-60Z" fill="#6d2a44"/>')
rays = "".join(f'<path d="M0 0L-60 -1500H60Z" transform="rotate({k*18})" fill="{AMBER}" opacity=".14"/>' for k in range(20))
i, g = s.group(rays, 960, 800, tag="rays"); s.add(g); s.anim(i, {"rotation": 0}, {"rotation": 60}, 0, s.dur, "none", "0 0")
s.add(f'<g transform="translate(960 800)">{cut("M-250 0a250 250 0 1 0 500 0a250 250 0 1 0 -500 0", "#d0592f")}</g>')
fig, _ = girl(s, 8, 12)
fly, g = s.group(fig, tag="fly"); s.sway(fly, {"rotation": -4}, {"rotation": 4}, 1.6, "0 0")
i, g = s.group(g, tag="rise"); s.add(g)
s.anim(i, {"x": 500, "y": 1500, "scale": .9, "rotation": -40}, {"x": 1030, "y": 900, "scale": .72, "rotation": -22}, s.t(138.0), 4, "power2.out", "0 0")
s.to(i, {"x": 1480, "y": -420, "scale": .9, "rotation": -50}, s.t(146.7), 2.3, "power2.in", "0 0")
rng = s.rng; tear = [(960 + rng.uniform(-46, 46) + 70 * math.sin(y / 170), y) for y in range(-80, H + 121, 30)]
edge = " L".join(f"{x:.0f} {y}" for x, y in tear)
for side, x0 in ((-1, -400), (1, W + 400)):
    d = f"M{x0} -80 L{edge} L{x0} {H+100}Z"
    fr = d.replace("M", "M", 1)
    inner = f'<path d="{d}" transform="translate({-side*26} 14)" fill="#1a0f22" opacity=".45"/><path d="{d}" transform="translate({-side*13} 0)" fill="{CREAM}"/><path d="{d}" fill="{NIGHT}"/>'
    for _ in range(9):
        a = rng.uniform(60, 830) if side < 0 else rng.uniform(1090, 1860)
        inner += f'<g transform="translate({a:.0f} {rng.uniform(60, 1000):.0f})">{drop(rng.uniform(14, 30), rng.choice([SLATE, MIST]))}</g>'
    inner += f'<g transform="translate({330 if side<0 else 1600} {960})">{cloud(rng, 560, 130, SLATE)}</g><g transform="translate({420 if side<0 else 1520} {150})">{cloud(rng, 600, 140, BLUE)}</g>'
    i, g = s.group(inner, tag="half"); s.add(g)
    s.anim(i, {"x": 0, "rotation": 0}, {"x": side * 90, "rotation": side * 1.2}, s.t(134.2), 1.9, "power2.inOut", f"960 {H}")
    s.to(i, {"x": side * 560, "rotation": side * 7}, s.t(142.6), 2.6, "power2.inOut", f"960 {H}")

# ---------- 9. El libro se cierra ----------
s = scene("cierre", 149.0, 171.925, "#2b2036", "bottom")
s.add('<ellipse cx="960" cy="560" rx="1050" ry="640" fill="#4a3350" opacity=".55"/><ellipse cx="960" cy="540" rx="680" ry="430" fill="#7b5158" opacity=".35"/>')
inside = pages + f'<g transform="translate(232 -40)">{moon(90)}</g><g transform="translate(232 170)">{cloud(s.rng, 360, 100, MIST)}</g>'
fig, _ = girl(s, 7, 0)
back = cut("M0 -322 H-470 Q-486 -322 -486 -306 V326 Q-486 342 -470 342 H0Z", BLUE, 6, 18, .4) + cut("M0 -300 H-452 V318 H0Z", CREAM, 0, 0, 0) + f'<g transform="translate(-210 20) scale(.62) rotate(-16)">{fig}</g>'
wl, _ = wing(s, 5, 200, 50, 110, 4); wr, _ = wing(s, 5, -20, -50, 110, 4)
cover = cut("M0 -322 H470 Q486 -322 486 -306 V326 Q486 342 470 342 H0Z", BLUE, 14, 18, .4) + f'<path d="M26 -296H460V316H26Z" fill="none" stroke="{AMBER}" stroke-width="5" stroke-dasharray="14 10"/><g transform="translate(243 10) scale(1.5)">{wl}{wr}{drop(26, CORAL)}</g>'
cid, cg = s.group(cover, tag="cover"); bid, bg = s.group(back, tag="back")
book, g = s.group(cut("M-6 -322 H470 Q486 -322 486 -306 V326 Q486 342 470 342 H-6Z", "#1f2f5c", 20, 26, .45) + inside + bg + cg, 960, 530, tag="book"); s.add(g)
s.anim(book, {"x": -20, "scale": 1.3, "rotation": 0}, {"x": 0, "scale": 1.12, "rotation": 0}, 0, 9.5, "sine.out", "0 0")
s.anim(bid, {"scaleX": 1}, {"scaleX": 0}, 10.2, .9, "power2.in", "0 0")
s.anim(cid, {"scaleX": 0}, {"scaleX": 1}, 11.1, 1.0, "power2.out", "0 0")
s.to(book, {"x": -243, "scale": 1, "rotation": -4}, 10.2, 2.4, "power2.inOut", "0 0")
rain(s, 9, .6, 9.0, [MIST, SLATE], (12, 20), False, (2.6, 3.6))
i, g = s.group(feather(190, CREAM), tag="last"); s.add(g)
s.anim(i, {"x": 500, "y": -160, "rotation": -30}, {"x": 1130, "y": 240, "rotation": 40}, 11.6, 3.0, "sine.inOut")
s.to(i, {"x": 760, "y": 560, "rotation": -35}, 14.6, 2.6, "sine.inOut"); s.to(i, {"x": 880, "y": 700, "rotation": -8}, 17.2, 1.9, "sine.out")
f = s.id("fade"); s.add(f'<rect id="{f}" x="-60" y="-60" width="2040" height="1200" fill="#0b0813" opacity="0"/>'); s.anim(f, {"opacity": 0}, {"opacity": 1}, s.dur - 2.2, 2.0, "power1.in", now=False)

publish(Path(__file__).resolve().parents[1], scenes)
print(len(scenes), "escenas")
