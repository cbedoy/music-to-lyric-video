"""El sitio y la galería del README se documentan solos desde site/evidence.json."""
import json
import re
import shutil
import subprocess

import pytest
from test_check import make_doc
from test_lyrics_command import project  # noqa: F401

from lyricvideo.project import UserError
from lyricvideo.signature import SKILL
from lyricvideo.site import add, build, load

PAGE = "<p>antes</p>\n<!-- evidence:start -->viejo<!-- evidence:end -->\n<p>después</p>"


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    (root / "site/images").mkdir(parents=True)
    (root / "site/evidence.json").write_text("[]")
    (root / "site/index.html").write_text(PAGE)
    (root / "README.md").write_text(PAGE)
    return root


@pytest.fixture
def song(project, tmp_path):  # noqa: F811
    video = tmp_path / "final.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=12:duration=12",
                    "-f", "lavfi", "-i", "sine=duration=12", "-pix_fmt", "yuv420p", str(video)], check=True)
    project.data.update(duration=12, artist="Los Otros", track="La <Canción>", style="grabado")
    project.lyrics_json.write_text(json.dumps(make_doc([[("hola", 1, 3, .9)]])))
    return project, video


needs_webp = pytest.mark.skipif(not shutil.which("img2webp"), reason="falta img2webp")


@needs_webp
def test_new_evidence_reaches_the_site_and_the_readme(song, repo):
    project, video = song
    entry = add(project, 5, 2, "An ink & paper eye", video=video, root=repo)
    clip, poster = repo / "site/images" / f"{entry['file']}.webp", repo / "site/images" / f"{entry['file']}.jpg"
    assert clip.read_bytes()[8:12] == b"WEBP" and clip.read_bytes().count(b"ANMF") > 1 and poster.stat().st_size
    for page in (repo / "site/index.html", repo / "README.md"):
        text = page.read_text()
        assert "viejo" not in text and "antes" in text and "después" in text
        assert f"images/{entry['file']}.webp" in text and "La &lt;Canción&gt;" in text and "An ink &amp; paper eye" in text
    assert load(repo)[0]["style"] == "grabado"


@needs_webp
def test_the_newest_evidence_goes_first_and_never_replaces_another(song, repo):
    project, video = song
    first, second = (add(project, at, 1, "x", video=video, root=repo) for at in (5, 8))
    assert first["file"] != second["file"] and [e["file"] for e in load(repo)] == [second["file"], first["file"]]


@pytest.mark.parametrize("start, length", [(2, 2), (0, 1.5)])
def test_lyrics_of_other_artists_are_never_published(song, repo, start, length):
    project, video = song
    with pytest.raises(UserError, match="letra"):
        add(project, start, length, "x", video=video, root=repo)
    assert load(repo) == [] and not list((repo / "site/images").iterdir())


@needs_webp
def test_own_songs_may_show_their_lyrics(song, repo):
    project, video = song
    assert add(project, 1, 2, "x", own=True, video=video, root=repo)["own"]


@pytest.mark.parametrize("start, length, alt", [(5, 6, "x"), (11, 3, "x"), (-1, 1, "x"), (5, 0, "x"), (5, 1, " ")])
def test_bad_evidence_is_refused(song, repo, start, length, alt):
    project, video = song
    with pytest.raises(UserError):
        add(project, start, length, alt, video=video, root=repo)
    assert load(repo) == []


def test_a_page_without_marks_is_not_touched(repo):
    (repo / "README.md").write_text("sin marcas")
    with pytest.raises(UserError):
        build(repo)
    assert (repo / "README.md").read_text() == "sin marcas" and "viejo" in (repo / "site/index.html").read_text()


def test_the_published_pages_are_up_to_date():
    assert build(SKILL, write=False) == []


def test_every_local_file_of_the_site_exists():
    text = (SKILL / "site/index.html").read_text()
    files = set(re.findall(r'(?:src|srcset|href|data-clip)="([^"#:]+)"', text))
    assert files and [f for f in files if not (SKILL / "site" / f).exists()] == []


def entry(**more):
    return {"file": "a", "track": "T", "artist": "A", "style": "bedoy", "technique": "Bedoy", "alt": "x", "own": True, "date": "2026-12-26", **more}


@pytest.mark.parametrize("url", ["https://www.youtube.com/watch?v=ZUta937qgGI&t=3", "https://youtu.be/ZUta937qgGI?list=RD1", "ZUta937qgGI"])
def test_a_published_video_can_be_played_from_the_gallery(repo, url):
    (repo / "site/evidence.json").write_text(json.dumps([entry(youtube=url), entry(file="b", track="Sin video")]))
    build(repo)
    site, readme = (repo / "site/index.html").read_text(), (repo / "README.md").read_text()
    assert site.count('data-video="ZUta937qgGI"') == 1 and site.count("https://youtu.be/ZUta937qgGI") == 2
    assert "](https://youtu.be/ZUta937qgGI)" in readme and "iframe" not in site


def test_a_wrong_video_link_is_refused(repo):
    (repo / "site/evidence.json").write_text(json.dumps([entry(youtube='https://example.com/"><script>')]))
    with pytest.raises(UserError, match="YouTube"):
        build(repo)
    assert "viejo" in (repo / "site/index.html").read_text()


@needs_webp
def test_new_evidence_can_bring_its_video(song, repo):
    project, video = song
    assert add(project, 5, 1, "x", video=video, root=repo, youtube="https://youtu.be/ZUta937qgGI")["youtube"] == "ZUta937qgGI"
    with pytest.raises(UserError):
        add(project, 8, 1, "x", video=video, root=repo, youtube="nada")
    assert len(load(repo)) == 1 and len(list((repo / "site/images").iterdir())) == 2


def test_the_site_links_to_its_author():
    links = json.loads((SKILL / "signature.json").read_text())["links"]
    text = (SKILL / "site/index.html").read_text()
    assert links and all(f'href="{url}"' in text for url in links.values())
