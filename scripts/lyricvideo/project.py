"""Carpeta de una canción: rutas, project.json y pasos ya terminados."""
import hashlib
import json
import re
import unicodedata
from pathlib import Path


class UserError(Exception):
    """Problema que la persona puede resolver; el CLI solo muestra el mensaje."""


def slugify(name: str) -> str:
    name = re.sub(r"\[[^\]]*\]", " ", name)
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-") or "cancion"


def file_hash(path: Path) -> str:
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


class Project:
    def __init__(self, root: Path, data: dict):
        self.root = Path(root)
        self.data = data

    @classmethod
    def load(cls, root) -> "Project":
        root = Path(root).expanduser().resolve()
        path = root / "project.json"
        if not path.is_file():
            raise UserError(f"{root} no es una canción preparada. Corre primero: music-to-lyric-video ingest CANCION")
        return cls(root, json.loads(path.read_text(encoding="utf-8")))

    def save(self) -> None:
        path = self.root / "project.json"
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(path)

    @property
    def song(self) -> Path:
        return self.root / "audio" / self.data["song"]

    @property
    def vocals(self) -> Path:
        return self.root / "audio" / "vocals.wav"

    @property
    def lyrics_txt(self) -> Path:
        return self.root / "lyrics.txt"

    @property
    def lyrics_json(self) -> Path:
        return self.root / "lyrics.json"

    def is_fresh(self, step: str, key: str) -> bool:
        return self.data["steps"].get(step) == key

    def mark(self, step: str, key: str) -> None:
        self.data["steps"][step] = key
