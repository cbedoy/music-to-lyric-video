"""Hojas de cuadros para revisar el video de un vistazo, antes y después de exportar."""
import json
import re
import subprocess
import tempfile
from pathlib import Path

from .captions import video_folder
from .project import Project, UserError

COMMAND = Path(__file__).resolve().parents[1] / "music-to-lyric-video"


def evenly(duration: float, count: int) -> list[float]:
    return [round(duration * (n + .5) / count, 2) for n in range(count)]


def tile(frames: list[Path], out: Path, columns: int = 4, width: int = 480) -> Path:
    rows = (len(frames) + columns - 1) // columns
    with tempfile.TemporaryDirectory() as temp:
        for n, frame in enumerate(frames):
            (Path(temp) / f"{n:03}.png").symlink_to(frame.resolve())
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{temp}/%03d.png", "-vf", f"scale={width}:-2,tile={columns}x{rows}:padding=4", "-frames:v", "1", "-q:v", "3", str(out)], check=True)
    return out


def sheet(shots: list[tuple[float, Path]], out: Path) -> Path:
    """Una sola imagen con los cuadros pedidos de un MP4, cuatro por fila."""
    with tempfile.TemporaryDirectory() as temp:
        frames = []
        for n, (at, video) in enumerate(shots):
            frame = Path(temp) / f"f{n:03}.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(at), "-i", str(video), "-frames:v", "1", str(frame)])
            if not frame.exists():
                raise UserError(f"No hay cuadro en el segundo {at} de {video}")
            frames.append(frame)
        return tile(frames, out)


def facts(video: Path) -> dict:
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(video)], capture_output=True, text=True, check=True).stdout)
    picture = next(s for s in info["streams"] if s["codec_type"] == "video")
    heard = subprocess.run(["ffmpeg", "-i", str(video), "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    level = re.search(r"mean_volume: (-?[\d.]+)", heard)
    return {"weight": f"{video.stat().st_size / 1e6:.0f} MB", "size": f"{picture['width']}x{picture['height']}", "duration": float(info["format"]["duration"]),
            "volume": float(level[1]) if level else None, **info["format"].get("tags", {})}


def look(project: Project, times: list[float] | None, vertical: bool, final: bool) -> tuple[Path, dict]:
    folder = video_folder(project, vertical)
    times = times or evenly(project.data["duration"], 24)
    if final:
        made = sorted((folder / "renders").glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if not made:
            raise UserError(f"No hay video exportado. Corre primero: music-to-lyric-video export {project.root}")
        return sheet([(t, made[-1]) for t in times], folder / "revision-final.jpg"), {"file": str(made[-1]), **facts(made[-1])}
    return tile(snapshots(folder, times), folder / "revision.jpg"), {}


def snapshots(folder: Path, times: list[float]) -> list[Path]:
    """Cuadros de un proyecto HyperFrames sin exportarlo."""
    run = subprocess.run([str(COMMAND), "hf", "snapshot", "--at", ",".join(map(str, times))], cwd=folder, capture_output=True, text=True)
    taken = sorted((folder / ".hyperframes/artifacts/snapshots").glob("*/"), key=lambda p: p.stat().st_mtime)
    if run.returncode or not taken:
        raise UserError("No se pudieron sacar los cuadros: " + (run.stderr or run.stdout).strip()[-400:])
    return sorted(taken[-1].glob("frame-*.png"))[:len(times)]
