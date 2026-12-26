"""Recorridos completos: lo que se corrige es lo que se exporta."""
import json
import subprocess
from types import SimpleNamespace

import pytest
from test_captions import fake_init
from test_check import make_doc, voice_of
from test_lyrics_command import FakeEngine, project  # noqa: F401
from test_reference import candidate

from lyricvideo.approval import approve, require_approved
from lyricvideo.check import find_issues
from lyricvideo.lyrics import mark_instrumental, run_lyrics
from lyricvideo.project import UserError
from lyricvideo.reference import retime
from lyricvideo.signature import export, metadata
from lyricvideo.timing import Timed
from lyricvideo.video import create_video

SIGN = {"text": "Por Ana", "emojis": "", "author": "Ana", "links": {}}
FOUND = candidate("[x:y]\n[00:01.00]hola mundo\n[00:03.00]bello y claro")


def engine(heard="hola mundi bello y claro"):
    e = FakeEngine(heard)
    e.onset = lambda *a: None
    e.align_window = lambda *a: []
    return e


def renderer(seen):
    def render(argv, cwd, **kwargs):
        seen.append((cwd / "compositions/captions.html").read_text())
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:d=1",
                        argv[argv.index("--output") + 1]], check=True)
        return SimpleNamespace(returncode=0)
    return render


def test_export_uses_the_corrected_lyrics(project):  # noqa: F811
    run_lyrics(project, engine(), None, None)
    project.data["style"] = "bedoy"
    approve(project)
    create_video(project, False, run=fake_init)
    project.lyrics_txt.write_text("hola mundo\nbello y claro\n")
    run_lyrics(project, engine(), None, None)
    approve(project)
    seen = []
    export(project, False, SIGN, renderer(seen))
    assert "MUNDO" in seen[0] and "MUNDI" not in seen[0]


def test_detecting_again_never_loses_hand_corrections(project):  # noqa: F811
    run_lyrics(project, engine(), None, None)
    for mine in ("mi primera versión", "mi segunda versión"):
        project.lyrics_txt.write_text(mine)
        run_lyrics(project, engine(), None, None, detect=True, lookup=lambda d: [FOUND])
    kept = "".join(p.read_text() for p in project.root.glob("lyrics*.txt"))
    assert "primera" in kept and "segunda" in kept and "mundi" in kept


def test_an_unpublished_chorus_does_not_drag_the_lines_after_it():
    names = ["uno a", "dos b", "tres c", "cuatro d", "cinco e", "seis f"]
    starts = [0, 5, 10, 27, 32, 37]                            # 12 s de coro extra tras la tercera
    doc = make_doc([[(w, s + i, s + i + .8, .9) for i, w in enumerate(n.split())] for n, s in zip(names, starts)])
    ref = {"timed": True, "lines": [{"text": n, "start": i * 5, "end": i * 5 + 5} for i, n in enumerate(names)]}
    moved = retime(doc, ref, lambda *a: [], onset=lambda s, e: s)
    assert [l["start"] for l in moved["lines"]] == starts


def test_a_well_heard_line_is_not_moved():
    doc = make_doc([[("hola", 1, 1.5, .9)], [("bello", 6, 7, .9)], [("ya", 20, 21, .9)]])
    ref = {"timed": True, "lines": [{"text": t, "start": s, "end": s + 3} for t, s in (("hola", 1), ("bello", 14), ("ya", 20))]}
    assert retime(doc, ref, lambda *a: [Timed("bello", 14, 15, .9)])["lines"][1]["start"] == 6
    assert "phrase_time" in {i["code"] for i in find_issues(doc, voice_of(doc), reference=ref)}


def test_a_line_nobody_hears_is_reported_even_if_published():
    doc = make_doc([[("hola", 1, 1.5, .01), ("mundo", 1.5, 2, .01)]])
    ref = {"timed": True, "lines": [{"text": "hola mundo", "start": 1, "end": 4}]}
    assert "unmatched_line" in {i["code"] for i in find_issues(doc, voice_of(doc), reference=ref)}


def test_edited_text_needs_new_times_before_approval(project):  # noqa: F811
    run_lyrics(project, engine(), None, None)
    approve(project)
    project.lyrics_txt.write_text("otra letra")
    with pytest.raises(UserError, match="music-to-lyric-video lyrics"):
        require_approved(project)
    with pytest.raises(UserError, match="music-to-lyric-video lyrics"):
        approve(project)


def test_instrumental_song_gets_a_video_without_lyrics(project):  # noqa: F811
    with pytest.raises(UserError, match="--instrumental"):
        run_lyrics(project, engine(""), None, None)
    project.data["style"] = "bedoy"
    mark_instrumental(project)
    require_approved(project)
    folder = create_video(project, False, run=fake_init)
    assert "k-l0" not in (folder / "compositions/captions.html").read_text()


def test_instrumental_never_discards_existing_lyrics(project):  # noqa: F811
    run_lyrics(project, engine(), None, None)
    with pytest.raises(UserError):
        mark_instrumental(project)
    assert json.loads(project.lyrics_json.read_text())["lines"]


def test_credit_comes_from_the_published_song_when_the_file_name_says_nothing(project):  # noqa: F811
    project.data["title"] = "audio_final_2"
    run_lyrics(project, engine(), None, None, lookup=lambda d: [{**FOUND, "artistName": "Banda", "trackName": "Canción"}])
    tags = metadata(project, SIGN)
    assert tags["artist"] == "Banda" and tags["title"] == "Canción (Lyric Video)" and "Banda" in tags["copyright"]
    project.data.update(artist="Otra", track="Mía")
    assert metadata(project, SIGN)["artist"] == "Otra"
