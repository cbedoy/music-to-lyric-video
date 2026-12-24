import shutil
import subprocess
from types import SimpleNamespace

import pytest

from lyricvideo.ingest import ingest
from lyricvideo.project import Project, UserError, slugify


def test_slugify():
    assert slugify('Canción "Rota" (En Vivo) [dQw4w9WgXcQ]') == "cancion-rota-en-vivo"
    assert slugify("¿¿??") == "cancion"


def test_ingest_wav_with_awkward_name(tone, tmp_path):
    p = ingest(str(tone("Mi Canción 'Ñ' [abc].wav")), tmp_path / "out")
    assert p.song.exists() and p.song.name == "song.wav"
    assert abs(p.data["duration"] - 2.0) < 0.05
    assert Project.load(p.root).data == p.data


def test_same_song_reuses_folder(tone, tmp_path):
    song = str(tone("a.wav"))
    first = ingest(song, tmp_path / "out")
    first.mark("separate", "k")
    first.save()
    again = ingest(song, tmp_path / "out")
    assert again.root == first.root
    assert again.is_fresh("separate", "k")


def test_other_song_with_same_name_gets_suffix(tone, tmp_path):
    first = ingest(str(tone("a.wav")), tmp_path / "out")
    other = ingest(str(tone("a.wav", freq=880, folder="src2")), tmp_path / "out")
    assert other.root.name == "a-2"
    assert first.root.exists()


def test_bad_file_leaves_nothing(tmp_path):
    bad = tmp_path / "x.mp3"
    bad.write_text("no soy audio")
    out = tmp_path / "out"
    with pytest.raises(UserError, match="audio"):
        ingest(str(bad), out)
    assert not out.exists() or not list(out.iterdir())


def test_missing_file(tmp_path):
    with pytest.raises(UserError, match="No encontré"):
        ingest(str(tmp_path / "nada.mp3"), tmp_path / "out")


def test_unsupported_extension(tmp_path):
    f = tmp_path / "letra.pdf"
    f.write_text("x")
    with pytest.raises(UserError, match="MP3 o WAV"):
        ingest(str(f), tmp_path / "out")


def test_youtube_calls_yt_down(tone, tmp_path):
    source = tone("base.mp3")
    calls = []

    def fake_run(argv, **kwargs):
        if "yt-down" not in str(argv[0]):
            return subprocess.run(argv, **kwargs)
        calls.append(argv)
        shutil.copy(source, f"{argv[2]}/Titulo [dQw4w9WgXcQ].mp3")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    url = "https://youtu.be/dQw4w9WgXcQ"
    p = ingest(url, tmp_path / "out", run=fake_run)
    assert calls[0][1] == "-o" and calls[0][3] == url
    assert p.root == tmp_path / "out" / "titulo"
    assert p.data["source"] == url and p.data["title"] == "Titulo"


def test_youtube_failure_asks_for_file(tmp_path):
    def fail(argv, **kwargs):
        return SimpleNamespace(returncode=1, stdout="", stderr="HTTP Error 403")

    with pytest.raises(UserError, match="MP3") as error:
        ingest("https://youtu.be/x", tmp_path / "out", run=fail)
    assert "403" in str(error.value)
