"""Subida contra un servidor local que imita el protocolo de YouTube; nunca sale a internet."""
import json
import os
import subprocess
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from test_lyrics_command import project  # noqa: F401

from lyricvideo import youtube
from lyricvideo.approval import approve
from lyricvideo.project import UserError

SIGN = {"text": "Por Ana", "emojis": "🌶️", "author": "Ana", "links": {"LinkedIn": "https://l.test/ana", "GitHub": "https://g.test/ana"}}


class Fake(BaseHTTPRequestHandler):
    log, cuts, refuse, received = [], 0, set(), b""

    def log_message(self, *a):
        pass

    def reply(self, code, body=None, **headers):
        self.send_response(code)
        for k, v in headers.items():
            self.send_header(k.replace("_", "-"), v)
        data = json.dumps(body or {}).encode()
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_any(self):
        cls, body = type(self), self.rfile.read(int(self.headers.get("Content-Length") or 0))
        path = urllib.parse.urlparse(self.path)
        cls.log.append((self.command, path.path, dict(urllib.parse.parse_qsl(path.query)), dict(self.headers), body))
        kind = path.path.rsplit("/", 1)[-1]
        if kind in cls.refuse:
            return self.reply(403, {"error": {"message": "youtubeSignupRequired"}})
        if kind == "token":
            return self.reply(200, {"access_token": "acceso", "refresh_token": "renovar", "expires_in": 3600})
        if kind == "videos":
            return self.reply(200, Location=f"http://127.0.0.1:{self.server.server_port}/sesion")
        if kind == "sesion":
            if self.headers.get("Content-Range", "").startswith("bytes */"):
                return self.reply(308, Range=f"bytes=0-{len(cls.received) - 1}")
            if cls.cuts:
                cls.cuts -= 1
                cls.received += body[:10]
                return self.reply(503)
            cls.received += body
            return self.reply(201, {"id": "VID123"})
        return self.reply(200, {"id": "ok"})

    do_POST = do_PUT = handle_any


@pytest.fixture
def server(monkeypatch, tmp_path):
    Fake.log, Fake.cuts, Fake.refuse, Fake.received = [], 0, set(), b""
    web = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=web.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{web.server_port}"
    monkeypatch.setattr(youtube, "UPLOAD", base + "/upload/youtube/v3")
    monkeypatch.setattr(youtube, "TOKEN", base + "/token")
    monkeypatch.setattr(youtube, "CONFIG", tmp_path / "config")
    monkeypatch.setattr(youtube, "WAIT", 0)
    (tmp_path / "config").mkdir()
    (tmp_path / "config/google-client.json").write_text(json.dumps({"installed": {"client_id": "cid", "client_secret": "sec"}}))
    (tmp_path / "config/youtube-token.json").write_text(json.dumps({"refresh_token": "renovar"}))
    yield base
    web.shutdown()


@pytest.fixture
def ready(project):  # noqa: F811
    project.data.update(title="x", artist="Banda", track="Luz <viva>", duration=12)
    project.lyrics_json.write_text(json.dumps({"language": "es", "duration": 12, "source": "provided", "sections": [], "lines": [
        {"id": "l001", "text": "hola mundo", "start": 1, "end": 3.5, "section": "s01", "words": []},
        {"id": "l002", "text": "bello", "start": 3.2, "end": 4, "section": "s01", "words": []}]}))
    approve(project)
    out = project.root / "video/renders"
    out.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=red:s=128x72:d=2", str(out / f"{project.data['slug']}.mp4")], check=True)
    return project


def test_prepares_everything_without_uploading(ready, server):
    info = youtube.prepare(ready, False, SIGN)
    assert Fake.log == []
    assert info["title"] == "Banda - Luz viva (Lyric Video)" and info["privacy"] == "private"
    for part in ("https://l.test/ana", "https://g.test/ana", "Por Ana 🌶️", "Banda"):
        assert part in info["description"]
    assert "hola mundo" not in info["description"]
    assert "00:00:01,000 --> 00:00:03,200\nhola mundo" in (ready.root / "youtube/subtitulos.srt").read_text()
    assert (ready.root / "youtube/miniatura.jpg").stat().st_size > 100


def test_edits_to_the_file_are_kept(ready, server):
    youtube.prepare(ready, False, SIGN)
    path = ready.root / "youtube/video.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "title": "Mi título"}))
    assert youtube.prepare(ready, False, SIGN)["title"] == "Mi título"
    assert youtube.prepare(ready, False, SIGN, privacy="unlisted")["privacy"] == "unlisted"


def test_limits_are_checked_before_uploading(ready, server):
    youtube.prepare(ready, False, SIGN)
    path = ready.root / "youtube/video.json"
    for bad in ({"title": "x" * 101}, {"title": "a<b"}, {"description": "x" * 5001}, {"tags": ["palabra larga"] * 40}, {"privacy": "todos"}):
        path.write_text(json.dumps({**json.loads(path.read_text()), **bad}))
        with pytest.raises(UserError):
            youtube.upload(ready, False)
        path.unlink(); youtube.prepare(ready, False, SIGN)
    assert Fake.log == []


