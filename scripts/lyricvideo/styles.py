"""Estilos visuales: arte propio de cada canción (el default), Bedoy y los que traen su letra, cámara y escenas. Ver references/styles.md."""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from .kinetic import _split
from .lienzo import World, publish
from .project import Project, UserError

KITS = Path(__file__).with_name("estilos")
DEFAULT, HAND = "propio", "bedoy"          # HAND: se dibuja con paper, neon o lienzo, con la letra en otra capa
MANO = "@font-face { font-family: 'Mano'; src: local('Bradley Hand Bold'), local('BradleyHandITCTT-Bold'); }"
STYLES = {
    "propio": {"name": "Arte propio", "looks": "un aspecto diseñado solo para esta canción: su material, su letra, su cámara", "suits": "de cualquier tipo; se propone con `sketch`", "fonts": []},
    "bedoy": {"name": "Estilo Bedoy", "looks": "siluetas planas, figuras de luz, un hilo que une y letra gruesa que gira", "suits": "historias con personajes; es la firma de la casa"},
    "cine-3d": {"name": "Cine 3D", "looks": "lugares reales de noche, sin personajes; la letra es luz, vaho o neón", "suits": "nocturnas, de ausencia, atmosféricas",
                "scenes": ["cuarto", "vidrio", "ciudad", "camino", "coche", "asiento", "banca", "espejo"], "fonts": [("Oswald", 700), ("Nunito", 700), ("Mano", 400)], "css": MANO},
    "pintura": {"name": "Pintura al óleo", "looks": "pinceladas gruesas que respiran con la música; la letra va pintada", "suits": "nostálgicas, íntimas, de paisaje",
                "scenes": ["habitacion", "lago", "tormenta"], "fonts": [("Playfair Display", 900)]},
    "grabado": {"name": "Grabado y collage", "looks": "tinta negra, papel rasgado y dos colores, como cartel de concierto; palabras recortadas", "suits": "rock, punk, irónicas, con rabia",
                "scenes": ["ojo", "labios", "rayos", "pulmones", "mano", "polilla", "rio", "cabeza", "rosas", "luna", "reloj", "ciudad", "vortice"], "fonts": [("Archivo Black", 400), ("League Gothic", 400), ("Playfair Display", 900), ("Oswald", 700)]},
    "tipografia": {"name": "Tipografía pura", "looks": "sin dibujos: las palabras llenan el cuadro, lloran, estallan y forman la ciudad", "suits": "rápidas, con mucha letra o frases muy fuertes",
                   "scenes": ["llora", "estalla", "llena", "filas", "ciudad", "atraviesa", "late"], "fonts": [("League Gothic", 400), ("Archivo Black", 400)], "least": .1},
}
MARK = """if (typeof CLAVES !== "undefined") for (const f of LETRA) { const es = w => CLAVES.some(c => c.toLowerCase() === limpia(w[0]).toLowerCase()); if (f.w.some(es)) f.w.forEach(w => { w[3] = es(w) ? 1 : 0; }); }"""
BUILD = '''from pathlib import Path

from lyricvideo.styles import Film, publish

aqui = Path(__file__).resolve().parent
publish(aqui.parent, [Film("mundo", "{style}", aqui / "mundo.js")])
'''


def find(style: str) -> dict:
    if style not in STYLES:
        raise UserError(f"No existe el estilo {style!r}. Hay: {', '.join(STYLES)}")
    return STYLES[style]


def chosen(project: Project) -> str:
    """El estilo de la canción. Los videos de antes de que existiera el arte propio no lo tienen escrito: son Bedoy."""
    old = any((project.root / one).exists() for one in ("video", "video-vertical"))
    return project.data.get("style") or (HAND if old else DEFAULT)


def sketches(project: Project) -> Path:
    return project.root / "bocetos"


