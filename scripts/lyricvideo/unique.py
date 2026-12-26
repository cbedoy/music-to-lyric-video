"""Arte propio: propuestas de una canción, comparadas con lo ya hecho y vistas en imágenes fijas. Ver references/unique-art.md."""
import json
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path

from .look import evenly, snapshots, tile
from .project import Project, UserError
from .styles import KITS, chosen, sketches, stage

TRAITS = ("material", "composicion", "letra", "paleta", "luz", "camara", "movimiento")
EMPTY = {"idea": "", **{k: [] if k == "paleta" else "" for k in TRAITS}, "fuentes": [["Oswald", 700]]}
COMMON = {"letra", "color", "sobre", "entre", "desde", "hasta", "cada", "como", "para", "todo", "toda", "todos", "todas", "cuadro", "palabra", "palabras", "muy"}
HOUSE = {
    "bedoy": ["siluetas planas de color y figuras de luz", "figuras abajo y bloque de palabras arriba", "gruesa, gira al entrar y se apila en bloques", ["#211040", "#fff3df", "#ff5c74"], "brillos sobre fondo oscuro", "sigue a las palabras", "personajes que caminan y bailan"],
    "cine-3d": ["lugares reales de noche en 3D", "calle o cuarto en perspectiva", "neón, vaho o proyección", ["#080a12", "#ffd9e4", "#8fe9ff"], "faros y neones en la noche", "avanza por el lugar", "recorrido lento de cámara"],
    "pintura": ["óleo de pinceladas gruesas", "paisaje con palabras encima", "pintada con pincel", ["#14315f", "#f6e7c1", "#f3ad35"], "atardecer o luna sobre agua", "casi fija", "pinceladas que respiran"],
    "grabado": ["tinta y papel rasgado", "lámina central con recortes encima", "recortada en papel", ["#e8e0cb", "#17130f", "#c9261b"], "plana, de imprenta", "acercamientos a saltos", "saltos cuadro por cuadro"],
    "tipografia": ["solo palabras", "muro de texto que llena el cuadro", "estirada, llora y estalla", ["#0c0d0e", "#f4f1e9", "#ff4a2b"], "sin luz, color plano", "fija", "golpes secos y destellos"],
}
STUDIES = {        # docs/unique-art.md: enseñan el nivel, no son para copiarse
    "Vicio": ["líquido magnético negro con púas", "un objeto aislado en un estudio", "púas que se levantan hacia un imán", ["#ee6fa4", "#12060c", "#b6f02a"], "estudio con ventanas de luz", "macro de producto", "púas que crecen y jalan"],
    "Nostalgia": ["lana tejida", "escena de frente con cenefas", "tejida, se desteje", ["#dc9a26", "#b8391f", "#1d5b4c"], "pareja, de mesa", "frontal", "hilos que se sueltan"],
    "Náufrago": ["carta náutica impresa", "mapa visto desde arriba", "curva, sigue corrientes y remolinos", ["#6fbad4", "#f3d68a", "#b0126e"], "papel sin sombras", "cenital", "derrotero que avanza y remolino"],
    "Animals": ["concreto y multitud diminuta", "laberinto en espiral", "edificios vistos desde el aire", ["#e0dac8", "#2b3442", "#8f8a7c"], "sol bajo con sombras largas y polvo", "aérea", "multitud que circula"],
    "Chicago, tablero": ["tablero de estación con paletas mecánicas", "retícula de paletas que ocupa todo", "cada carácter gira hasta caer en su paleta", ["#17181a", "#f4c531", "#d8372c", "#3f86c9"], "pareja de vestíbulo", "inmóvil, frente al tablero", "oleadas de paletas que giran"],
    "Chicago, radiografía": ["placa de rayos X sobre su caja iluminada", "tórax enorme cortado por las orillas", "marcadores de plomo en diagonal", ["#050b12", "#7fb4c9", "#e6f4f6"], "atraviesa la película desde atrás", "se acerca al pecho muy despacio", "respiración y niebla que sube"],
    "Popular Monster": ["juguete de plástico en su empaque", "anaquel de tienda", "logotipo de juguete y vaho en el plástico", ["#f2491d", "#2a0f5e", "#2fbf8a"], "tienda, con reflejos de plástico", "de frente al anaquel", "empaques que se balancean y se rompen"],
}


def _traits(values: list) -> dict:
    return dict(zip(TRAITS, values))


def _words(text) -> set[str]:
    plain = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    return {w[:5] for w in re.findall(r"[a-z]+", plain) if len(w) > 3 and w not in COMMON}


def _rgb(color: str) -> list[int]:
    return [int(color[i:i + 2], 16) for i in (1, 3, 5)]


def _same(trait: str, a, b) -> bool:
    if trait == "paleta":
        if not a or not b:
            return False
        near = sum(min(sum((x - y) ** 2 for x, y in zip(_rgb(one), _rgb(two))) ** .5 for two in b) < 60 for one in a)
        return near / len(a) >= 2 / 3
    a, b = _words(a), _words(b)
    return bool(a and b) and len(a & b) / min(len(a), len(b)) >= .5


def clashes(new: dict, old: dict) -> list[str]:
    """Rasgos repetidos, si alcanzan para que dos videos se confundan: el mismo material, o tres rasgos cualquiera."""
    shared = [k for k in TRAITS if _same(k, new.get(k), old.get(k))]
    return shared if "material" in shared or len(shared) >= 3 else []


