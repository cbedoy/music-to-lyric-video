"""Subir el video exportado a YouTube con la API oficial. Ver references/youtube.md."""
import base64
import hashlib
import json
import mimetypes
import os
import re
import secrets
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .approval import require_approved
from .project import Project, UserError
from .reference import guess_song
from .signature import MADE_WITH, load_signature, made_by_others

AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN = "https://oauth2.googleapis.com/token"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3"
SCOPE = "https://www.googleapis.com/auth/youtube.force-ssl"     # el único que también acepta subtítulos
CONFIG = Path.home() / ".config/lyric-video"                    # fuera del repositorio
PRIVACY = ("private", "unlisted", "public")
WAIT, TRIES = 2, 6


def _folder(project: Project, vertical: bool) -> Path:
    return project.root / ("youtube-vertical" if vertical else "youtube")


def _render(project: Project, vertical: bool) -> Path:
    found = sorted((project.root / ("video-vertical" if vertical else "video") / "renders").glob(f"{project.data['slug']}*.mp4"),
                   key=lambda p: p.stat().st_mtime)
    if not found:
        raise UserError(f"No hay video exportado. Corre primero: music-to-lyric-video export {project.root}")
    if found[-1].stat().st_mtime < project.lyrics_json.stat().st_mtime:
        raise UserError(f"La letra cambió después de exportar el video. Corre otra vez: music-to-lyric-video export {project.root}")
    return found[-1]


