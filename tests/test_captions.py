import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_check import make_doc

from lyricvideo.captions import DEFAULT_STYLE, build_captions, line_windows, write_captions
from lyricvideo.ingest import ingest
from lyricvideo.video import create_video

HD = (1920, 1080)


def doc_of(*spans):
    return make_doc([[(f"p{i}", a, b, .9)] for i, (a, b) in enumerate(spans)])


def test_line_enters_before_it_is_sung_and_leaves_after():
    assert line_windows(doc_of((5, 7))) == [{"id": "l001", "enter": 4.7, "active": 5, "exit": 7.8, "preview": None}]


def test_first_line_never_starts_at_zero():
    assert line_windows(doc_of((0.05, 2)))[0]["enter"] == 0.05
    assert line_windows(doc_of((0.2, 2)))[0]["enter"] == 0.1


@pytest.mark.parametrize("spans", [[(5, 7), (7.1, 9)], [(5, 7), (6.8, 9)], [(5, 7), (7.6, 9)]])
def test_consecutive_lines_never_overlap_nor_start_late(spans):
    a, b = line_windows(doc_of(*spans))
    assert a["exit"] <= b["enter"] <= b["active"]


def test_line_stays_until_its_last_word_when_there_is_room():
    a, b = line_windows(doc_of((5, 7), (7.1, 9)))
    assert a["exit"] == 7


def test_instrumental_gap_has_no_text():
    a, b = line_windows(doc_of((5, 7), (17, 19)))
    assert a["exit"] == 7.8 and b["enter"] == 16.7 and b["preview"] is None


def test_next_line_is_previewed_when_it_is_close():
    a, b = line_windows(doc_of((5, 7), (10, 12)))
    assert b["preview"] == a["enter"]


def fills(html):
    return {m[0]: (float(m[1]), float(m[2])) for m in re.findall(r'\["(l\d+w\d+)", ([\d.]+), ([\d.]+)\]', html)}


def test_word_fill_uses_exact_times():
    html = build_captions(make_doc([[("sol", 1.25, 2.5, 1), ("mar", 2.5, 2.52, 1)]]), DEFAULT_STYLE, HD)
    assert fills(html)["l001w01"] == (1.25, 1.25)
    assert fills(html)["l001w02"] == (2.5, 0.08)       # mínimo visible, mismo inicio


def test_text_is_escaped():
    html = build_captions(make_doc([[('¿Tú&<yo>"así"?', 1, 2, 1)]]), DEFAULT_STYLE, HD)
    assert "¿Tú&amp;&lt;yo&gt;" in html and "<yo>" not in html


def test_section_style_overrides_base():
    doc = doc_of((1, 2), (3, 4))
    doc["sections"].append({"id": "s02", "label": "Coro", "start": 3, "end": 4})
    doc["lines"][1]["section"] = "s02"
    html = build_captions(doc, {**DEFAULT_STYLE, "sung": "#111111", "sections": {"s02": {"sung": "#ff0000"}}}, HD)
    first, second = (re.search(rf'id="cap-{i}"[^>]*', html)[0] for i in ("l001", "l002"))
    assert "#111111" in first and "#ff0000" in second


def test_every_line_is_a_clip_with_unique_id():
    html = build_captions(doc_of((1, 2), (3, 4), (5, 6)), DEFAULT_STYLE, HD)
    ids = re.findall(r'\bid="([^"]+)"', html)
    assert len(ids) == len(set(ids))
    assert len(re.findall(r'id="cap-l\d+" class="clip', html)) == 3


def test_long_line_uses_smaller_type_and_vertical_even_smaller():
    def size(text, frame):
        html = build_captions(make_doc([[(text, 1, 2, 1)]]), DEFAULT_STYLE, frame)
        return float(re.search(r"font-size:([\d.]+)px", html)[1])

    assert size("sol", HD) == DEFAULT_STYLE["size"]
    long = "palabras larguísimas " * 4
    assert size(long, (1080, 1920)) < size(long, HD) < DEFAULT_STYLE["size"]


@pytest.fixture
def project(tone, tmp_path):
    p = ingest(str(tone("a.wav")), tmp_path / "out")
    p.lyrics_json.write_text(json.dumps(doc_of((0.5, 1.5))))
    p.data["style"] = "bedoy"
    p.save()
    return p


def fake_init(argv, **kwargs):
    folder = Path(kwargs["cwd"]) / argv[argv.index("init") + 1]
    folder.mkdir()
    (folder / "index.html").write_text("andamio")
    return SimpleNamespace(returncode=0, stdout="", stderr="")


def test_video_has_song_captions_and_duration(project):
    folder = create_video(project, vertical=False, run=fake_init)
    index = (folder / "index.html").read_text()
    assert folder.name == "video" and (folder / "assets/song.wav").exists()
    assert 'id="song"' in index and 'src="assets/song.wav"' in index
    assert re.search(r'data-duration="2(\.0+)?"', index) and 'data-width="1920"' in index
    assert 'data-composition-src="compositions/captions.html"' in index
    assert (folder / "compositions/captions.html").exists()


def test_vertical_video_is_a_separate_project(project):
    folder = create_video(project, vertical=True, run=fake_init)
    index = (folder / "index.html").read_text()
    assert folder.name == "video-vertical"
    assert 'data-width="1080"' in index and 'data-height="1920"' in index


def test_video_command_never_overwrites_scenes(project):
    folder = create_video(project, vertical=False, run=fake_init)
    (folder / "index.html").write_text("mi arte")
    style = folder / "captions.style.json"
    style.write_text(json.dumps({"sung": "#abcdef"}))
    (folder / "compositions/captions.html").write_text("viejo")
    create_video(project, vertical=False, run=fake_init)
    assert (folder / "index.html").read_text() == "mi arte"
    assert "#abcdef" in (folder / "compositions/captions.html").read_text()


def test_broken_style_file_is_user_error(project):
    from lyricvideo.project import UserError

    folder = create_video(project, vertical=False, run=fake_init)
    (folder / "captions.style.json").write_text("{mal")
    with pytest.raises(UserError, match="captions.style.json"):
        write_captions(project, vertical=False)


def test_fill_avoids_clip_path_which_can_render_black():
    html = build_captions(doc_of((1, 2)), DEFAULT_STYLE, HD)
    assert "clip-path" not in html and "clipPath" not in html
