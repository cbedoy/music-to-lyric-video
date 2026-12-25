import pytest

from lyricvideo.coverage import fill_gaps, voiced_gaps
from lyricvideo.timing import Timed


def voice(*ranges):
    """Volumen falso: hay voz solo dentro de los intervalos."""
    return lambda s, e: -20.0 if any(a < e and b > s for a, b in ranges) else -80.0


def words(start, n, confidence=.9, step=.5):
    return [Timed(f"p{i}", start + i * step, start + (i + 1) * step, confidence) for i in range(n)]


def test_voice_without_words_is_a_gap():
    gaps = voiced_gaps([(17, 25)], voice((11, 25)), 60)
    assert gaps == [(11, 17)]


def test_short_gaps_and_silence_are_ignored():
    assert voiced_gaps([(10, 12), (14, 20)], voice((10, 20)), 60) == []


def test_brief_breath_does_not_split_a_gap():
    assert voiced_gaps([], voice((10, 13), (13.8, 17)), 60) == [(10, 17)]


def test_missed_verse_is_heard_again_with_its_whole_block():
    asked = []

    def listen(start, end):
        asked.append((start, end))
        return [words(11, 14, step=.4), words(19, 13)]

    parts = [words(17.5, 7, step=1.1), words(42, 3)]
    result = fill_gaps(parts, voice((11, 26), (42, 44)), 60, listen)
    assert asked == [(11, 26)]
    assert [len(p) for p in result] == [14, 13, 3]      # reemplaza la línea incompleta
    assert result[-1] == parts[-1]


def test_uncertain_rehearing_is_discarded():
    parts = [words(42, 3)]
    result = fill_gaps(parts, voice((11, 26), (42, 44)), 60, lambda s, e: [words(12, 6, confidence=.5)])
    assert result == parts


def test_rehearing_with_fewer_words_does_not_replace():
    parts = [words(17, 16)]
    assert fill_gaps(parts, voice((11, 26)), 60, lambda s, e: [words(12, 4)]) == parts


def test_long_continuous_singing_only_rehears_the_gap():
    asked = []
    parts = [words(0, 40), words(30, 60)]          # 0-20 y 30-60, con voz de 0 a 60
    fill_gaps(parts, voice((0, 60)), 60, lambda s, e: asked.append((s, e)) or [])
    assert asked == [(20, 30)]


def test_incomplete_line_after_a_short_pause_is_heard_again_too():
    asked = []
    parts = [words(19.5, 7, step=.9)]
    fill_gaps(parts, voice((11, 17.5), (19, 26)), 60, lambda s, e: asked.append((s, e)) or [])
    assert asked == [(11, 26)]


def test_a_window_starts_where_the_voice_starts():
    from lyricvideo.coverage import voice_start

    level = lambda a, b: -20.0 if b > 76.55 else -80.0  # noqa: E731
    assert voice_start(level, 76.0, 80.0) == pytest.approx(76.5, abs=.06)
    assert voice_start(lambda a, b: -20.0, 5, 9) == 5
    assert voice_start(lambda a, b: -80.0, 5, 9) is None
