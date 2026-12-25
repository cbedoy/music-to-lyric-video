import json

import pytest
from test_check import make_doc, voice_of
from test_lyrics_command import FakeEngine, project  # noqa: F401

from lyricvideo.check import find_issues
from lyricvideo.lyrics import run_lyrics
from lyricvideo.reference import choose, differences, fit, guess_song, parse_lrc, retime, search
from lyricvideo.timing import Timed

LRC = "[ti:algo]\n[00:01.00] la luna baja\n[00:03.50]sobre el mar azul\n[00:06.00]\n[00:09.00]nadie la mira"


def heard(text, start=1.0, step=.8):
    return [Timed(w, start + i * step, start + i * step + .5, .9) for i, w in enumerate(text.split())]


def candidate(lrc=LRC, duration=12, **more):
    plain = "\n".join(row.split("]", 1)[1].strip() for row in lrc.splitlines()[1:])
    return {"id": 1, "artistName": "A", "trackName": "T", "duration": duration, "syncedLyrics": lrc, "plainLyrics": plain, **more}


@pytest.mark.parametrize("title, expected", [
    ("INSITE  - CIELOS QUE LLORAN (VISUALIZER)", ("INSITE", "CIELOS QUE LLORAN")),
    ("Banda – Mi canción [Official Video] (Lyric Video)", ("Banda", "Mi canción")),
    ("Banda - Mi canción (En vivo)", ("Banda", "Mi canción (En vivo)")),
    ("solo titulo", ("", "solo titulo")),
])
def test_artist_and_track_come_from_the_title(title, expected):
    assert guess_song(title) == expected


def test_lrc_gives_each_phrase_its_start_and_end():
    lines = parse_lrc(LRC, 12)
    assert [(l["start"], l["end"]) for l in lines] == [(1.0, 3.5), (3.5, 6.0), (9.0, 12)]
    assert lines[1]["text"] == "sobre el mar azul"


def test_repeated_timestamps_repeat_the_line():
    assert [(l["start"], l["text"]) for l in parse_lrc("[00:05.0][00:01.0]coro\n[00:03.0]verso", 9)] == \
        [(1.0, "coro"), (3.0, "verso"), (5.0, "coro")]


def test_another_song_is_never_chosen():
    assert choose([candidate()], heard("otra cosa muy distinta que no se parece"), 12) is None
    assert choose([], heard("la luna"), 12) is None
    assert choose([candidate(syncedLyrics=None, plainLyrics=None)], heard("la luna"), 12) is None


def test_best_version_is_the_one_whose_phrases_match_in_time():
    words = [Timed(w, s, s + .3, .9) for w, s in zip(
        "la luna baja sobre el mar azul nadie la mira".split(), [1, 1.5, 2, 3.5, 4, 4.5, 5, 9, 9.5, 10])]
    live = candidate("[x:y]\n[00:01.00]la luna baja\n[00:09.00]sobre el mar azul\n[00:21.00]nadie la mira", id=2)
    found = choose([live, candidate()], words, 12)
    assert found["id"] == 1 and found["timed"] and abs(found["offset"]) < .01


def test_offset_moves_phrases_to_this_recording():
    words = [Timed(w, s + 2, s + 2.3, .9) for w, s in zip(
        "la luna baja sobre el mar azul nadie la mira".split(), [1, 1.5, 2, 3.5, 4, 4.5, 5, 9, 9.5, 10])]
    assert fit(parse_lrc(LRC, 12), words)[0] == pytest.approx(2)
    assert choose([candidate()], words, 14)["lines"][0]["start"] == pytest.approx(3)


def test_plain_lyrics_are_used_without_times():
    found = choose([candidate(syncedLyrics=None)], heard("la luna baja sobre el mar azul nadie la mira"), 12)
    assert not found["timed"] and [l["text"] for l in found["lines"]] == ["la luna baja", "sobre el mar azul", "nadie la mira"]


def test_differences_show_what_was_misheard_and_when():
    words = heard("la luna baja sobre el bar azul nadie la mira")
    assert differences(words, [{"text": "la luna baja"}, {"text": "sobre el mar azul"}, {"text": "nadie la mira"}]) == \
        [{"at": pytest.approx(5.0), "heard": "bar", "reference": "mar"}]


def test_search_only_sends_artist_and_track():
    asked = []
    search("Banda", "Canción", lambda params: asked.append(params) or [])
    assert {k for p in asked for k in p} <= {"artist_name", "track_name", "q"}


def test_detected_lyrics_take_the_reference_text_and_keep_a_copy(project):  # noqa: F811
    engine = FakeEngine("hola mundi bello y claro")
    found = candidate("[x:y]\n[00:01.00]hola mundo\n[00:03.00]bello y claro")
    doc = run_lyrics(project, engine, None, None, lookup=lambda data: [found])
    assert [l["text"] for l in doc["lines"]] == ["hola mundo", "bello y claro"]
    assert "mundi" in (project.root / "lyrics.detectada.txt").read_text()
    assert json.loads((project.root / "reference.json").read_text())["id"] == 1
    assert doc["source"] == "reference"


