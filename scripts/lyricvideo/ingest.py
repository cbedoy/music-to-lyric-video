"""Convierte un archivo o link de YouTube en la carpeta de una canción."""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from .project import Project, UserError, file_hash, slugify

EXTENSIONS = {".mp3", ".wav"}
YT_DOWN_SIBLING = Path(__file__).resolve().parents[3] / "yt-down/scripts/yt-down"


def _probe_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0",
         "-show_entries", "stream=codec_type:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True,
    )
    try:
        info = json.loads(result.stdout or "{}")
        duration = float(info["format"]["duration"]) if info.get("streams") else 0.0
    except (KeyError, ValueError):
        duration = 0.0
    if result.returncode != 0 or duration <= 0:
        raise UserError(f"{path.name} no tiene audio que se pueda leer. Prueba con otro MP3 o WAV.")
    return duration


def _download(url: str, folder: str, run) -> Path:
    yt_down = shutil.which("yt-down") or str(YT_DOWN_SIBLING)
    result = run([yt_down, "-o", folder, url], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    files = sorted(Path(folder).glob("*.mp3"))
    if result.returncode != 0 or not files:
        detail = (result.stderr or result.stdout or "").strip().splitlines()
        reason = f" ({detail[-1]})" if detail else ""
        raise UserError(f"No se pudo descargar de YouTube{reason}. Pásame el MP3 o WAV de la canción.")
    return files[0]


def _choose_root(base: Path, slug: str, audio_hash: str) -> Path:
    n = 1
    while True:
        root = base / (slug if n == 1 else f"{slug}-{n}")
        if not root.exists():
            return root
        if (root / "project.json").is_file() and Project.load(root).data["audio_hash"] == audio_hash:
            return root
        n += 1


def ingest(source: str, base: Path, run=subprocess.run) -> Project:
    if re.match(r"https?://", source):
        with tempfile.TemporaryDirectory() as folder:
            return _create(_download(source, folder, run), source, base)
    path = Path(source).expanduser()
    if not path.is_file():
        raise UserError(f"No encontré la canción: {path}")
    if path.suffix.lower() not in EXTENSIONS:
        raise UserError(f"{path.name} no sirve: necesito un MP3 o WAV.")
    return _create(path, str(path.resolve()), base)


def _create(path: Path, source: str, base: Path) -> Project:
    duration = _probe_duration(path)
    audio_hash = file_hash(path)
    title = re.sub(r"\s*\[[^\]]*\]\s*$", "", path.stem)
    slug = slugify(path.stem)
    root = _choose_root(Path(base).expanduser(), slug, audio_hash)
    if root.exists():
        return Project.load(root)

    root.parent.mkdir(parents=True, exist_ok=True)
    # Se arma aparte y se renombra: una falla a medias no deja una carpeta incompleta.
    staging = Path(tempfile.mkdtemp(prefix=".ingest-", dir=root.parent))
    try:
        (staging / "audio").mkdir()
        song = "song" + path.suffix.lower()
        shutil.copyfile(path, staging / "audio" / song)
        project = Project(staging, {
            "slug": root.name, "title": title, "source": source, "song": song,
            "duration": duration, "audio_hash": audio_hash, "steps": {},
        })
        project.save()
        staging.chmod(0o755)
        staging.rename(root)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return Project(root, project.data)
