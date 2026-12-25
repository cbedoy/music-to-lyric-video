"""Golpes de batería, para que las luces laten con la canción."""
import subprocess
from pathlib import Path

import numpy as np

RATE, HOP = 22050, 256


def hits(song: Path, start: float, end: float, gap: float = .24) -> list[float]:
    """Segundos de la canción donde entra un golpe fuerte."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(max(0, start - 1)), "-t", str(end - start + 2), "-i", str(song),
                          "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32)
    frames = np.lib.stride_tricks.sliding_window_view(audio, 1024)[::HOP] * np.hanning(1024)
    level = np.log1p(20 * np.abs(np.fft.rfft(frames, axis=1)))
    rise = np.maximum(np.diff(level, axis=0), 0).sum(axis=1)
    reach = int(gap * RATE / HOP)
    base, found, floor = max(0, start - 1), [], .15 * np.percentile(rise, 99.5)
    for n, value in enumerate(rise):
        near = rise[max(0, n - reach):n + reach + 1]
        if value == near.max() and value > max(floor, near.mean() * 1.6):
            at = base + (n * HOP + 1024) / RATE
            if start <= at < end and (not found or at - found[-1] >= gap):
                found.append(round(float(at), 3))
    return found