def test_given_or_corrected_lyrics_are_never_replaced(project, tmp_path):  # noqa: F811
    mine = tmp_path / "mia.txt"
    mine.write_text("hola mundi")
    asked = []
    run_lyrics(project, FakeEngine("hola mundo"), mine, None, lookup=lambda d: asked.append(d) or [])
    project.lyrics_txt.write_text("hola mundillo")
    run_lyrics(project, FakeEngine("hola mundo"), None, None, lookup=lambda d: asked.append(d) or [])
    assert asked == [] and "mundillo" in project.lyrics_txt.read_text()


def test_no_internet_still_detects(project):  # noqa: F811
    def broken(data):
        raise OSError("sin red")
    assert run_lyrics(project, FakeEngine("hola mundo"), None, None, lookup=broken)["source"] == "detected"


def issue_codes(doc, **k):
    return [i["code"] for i in find_issues(doc, voice_of(doc), **k)]


def test_check_warns_when_a_phrase_is_far_from_the_reference():
    doc = make_doc([[("hola", 1, 1.5, .9), ("mundo", 1.5, 2, .9)], [("bello", 8, 8.5, .9), ("dia", 8.5, 9, .9)]])
    ref = {"timed": True, "lines": [{"text": "Hola mundo", "start": 1.1, "end": 4}, {"text": "bello día", "start": 4, "end": 7}]}
    assert issue_codes(doc, reference=ref).count("phrase_time") == 1
    assert "phrase_time" not in issue_codes(doc, reference={**ref, "timed": False})


def test_check_warns_when_a_second_listen_disagrees():
    doc = make_doc([[("hola", 1, 1.5, .9), ("rai", 1.5, 2, .9)]])
    issues = find_issues(doc, voice_of(doc), second=heard("hola volar", 1, .5))
    assert [(i["code"], i["word"]) for i in issues] == [("other_hearing", "l001w02")]
    assert "volar" in issues[0]["message"]
    assert issue_codes(doc, second=heard("hola rai", 1, .5)) == []


REF = {"timed": True, "lines": [{"text": "hola mundo", "start": 1, "end": 4}, {"text": "bello día", "start": 14, "end": 17},
                                {"text": "ya", "start": 20, "end": 22}]}


def song_with(second_start):
    return make_doc([[("hola", 1, 1.5, .9), ("mundo", 1.5, 2, .9)],
                     [("bello", second_start, second_start + .2, .3), ("día", second_start + .2, second_start + .4, .3)],
                     [("ya", 20, 21, .9)]])


def test_misplaced_phrase_moves_to_its_published_moment():
    asked = []

    def align(text, start, end):
        asked.append((text, start, end))
        return [Timed("bello", 14.1, 14.8, .8), Timed("día", 14.8, 15.6, .8)]

    doc = retime(song_with(4), REF, align)
    assert [w["start"] for w in doc["lines"][1]["words"]] == [14.1, 14.8]
    assert (doc["lines"][1]["start"], doc["lines"][1]["end"]) == (14.1, 15.6)
    assert len(asked) == 1 and asked[0][0] == "bello día" and 13 <= asked[0][1] < 14 and 17 <= asked[0][2] < 18
    assert doc["lines"][0]["start"] == 1 and "phrase_time" not in issue_codes(doc, reference=REF)


@pytest.mark.parametrize("result", [
    [], [Timed("bello", 14.1, 14.8, .05), Timed("día", 14.8, 15.6, .02)],     # no se oye ahí
    [Timed("bello", 14.1, 14.8, .8)],                                         # faltan palabras
    [Timed("bello", 19, 20.5, .8), Timed("día", 20.5, 21, .8)],               # choca con la frase siguiente
])
def test_doubtful_move_is_not_made_and_stays_flagged(result):
    doc = retime(song_with(4), REF, lambda *a: result)
    assert doc["lines"][1]["start"] == 4 and "phrase_time" in issue_codes(doc, reference=REF)


def test_untimed_reference_moves_nothing():
    assert retime(song_with(4), {**REF, "timed": False}, None)["lines"][1]["start"] == 4


def test_a_weak_word_confirmed_by_the_reference_is_not_reported():
    ref = {"timed": True, "lines": [{"text": "hola mundo bello", "start": 1, "end": 4}]}
    doc = make_doc([[("hola", 1, 1.5, .9), ("mundo", 1.5, 2, .03), ("bello", 2, 2.5, .9)]])
    assert issue_codes(doc) == ["low_confidence"]
    assert issue_codes(doc, reference=ref) == []


def test_detection_with_reference_retimes(project):  # noqa: F811
    engine = FakeEngine("hola mundo uno dos")
    engine.align_window = lambda vocals, text, start, end, language: [Timed("uno", 9.1, 9.5, .9), Timed("dos", 9.5, 9.9, .9)]
    engine.onset = lambda vocals, start, end: None
    project.data["duration"] = 12
    found = candidate("[x:y]\n[00:01.00]hola mundo\n[00:09.00]uno dos")
    doc = run_lyrics(project, engine, None, None, lookup=lambda data: [found])
    assert doc["lines"][1]["start"] in (3.0, 9.1)


def test_unrecognised_phrase_is_estimated_where_the_voice_is_and_stays_flagged():
    doc = retime(song_with(4), REF, lambda *a: [], onset=lambda start, end: 14.5)
    a, b = doc["lines"][1]["words"]
    assert a["start"] == 14.5 and a["end"] == b["start"] < b["end"] <= 17
    assert "low_confidence" in issue_codes(doc, reference=REF)
    assert retime(song_with(4), REF, lambda *a: [], onset=lambda s, e: None)["lines"][1]["start"] == 4
