"""Comandos de lyric-video."""
import argparse
import json
import os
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
    from .lyrics import run_lyrics

    project = Project.load(args.project)
    doc = run_lyrics(project, Engine(args.model), args.lyrics, args.language, args.detect)
    words = sum(len(line["words"]) for line in doc["lines"])
    print(f"{len(doc['lines'])} líneas, {words} palabras, idioma {doc['language']}: {project.lyrics_txt}")


def _load_doc(project: Project) -> dict:
    if not project.lyrics_json.exists():
        raise UserError(f"Falta la letra con tiempos. Corre primero: lyric-video lyrics {project.root}")
    return json.loads(project.lyrics_json.read_text(encoding="utf-8"))


def _clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:04.1f}"


def cmd_check(args) -> None:
    from .check import find_issues
    from .loudness import Loudness
    from .review import write_review

    project = Project.load(args.project)
    doc = _load_doc(project)
    issues = find_issues(doc, Loudness(project.vocals))
    report = json.dumps(issues, ensure_ascii=False, indent=1)
    (project.root / "report.json").write_text(report, encoding="utf-8")
    page = write_review(project, doc, issues)
    texts = {line["id"]: line for line in doc["lines"]}
    lines = list(dict.fromkeys(i["line"] for i in issues if i["line"]))
    print(f"{len(lines)} de {len(doc['lines'])} líneas con dudas")
    for line_id in lines:
        mine = [i for i in issues if i["line"] == line_id]
        whole = [i["message"] for i in mine if i["word"] is None]
        print(f"  {_clock(texts[line_id]['start'])}  {texts[line_id]['text']}")
        for message in whole or dict.fromkeys(i["message"] for i in mine):
            print(f"          {message}")
    for gap in (i for i in issues if i["code"] == "missing_lyrics"):
        print(f"  {_clock(gap['start'])}-{_clock(gap['end'])}  {gap['message']}")
    print(f"Revisar: {page}")


def cmd_measure(args) -> None:
    from .check import load_marks, measure

    result = measure(_load_doc(Project.load(args.project)), load_marks(args.marks))
    print(f"{result['within_150ms']:.0%} de {result['count']} palabras a menos de 150 ms (meta: 90%); "
          f"mediana {result['median_ms']:.0f} ms")
    for item in result["worst"]:
        print(f"  {item['error_ms']:+5d} ms  {item['text']}  ({item['word']})")


def cmd_video(args) -> None:
    from .video import create_video

    print(create_video(Project.load(args.project), args.vertical))


def cmd_captions(args) -> None:
    from .captions import write_captions

    print(write_captions(Project.load(args.project), args.vertical))


def cmd_download_models(args) -> None:
    from . import engine

    engine.download_demucs()
    engine.download_whisper(args.model)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lyric-video")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("ingest", help="prepara un MP3, WAV o link de YouTube")
    p.add_argument("source")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.set_defaults(run=cmd_ingest)

    p = commands.add_parser("lyrics", help="detecta o alinea la letra")
    p.add_argument("project", type=Path)
    p.add_argument("--lyrics", type=Path, help="letra en texto; si falta, se detecta")
    p.add_argument("--detect", action="store_true", help="vuelve a detectar la letra; guarda copia de la actual")
    p.add_argument("--language", help="es, en...; si falta, se detecta")
    p.add_argument("--model", default="large-v3-turbo")
    p.set_defaults(run=cmd_lyrics)

    p = commands.add_parser("check", help="señala líneas dudosas y crea review.html")
    p.add_argument("project", type=Path)
    p.set_defaults(run=cmd_check)

    p = commands.add_parser("measure", help="mide la sincronía con marks.csv")
    p.add_argument("project", type=Path)
    p.add_argument("marks", type=Path)
    p.set_defaults(run=cmd_measure)

    for name, run, text in (("video", cmd_video, "crea el proyecto de video con la letra"),
                            ("captions", cmd_captions, "reescribe solo la capa de letra")):
        p = commands.add_parser(name, help=text)
        p.add_argument("project", type=Path)
        p.add_argument("--vertical", action="store_true", help="1080x1920")
        p.set_defaults(run=run)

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
