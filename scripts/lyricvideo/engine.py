"""Modelos de audio. Es el único módulo que importa torch, y lo hace al usarse."""
import os
from pathlib import Path

DEFAULT_MODEL = "large-v3-turbo"


def models_dir() -> Path:
    default = Path.home() / ".cache/lyric-video/whisper"
    return Path(os.environ.get("LYRIC_VIDEO_MODELS", default))


def download_demucs() -> None:
    from demucs.pretrained import get_model

    get_model("htdemucs")


def download_whisper(name: str = DEFAULT_MODEL) -> None:
    import whisper

    models_dir().mkdir(parents=True, exist_ok=True)
    whisper._download(whisper._MODELS[name], str(models_dir()), False)