def test_upload_sends_video_metadata_captions_and_cover(ready, server):
    youtube.prepare(ready, False, SIGN)
    url, problems = youtube.upload(ready, False)
    assert url == "https://youtu.be/VID123" and problems == []
    assert Fake.received == next((ready.root / "video/renders").glob("*.mp4")).read_bytes()
    sent = json.loads(next(b for m, p, q, h, b in Fake.log if p.endswith("/videos")))
    assert sent["snippet"]["categoryId"] == "10" and sent["snippet"]["defaultAudioLanguage"] == "es"
    assert sent["status"] == {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}
    caption = next(b for m, p, q, h, b in Fake.log if p.endswith("/captions"))
    assert b'"videoId": "VID123"' in caption and b"hola mundo" in caption
    assert next(q for m, p, q, h, b in Fake.log if p.endswith("/thumbnails/set"))["videoId"] == "VID123"


def test_a_cut_upload_resumes_where_it_stopped(ready, server):
    youtube.prepare(ready, False, SIGN)
    Fake.cuts = 2
    youtube.upload(ready, False)
    assert Fake.received == next((ready.root / "video/renders").glob("*.mp4")).read_bytes()


def test_running_again_never_duplicates_the_video(ready, server):
    youtube.prepare(ready, False, SIGN)
    Fake.refuse = {"captions"}
    url, problems = youtube.upload(ready, False)
    assert url and len(problems) == 1
    Fake.refuse, Fake.log = set(), []
    url, problems = youtube.upload(ready, False)
    kinds = [p.rsplit("/", 1)[-1] for m, p, *_ in Fake.log]
    assert problems == [] and "captions" in kinds and "videos" not in kinds and "set" not in kinds
    Fake.log = []
    with pytest.raises(UserError, match="VID123"):
        youtube.upload(ready, False)


def test_a_render_older_than_the_lyrics_is_refused(ready, server):
    youtube.prepare(ready, False, SIGN)
    os.utime(next((ready.root / "video/renders").glob("*.mp4")), (1, 1))
    with pytest.raises(UserError, match="export"):
        youtube.upload(ready, False)


def test_errors_from_youtube_are_readable(ready, server):
    youtube.prepare(ready, False, SIGN)
    Fake.refuse = {"videos"}
    with pytest.raises(UserError, match="youtubeSignupRequired"):
        youtube.upload(ready, False)


def test_without_login_it_explains_what_to_do(ready, server):
    youtube.prepare(ready, False, SIGN)
    (youtube.CONFIG / "youtube-token.json").unlink()
    with pytest.raises(UserError, match="youtube-login"):
        youtube.upload(ready, False)


def test_login_keeps_the_permission_private(server):
    (youtube.CONFIG / "youtube-token.json").unlink()

    def browser(url):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
        assert q["code_challenge_method"] == "S256" and "youtube.force-ssl" in q["scope"]
        def visit():
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(f"{q['redirect_uri']}/?state=otro&code=malo")
            urllib.request.urlopen(f"{q['redirect_uri']}/?state={q['state']}&code=abc").read()
        threading.Thread(target=visit).start()
    youtube.login(browser)
    path = youtube.CONFIG / "youtube-token.json"
    assert json.loads(path.read_text()) == {"refresh_token": "renovar"} and path.stat().st_mode & 0o777 == 0o600
    form = dict(urllib.parse.parse_qsl(Fake.log[-1][4].decode()))
    assert form["code"] == "abc" and len(form["code_verifier"]) >= 43


def test_description_is_ready_to_paste(project):  # noqa: F811
    from lyricvideo.youtube import _describe
    project.data.update(source="https://youtu.be/abcdefghijk?list=RDabc")
    (project.root / "descripcion.md").write_text("Un barco de papel.\n")
    text = _describe(project, "Banda - Mar azul", "Banda", "Mar azul", {**SIGN, "made_with": "Hecho con la skill X"})
    for part in ("Un barco de papel.", "https://youtu.be/abcdefghijk\n", "LinkedIn: https://l.test/ana", "GitHub: https://g.test/ana", "Hecho con la skill X", "#Banda #MarAzul #LyricVideo"):
        assert part in text
    (project.root / "descripcion.md").unlink()
    assert "\n\n\n" not in _describe(project, "Mar", None, "Mar", SIGN)
    project.data.update(source="/musica/Banda - Mar (Video) [eAA_S1LQ610].mp3")           # así nombra yt-dlp los archivos
    assert "https://youtu.be/eAA_S1LQ610\n" in _describe(project, "Mar", None, "Mar", SIGN)