def read_look(path: Path) -> dict:
    """La ficha arte.json, revisada."""
    try:
        look = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise UserError(f"{path} tiene un error de formato: {error}") from error
    empty = [k for k in ("idea", *TRAITS) if not (look.get(k).strip() if isinstance(look.get(k), str) else look.get(k))]
    if empty:
        raise UserError(f"Falta llenar en {path}: {', '.join(empty)}")
    if not isinstance(look["paleta"], list) or not all(isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in look["paleta"]):
        raise UserError(f"{path}: paleta es una lista de colores como #1f8a5b, del más usado al menos usado")
    fonts = look.get("fuentes", [])
    if not isinstance(fonts, list) or not all(isinstance(f, list) and len(f) in (2, 3) and isinstance(f[0], str) for f in fonts):
        raise UserError(f'{path}: fuentes es una lista como [["Oswald", 700], ["Mia", 400, "mia.woff2"]]')
    return look


def looks(project: Project, name: str | None = None) -> list[dict]:
    """Aspectos ya usados: las otras propuestas de esta canción, las demás canciones de la carpeta y los del estudio."""
    out = []
    for path in sorted(sketches(project).glob("*/arte.json")):
        if path.parent.name != name:
            try:
                out.append({"name": f"{path.parent.name} (otra propuesta de esta canción)", "look": read_look(path)})
            except UserError:                                      # todavía vacía
                continue
    for path in sorted(project.root.parent.glob("*/project.json")):
        if path.parent == project.root:
            continue
        try:
            other = Project.load(path.parent)
            style, title = chosen(other), other.data.get("track") or other.data.get("title") or path.parent.name
        except (ValueError, UserError):
            continue
        made = [path.parent / "video/arte/arte.json", path.parent / "video-vertical/arte/arte.json", sketches(other) / other.data.get("sketch", "-") / "arte.json"]
        file = next((p for p in made if p.is_file()), None)
        try:
            look = read_look(file) if file else _traits(HOUSE[style]) if style in HOUSE else None
        except UserError:
            continue
        if look:
            out.append({"name": title, "look": look})
    return out + [{"name": f"{title} (estudio)", "look": _traits(values)} for title, values in STUDIES.items()]


def _folder(project: Project, name: str) -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name or ""):
        raise UserError("El nombre del boceto lleva solo minúsculas, números y guiones: tablero, casa-de-sal")
    return sketches(project) / name


def sketch(project: Project, name: str, times=None, vertical=False, repeat=False, run=subprocess.run) -> tuple[Path, Path | None]:
    """La primera vez deja la ficha y el dibujo de arranque. Después revisa la ficha y saca las imágenes fijas."""
    folder = _folder(project, name)
    if not project.lyrics_json.exists():
        raise UserError(f"Falta la letra con tiempos. Corre primero: music-to-lyric-video lyrics {project.root}")
    if not folder.exists():
        folder.mkdir(parents=True)
        (folder / "arte.json").write_text(json.dumps(EMPTY, ensure_ascii=False, indent=2), encoding="utf-8")
        shutil.copyfile(KITS / "propio.js", folder / "mundo.js")
        return folder, None
    look = read_look(folder / "arte.json")
    if (folder / "mundo.js").read_text(encoding="utf-8") == (KITS / "propio.js").read_text(encoding="utf-8"):
        raise UserError(f"{folder / 'mundo.js'} sigue siendo el borrador: falta dibujar")
    if not repeat:
        for one in looks(project, name):
            if same := clashes(look, one["look"]):
                raise UserError(f"Se parece demasiado a «{one['name']}» en: {', '.join(same)}. Cambia la idea, no solo las palabras de la ficha. Si la persona quiere ese parecido, usa --repeat")
    times = times or evenly(project.data["duration"], 3)
    if any(not 0 <= t < project.data["duration"] for t in times):
        raise UserError(f"--at debe caer dentro de la canción, que dura {project.data['duration']:.0f} s")
    end = "-vertical" if vertical else ""
    made = stage(project, sketches(project) / ".hf" / f"{name}{end}", "propio", folder / "mundo.js", 0, round(project.data["duration"], 3), vertical, run)
    columns = min(3, len(times))
    image = tile(snapshots(made, times), sketches(project) / f"{name}{end}.jpg", columns, 1920 // columns)
    _compare(project, end)
    return folder, image


def _compare(project: Project, end: str) -> None:
    """Todas las propuestas en una hoja, una debajo de otra."""
    images = [p for p in (sketches(project) / f"{f.parent.name}{end}.jpg" for f in sorted(sketches(project).glob("*/arte.json"))) if p.exists()]
    if len(images) < 2:
        return
    chain = "".join(f"[{n}]scale=1920:-2,setsar=1[v{n}];" for n in range(len(images))) + "".join(f"[v{n}]" for n in range(len(images))) + f"vstack={len(images)}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *(x for p in images for x in ("-i", str(p))), "-filter_complex", chain, "-frames:v", "1", "-q:v", "3", str(sketches(project) / f"comparacion{end}.jpg")], check=True)


def choose(project: Project, name: str) -> None:
    """La persona ya vio las imágenes y eligió esta propuesta."""
    folder = _folder(project, name)
    if not (folder / "arte.json").is_file():
        there = ", ".join(sorted(p.parent.name for p in sketches(project).glob("*/arte.json"))) or "ninguna"
        raise UserError(f"No existe la propuesta {name!r}. Hay: {there}")
    read_look(folder / "arte.json")
    if not any((sketches(project) / f"{name}{end}.jpg").exists() for end in ("", "-vertical")):
        raise UserError(f"Falta sacar una imagen para que la persona la vea: music-to-lyric-video sketch {project.root} {name} --at 12,40,80")
    project.data.update(style="propio", sketch=name)
    project.save()

