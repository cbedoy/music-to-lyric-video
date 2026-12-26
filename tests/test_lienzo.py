import json
import re
import shutil

import numpy as np
import pytest
import soundfile as sf

from lyricvideo.lienzo import World, jumps, sound
from lyricvideo.rhythm import tempo

MOVIE = """
function escena(t) { const e = { t, x: 100 + t * 10, vivo: parado(t) }; if (t >= SALTO) e.x += 400; return e; }
function dibuja(t) { escucha(t); }
"""


@pytest.fixture
def song(tmp_path):
    rate, rng = 22050, np.random.default_rng(3)
    a = np.zeros(rate * 14)
    for t in np.arange(.7, 13.5, .6):
        n = int(t * rate)
        a[n:n + 1200] += rng.normal(size=1200) * np.exp(-np.arange(1200) / 220)
    (tmp_path / "audio").mkdir()
    (tmp_path / "video/arte").mkdir(parents=True)
    (tmp_path / "video/compositions").mkdir()
    sf.write(tmp_path / "audio/song.wav", a * .3, rate)
    sf.write(tmp_path / "audio/vocals.wav", a * .1, rate)
    return tmp_path


def world(song, jump):
    movie = song / "video/arte/mundo.js"
    movie.write_text(MOVIE.replace("SALTO", str(jump)))
    return World("mundo", 0, 6, movie, titles=[{"text": "Uno & dos", "top": 200, "size": 90, "in": 1, "out": 3}])


def test_tempo_finds_beat_and_first_hit(song):
    beat, first = tempo(song / "audio/song.wav", 0, 14)
    assert beat == pytest.approx(.6, abs=.004)
    assert ((first - .7 + .3) % .6) - .3 == pytest.approx(0, abs=.05)


def test_sound_has_every_frame_and_silence_is_zero(song):
    data = sound(song / "audio/song.wav", 2)
    assert data.shape[0] >= 60 and data.shape[1] == 10
    assert data[3].max() < 20 < data[22].max()


def test_world_is_repeatable_and_complete(song):
    out = []
    for _ in range(2):
        world(song, 99).write(song / "video")
        out.append((song / "video/compositions/mundo.html").read_text())
    assert out[0] == out[1]
    assert "Uno &amp; dos" in out[0] and 'window.__timelines["mundo"]' in out[0]
    assert not re.search(r"Math\.random|Date\.now", out[0])
    assert json.loads(re.search(r"const AUDIO = (\{.*?\});", out[0])[1])["fps"] == 30


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
def test_jumps_reports_only_the_sudden_change(song):
    world(song, 99).write(song / "video")
    assert jumps(song / "video/compositions/mundo.html", 6) == []
    world(song, 3).write(song / "video")
    found = jumps(song / "video/compositions/mundo.html", 6)
    assert [(round(f["at"], 1), f["what"]) for f in found] == [(3.0, "x")]


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
def test_finished_example_still_runs_with_the_kit(song):
    from pathlib import Path
    movie = Path(__file__).parents[1] / "examples/lienzo-al-pasar/mundo.js"
    World("mundo", 0, 226, movie).write(song / "video")
    assert jumps(song / "video/compositions/mundo.html", 226) == []


@pytest.mark.skipif(not shutil.which("node"), reason="sin node")
def test_jumps_measures_against_the_range_and_skips_marked_values(song):
    movie = song / "video/arte/mundo.js"
    movie.write_text("function escena(t) { return { lejos: (t - 3) * 200, _oculto: t > 2 ? 900 : 0 }; }\nfunction dibuja(t) {}")
    World("mundo", 0, 6, movie).write(song / "video")
    assert jumps(song / "video/compositions/mundo.html", 6) == []
