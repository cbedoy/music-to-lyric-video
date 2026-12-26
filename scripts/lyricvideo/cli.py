"""Comandos de music-to-lyric-video."""
import argparse
import json
import os
import subprocess
import sys
import warnings
from pathlib import Path

from .project import Project, UserError

DEFAULT_OUT = Path.home() / "ai/music-to-video"


def cmd_ingest(args) -> None:
    from .ingest import ingest

    print(ingest(args.source, args.out).root)


def cmd_lyrics(args) -> None:
    os.environ.setdefault("TQDM_DISABLE", "1")
    warnings.filterwarnings("ignore")
    from .engine import Engine
    from .lyrics import mark_instrumental, run_lyrics

    project = Project.load(args.project)
    from .reference import guess_song, search

    if args.instrumental:
        mark_instrumental(project)
        print("Video sin letra: listo para `music-to-lyric-video video`")
        return
    project.data.update({k: v for k, v in (("artist", args.artist), ("track", args.track)) if v})

    def lookup(data):
        artist, track = guess_song(data["title"])
        return search(args.artist or artist, args.track or track)

    doc = run_lyrics(project, Engine(args.model), args.lyrics, args.language, args.detect,
                     None if args.offline else lookup)
    found = _reference(project)
    if doc["source"] == "reference" and found:
        when = "con tiempos por frase" if found["timed"] else "sin tiempos útiles"
        print(f"Letra publicada: {found['artist']} - {found['track']} ({found['source']}), "
              f"{found['similarity']:.0%} igual a lo oído, {when}")
        for d in found["differences"]:
            print(f"  {_clock(d['at'])}  se oyó «{d['heard']}», publicada «{d['reference']}»")
    elif doc["source"] == "detected":
        print("Sin letra publicada: `check` hará una segunda escucha para encontrar palabras dudosas")
    words = sum(len(line["words"]) for line in doc["lines"])
    print(f"{len(doc['lines'])} líneas, {words} palabras, idioma {doc['language']}: {project.lyrics_txt}")


def _load_doc(project: Project) -> dict:
    if not project.lyrics_json.exists():
        raise UserError(f"Falta la letra con tiempos. Corre primero: music-to-lyric-video lyrics {project.root}")
    return json.loads(project.lyrics_json.read_text(encoding="utf-8"))


def _reference(project: Project) -> dict | None:
    path = project.root / "reference.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:04.1f}"


def cmd_check(args) -> None:
    from .check import find_issues
    from .loudness import Loudness
    from .review import write_review

    project = Project.load(args.project)
    doc = _load_doc(project)
    reference = second = None
    if doc["source"] == "reference":
        reference = _reference(project)
    elif doc["source"] == "detected":
        os.environ.setdefault("TQDM_DISABLE", "1")
        warnings.filterwarnings("ignore")
        from .engine import Engine

        second = Engine().second_listen(project.song, project.vocals, doc["language"])
    issues = find_issues(doc, Loudness(project.vocals), reference, second)
    report = json.dumps(issues, ensure_ascii=False, indent=1)
    (project.root / "report.json").write_text(report, encoding="utf-8")
    page = write_review(project, doc, issues)
    texts = {line["id"]: line for line in doc["lines"]}
    lines = list(dict.fromkeys(i["line"] for i in issues if i["line"]))
    print(f"{len(lines)} de {len(doc['lines'])} líneas con dudas")
    for line_id in lines:
        mine = [i for i in issues if i["line"] == line_id]
        whole = [i["message"] for i in mine if i["word"] is None]
        print(f"  {line_id}  {_clock(texts[line_id]['start'])}  {texts[line_id]['text']}")
        for message in whole or dict.fromkeys(i["message"] for i in mine):
            print(f"          {message}")
    for gap in (i for i in issues if i["code"] == "missing_lyrics"):
        print(f"  {_clock(gap['start'])}-{_clock(gap['end'])}  {gap['message']}")
    print(f"Revisar: {page}")


def cmd_move(args) -> None:
    from .moves import move_line

    line = move_line(Project.load(args.project), args.line, args.start, args.end)
    print(f"{args.line} ahora va de {_clock(line['start'])} a {_clock(line['end'])}")


