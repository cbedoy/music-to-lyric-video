import subprocess

from lyricvideo.loudness import Loudness


def test_level_tells_voice_from_silence(tmp_path):
    path = tmp_path / "v.wav"
    # 1 s de tono y 1 s de silencio
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=duration=1,apad=whole_dur=2", str(path)], check=True)
    level = Loudness(path)
    assert level(0.2, 0.8) > -30
    assert level(1.2, 1.8) < -80
    assert level(0.5, 0.5) > -30     # intervalo vacío: mira alrededor
    assert level(50, 51) < -80       # fuera del audio
