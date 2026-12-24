import pytest

from lyricvideo.project import UserError
from lyricvideo.text import format_lyrics, parse_lyrics


def texts(raw):
    return [line.text for line in parse_lyrics(raw)]


def test_repeated_section_with_body():
    assert texts("[Coro x2]\nA\nB") == ["A", "B", "A", "B"]


def test_empty_section_repeats_the_earlier_one():
    lines = parse_lyrics("[Coro]\nA\n[Verso]\nB\n[Coro]")
    assert [(l.text, l.section) for l in lines] == [("A", "Coro"), ("B", "Verso"), ("A", "Coro")]


def test_empty_section_can_repeat_twice():
    assert texts("[Coro]\nA\n[Verso]\nB\n[Coro x2]") == ["A", "B", "A", "A"]


@pytest.mark.parametrize("raw", ["Hola (x2)", "Hola x2", "Hola (X 2)"])
def test_repeated_line(raw):
    assert texts(raw) == ["Hola", "Hola"]


def test_backing_words():
    words = parse_lyrics("ven (ven, ven) ya")[0].words
    assert words == [("ven", False), ("ven,", True), ("ven", True), ("ya", False)]


def test_loose_punctuation_joins_previous_word():
    assert parse_lyrics("sol — y luna")[0].words == [("sol —", False), ("y", False), ("luna", False)]


def test_blank_lines_and_crlf_ignored():
    assert texts("\r\nA\r\n\r\n  B  \r\n") == ["A", "B"]


@pytest.mark.parametrize("raw", ["", " \n\n", "[Coro]", "...\n"])
def test_empty_lyrics_is_user_error(raw):
    with pytest.raises(UserError, match="vacía"):
        parse_lyrics(raw)


def test_format_then_parse_round_trips():
    doc = {
        "sections": [{"id": "s01", "label": "Verso"}, {"id": "s02", "label": "Coro"}],
        "lines": [
            {"section": "s01", "text": "uno (dos)"},
            {"section": "s02", "text": "¿tres?"},
        ],
    }
    lines = parse_lyrics(format_lyrics(doc))
    assert [(l.text, l.section) for l in lines] == [("uno (dos)", "Verso"), ("¿tres?", "Coro")]