def cmd_measure(args) -> None:
    from .check import load_marks, measure

    result = measure(_load_doc(Project.load(args.project)), load_marks(args.marks))
    print(f"{result['within_150ms']:.0%} de {result['count']} palabras a menos de 150 ms (meta: 90%); "
          f"mediana {result['median_ms']:.0f} ms")
    for item in result["worst"]:
        print(f"  {item['error_ms']:+5d} ms  {item['text']}  ({item['word']})")


def cmd_approve(args) -> None:
    from .approval import approve

    approve(Project.load(args.project))
    print("Letra aprobada")


def cmd_video(args) -> None:
    from .approval import require_approved
    from .video import create_video

    project = Project.load(args.project)
    require_approved(project)
    print(create_video(project, args.vertical))


def cmd_style(args) -> None:
    from .captions import video_folder
    from .styles import DEFAULT, STYLES, chosen, find
    from .unique import choose

    project = Project.load(args.project)
    now = chosen(project)
    if args.sketch and args.name != "propio":
        raise UserError("--sketch solo va con el estilo propio")
    if args.name:
        find(args.name)
        if args.name == "propio" and not args.sketch:
            raise UserError(f"Di cuál propuesta eligió la persona, con --sketch NOMBRE. Para proponer: music-to-lyric-video sketch {project.root} NOMBRE")
        if (args.name != now or args.sketch != project.data.get("sketch")) and any(video_folder(project, v).exists() for v in (False, True)):
            raise UserError(f"Este video ya empezó en {STYLES[now]['name']}. Para compararlo con otro usa `sample`; "
                            "para rehacerlo, la persona debe mover o renombrar antes su carpeta video/")
        now = args.name
        if args.sketch:
            choose(project, args.sketch)
        else:
            project.data["style"] = now
            project.data.pop("sketch", None)
            project.save()
    for key, one in STYLES.items():
        print(f"{'->' if key == now else '  '} {key}{' (default)' if key == DEFAULT else ''}: {one['name']}. {one['looks'].capitalize()}. Va con canciones {one['suits']}.")


def cmd_sketch(args) -> None:
    from .unique import TRAITS, looks, sketch

    project = Project.load(args.project)
    try:
        times = [float(t) for t in args.at.split(",")] if args.at else None
    except ValueError as error:
        raise UserError("--at lleva segundos separados por comas: 3,12.5,40") from error
    folder, image = sketch(project, args.name, times, args.vertical, args.repeat) if args.name else (None, None)
    if image:
        together = image.with_name(f"comparacion{'-vertical' if args.vertical else ''}.jpg")
        print(f"{image}" + (f"\nTodas las propuestas: {together}" if together.exists() else ""))
        return
    print("Ya usados, para no repetirlos:")
    for one in looks(project, args.name):
        print(f"  {one['name']}: " + " | ".join(", ".join(v) if isinstance(v, list) else v for v in (one["look"][k] for k in TRAITS)))
    if folder:
        print(f"Llena {folder / 'arte.json'}, dibuja en {folder / 'mundo.js'} y repite este comando con --at SEGUNDOS")


def cmd_sample(args) -> None:
    from .approval import require_approved
    from .styles import STYLES, compare, find, sample

    project = Project.load(args.project)
    require_approved(project)
    names = [k for k, v in STYLES.items() if "scenes" in v or k == "propio" and project.data.get("sketch")] if args.style == "todos" else args.style.split(",")
    for name in names:
        find(name)
    made = []
    for name in names:
        made.append(sample(project, name, args.start, args.length, vertical=args.vertical))
        print(made[-1], flush=True)
    print(f"Hoja, un renglón por estilo: {compare(project, made, args.length)}")


def cmd_art(args) -> None:
    script = Project.load(args.project).root / ("video-vertical" if args.vertical else "video") / "arte/build.py"
    if not script.is_file():
        raise UserError(f"Falta {script}. Ver references/art.md")
    if subprocess.run([sys.executable, str(script)]).returncode != 0:
        raise UserError(f"Falló {script}")


def cmd_export(args) -> None:
    from .approval import require_approved
    from .signature import export

    project = Project.load(args.project)
    require_approved(project)
    print(export(project, args.vertical))


def cmd_captions(args) -> None:
    from .approval import require_approved
    from .captions import write_captions

    project = Project.load(args.project)
    require_approved(project)
    print(write_captions(project, args.vertical))


