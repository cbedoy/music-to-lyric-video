import json
import subprocess

import pytest

from lyricvideo.look import evenly, facts, sheet
from lyricvideo.project import UserError


@pytest.fixture
def clip(tmp_path):
    out = tmp_path / "a.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=640x360:d=4:r=30", "-f", "lavfi", "-i", "sine=d=4",
                    "-metadata", "title=Prueba", "-shortest", str(out)], check=True)
    return out


def test_sheet_joins_frames_in_order(clip, tmp_path):
    out = sheet([(t, clip) for t in (0, 1, 2, 3, 3.5)], tmp_path / "hoja.jpg")
    size = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(out)], capture_output=True, text=True).stdout)["streams"][0]
    assert size["width"] > 1900 and size["height"] > 500          # cuatro por fila, dos filas


def test_facts_reads_the_exported_file(clip):
    told = facts(clip)
    assert told["size"] == "640x360" and told["title"] == "Prueba"
    assert told["duration"] == pytest.approx(4, abs=.1) and told["volume"] < 0


def test_evenly_stays_inside_the_video():
    times = evenly(100, 8)
    assert len(times) == 8 and times[0] > 0 and times[-1] < 100


def test_bad_times_are_explained(clip, tmp_path):
    with pytest.raises(UserError):
        sheet([(99, clip)], tmp_path / "hoja.jpg")
