"""Modelos de audio. Es el único módulo que importa torch, y lo hace al usarse."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .loudness import SILENCE_DB, Loudness
from .project import UserError
from .text import Line, normalize
from .timing import Timed

DEFAULT_MODEL = "large-v3-turbo"
MAX_LINE_WORDS = 8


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


def split_words(words: list[Timed], limit: int = MAX_LINE_WORDS) -> list[list[Timed]]:
    """Parte un segmento largo donde quien canta hace la pausa más larga."""
    if len(words) <= limit:
        return [words]
    # Nunca deja una sola palabra suelta en un extremo.
    cut = max(range(2, len(words) - 1), key=lambda i: words[i].start - words[i - 1].end)
    return split_words(words[:cut], limit) + split_words(words[cut:], limit)


class Engine:
    def __init__(self, model: str = DEFAULT_MODEL):
        self.model = model
        self._whisper = None

    @property
    def whisper(self):
        if self._whisper is None:
            import stable_whisper

            if not (models_dir() / f"{self.model}.pt").exists() and self.model not in ("turbo", "large"):
                raise UserError(f"Falta el modelo {self.model}. Descárgalo con: lyric-video download-models {self.model}")
            # En CPU: los tiempos por palabra necesitan float64, que la GPU de Apple no tiene.
            self._whisper = stable_whisper.load_model(self.model, device="cpu", download_root=str(models_dir()))
        return self._whisper

    def separate(self, song: Path, out: Path) -> None:
        with tempfile.TemporaryDirectory() as folder:
            command = [sys.executable, "-m", "demucs", "-n", "htdemucs", "--two-stems", "vocals",
                       "-o", folder, "--filename", "{stem}.{ext}"]
            for device in ("mps", "cpu"):
                result = subprocess.run([*command, "-d", device, str(song)], capture_output=True, text=True)
                stem = Path(folder) / "htdemucs" / "vocals.wav"
                if result.returncode == 0 and stem.exists():
                    shutil.move(stem, out)
                    return
        raise UserError("No se pudo separar la voz: " + (result.stderr.strip().splitlines() or ["sin detalle"])[-1])

    def _language(self, vocals: Path) -> str:
        """Detecta el idioma en los 30 s con más voz, no en la introducción."""
        import numpy as np
        import whisper

        audio = whisper.load_audio(str(vocals))
        size, step = 30 * 16000, 5 * 16000
        starts = range(0, max(1, len(audio) - size), step)
        best = max(starts, key=lambda s: float(np.sum(audio[s:s + size] ** 2)))
        mel = whisper.log_mel_spectrogram(whisper.pad_or_trim(audio[best:best + size]), self.whisper.dims.n_mels)
        _, scores = self.whisper.detect_language(mel)
        return max(scores, key=scores.get)

    def transcribe(self, vocals: Path, language: str | None) -> tuple[str, list[Line], list[Timed]]:
        language = language or self._language(vocals)
        result = self.whisper.transcribe(str(vocals), language=language, condition_on_previous_text=False, verbose=None)
        level = Loudness(vocals)
        lines, timed = [], []
        for segment in result.segments:
            words = [_timed(w) for w in segment.words]
            # Whisper inventa frases en los silencios.
            words = [w for w in words if normalize(w.text) and level(w.start, w.end) >= SILENCE_DB]
            for part in split_words(words) if words else []:
                lines.append(Line(" ".join(w.text for w in part)))
                timed.extend(part)
        return language, lines, timed

    def align(self, vocals: Path, lines: list[Line], language: str | None) -> tuple[str, list[Timed]]:
        language = language or self._language(vocals)
        text = "\n".join(" ".join(word for word, _ in line.words) for line in lines)
        result = self.whisper.align(str(vocals), text, language=language, original_split=True, verbose=None)
        if result is None:
            return language, []
        return language, [_timed(w) for segment in result.segments for w in segment.words]


def _timed(word) -> Timed:
    return Timed(word.word.strip(), float(word.start), float(word.end), float(word.probability or 0))
