import subprocess

import pytest


@pytest.fixture
def tone(tmp_path):
    """Crea un audio real de 2 s; `freq` distinto produce otra canción."""

    def make(name, freq=440, folder="src"):
        path = tmp_path / folder / name
        path.parent.mkdir(exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
             f"sine=frequency={freq}:duration=2", str(path)],
            check=True,
        )
        return path

    return make
