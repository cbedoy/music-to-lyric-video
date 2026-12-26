"""Fallas que encontró una sesión sin contexto al usar la skill."""
import copy
import json

import pytest
from test_check import make_doc
from test_lyrics_command import FakeEngine, project  # noqa: F401

from lyricvideo.kinetic import plan
from lyricvideo.lyrics import run_lyrics
from lyricvideo.moves import move_line
from lyricvideo.project import Project, UserError


def test_a_corrected_time_survives_running_lyrics_again(project):  # noqa: F811
    project.data["duration"] = 20
    run_lyrics(project, FakeEngine("hola mundo"), None, None)
    move_line(project, "l001", 4, None)
    words = json.loads(project.lyrics_json.read_text())["lines"][0]["words"]
    assert [w["start"] for w in words] == [4, 5] and words[1]["end"] == 5.5
    move_line(project, "l001", 4, 5)
    again = Project.load(project.root)
    again.data["steps"].pop("lyrics")
    line = run_lyrics(again, FakeEngine("hola mundo"), None, None)["lines"][0]
    assert line["start"] == 4 and line["end"] == 5 and line["words"][-1]["end"] == 5


def test_a_time_is_forgotten_when_that_line_changes(project):  # noqa: F811
    project.data["duration"] = 20
    run_lyrics(project, FakeEngine("hola mundo"), None, None)
    move_line(project, "l001", 4, None)
    project.lyrics_txt.write_text("adiós mundo\n")
    assert run_lyrics(project, FakeEngine("adiós mundo"), None, None)["lines"][0]["start"] == 1


@pytest.mark.parametrize("line, start, end", [("l099", 4, None), ("l001", 5, 4), ("l001", 9999, None)])
def test_impossible_times_are_refused(project, line, start, end):  # noqa: F811
    project.data["duration"] = 20
    run_lyrics(project, FakeEngine("hola mundo"), None, None)
    before = project.lyrics_json.read_text()
    with pytest.raises(UserError):
        move_line(project, line, start, end)
    assert project.lyrics_json.read_text() == before


def test_a_new_area_opens_a_new_shot():
    doc = make_doc([[("uno", 1, 1.4, .9), ("dos", 1.4, 2, .9)], [("tres", 2.6, 3, .9), ("cuatro", 3, 3.5, .9)]])
    other = copy.deepcopy(doc)
    other["lines"][1]["section"] = "s02"
    look = {"sections": {"s02": {"area": [0, 0, 40, 60]}}}
    assert len(plan(doc, look, (1920, 1080))) == 1
    shots = plan(other, look, (1920, 1080))
    assert [s["area"] for s in shots] == [[0, 0, 100, 100], [0, 0, 40, 60]]
    assert shots[0]["exit"] <= shots[1]["words"][0]["start"] + .12
