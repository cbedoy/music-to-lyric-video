from lyricvideo.text import Line
from lyricvideo.timing import Timed, realign


def heard(*items):
    return [Timed(w, s, s + .4, .9) for w, s in items]


HEARD = heard(("sol", 1), ("grande", 2), ("luna", 5), ("clara", 6), ("mar", 9), ("abierto", 10))


def never(lines, start, end):
    raise AssertionError("no debía alinear")


def test_unchanged_lyrics_keep_their_times():
    lines = [Line("sol grande"), Line("luna clara"), Line("mar abierto")]
    assert [(t.text, t.start) for t in realign(lines, HEARD, 20, never)] == [(h.text, h.start) for h in HEARD]


def test_only_the_corrected_line_is_aligned_between_its_neighbours():
    calls = []

    def align(lines, start, end):
        calls.append(([l.text for l in lines], start, end))
        return heard(("estrella", 5.1), ("fugaz", 6.1))

    timed = realign([Line("sol grande"), Line("estrella fugaz"), Line("mar abierto")], HEARD, 20, align)
    assert calls == [(["estrella fugaz"], 2.4, 9)]
    assert [t.start for t in timed] == [1, 2, 5.1, 6.1, 9, 10]


def test_missing_first_and_last_lines_reach_the_edges_of_the_song():
    calls = []
    realign([Line("viento"), Line("luna clara"), Line("fuego")], HEARD, 20,
            lambda lines, start, end: calls.append((start, end)) or [])
    assert calls == [(0, 5), (6.4, 20)]


def test_line_with_no_room_is_not_aligned():
    tight = [Timed("sol", 1, 2, .9), Timed("mar", 2, 3, .9)]
    timed = realign([Line("sol"), Line("extra"), Line("mar")], tight, 20, never)
    assert [t.text for t in timed] == ["sol", "mar"]
