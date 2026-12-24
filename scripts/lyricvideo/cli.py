"""Comandos de lyric-video."""
import argparse
import sys
from pathlib import Path

from .project import UserError

DEFAULT_OUT = Path.home() / "ai/music-to-video"


def cmd_ingest(args) -> None:
    from .ingest import ingest

    print(ingest(args.source, args.out).root)


def cmd_download_models(args) -> None:
    from . import engine

    engine.download_demucs()
    engine.download_whisper()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lyric-video")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("ingest", help="prepara un MP3, WAV o link de YouTube")
    p.add_argument("source")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.set_defaults(run=cmd_ingest)

    p = commands.add_parser("download-models")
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
