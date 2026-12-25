"""Tramos donde se oye voz pero falta la letra."""
from collections.abc import Callable

from .timing import Timed

Level = Callable[[float, float], float]

VOICE_DB = -40.0
STEP = 0.5
BREATH = 1.0          # una pausa así de corta no separa dos tramos
PHRASE_PAUSE = 2.0    # hasta aquí, dos versos se escuchan juntos
MIN_GAP = 3.0
MAX_BLOCK = 28.0      # Whisper escucha ventanas de 30 s
MIN_CONFIDENCE = 0.6


def _voiced_steps(level: Level, start: float, end: float) -> list[float]:
    count = int((end - start) / STEP)
    return [t for t in (start + i * STEP for i in range(count)) if level(t, t + STEP) > VOICE_DB]


def _join(steps: list[float], pause: float = BREATH) -> list[tuple[float, float]]:
    ranges: list[list[float]] = []
    for t in steps:
        if ranges and t - ranges[-1][1] <= pause:
            ranges[-1][1] = t + STEP
        else:
            ranges.append([t, t + STEP])
    return [(a, b) for a, b in ranges]


def voiced_gaps(words: list[tuple[float, float]], level: Level, duration: float) -> list[tuple[float, float]]:
    empty = [t for t in _voiced_steps(level, 0, duration) if not any(a < t + STEP and b > t for a, b in words)]
    return [(a, b) for a, b in _join(empty) if b - a >= MIN_GAP]


def fill_gaps(parts: list[list[Timed]], level: Level, duration: float,
              listen: Callable[[float, float], list[list[Timed]]]) -> list[list[Timed]]:
    """Vuelve a escuchar cada hueco; solo acepta lo que mejora lo que ya había."""
    voiced = _voiced_steps(level, 0, duration)
    blocks = _join(voiced, PHRASE_PAUSE) + _join(voiced)
    done = set()
    for gap in voiced_gaps([(w.start, w.end) for part in parts for w in part], level, duration):
        # La frase completa da contexto, y corrige líneas a medias junto al hueco.
        around = (b for b in blocks if b[0] <= gap[0] < b[1] and b[1] - b[0] <= MAX_BLOCK)
        start, end = next(around, gap)
        if (start, end) in done:
            continue
        done.add((start, end))
        heard = [part for part in listen(start, end) if part]
        new = [w for part in heard for w in part]
        inside = [p for p in parts if start <= (p[0].start + p[-1].end) / 2 <= end]
        if len(new) <= sum(map(len, inside)) or sum(w.confidence for w in new) / len(new) < MIN_CONFIDENCE:
            continue
        parts = sorted([p for p in parts if p not in inside] + heard, key=lambda p: p[0].start)
    return parts


def voice_start(level: Level, start: float, end: float) -> float | None:
    """Primer momento con voz dentro de la ventana, o None si no hay."""
    count = int((end - start) / .05)
    return next((start + i * .05 for i in range(count) if level(start + i * .05, start + i * .05 + .1) > VOICE_DB), None)
