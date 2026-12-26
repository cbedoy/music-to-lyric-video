import json
import re
import subprocess
from types import SimpleNamespace

import pytest
from test_captions import fake_init, project  # noqa: F401

from lyricvideo.approval import approve, require_approved
from lyricvideo.project import UserError
from lyricvideo.signature import export, load_signature, metadata, write_signature
from lyricvideo.video import create_video

SIGN = {"text": "Hecho con Amor por Ana Ñ", "emojis": "🇲🇽 🌶️", "author": "Ana Ñ", "links": {"GitHub": "https://g.test/ana"}}


def test_every_video_is_signed(project):  # noqa: F811
    folder = create_video(project, vertical=False, run=fake_init)
    page = (folder / "compositions/signature.html").read_text()
    sign = load_signature()
    assert sign["text"] in page and sign["emojis"] in page
    assert (folder / "index.html").read_text().count('<div id="signature"') == 1


def test_an_emoji_can_go_inside_the_text(project):  # noqa: F811
    sign = {**SIGN, "text": "Made by 🌮 Ana", "emojis": ""}
    folder = create_video(project, vertical=False, run=fake_init)
    write_signature(project, folder, (1920, 1080), sign)
    page = (folder / "compositions/signature.html").read_text()
    assert "<span>Made by 🌮 Ana</span>" in page and "<b></b>" not in page
    assert metadata(project, sign)["comment"].startswith("Made by 🌮 Ana | ")


def test_signature_is_added_once_to_a_video_that_already_had_art(project):  # noqa: F811
    folder = create_video(project, vertical=False, run=fake_init)
    index = folder / "index.html"
    index.write_text('<div id="arte"></div>\n<audio id="song" src="x"></audio>')
    for _ in range(2):
        create_video(project, vertical=False, run=fake_init)
    assert index.read_text().count('<div id="signature"') == 1 and 'id="arte"' in index.read_text()


def test_metadata_names_the_author_and_credits_the_music(project):  # noqa: F811
    project.data["title"] = "Banda - Canción (Visualizer)"
    tags = metadata(project, SIGN)
    assert tags["title"] == "Canción (Lyric Video)" and tags["artist"] == "Banda"
    assert "https://g.test/ana" in tags["comment"] and "Ana Ñ" in tags["comment"]
    assert "Banda" in tags["copyright"] and "Ana Ñ" in tags["copyright"]


def test_export_writes_readable_metadata(project):  # noqa: F811
    folder = create_video(project, vertical=False, run=fake_init)

    def render(argv, **kwargs):
        out = argv[argv.index("--output") + 1]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:d=1", out], check=True)
        return SimpleNamespace(returncode=0)

    path = export(project, vertical=False, sign=SIGN, run=render)
    shown = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags", "-of", "json", str(path)],
                                      capture_output=True, text=True, check=True).stdout)["format"]["tags"]
    assert "https://g.test/ana" in shown["comment"] and "https://g.test/ana" in shown["description"]
    assert path.parent == folder / "renders" and list(path.parent.iterdir()) == [path]


def test_export_never_replaces_a_previous_video(project):  # noqa: F811
    create_video(project, vertical=False, run=fake_init)

    def render(argv, **kwargs):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:d=1",
                        argv[argv.index("--output") + 1]], check=True)
        return SimpleNamespace(returncode=0)

    assert export(project, False, SIGN, render) != export(project, False, SIGN, render)


def test_a_page_without_the_song_is_left_alone_but_cannot_be_exported_unsigned(project):  # noqa: F811
    folder = create_video(project, vertical=False, run=fake_init)
    (folder / "index.html").write_text("mi arte")
    create_video(project, vertical=False, run=fake_init)
    assert (folder / "index.html").read_text() == "mi arte"
    with pytest.raises(UserError, match="firma"):
        export(project, False, SIGN, lambda *a, **k: SimpleNamespace(returncode=0))


def test_failed_render_is_user_error(project):  # noqa: F811
    create_video(project, vertical=False, run=fake_init)
    with pytest.raises(UserError):
        export(project, False, SIGN, lambda *a, **k: SimpleNamespace(returncode=1))


def test_video_needs_approved_lyrics_and_any_change_asks_again(project):  # noqa: F811
    with pytest.raises(UserError, match="approve"):
        require_approved(project)
    approve(project)
    require_approved(project)
    doc = json.loads(project.lyrics_json.read_text())
    doc["lines"][0]["words"][0]["text"] = "otra"
    project.lyrics_json.write_text(json.dumps(doc))
    with pytest.raises(UserError, match="approve"):
        require_approved(project)


def test_each_person_signs_with_their_own_file(tmp_path, monkeypatch):
    from lyricvideo import signature

    own = tmp_path / "signature.json"
    monkeypatch.setattr(signature, "OWN", own)
    assert load_signature()["author"] == json.loads((signature.SKILL / "signature.json").read_text())["author"]
    own.write_text(json.dumps(SIGN))
    assert load_signature() == SIGN


def test_an_installed_plugin_never_signs_as_its_author(tmp_path, monkeypatch):
    from lyricvideo import signature

    monkeypatch.setattr(signature, "OWN", tmp_path / "signature.json")
    monkeypatch.setattr(signature, "SKILL", tmp_path / ".claude/plugins/cache/bedoy/music-to-lyric-video/1.0.0")
    with pytest.raises(UserError, match="firma"):
        load_signature()


def test_the_plugin_and_its_marketplace_agree():
    from lyricvideo.signature import SKILL

    plugin, market = (json.loads((SKILL / ".claude-plugin" / f).read_text()) for f in ("plugin.json", "marketplace.json"))
    assert market["plugins"][0]["name"] == plugin["name"] == "music-to-lyric-video" and market["plugins"][0]["source"] == "./"
    page = (SKILL / "site/index.html").read_text()
    assert f"{plugin['name']}@{market['name']}" in page and f"{plugin['name']}@{market['name']}" in (SKILL / "README.md").read_text()


def test_the_skill_author_is_credited_in_every_other_persons_video(project):  # noqa: F811
    from lyricvideo.signature import CREDIT, MADE_WITH
    from lyricvideo.youtube import _describe

    folder = create_video(project, vertical=False, run=fake_init)
    write_signature(project, folder, (1920, 1080), {**SIGN, "credit": "", "made_with": ""})
    page = (folder / "compositions/signature.html").read_text()
    assert page.count(CREDIT) == page.count(SIGN["text"]) >= 1
    assert MADE_WITH in metadata(project, SIGN)["comment"]
    assert MADE_WITH in _describe(project, "A - B", "A", "B", {**SIGN, "made_with": ""})


def test_the_skill_author_is_not_credited_twice(project):  # noqa: F811
    from lyricvideo.signature import CREDIT, MADE_WITH

    folder = create_video(project, vertical=False, run=fake_init)
    assert CREDIT not in (folder / "compositions/signature.html").read_text()
    assert MADE_WITH not in metadata(project, load_signature())["comment"]


def test_in_vertical_the_signature_stays_clear_of_the_app_buttons(project):  # noqa: F811
    folder = create_video(project, vertical=True, run=fake_init)
    page = (folder / "compositions/signature.html").read_text()
    # Shorts, Reels y TikTok tapan el quinto de abajo y la orilla derecha
    small, end = re.search(r"\.small > div \{([^}]*)", page)[1], re.search(r"\.end > div \{([^}]*)", page)[1]
    assert "left:" in small and "right:" not in small
    assert all(float(re.search(r"bottom: ([\d.]+)%", css)[1]) >= 20 for css in (small, end))
