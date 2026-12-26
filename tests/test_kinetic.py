import json
import math
import re

import pytest
from test_captions import fake_init, project  # noqa: F401
from test_check import make_doc

from lyricvideo.captions import DEFAULT_STYLE
from lyricvideo.kinetic import build_kinetic, camera_path, phrases, plan
from lyricvideo.video import create_video

HD, TALL = (1920, 1080), (1080, 1920)


def spread(text, start=1.0, step=0.5):
    return [(w, round(start + i * step, 3), round(start + (i + 1) * step - .02, 3), .9) for i, w in enumerate(text.split())]


SONG = make_doc([
    spread("ella vuela sobre montañas azules"),
    spread("y nadie la ve", 3.6),
    spread("baja despacio hasta la orilla del inmenso mar", 7.0),
    spread("luz", 20.0),
])


def ids(group):
    return [w["id"] for w in group]


def on_screen(box, cam, size):
    """Esquinas de una palabra vistas por la cámara."""
    a = math.radians(box["angle"])
    b = math.radians(cam["r"])
    for dx in (-box["w"] / 2, box["w"] / 2):
        for dy in (-box["h"] / 2, box["h"] / 2):
            x = box["x"] + dx * math.cos(a) - dy * math.sin(a) - cam["x"]
            y = box["y"] + dx * math.sin(a) + dy * math.cos(a) - cam["y"]
            yield (size[0] / 2 + cam["s"] * (x * math.cos(b) - y * math.sin(b)),
                   size[1] / 2 + cam["s"] * (x * math.sin(b) + y * math.cos(b)))


def test_lines_cut_mid_phrase_are_joined_when_short():
    doc = make_doc([spread("yo vi", 1), spread("volar la nube", 2)])
    assert [len(p) for p in phrases(doc, {})] == [5]


def test_a_pause_or_too_many_words_start_a_new_phrase():
    assert [len(p) for p in phrases(make_doc([spread("yo vi", 1), spread("volar", 4)]), {})] == [2, 1]
    long = phrases(make_doc([spread("a b c d e f g h i j k l m n", 1)]), {})
    assert len(long) > 1 and max(map(len, long)) <= 9


def test_forced_break_wins():
    doc = make_doc([spread("yo vi", 1), spread("volar la nube", 2)])
    assert [len(p) for p in phrases(doc, {"breaks": ["l002w02"]})] == [3, 2]


@pytest.mark.parametrize("size", [HD, TALL])
def test_every_word_appears_once_in_order(size):
    boxes = [b for shot in plan(SONG, {}, size) for b in shot["words"]]
    assert ids(boxes) == [w["id"] for line in SONG["lines"] for w in line["words"]]


@pytest.mark.parametrize("size", [HD, TALL])
def test_words_of_a_phrase_do_not_overlap(size):
    for shot in plan(SONG, {}, size):
        for block in shot["blocks"]:
            for i, a in enumerate(block):
                for b in block[i + 1:]:
                    apart_x = abs(a["lx"] - b["lx"]) >= (a["w"] + b["w"]) / 2 - .5
                    apart_y = abs(a["ly"] - b["ly"]) >= (a["h"] + b["h"]) / 2 - .5
                    assert apart_x or apart_y, (a["text"], b["text"])


@pytest.mark.parametrize("size", [HD, TALL])
def test_camera_shows_each_word_whole_and_upright_when_sung(size):
    for shot in plan(SONG, {}, size):
        cams = camera_path(shot, size)
        for word in shot["words"]:
            cam = [c for c in cams if c["t"] <= word["start"]][-1]
            assert (cam["r"] + word["angle"]) % 360 == 0
            for x, y in on_screen(word, cam, size):
                assert size[0] * .04 <= x <= size[0] * .96 and size[1] * .04 <= y <= size[1] * .96, word["text"]


def test_camera_moves_never_overlap():
    fast = make_doc([[(f"p{i}", 1 + i * .09, 1.08 + i * .09, .9) for i in range(9)]])
    for doc in (SONG, fast):
        for shot in plan(doc, {}, HD):
            cams = camera_path(shot, HD)
            assert all(a["t"] + a["d"] <= b["t"] + 1e-6 for a, b in zip(cams, cams[1:]))


def test_word_lands_on_its_sung_moment():
    html = build_kinetic(SONG, DEFAULT_STYLE, HD)
    enters = {m[0]: (float(m[1]), float(m[2])) for m in re.findall(r'\["(l\d+w\d+)", ([\d.]+), ([\d.]+)', html)}
    for line in SONG["lines"]:
        for w in line["words"]:
            start, duration = enters[w["id"]]
            assert start < w["start"] <= start + duration <= w["start"] + .25


def test_no_text_during_instrumental():
    third, last = plan(SONG, {}, HD)[-2:]
    assert third["exit"] < 13 and last["enter"] > 19


def test_shot_stays_until_its_last_word_was_sung():
    for shot in plan(SONG, {}, HD):
        assert shot["exit"] > shot["words"][-1]["start"] + .2


def test_long_note_gets_its_own_row():
    doc = make_doc([[("la", 1, 1.2, 1), ("noche", 1.2, 1.5, 1), ("cae", 1.5, 1.8, 1), ("eterna", 1.8, 5, 1)]])
    words = plan(doc, {}, HD)[0]["words"]
    assert words[-1]["size"] == max(w["size"] for w in words)
    assert all(w["ly"] != words[-1]["ly"] for w in words[:-1])


def test_next_phrase_turns_the_world():
    doc = make_doc([spread("ella vuela sobre montañas azules y nadie la"), spread("mira desde lejos", 6)])
    shot = plan(doc, {}, HD)[0]
    assert len(shot["blocks"]) == 2 and shot["blocks"][0][0]["angle"] != shot["blocks"][1][0]["angle"]
    assert plan(doc, {"turn": False}, HD)[0]["blocks"][1][0]["angle"] == 0


