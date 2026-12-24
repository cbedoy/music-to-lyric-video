"""Letra en texto plano: un verso por renglón, [Sección], (voces de fondo) y x2."""
import re
import unicodedata
from dataclasses import dataclass

from .project import UserError

HEADER = re.compile(r"^\[(?P<label>[^\]]*?)(?:\s*\(?x\s*(?P<times>\d{1,2})\)?)?\s*\]$", re.IGNORECASE)
REPEAT = re.compile(r"^(?P<text>.*\S)\s+(?:\(x\s*(?P<a>\d{1,2})\)|x(?P<b>\d{1,2}))$", re.IGNORECASE)


def normalize(text: str) -> str:
    """Solo letras y números, sin acentos ni mayúsculas, para comparar textos."""
    decomposed = unicodedata.normalize("NFKD", text).casefold()
    return "".join(c for c in decomposed if c.isalnum())


@dataclass
class Line:
    text: str
    section: str | None = None

    @property
    def words(self) -> list[tuple[str, bool]]:
        result: list[tuple[str, bool]] = []
        depth = 0
        for token in re.findall(r"[()]|[^\s()]+", self.text):
            if token == "(":
                depth += 1
            elif token == ")":
                depth = max(0, depth - 1)
            elif normalize(token) or not result:
                result.append((token, depth > 0))
            else:
                text, backing = result[-1]
                result[-1] = (f"{text} {token}", backing)
        return result


def parse_lyrics(raw: str) -> list[Line]:
    blocks: list[tuple[str | None, int, list[str]]] = [(None, 1, [])]
    for row in raw.lstrip("\ufeff").splitlines():
        row = row.strip()
        header = HEADER.match(row)
        if header:
            blocks.append((header["label"].strip() or None, int(header["times"] or 1), []))
        elif normalize(row):
            repeat = REPEAT.match(row)
            text, times = (repeat["text"], int(repeat["a"] or repeat["b"])) if repeat else (row, 1)
            blocks[-1][2].extend([text] * times)

    lines: list[Line] = []
    known: dict[str, list[str]] = {}
    for label, times, body in blocks:
        key = normalize(label or "")
        if body:
            known.setdefault(key, body)
        else:
            body = known.get(key, []) if label else []
        lines.extend(Line(text, label) for text in body * times)
    if not lines:
        raise UserError("La letra está vacía.")
    return lines


def format_lyrics(doc: dict) -> str:
    parts = []
    for section in doc["sections"]:
        rows = [line["text"] for line in doc["lines"] if line["section"] == section["id"]]
        parts.append("\n".join([f"[{section['label']}]", *rows]))
    return "\n\n".join(parts) + "\n"