def cmd_look(args) -> None:
    from .look import look

    try:
        times = [float(t) for t in args.at.split(",")] if args.at else None
    except ValueError as error:
        raise UserError("--at lleva segundos separados por comas: 3,12.5,40") from error
    image, told = look(Project.load(args.project), times, args.vertical, args.final)
    print(f"{image}\nCuatro por fila, en el orden pedido")
    for key, value in told.items():
        print(f"  {key}: {value}")


def cmd_tempo(args) -> None:
    from .rhythm import tempo

    project = Project.load(args.project)
    try:
        beat, first = tempo(project.song, args.start, min(args.end or project.data["duration"], project.data["duration"]))
    except ValueError as error:
        raise UserError(str(error)) from error
    print(f"Un tiempo dura {beat} s ({60 / beat:.1f} por minuto); el primero cae en {first} s")


def cmd_youtube(args) -> None:
    from .youtube import prepare, upload

    project = Project.load(args.project)
    if args.upload:
        url, problems = upload(project, args.vertical)
        print(url)
        for problem in problems:
            print(f"Aviso: {problem}. Repite el mismo comando para completar lo que falta.")
        return
    info = prepare(project, args.vertical, privacy=args.privacy, cover=args.cover)
    print(f"Video: {info['video']}\nTítulo: {info['title']}\nPrivacidad: {info['privacy']}\n"
          f"Hecho para niños: {'sí' if info['made_for_kids'] else 'no'}\nEtiquetas: {', '.join(info['tags'])}\n\n{info['description']}\n\n"
          f"Revisa la miniatura, los subtítulos y video.json en {info['folder']}\nTodavía no se sube nada: falta --upload")


def cmd_youtube_login(args) -> None:
    from .youtube import login

    login()
    print("Cuenta de YouTube conectada")


def cmd_evidence(args) -> None:
    from .site import add

    entry = add(Project.load(args.project), args.at, args.length, args.alt, args.technique, args.own, args.video, youtube=args.youtube)
    print(f"Agregado al sitio y al README: {entry['track']} ({entry['file']}). Revisa site/index.html y haz commit.")


def cmd_site(args) -> None:
    from .site import build

    print("\n".join(f"Actualizado {page}" for page in build()) or "El sitio y el README ya estaban al día")