def test_ids_are_unique_and_text_is_escaped():
    html = build_kinetic(make_doc([[("¿tú&<yo>?", 1, 2, 1), ("mar,", 2, 3, 1)]]), DEFAULT_STYLE, HD)
    found = re.findall(r'\bid="([^"]+)"', html)
    assert len(found) == len(set(found))
    assert "¿TÚ&amp;&lt;YO&gt;?" in html and "MAR<" in html


def test_section_colors_apply():
    style = {**DEFAULT_STYLE, "sung": "#111111", "sections": {"s01": {"sung": "#ff0000"}}}
    html = build_kinetic(SONG, style, HD)
    assert "#ff0000" in html and "#111111" not in html


def test_kinetic_is_default_and_karaoke_is_an_option(project):  # noqa: F811
    folder = create_video(project, vertical=False, run=fake_init)
    captions = folder / "compositions/captions.html"
    assert 'class="cam"' in captions.read_text() and "data-motion-blur" in (folder / "index.html").read_text()
    (folder / "captions.style.json").write_text(json.dumps({"mode": "karaoke"}))
    create_video(project, vertical=False, run=fake_init)
    assert 'class="fill"' in captions.read_text()


def test_unknown_mode_is_user_error(project):  # noqa: F811
    from lyricvideo.project import UserError

    folder = create_video(project, vertical=False, run=fake_init)
    (folder / "captions.style.json").write_text(json.dumps({"mode": "baile"}))
    with pytest.raises(UserError, match="mode"):
        create_video(project, vertical=False, run=fake_init)


def test_only_one_automatic_key_word_per_phrase():
    held = [("sube", 1, 1.2, 1), ("noche", 1.2, 3, 1), ("hasta", 3, 3.2, 1), ("mañana", 3.2, 5.4, 1), ("y", 5.4, 5.5, 1),
            ("ya", 5.5, 5.6, 1), ("no", 5.6, 5.7, 1)]
    assert [w["text"] for w in plan(make_doc([held]), {}, HD)[0]["words"] if w["strong"]] == ["mañana"]
    chosen = plan(make_doc([held]), {"strong": ["l001w02"]}, HD)[0]["words"]
    assert [w["text"] for w in chosen if w["strong"]] == ["noche"]


def test_rows_fill_the_block_width():
    words = plan(make_doc([spread("ella vuela sobre montañas azules y nadie la ve")]), {}, HD)[0]["words"]
    for y in {w["ly"] for w in words}:
        row = [w for w in words if w["ly"] == y]
        assert max(w["lx"] + w["w"] / 2 for w in row) - min(w["lx"] - w["w"] / 2 for w in row) > 1400 * .8


def test_font_is_declared_in_css_where_the_compiler_finds_it():
    html = build_kinetic(SONG, {**DEFAULT_STYLE, "font": "League Gothic"}, HD)
    assert "font-family: 'League Gothic'" in html.split("</style>")[0]


def test_words_stay_inside_the_chosen_area():
    area = [10, 5, 90, 70]                     # izquierda, arriba, derecha, abajo, en % del cuadro
    for shot in plan(SONG, {"area": area}, HD):
        cams = camera_path(shot, HD)
        for word in shot["words"]:
            cam = [c for c in cams if c["t"] <= word["start"]][-1]
            for x, y in on_screen(word, cam, HD):
                assert 192 <= x <= 1728 and 54 <= y <= 756, word["text"]


@pytest.mark.parametrize("step", [.18, .3, .5])
def test_a_shot_is_gone_when_the_next_one_starts(step):
    """Frases pegadas, sin pausa: la toma vieja no puede encimarse con la nueva."""
    doc = make_doc([spread("uno dos tres cuatro cinco seis siete ocho", 1 + n * 8 * step, step) for n in range(9)])
    shots = plan(doc, {}, HD)
    assert len(shots) > 1
    for a, b in zip(shots, shots[1:]):
        assert a["exit"] <= b["words"][0]["start"] + .13
        assert a["words"][-1]["start"] < a["exit"] - a["leaving"]


def test_a_phrase_split_only_by_length_stays_in_one_shot():
    doc = make_doc([spread("ella vuela sobre montañas azules y"), spread("nadie la ve", 6), spread("a b c d e f g h i j k l", 8)])
    shots = plan(doc, {}, HD)
    together = [s for s in shots if any(w["id"] == "l003w01" for w in s["words"])]
    assert any(w["id"] == "l003w12" for w in together[0]["words"])


def test_quotes_are_not_shown_on_screen():
    assert build_kinetic(make_doc([[("“Perdón”,", 1, 1.5, .9), ('"ya"', 1.5, 2, .9)]]), {}, HD).count("&quot;") == 0


def test_vertical_lyrics_never_cover_the_signature_or_the_app_buttons():
    long = make_doc([spread("para en tu mente siempre estar"), spread("con el de alguien más", 9)])
    for shot in plan(long, DEFAULT_STYLE, TALL):
        for stop, box in ((s, b) for s in camera_path(shot, TALL)[-1:] for b in shot["blocks"][-1]):
            assert all(.05 * 1920 < y < .76 * 1920 for _, y in on_screen(box, stop, TALL))
    # una zona elegida a mano manda, y en horizontal nada cambia
    assert plan(long, {**DEFAULT_STYLE, "area": [0, 0, 100, 60]}, TALL)[0]["area"] == [0, 0, 100, 60]
    assert plan(long, DEFAULT_STYLE, HD)[0]["area"] == [0, 0, 100, 100]
