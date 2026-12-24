"""Volumen de la pista de voz en un intervalo, en dBFS."""
import numpy as np
import soundfile as sf

SILENCE_DB = -45.0
MIN_WINDOW = 0.05


class Loudness:
    def __init__(self, path):
        samples, self.rate = sf.read(path, dtype="float32", always_2d=True)
        self.samples = samples.mean(axis=1)

    def __call__(self, start: float, end: float) -> float:
        if end - start < MIN_WINDOW:
            middle = (start + end) / 2
            start, end = middle - MIN_WINDOW / 2, middle + MIN_WINDOW / 2
        part = self.samples[max(0, int(start * self.rate)):max(0, int(end * self.rate))]
        if not len(part):
            return -120.0
        return float(20 * np.log10(max(np.sqrt(np.mean(part**2)), 1e-6)))
