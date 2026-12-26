"""Dos sombras: arriba camina una persona, abajo siempre van dos. Correr: music-to-lyric-video art PROYECTO"""
from pathlib import Path

from lyricvideo.lienzo import World, publish

HERE = Path(__file__).resolve().parent
publish(HERE.parent, [World("mundo", 0, 226.773, HERE / "mundo.js", titles=[
    {"text": "AL PASAR", "top": 215, "size": 190, "spacing": 6, "in": .7, "out": 3.95},
    {"text": "MORFEMA", "top": 455, "size": 46, "spacing": 26, "color": "#ffc24b", "in": 1.5, "out": 3.95}])])
