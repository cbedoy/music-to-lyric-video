"""Evidencias del sitio y del README: fragmentos mudos de videos reales, listados en site/evidence.json."""
import json
import re
import shutil
import subprocess
import tempfile
from datetime import date
from html import escape
from pathlib import Path

from .project import Project, UserError
from .reference import guess_song
from .signature import SKILL
from .styles import chosen

MAX = 5.0                   # segundos por fragmento
NAMES = {"propio": "One-off art", "bedoy": "Bedoy", "cine-3d": "Cine 3D", "pintura": "Pintura", "grabado": "Grabado", "tipografia": "Tipografía"}
MARKS = re.compile(r"(<!-- evidence:start -->).*?(<!-- evidence:end -->)", re.S)


def load(root: Path = SKILL) -> list[dict]:
    return json.loads((root / "site/evidence.json").read_text(encoding="utf-8"))


def video_id(link: str) -> str:
    found = re.fullmatch(r"(?:https://(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/))?([\w-]{11})(?:[?&][\w=&.-]*)?", link.strip())
    if not found:
        raise UserError(f"No parece un link de YouTube: {link}")
    return found[1]


def _figure(e: dict) -> str:
    image = (f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="images/{e["file"]}.jpg">'
             f'<img src="images/{e["file"]}.webp" alt="{escape(e["alt"])}" width="600" height="338" loading="lazy"></picture>')
    track, link = escape(e["track"]), ""
    if e.get("youtube"):
        url = f"https://youtu.be/{video_id(e['youtube'])}"
        image = f'<a class="play" href="{url}" data-video="{video_id(e["youtube"])}" data-title="{track}">{image}<span>Play with sound</span></a>'
        link = f' <a href="{url}" aria-label="{track} on YouTube">Open on YouTube</a>'
    return f"""      <figure class="piece" data-kind="{escape(e['style'])}">
        {image}
        <figcaption><strong>{track}</strong> <span>{escape(e['artist'])}</span> <em>{escape(e['technique'])}</em>{link}</figcaption>
      </figure>"""


def _site(entries: list[dict]) -> str:
    return "\n".join(map(_figure, entries)) + f'\n      <p class="credit">{_credit(entries)}</p>'


def _picture(e: dict) -> str:
    image = f"![{escape(e['alt'])}](site/images/{e['file']}.webp)"
    return f"[{image}](https://youtu.be/{video_id(e['youtube'])})" if e.get("youtube") else image


def _readme(entries: list[dict]) -> str:
    cells = [f"**{escape(e['track'])}** · {escape(e['artist'])}<br>{escape(e['technique'])}<br>"
             f"{_picture(e)}" for e in entries]
    rows = [cells[i:i + 2] + [""] * (2 - len(cells[i:i + 2])) for i in range(0, len(cells), 2)]
    return "\n".join(["| | |", "|---|---|", *(f"| {a} | {b} |" for a, b in rows), "", _credit(entries)])


def _credit(entries: list[dict]) -> str:
    others = sorted({e["artist"] for e in entries if not e["own"]}, key=str.casefold)
    if not others:
        return "The previews are silent."
    names = others[0] if len(others) == 1 else f"{', '.join(others[:-1])} and {others[-1]}"
    return (f"The previews are silent. The videos for songs by {escape(names)} are fan-made, not official, "
            "and imply no endorsement by the artists.")


def build(root: Path = SKILL, write: bool = True) -> list[Path]:
    """Reescribe la galería en las dos páginas y devuelve las que cambiaron."""
    entries, new = load(root), {}
    for page, draw in ((root / "site/index.html", _site), (root / "README.md", _readme)):
        text = page.read_text(encoding="utf-8")
        if not MARKS.search(text):
            raise UserError(f"Faltan las marcas <!-- evidence:start --> y <!-- evidence:end --> en {page}")
        fresh = MARKS.sub(lambda m: f"{m[1]}\n{draw(entries)}\n{m[2]}", text)
        if fresh != text:
            new[page] = fresh
    if write:
        for page, text in new.items():
            page.write_text(text, encoding="utf-8")
    return list(new)


def _video(project: Project) -> Path:
    made = sorted(project.root.glob("video*/renders/*.mp4"), key=lambda p: p.stat().st_mtime)
    if not made:
        raise UserError("No hay un MP4 exportado de esta canción. Indícalo con --video")
    return made[-1]


def add(project: Project, start: float, length: float, alt: str, technique: str | None = None, own: bool = False,
        video: Path | None = None, root: Path = SKILL, youtube: str | None = None) -> dict:
    """Recorta un fragmento mudo y lo publica en las dos galerías, el más nuevo primero."""
    if not alt.strip():
        raise UserError("Describe en inglés lo que se ve, con --alt")
    published = {"youtube": video_id(youtube)} if youtube else {}
    if start < 0 or not 0 < length <= MAX or start + length > project.data["duration"] + .01:
        raise UserError(f"El fragmento debe caber en la canción y durar {MAX:.0f} s como máximo")
    if not own and project.lyrics_json.exists():
        lines = json.loads(project.lyrics_json.read_text(encoding="utf-8"))["lines"]
        if any(l["start"] - .5 < start + length and l["end"] + 1 > start for l in lines):
            raise UserError("En ese tramo hay letra. De otros artistas solo van instrumentales; usa --own si la canción es de la persona")
    if not shutil.which("img2webp"):
        raise UserError("Falta img2webp: brew install webp")
    video = video or _video(project)
    build(root, write=False)                            # si falta una marca, falla antes de crear archivos
    entries, images = load(root), root / "site/images"
    guessed = guess_song(project.data["title"])
    style = chosen(project)
    name = base = f"{project.data['slug']}-{round(start)}"
    n = 2
    while (images / f"{name}.webp").exists():
        name, n = f"{base}-{n}", n + 1
    with tempfile.TemporaryDirectory() as temp:
        def cut(*args):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-t", str(length), "-i", str(video), "-an", *args], check=True)
        cut("-vf", "fps=12,scale=600:-2:flags=lanczos", f"{temp}/%03d.png")
        frames = sorted(Path(temp).glob("*.png"))
        if not frames:
            raise UserError(f"{video} no tiene imagen en ese segundo")
        cut("-frames:v", "1", "-vf", "scale=1000:-2", "-q:v", "4", str(images / f"{name}.jpg"))
        subprocess.run(["img2webp", "-loop", "0", "-lossy", "-q", "50", "-m", "4", "-d", "83", *map(str, frames),
                        "-o", str(images / f"{name}.webp")], check=True, capture_output=True)
    entry = {"file": name, "track": project.data.get("track") or guessed[1], "artist": project.data.get("artist") or guessed[0] or "Unknown artist",
             "style": style, "technique": technique or NAMES.get(style, style), "alt": alt.strip(), "own": own, "date": date.today().isoformat(), **published}
    (root / "site/evidence.json").write_text(json.dumps([entry, *entries], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build(root)
    return entry