def cmd_download_models(args) -> None:
    from . import engine

    engine.download_demucs()
    engine.download_whisper(args.model)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="music-to-lyric-video")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("ingest", help="prepara un MP3, WAV o link de YouTube")
    p.add_argument("source")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT, help="carpeta que contendrá el proyecto; dentro se crea una con el nombre de la canción")
    p.set_defaults(run=cmd_ingest)

    p = commands.add_parser("lyrics", help="detecta o alinea la letra")
    p.add_argument("project", type=Path)
    p.add_argument("--lyrics", type=Path, help="letra en texto; si falta, se detecta")
    p.add_argument("--detect", action="store_true", help="vuelve a detectar la letra; guarda copia de la actual")
    p.add_argument("--language", help="es, en...; si falta, se detecta")
    p.add_argument("--model", default="large-v3-turbo")
    p.add_argument("--artist", help="para buscar la letra publicada, si el título del archivo no ayuda")
    p.add_argument("--track", help="título exacto de la canción")
    p.add_argument("--instrumental", action="store_true", help="la canción no tiene letra")
    p.add_argument("--offline", action="store_true", help="no buscar la letra en internet")
    p.set_defaults(run=cmd_lyrics)

    p = commands.add_parser("check", help="señala líneas dudosas y crea review.html")
    p.add_argument("project", type=Path)
    p.set_defaults(run=cmd_check)

    p = commands.add_parser("measure", help="mide la sincronía con marks.csv")
    p.add_argument("project", type=Path)
    p.add_argument("marks", type=Path)
    p.set_defaults(run=cmd_measure)

    p = commands.add_parser("approve", help="la persona ya revisó la letra")
    p.add_argument("project", type=Path)
    p.set_defaults(run=cmd_approve)

    for name, run, text in (("video", cmd_video, "crea el proyecto de video con la letra y la firma"),
                            ("art", cmd_art, "genera las escenas con arte/build.py"),
                            ("export", cmd_export, "exporta el MP4 con los datos del autor"),
                            ("captions", cmd_captions, "reescribe solo la capa de letra")):
        p = commands.add_parser(name, help=text)
        p.add_argument("project", type=Path)
        p.add_argument("--vertical", action="store_true", help="1080x1920")
        p.set_defaults(run=run)

    p = commands.add_parser("style", help="muestra los estilos o elige uno para esta canción")
    p.add_argument("project", type=Path)
    p.add_argument("name", nargs="?", help="propio lleva también --sketch")
    p.add_argument("--sketch", help="la propuesta de bocetos/ que eligió la persona")
    p.set_defaults(run=cmd_style)

    p = commands.add_parser("sketch", help="propone un arte propio: lo compara con los anteriores y saca imágenes fijas")
    p.add_argument("project", type=Path)
    p.add_argument("name", nargs="?", help="nombre corto de la propuesta; sin él, solo muestra los aspectos ya usados")
    p.add_argument("--at", help="segundos separados por comas; sin esto, tres repartidos")
    p.add_argument("--vertical", action="store_true", help="1080x1920")
    p.add_argument("--repeat", action="store_true", help="la persona quiere que se parezca a un video anterior")
    p.set_defaults(run=cmd_sketch)

    p = commands.add_parser("sample", help="exporta un fragmento en uno o varios estilos, para comparar")
    p.add_argument("project", type=Path)
    p.add_argument("--style", default="todos", help="nombres separados por comas; sin esto, todos los que no se dibujan a mano")
    p.add_argument("--start", type=float, required=True)
    p.add_argument("--length", type=float, default=20)
    p.add_argument("--vertical", action="store_true", help="1080x1920")
    p.set_defaults(run=cmd_sample)

    p = commands.add_parser("move", help="corrige a mano cuándo empieza (y termina) una frase")
    p.add_argument("project", type=Path)
    p.add_argument("line", help="id de la frase, como l047; check los muestra")
    p.add_argument("start", type=float)
    p.add_argument("end", type=float, nargs="?")
    p.set_defaults(run=cmd_move)

    p = commands.add_parser("look", help="una hoja de cuadros para revisar; con --final, del MP4 exportado y con sus datos")
    p.add_argument("project", type=Path)
    p.add_argument("--at", help="segundos separados por comas; sin esto, 24 repartidos")
    p.add_argument("--vertical", action="store_true")
    p.add_argument("--final", action="store_true")
    p.set_defaults(run=cmd_look)

    p = commands.add_parser("tempo", help="mide el ritmo de un tramo de la canción")
    p.add_argument("project", type=Path)
    p.add_argument("--start", type=float, default=0)
    p.add_argument("--end", type=float)
    p.set_defaults(run=cmd_tempo)

    p = commands.add_parser("youtube", help="prepara los datos para YouTube; con --upload, sube el video")
    p.add_argument("project", type=Path)
    p.add_argument("--vertical", action="store_true", help="sube la versión 1080x1920")
    p.add_argument("--privacy", choices=("private", "unlisted", "public"), help="private si no se dice otra cosa")
    p.add_argument("--cover", type=float, help="segundo del video para la miniatura")
    p.add_argument("--upload", action="store_true", help="sube lo ya revisado; solo con el sí de la persona")
    p.set_defaults(run=cmd_youtube)

    p = commands.add_parser("youtube-login", help="conecta la cuenta de YouTube; lo corre la persona")
    p.set_defaults(run=cmd_youtube_login)

    p = commands.add_parser("evidence", help="agrega un fragmento mudo de un video a la galería del sitio y del README")
    p.add_argument("project", type=Path)
    p.add_argument("--at", type=float, required=True, help="segundo donde empieza")
    p.add_argument("--length", type=float, default=4.5, help="5 como máximo")
    p.add_argument("--alt", required=True, help="qué se ve, en inglés")
    p.add_argument("--technique", help="por ejemplo «Cine 3D, road scenes»; sin esto, el nombre del estilo")
    p.add_argument("--own", action="store_true", help="la canción es de la persona: puede verse la letra")
    p.add_argument("--video", type=Path, help="MP4 a usar, si ya no está en la carpeta de la canción")
    p.add_argument("--youtube", help="link del video ya publicado, para reproducirlo desde el sitio")
    p.set_defaults(run=cmd_evidence)

    p = commands.add_parser("site", help="rehace la galería después de editar site/evidence.json a mano")
    p.set_defaults(run=cmd_site)

    p = commands.add_parser("download-models")
    p.add_argument("model", nargs="?", default="large-v3-turbo")
    p.set_defaults(run=cmd_download_models)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        args.run(args)
    except UserError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
