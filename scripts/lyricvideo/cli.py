"""Comandos de lyric-video."""
import argparse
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
    doc = run_lyrics(project, Engine(args.model), args.lyrics, args.language)
    words = sum(len(line["words"]) for line in doc["lines"])
    print(f"{len(doc['lines'])} líneas, {words} palabras, idioma {doc['language']}: {project.lyrics_txt}")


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
    p.add_argument("--language", help="es, en...; si falta, se detecta")
    p.add_argument("--model", default="large-v3-turbo")
    p.set_defaults(run=cmd_lyrics)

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
