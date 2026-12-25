import json
import re

import numpy as np
import soundfile as sf
from test_check import make_doc

from lyricvideo.kinetic import build_kinetic
from lyricvideo.neon import KINDS, Scene, glow, pulse, skyline, tower, walker
from lyricvideo.rhythm import hits


def test_glow_style_draws_a_neon_tube_in_each_color():
    doc = make_doc([[("hola", 1, 1.5, .9), ("ciudad", 1.5, 2.4, .9)]])
    plain = build_kinetic(doc, {}, (1920, 1080))
    neon = build_kinetic(doc, {"glow": ["#ff3d81", "#2de2e6"], "strong": ["l001w02"]}, (1920, 1080))
    assert "stroke=" not in plain
    assert 'stroke="#ff3d81"' in neon and 'stroke="#2de2e6"' in neon


def test_hits_finds_the_drum(tmp_path):
    rate, rng = 22050, np.random.default_rng(1)
    audio = np.zeros(rate * 6)
    truth = np.arange(.5, 5.6, .5)
    for t in truth:
        n = int(t * rate)
        audio[n:n + 1500] += rng.normal(size=1500) * np.exp(-np.arange(1500) / 250)
    sf.write(tmp_path / "a.wav", audio * .3, rate)
    found = hits(tmp_path / "a.wav", 1.2, 5.2)
    assert len(found) == len([t for t in truth if 1.2 <= t < 5.2])
    assert all(min(abs(truth - f)) < .04 for f in found)


def test_scenes_are_repeatable_and_ids_unique(tmp_path):
    (tmp_path / "compositions").mkdir()
    out = []
    for _ in range(2):
        s = Scene("urbe", 10, 20, "#000", "none")
        s.add(glow(s, "#ff0000", 200, 5, 5)); s.add(glow(s, "#ff0000", 90, 9, 9))
        s.add(skyline(s, 900)); fig, g = walker(s); s.add(g); pulse(s, fig, [11, 12, 25])
        for kind in KINDS:
            s.add(tower(s.rng, kind, 120, 400))
        s.write(tmp_path)
        out.append((tmp_path / "compositions/urbe.html").read_text())
    assert out[0] == out[1]
    ids = re.findall(r'\bid="([^"]+)"', out[0])
    assert len(ids) == len(set(ids))
    moved = set(re.findall(r'"#(urbe-[a-z]+\d+)"', out[0]))
    assert moved <= set(ids)
    assert json.dumps({"opacity": 1}) in out[0] and len(s.js) < 40       # el golpe fuera de la escena no cuenta
