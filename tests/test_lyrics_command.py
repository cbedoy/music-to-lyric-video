import json

import pytest

from lyricvideo.engine import join_short, split_words
from lyricvideo.ingest import ingest
from lyricvideo.lyrics import run_lyrics
from lyricvideo.project import Project, UserError
from lyricvideo.text import Line
from lyricvideo.timing import Timed


class FakeEngine:
    model = "fake"

    def __init__(self, heard="hola mundo"):
        self.heard = heard
        self.separated = self.transcribed = self.aligned = 0
        self.languages = []

    def separate(self, song, out):
        self.separated += 1
        out.write_bytes(b"voz")

    def _timed(self, words):
        return [Timed(w, i + 1.0, i + 1.5, .9) for i, w in enumerate(words)]

    def transcribe(self, vocals, language):
        self.transcribed += 1
        lines = [Line(self.heard)] if self.heard else []
        return language or "es", lines, self._timed(self.heard.split())

    def align(self, vocals, lines, language):
        self.aligned += 1
        self.languages.append(language)
        return language or "es", self._timed([w for l in lines for w, _ in l.words])

    @property
    def counts(self):
        return self.separated, self.transcribed, self.aligned


@pytest.fixture
def project(tone, tmp_path):
    return ingest(str(tone("a.wav")), tmp_path / "out")


@pytest.fixture
def fake():
    return FakeEngine()


def test_detected_lyrics_write_both_files(project, fake):
    doc = run_lyrics(project, fake, None, None)
    assert fake.counts == (1, 1, 0)
    assert doc["source"] == "detected"
    assert "hola mundo" in project.lyrics_txt.read_text()
    assert json.loads(project.lyrics_json.read_text()) == doc


def test_provided_lyrics_are_aligned_not_transcribed(project, fake, tmp_path):
    mine = tmp_path / "mia.txt"
    mine.write_text("[Coro x2]\nmi letra")
    doc = run_lyrics(project, fake, mine, None)
    assert fake.counts == (1, 0, 1)
    assert doc["source"] == "provided"
    assert [l["text"] for l in doc["lines"]] == ["mi letra", "mi letra"]


def test_edit_realigns_without_separating_again(project, fake):
    run_lyrics(project, fake, None, None)
    project.lyrics_txt.write_text("letra corregida")
    doc = run_lyrics(Project.load(project.root), fake, None, None)
    assert fake.counts == (1, 1, 1)
    assert doc["lines"][0]["text"] == "letra corregida"
    assert doc["source"] == "detected"
    assert fake.languages == ["es"]
    assert project.lyrics_txt.read_text() == "letra corregida"


def test_unchanged_run_does_nothing(project, fake):
    first = run_lyrics(project, fake, None, None)
    assert run_lyrics(Project.load(project.root), fake, None, None) == first
    assert fake.counts == (1, 1, 0)


@pytest.mark.parametrize("change", ["model", "language"])
def test_changing_model_or_language_reruns_alignment(project, fake, change):
    run_lyrics(project, fake, None, None)
    if change == "model":
        fake.model = "otro"
    run_lyrics(project, fake, None, "en" if change == "language" else None)
    assert fake.counts == (1, 1, 1)


def test_new_lyrics_file_keeps_a_copy_of_the_corrected_one(project, fake, tmp_path):
    run_lyrics(project, fake, None, None)
    project.lyrics_txt.write_text("mis correcciones")
    other = tmp_path / "otra.txt"
    other.write_text("otra letra")
    run_lyrics(project, fake, other, None)
    assert project.lyrics_txt.read_text() == "otra letra"
    assert (project.root / "lyrics.anterior.txt").read_text() == "mis correcciones"


def test_empty_lyrics_file_does_not_replace_the_good_one(project, fake, tmp_path):
    run_lyrics(project, fake, None, None)
    good = project.lyrics_txt.read_text()
    empty = tmp_path / "vacia.txt"
    empty.write_text("")
    with pytest.raises(UserError):
        run_lyrics(project, fake, empty, None)
    assert project.lyrics_txt.read_text() == good


def test_failed_separation_leaves_no_vocals_file(project, fake):
    def broken(song, out):
        out.write_bytes(b"a medias")
        raise RuntimeError("se cayó")

    fake.separate = broken
    with pytest.raises(RuntimeError):
        run_lyrics(project, fake, None, None)
    assert not project.vocals.exists()


def test_no_words_found_is_user_error_about_instrumental(project):
    with pytest.raises(UserError, match="instrumental"):
        run_lyrics(project, FakeEngine(heard=""), None, None)
    assert not project.lyrics_txt.exists()


def test_long_segments_split_at_the_longest_pause():
    # 10 palabras; la pausa mayor está después de la cuarta
    words = [Timed(str(i), i + (3 if i >= 4 else 0), i + .9 + (3 if i >= 4 else 0), 1) for i in range(10)]
    assert [len(part) for part in split_words(words)] == [4, 6]


def test_short_segments_stay_whole():
    words = [Timed(str(i), i, i + .5, 1) for i in range(8)]
    assert split_words(words) == [words]


def test_detect_again_replaces_lyrics_and_keeps_a_copy(project, fake):
    run_lyrics(project, fake, None, None)
    project.lyrics_txt.write_text("mis correcciones")
    fake.heard = "hola mundo entero"
    doc = run_lyrics(project, fake, None, None, detect=True)
    assert fake.counts == (1, 2, 0)
    assert doc["lines"][0]["text"] == "hola mundo entero"
    assert (project.root / "lyrics.anterior.txt").read_text() == "mis correcciones"


def run_of(start, n, step=.2):
    return [Timed("p", start + i * step, start + (i + 1) * step, 1) for i in range(n)]


def test_flashes_of_two_words_join_the_next_line():
    parts = [run_of(1, 2), run_of(1.4, 2), run_of(1.8, 4)]
    assert [len(p) for p in join_short(parts)] == [8]


def test_short_line_followed_by_a_pause_stays_alone():
    assert [len(p) for p in join_short([run_of(1, 2), run_of(3, 4)])] == [2, 4]


def test_joining_never_exceeds_the_line_limit():
    assert [len(p) for p in join_short([run_of(1, 2), run_of(1.4, 8)])] == [2, 8]