def lyric(doc: dict, strong=(), breaks=()) -> list[dict]:
    """Una frase por línea cantada (las largas se parten), sin que se encimen. Cada palabra: [texto, inicio, fin, clave]."""
    strong, groups = set(strong), []
    for line in doc["lines"]:
        for words in (part for half in _split(line["words"], set(breaks)) for part in ([half] if len(half) <= 7 else [half[:(len(half) + 1) // 2], half[(len(half) + 1) // 2:]])):
            groups.append((line["section"], words))
    out = []
    for n, (section, words) in enumerate(groups):
        loud = {w["id"] for w in words} & strong or {max(words, key=lambda w: (len(w["text"]) > 3, w["end"] - w["start"]))["id"]}
        follow = groups[n + 1][1][0]["start"] if n + 1 < len(groups) else doc["duration"] + 9
        out.append({"a": max(out[-1]["z"] if out else 0, round(words[0]["start"] - .2, 3)), "z": round(max(words[-1]["end"], min(words[-1]["end"] + 1.6, follow - .06)) if follow - .06 > words[-1]["end"] else follow - .02, 3), "s": section,
                    "w": [[w["text"], w["start"], w["end"], int(w["id"] in loud)] for w in words]})
    return out


def shots(phrases: list[dict], scenes: list[str], start: float, end: float, least: float = 5) -> list[dict]:
    """Punto de partida: tomas que cambian entre frases, en el orden de las escenas del estilo."""
    cuts = [start]
    for one in phrases:
        if start < one["a"] < end and one["a"] - cuts[-1] >= least and end - one["a"] >= least * .6:
            cuts.append(one["a"])
    return [{"a": a, "z": z, "escena": scenes[n % len(scenes)]} for n, (a, z) in enumerate(zip(cuts, [*cuts[1:], end]))]


def movie(doc: dict, style: str, start: float, end: float) -> str:
    words = [w for one in lyric(doc) for w in one["w"] if w[3]]
    takes = [{**one, "rayos": [w[1] for w in words if one["a"] <= w[1] < one["z"]]} for one in shots(lyric(doc), find(style)["scenes"], start, end, find(style).get("least", 5))]
    rows = ",\n  ".join(json.dumps(one, ensure_ascii=False) for one in takes)
    return f"// Tomas en segundos de la canción. Cámbialas y agrega escenas propias: ver references/styles.md\nconst TOMAS = [\n  {rows}];\n"


class Film(World):
    """Película de un estilo con letra propia. Dura lo que la canción; `shift` y `length` recortan una muestra."""

    def __init__(self, name, style, movie, length=None, shift=0, project=None, strong=(), breaks=(), kit=None, vertical=None):
        self.code = Path(kit) if kit else KITS / f"{style}.js"
        self.kit, self.project = find(style), Path(project) if project else Path(movie).resolve().parents[2]
        if style == HAND:
            raise UserError("El estilo Bedoy se dibuja con lyricvideo.paper, neon o lienzo: ver references/art.md")
        self.doc = json.loads((self.project / "lyrics.json").read_text(encoding="utf-8"))
        tall = Path(movie).resolve().parents[1].name.endswith("-vertical") if vertical is None else vertical
        size = (1080, 1920) if tall else (1920, 1080)
        super().__init__(name, 0, length or round(self.doc["duration"], 3), movie, size=size)
        self.style, self.shift, self.phrases = style, shift, lyric(self.doc, strong, breaks)
        self.css, fonts, card = "\n    " + self.kit["css"] if self.kit.get("css") else "", self.kit["fonts"], self.movie.with_name("arte.json")
        self.files = []
        if style == "propio" and card.is_file():
            listed = json.loads(card.read_text(encoding="utf-8")).get("fuentes", [])
            fonts = [(one[0], one[1]) for one in listed]
            self.files = [self.movie.with_name(one[2]) for one in listed if len(one) == 3]
            for lost in (p for p in self.files if not p.is_file()):
                raise UserError(f"Falta la fuente {lost}")
            self.css += "".join(f"\n    @font-face {{ font-family: '{one[0]}'; font-weight: {one[1]}; src: url('assets/fonts/{one[2]}'); }}" for one in listed if len(one) == 3)
        self.extra = "".join(f'<span style="position:absolute;opacity:0.001;font:{w} 10px \'{f}\'" data-layout-ignore>Áñ</span>' for f, w in fonts) + "\n    "

    def root(self, folder):
        return self.project

    def script(self, root):
        movie, base = self.movie.read_text(encoding="utf-8"), (KITS / "motor.js").read_text(encoding="utf-8")
        if self.style == "propio":
            if re.search(r"\b(function|const|let|var)\s+escena\b", movie):       # su propio estado manda sobre el del motor
                base = base.replace("const escena = t => ({ t });\n", "")
            return "\n".join([f"const LETRA = {json.dumps(self.phrases, ensure_ascii=False)};", base, movie, MARK])
        kit = [base, self.code.read_text(encoding="utf-8")]
        # mundo.js va antes que el estilo: ahí se definen TOMAS, COLORES y las escenas propias
        return "\n".join([f"const LETRA = {json.dumps(self.phrases, ensure_ascii=False)};", kit[0], movie, MARK, kit[1]])

    def write(self, folder):
        if self.files:
            (Path(folder) / "assets/fonts").mkdir(parents=True, exist_ok=True)
            for one in self.files:
                shutil.copyfile(one, Path(folder) / "assets/fonts" / one.name)
        super().write(folder)


def starter(project: Project, folder: Path, style: str) -> None:
    """Deja arte/build.py y mundo.js con tomas de arranque. Nunca toca arte que ya existe."""
    art = folder / "arte"
    if style == HAND or (art / "build.py").exists():
        return
    twin = project.root / "video/arte"
    if folder.name == "video-vertical" and (twin / "build.py").exists():       # la misma película, en el otro formato
        shutil.copytree(twin, art, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        return
    if style == "propio":
        shutil.copytree(sketches(project) / project.data["sketch"], art, dirs_exist_ok=True)
        (art / "build.py").write_text(BUILD.format(style=style), encoding="utf-8")
        return
    doc = json.loads(project.lyrics_json.read_text(encoding="utf-8"))
    art.mkdir(exist_ok=True)
    (art / "build.py").write_text(BUILD.format(style=style), encoding="utf-8")
    (art / "mundo.js").write_text(movie(doc, style, 0, round(project.data["duration"], 3)), encoding="utf-8")


def stage(project: Project, folder: Path, style: str, film: Path, start: float, length: float, vertical: bool, run=subprocess.run) -> Path:
    """Un proyecto HyperFrames aparte con un tramo de la canción, para muestras y bocetos. No toca video/."""
    from .captions import EMPTY
    from .signature import write_signature
    from .video import scaffold

    size = (1080, 1920) if vertical else (1920, 1080)
    piece = Project(project.root, {**project.data, "duration": length})
    if not folder.exists():
        folder.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as temp:
            song = Path(temp) / "tramo.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(length), "-i", str(project.song), "-af", f"afade=t=in:d=0.2,afade=t=out:st={max(0, length - .8)}:d=0.8", str(song)], check=True)
            scaffold(piece, folder, vertical, song, run)
    (folder / "arte").mkdir(exist_ok=True)
    if not film.exists():
        film.write_text(movie(json.loads(project.lyrics_json.read_text(encoding="utf-8")), style, start, start + length), encoding="utf-8")
    (folder / "compositions/captions.html").write_text(EMPTY.format(width=size[0], height=size[1]), encoding="utf-8")
    publish(folder, [Film("mundo", style, film, length, start, project.root, vertical=vertical)])
    write_signature(piece, folder, size)
    return folder


def sample(project: Project, style: str, start: float, length: float, run=subprocess.run, vertical: bool = False) -> Path:
    """Un fragmento exportado del estilo, para comparar antes de elegir. Usa muestras/<estilo>/arte/mundo.js si ya existe."""
    from .captions import video_folder
    from .video import COMMAND

    find(style)
    if style == "propio" and not project.data.get("sketch"):
        raise UserError("Todavía no hay arte elegido: propónlo con `sketch` y elígelo con `style PROYECTO propio --sketch NOMBRE`")
    box = project.root / "muestras"
    name = f"{style}-vertical" if vertical else style
    out = box / f"{name}.mp4"
    if start < 0 or length <= 0 or start + length > project.data["duration"] + .01:
        raise UserError(f"El fragmento no cabe en la canción, que dura {project.data['duration']:.0f} s")
    box.mkdir(exist_ok=True)
    if style == HAND:
        made = sorted((video_folder(project, vertical) / "renders").glob("*.mp4"), key=lambda p: p.stat().st_mtime)
        if not made:
            raise UserError("El estilo Bedoy se dibuja a mano para cada canción: solo hay muestra si ya exportaste ese video")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-i", str(made[-1]), "-t", str(length), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", str(out)], check=True)
        return out
    film = next((p for p in (project.root / "video/arte/mundo.js", sketches(project) / project.data.get("sketch", "-") / "mundo.js") if p.is_file()), None) if style == "propio" else None
    folder = stage(project, box / name, style, film or box / name / "arte/mundo.js", start, length, vertical, run)
    if run([str(COMMAND), "hf", "render", "--output", str(out)], cwd=folder, capture_output=True, text=True).returncode or not out.exists():
        raise UserError(f"No se pudo exportar la muestra. Revisa con: music-to-lyric-video hf check, dentro de {folder}")
    return out


def compare(project: Project, videos: list[Path], length: float) -> Path:
    """Una hoja con un renglón por muestra: cuatro momentos de cada una."""
    from .look import sheet

    return sheet([(round(length * f, 2), v) for v in videos for f in (.12, .38, .64, .9)], project.root / f"muestras/comparacion{'-vertical' if videos[0].stem.endswith('-vertical') else ''}.jpg")