def _srt(doc: dict) -> str:
    def clock(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    lines = doc["lines"]
    ends = [min(a["end"], b["start"]) for a, b in zip(lines, lines[1:])] + [line["end"] for line in lines[-1:]]
    return "\n".join(f"{n}\n{clock(line['start'])} --> {clock(end)}\n{line['text']}\n" for n, (line, end) in enumerate(zip(lines, ends), 1))


def _hashtags(*names: str | None) -> str:
    joined = ["".join(w[:1].upper() + w[1:] for w in re.findall(r"\w+", n or "")) for n in names]
    return " ".join(f"#{t}" for t in dict.fromkeys(joined) if t)


def _describe(project: Project, name: str, artist: str, track: str, sign: dict) -> str:
    """Texto listo para pegar. Lo que se ve en el video sale de descripcion.md, que escribe quien hizo el arte."""
    about = project.root / "descripcion.md"
    source = re.search(r"(?:youtu\.be/|[?&]v=|\[)([\w-]{11})(?![\w-])", str(project.data.get("source", "")))
    parts = [f"{name} (Lyric Video)",
             about.read_text(encoding="utf-8").strip() if about.exists() else "",
             f"🎧 Canción original: https://youtu.be/{source[1]}" if source else "",
             f"{sign['text']} {sign['emojis']}".strip() + "\n" + "\n".join(f"{k}: {v}" for k, v in sign["links"].items()),
             f"🛠️ {sign['made_with']}" if sign.get("made_with") else "",
             f"🌶️ 🇲🇽 {MADE_WITH}" if made_by_others(sign) else "",
             f"Música y letra: {artist or 'sus autores'}. Todos los derechos de la canción son de sus titulares.\n"
             f"Video, animación y arte: {sign['author']}. Video hecho por un fan, sin relación oficial con el artista.",
             _hashtags(artist, track, "LyricVideo", "VideoConLetra")]
    return "\n\n".join(p for p in parts if p)


def _save(path: Path, info: dict) -> None:
    path.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")


def prepare(project: Project, vertical: bool, sign: dict | None = None, privacy: str | None = None, cover: float | None = None) -> dict:
    """Datos, subtítulos y miniatura, listos para revisar. No sube nada."""
    require_approved(project)
    sign, folder, video = sign or load_signature(), _folder(project, vertical), _render(project, vertical)
    folder.mkdir(exist_ok=True)
    doc = json.loads(project.lyrics_json.read_text(encoding="utf-8"))
    path = folder / "video.json"
    if path.exists():
        info = json.loads(path.read_text(encoding="utf-8"))
    else:
        guessed = guess_song(project.data["title"])
        artist, track = project.data.get("artist") or guessed[0], project.data.get("track") or guessed[1]
        track = track.capitalize() if track.isupper() and " " in track else track
        name = (f"{artist} - {track}" if artist else track).replace("<", "").replace(">", "")
        tags = [t for t in (artist, track, "lyric video", "letra", "video con letra", "lyrics", "karaoke") if t]
        info = {
            "title": f"{name[:86]} (Lyric Video)",
            "description": _describe(project, name, artist, track, sign),
            "tags": list(dict.fromkeys(t.replace("<", "").replace(">", "") for t in tags)),
            "category": "10", "language": doc["language"], "privacy": "private", "made_for_kids": False, "synthetic": False,
        }
    if privacy:
        info["privacy"] = privacy
    _save(path, info)
    (folder / "descripcion.txt").write_text(info["description"] + "\n", encoding="utf-8")      # para pegarla a mano
    (folder / "subtitulos.srt").write_text(_srt(doc), encoding="utf-8")
    image = folder / "miniatura.jpg"
    if cover is not None or not image.exists():
        length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                                      capture_output=True, text=True, check=True).stdout)
        at = min(length * .25 if cover is None else cover, max(0, length - .1))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{at:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=1280:-2", "-q:v", "2", str(image)], check=True)
    return {**info, "video": str(video), "folder": str(folder)}


def _validate(info: dict) -> None:
    size = sum(len(t) + (2 if " " in t else 0) for t in info["tags"]) + max(0, len(info["tags"]) - 1)
    for bad, text in ((not info["title"].strip() or len(info["title"]) > 100, "el título debe tener de 1 a 100 caracteres"),
                      (len(info["description"].encode()) > 5000, "la descripción pasa de 5000 caracteres"),
                      (any(c in info["title"] + info["description"] for c in "<>"), "título y descripción no aceptan < ni >"),
                      (size > 500, "las etiquetas pasan de 500 caracteres"),
                      (info["privacy"] not in PRIVACY, f"privacy debe ser {', '.join(PRIVACY)}")):
        if bad:
            raise UserError(f"YouTube no lo aceptaría: {text}. Corrige video.json")


def _request(method: str, url: str, body=None, **headers):
    """(código, cabeceras, cuerpo). Un corte de red cuenta como 503."""
    request = urllib.request.Request(url, data=body, method=method, headers={k.replace("_", "-"): str(v) for k, v in headers.items()})
    try:
        with urllib.request.urlopen(request, timeout=300) as answer:
            return answer.status, answer.headers, answer.read()
    except urllib.error.HTTPError as error:
        return error.code, error.headers, error.read()
    except (urllib.error.URLError, OSError):
        return 503, {}, b""


def _fail(what: str, code: int, body: bytes) -> UserError:
    try:
        error = json.loads(body)
        text = error["error"]["message"] if isinstance(error["error"], dict) else error.get("error_description", error["error"])
    except (ValueError, KeyError, TypeError):
        text = "sin detalle"
    return UserError(f"{what} (código {code}): {text}")


def _client() -> dict:
    path = CONFIG / "google-client.json"
    if not path.exists():
        raise UserError(f"Falta {path}. Los pasos están en references/youtube.md")
    try:
        return json.loads(path.read_text(encoding="utf-8"))["installed"]
    except (ValueError, KeyError) as error:
        raise UserError(f"{path} no es de un cliente de tipo «App de escritorio». Ver references/youtube.md") from error


def _token(**form) -> dict:
    client = _client()
    form.update(client_id=client["client_id"], client_secret=client.get("client_secret", ""))
    code, _, body = _request("POST", TOKEN, urllib.parse.urlencode(form).encode(), Content_Type="application/x-www-form-urlencoded")
    if code != 200:
        raise _fail("Google no dio permiso; si caducó, corre otra vez music-to-lyric-video youtube-login", code, body)
    return json.loads(body)


def login(browser=webbrowser.open) -> None:
    """La persona acepta en su navegador; aquí solo llega el permiso de su propio cliente."""
    client, state = _client(), secrets.token_urlsafe(24)
    verifier, answer = secrets.token_urlsafe(64), {}

    class Back(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
            good = secrets.compare_digest(query.get("state", ""), state)
            if good:
                answer.update(query)
            self.send_response(200 if good else 400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("Listo. Ya puedes cerrar esta pestaña.".encode() if good else b"")

    with HTTPServer(("127.0.0.1", 0), Back) as web:
        web.timeout, limit = 5, time.time() + 300
        home = f"http://127.0.0.1:{web.server_port}"
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
        url = AUTH + "?" + urllib.parse.urlencode({
            "client_id": client["client_id"], "redirect_uri": home, "response_type": "code", "scope": SCOPE,
            "code_challenge": challenge, "code_challenge_method": "S256", "state": state})
        print("Acepta el permiso en tu navegador (5 minutos).")
        browser(url)
        while not answer and time.time() < limit:
            web.handle_request()
    if "code" not in answer:
        raise UserError(f"No se completó el permiso: {answer.get('error', 'se acabó el tiempo')}")
    token = _token(grant_type="authorization_code", code=answer["code"], code_verifier=verifier, redirect_uri=home)
    if "refresh_token" not in token:
        raise UserError("Google no entregó un permiso duradero. Corre otra vez music-to-lyric-video youtube-login")
    path = CONFIG / "youtube-token.json"
    path.unlink(missing_ok=True)
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as file:
        json.dump({"refresh_token": token["refresh_token"]}, file)


def _access() -> str:
    path = CONFIG / "youtube-token.json"
    if not path.exists():
        raise UserError("Falta conectar tu cuenta de YouTube. Corre: music-to-lyric-video youtube-login")
    return "Bearer " + _token(grant_type="refresh_token", refresh_token=json.loads(path.read_text())["refresh_token"])["access_token"]


def _send_video(video: Path, info: dict, access: str) -> str:
    size = video.stat().st_size
    body = json.dumps({
        "snippet": {"title": info["title"], "description": info["description"], "tags": info["tags"], "categoryId": info["category"],
                    "defaultLanguage": info["language"], "defaultAudioLanguage": info["language"]},
        "status": {"privacyStatus": info["privacy"], "selfDeclaredMadeForKids": info["made_for_kids"],
                   "containsSyntheticMedia": info["synthetic"]}}).encode()
    code, headers, answer = _request("POST", f"{UPLOAD}/videos?uploadType=resumable&part=snippet%2Cstatus", body, Authorization=access,
                                     Content_Type="application/json; charset=UTF-8", X_Upload_Content_Length=size, X_Upload_Content_Type="video/mp4")
    if code != 200:
        raise _fail("YouTube no aceptó el video", code, answer)
    session, sent = headers["Location"], 0
    for attempt in range(TRIES):
        with open(video, "rb") as file:
            file.seek(sent)
            extra = {"Content_Range": f"bytes {sent}-{size - 1}/{size}"} if sent else {}
            code, headers, answer = _request("PUT", session, file, Authorization=access, Content_Length=size - sent, Content_Type="video/mp4", **extra)
        if code not in (200, 201, 308) and code < 500:
            break
        if code >= 500 or code == 308:
            time.sleep(WAIT * 2 ** attempt)
            code, headers, answer = _request("PUT", session, b"", Authorization=access, Content_Length=0, Content_Range=f"bytes */{size}")
            if code == 308:
                sent = int(headers["Range"].rsplit("-", 1)[1]) + 1 if headers.get("Range") else 0
        if code in (200, 201):
            return json.loads(answer)["id"]
    raise _fail("La subida se cortó. Antes de repetirla, revisa en YouTube Studio que el video no haya llegado", code, answer)


def _send_captions(path: Path, video_id: str, language: str, access: str) -> None:
    mark = "lyricvideo" + secrets.token_hex(8)
    about = json.dumps({"snippet": {"videoId": video_id, "language": language, "name": "Letra"}})
    body = (f"--{mark}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{about}\r\n--{mark}\r\nContent-Type: application/octet-stream\r\n\r\n"
            f"{path.read_text(encoding='utf-8')}\r\n--{mark}--\r\n").encode()
    code, _, answer = _request("POST", f"{UPLOAD}/captions?uploadType=multipart&part=snippet", body, Authorization=access,
                               Content_Type=f"multipart/related; boundary={mark}")
    if code not in (200, 201):
        raise _fail("No se pudieron subir los subtítulos", code, answer)


def _send_cover(path: Path, video_id: str, access: str) -> None:
    code, _, answer = _request("POST", f"{UPLOAD}/thumbnails/set?videoId={video_id}", path.read_bytes(), Authorization=access,
                               Content_Type=mimetypes.guess_type(path.name)[0])
    if code not in (200, 201):
        raise _fail("No se pudo poner la miniatura", code, answer)


def upload(project: Project, vertical: bool) -> tuple[str, list[str]]:
    """Sube video, subtítulos y miniatura. Si algo faltó, otra corrida solo completa lo que falta."""
    require_approved(project)
    folder = _folder(project, vertical)
    path, done_path = folder / "video.json", folder / "subido.json"
    if not path.exists():
        raise UserError(f"Primero prepara y revisa los datos: music-to-lyric-video youtube {project.root}")
    info = json.loads(path.read_text(encoding="utf-8"))
    _validate(info)
    done = json.loads(done_path.read_text(encoding="utf-8")) if done_path.exists() else {}
    has_lyrics = (folder / "subtitulos.srt").stat().st_size > 0
    if done.get("id") and done.get("cover") and (done.get("captions") or not has_lyrics):
        raise UserError(f"Este video ya se subió: https://youtu.be/{done['id']}. Para subirlo como otro video, mueve {done_path}")
    video = None if done.get("id") else _render(project, vertical)
    access, problems = _access(), []
    if video:
        done = {"id": _send_video(video, info, access), "file": video.name, "privacy": info["privacy"]}
        _save(done_path, done)
    steps = [("cover", lambda: _send_cover(folder / "miniatura.jpg", done["id"], access))]
    if has_lyrics:
        steps.append(("captions", lambda: _send_captions(folder / "subtitulos.srt", done["id"], info["language"], access)))
    for name, step in steps:
        if not done.get(name):
            try:
                step()
                done[name] = True
                _save(done_path, done)
            except UserError as error:
                problems.append(str(error))
    return f"https://youtu.be/{done['id']}", problems
