from lyricvideo.text import Line
from lyricvideo.timing import Timed, assign


def make(lines, timed, duration=60):
    return assign(lines, [Timed(*t) for t in timed], "es", duration, "provided")


def spans(line):
    return [(w["text"], w["start"], w["end"]) for w in line["words"]]


def test_assign_matches_by_position_when_tokens_differ():
    doc = make([Line("corazón te quiero", None)],
               [("cora", 1, 1.5, .9), ("zón", 1.5, 2, .7), ("te", 2, 2.2, .9), ("quiero", 2.2, 3, .9)])
    line = doc["lines"][0]
    assert spans(line) == [("corazón", 1, 2), ("te", 2, 2.2), ("quiero", 2.2, 3)]
    assert line["words"][0]["confidence"] == .7
    assert (line["start"], line["end"]) == (1, 3)


def test_one_token_covering_two_words_is_divided():
    doc = make([Line("te amo", None)], [("teamo", 0, 1, .9)])
    assert spans(doc["lines"][0]) == [("te", 0, .4), ("amo", .4, 1)]


def test_repeated_words_keep_order():
    doc = make([Line("no no", None), Line("no", None)],
               [("no", 1, 1.2, .9), ("no", 2, 2.2, .9), ("no", 3, 3.2, .9)])
    assert [w["start"] for l in doc["lines"] for w in l["words"]] == [1, 2, 3]


def test_leftover_text_gets_zero_confidence():
    doc = make([Line("hola mundo", None)], [("hola", 1, 2, .9)])
    word = doc["lines"][0]["words"][1]
    assert (word["start"], word["end"], word["confidence"]) == (2, 2, 0)


def test_missing_word_in_the_middle_does_not_shift_the_rest():
    doc = make([Line("alto zigzag bueno", None)], [("alto", 1, 2, .9), ("bueno", 5, 6, .9)])
    words = doc["lines"][0]["words"]
    assert words[1]["confidence"] == 0
    assert (words[2]["start"], words[2]["end"]) == (5, 6)


def test_sections_span_their_lines():
    doc = make([Line("a", "Verso"), Line("b", "Verso"), Line("c", "Coro")],
               [("a", 1, 2, 1), ("b", 3, 4, 1), ("c", 5, 6, 1)])
    assert doc["sections"] == [
        {"id": "s01", "label": "Verso", "start": 1, "end": 4},
        {"id": "s02", "label": "Coro", "start": 5, "end": 6},
    ]
    assert [l["section"] for l in doc["lines"]] == ["s01", "s01", "s02"]


def test_without_labels_gap_over_4s_splits_sections():
    doc = make([Line("a", None), Line("b", None), Line("c", None)],
               [("a", 1, 2, 1), ("b", 6, 7, 1), ("c", 11.5, 12, 1)])
    assert [s["label"] for s in doc["sections"]] == ["Parte 1", "Parte 2"]
    assert [l["section"] for l in doc["lines"]] == ["s01", "s01", "s02"]


def test_document_header_ids_and_backing():
    doc = make([Line("ven (ya)", None)], [("ven", 1, 2, 1), ("ya", 2, 3, 1)], duration=9.5)
    assert (doc["version"], doc["language"], doc["duration"], doc["source"]) == (1, "es", 9.5, "provided")
    line = doc["lines"][0]
    assert line["id"] == "l001" and line["text"] == "ven (ya)"
    assert [(w["id"], w["backing"]) for w in line["words"]] == [("l001w01", False), ("l001w02", True)]
