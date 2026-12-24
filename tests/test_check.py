import pytest

from lyricvideo.check import find_issues, load_marks, measure, sample_words
from lyricvideo.project import UserError


def make_doc(lines):
    """lines: listas de (texto, inicio, fin, confianza[, fondo])"""
    out = []
    for n, words in enumerate(lines, 1):
        ws = [{"id": f"l{n:03d}w{m:02d}", "text": w[0], "start": w[1], "end": w[2], "confidence": w[3],
               "backing": len(w) > 4 and w[4]} for m, w in enumerate(words, 1)]
        out.append({"id": f"l{n:03d}", "section": "s01", "text": " ".join(w[0] for w in words),
                    "start": ws[0]["start"], "end": ws[-1]["end"], "words": ws})
    return {"version": 1, "language": "es", "duration": 300, "source": "provided",
            "sections": [{"id": "s01", "label": "Verso", "start": 0, "end": 300}], "lines": out}


def voice_of(doc):
    """Volumen falso: se oye voz solo donde hay palabras."""
    words = [w for line in doc["lines"] for w in line["words"]]
    return lambda s, e: -20.0 if any(w["start"] <= e and w["end"] >= s for w in words) else -80.0


def codes(doc, level=None):
    return {i["code"] for i in find_issues(doc, level or voice_of(doc))}


GOOD = [("hola", 1.0, 1.4, .9), ("mundo", 1.4, 2.0, .9), ("bello", 2.0, 2.5, .9)]


def test_clean_song_has_no_issues():
    assert codes(make_doc([GOOD])) == set()


@pytest.mark.parametrize("code, word", [
    ("low_confidence", ("mundo", 1.4, 2.0, .39)),
    ("too_short", ("mundo", 1.4, 1.43, .9)),
    ("too_long", ("mundo", 1.4, 7.5, .9)),
    ("out_of_order", ("mundo", 0.5, 0.9, .9)),
])
def test_each_problem_is_reported(code, word):
    doc = make_doc([[GOOD[0], word]])
    issues = find_issues(doc, voice_of(doc))
    assert [(i["line"], i["word"]) for i in issues if i["code"] == code] == [("l001", "l001w02")]
    assert all(i["message"] for i in issues)


def test_word_over_silence_is_reported():
    doc = make_doc([GOOD])
    voice = voice_of(doc)
    assert codes(doc, lambda s, e: -60 if (s, e) == (1.4, 2.0) else voice(s, e)) == {"silent"}


def test_extra_chorus_not_sung_is_flagged_as_unmatched():
    good = [[(w, n * 10 + i, n * 10 + i + .5, .9) for i, w in enumerate("a b c".split())] for n in range(4)]
    extra = [[("x", 32.5, 32.5, 0), ("y", 32.5, 32.5, 0)]] * 2
    doc = make_doc(good + extra)
    issues = find_issues(doc, voice_of(doc))
    assert {i["line"] for i in issues if i["code"] == "unmatched_line"} == {"l005", "l006"}


def test_sample_is_spread_stable_and_skips_backing():
    words = [(f"p{i}", float(i), i + .5, .9, i % 10 == 0) for i in range(300)]
    doc = make_doc([words[i:i + 5] for i in range(0, 300, 5)])
    ids = sample_words(doc)
    assert ids == sample_words(doc) and len(set(ids)) == 30
    by_id = {w["id"]: w for l in doc["lines"] for w in l["words"]}
    assert not any(by_id[i]["backing"] for i in ids)
    assert {int(by_id[i]["start"] // 100) for i in ids} == {0, 1, 2}


def test_sample_of_a_short_song_uses_every_word():
    assert sample_words(make_doc([GOOD])) == ["l001w01", "l001w02", "l001w03"]


def test_measure():
    doc = make_doc([[("a", 1.0, 1.5, 1), ("b", 2.0, 2.5, 1)]])
    result = measure(doc, {"l001w01": 1.10, "l001w02": 2.30})
    assert result["within_150ms"] == 0.5
    assert round(result["median_ms"]) == 200
    assert result["worst"][0]["word"] == "l001w02"


def test_marks_file(tmp_path):
    path = tmp_path / "marks.csv"
    path.write_text("word_id,seconds\nl001w01,1.25\n")
    assert load_marks(path) == {"l001w01": 1.25}


@pytest.mark.parametrize("content", ["", "word_id,seconds\n", "word_id,seconds\nl001w01,hola\n"])
def test_unusable_marks_file(tmp_path, content):
    path = tmp_path / "marks.csv"
    path.write_text(content)
    with pytest.raises(UserError):
        load_marks(path)


def test_marks_from_another_lyrics_version():
    with pytest.raises(UserError, match="otra versión"):
        measure(make_doc([GOOD]), {"l099w01": 1.0})


def test_voice_without_lyrics_is_reported():
    issues = find_issues(make_doc([GOOD]), lambda s, e: -20.0 if s < 3 or 11 <= s < 17 else -80.0)
    assert issues == [{"line": None, "word": None, "code": "missing_lyrics", "start": 11, "end": 17,
                       "message": "Se oye voz, pero no hay letra"}]
