import re

import pytest

from lyricvideo.paper import CREAM, Scene, cut, publish

PAGE = '<style>#captions { z-index: 50; }</style><!-- escenas: aquí --><div id="captions"></div><audio id="song"></audio>'


def scene(name="uno", start=2.0, end=6.0):
    s = Scene(name, start, end, "#111", "right")
    i, g = s.group(cut("M0 0H9V9Z", CREAM), 100, 50)
    s.add(g)
    s.anim(i, {"y": 0}, {"y": 9}, s.t(3), 1)
    return s


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "compositions").mkdir()
    (tmp_path / "index.html").write_text(PAGE)
    return tmp_path


def test_scenes_go_under_the_lyrics_and_twice_changes_nothing(folder):
    publish(folder, [scene(), scene("dos", 5, 9)])
    first = (folder / "index.html").read_text()
    publish(folder, [scene(), scene("dos", 5, 9)])
    assert (folder / "index.html").read_text() == first
    assert max(int(z) for z in re.findall(r'class="scene" style="z-index:(\d+)', first)) < 50
    assert 'data-start="5" data-duration="4"' in first and '<audio id="song">' in first


def test_scene_is_identical_on_every_run_and_uses_song_seconds(folder):
    publish(folder, [scene()])
    text = (folder / "compositions/uno.html").read_text()
    publish(folder, [scene()])
    assert (folder / "compositions/uno.html").read_text() == text
    assert '},1.0);' in text and 'data-composition-id="uno"' in text


def test_page_without_the_mark_is_not_touched(folder):
    (folder / "index.html").write_text("mi arte")
    with pytest.raises(SystemExit):
        publish(folder, [scene()])
    assert (folder / "index.html").read_text() == "mi arte"
