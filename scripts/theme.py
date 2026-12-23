"""Shared colours, fonts and SVG helpers for every image in this repository."""

from __future__ import annotations

import base64
from collections.abc import Iterable, Mapping
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONTS = Path(__file__).resolve().parent / "fonts"

NIGHT = "#0C0A1D"
PANEL = "#151130"
LINE = "#2F2766"
INK = "#F5F2FF"
DIM = "#B4ACE0"
MINT = "#2BF5C9"
PINK = "#FF3D81"
AMBER = "#FFC247"
VIOLET = "#7C5CFF"


def font_css(weights: Iterable[int] = (500, 700)) -> str:
    """Embed the fonts, because an SVG shown in a README cannot load files."""
    rules = []
    for weight in weights:
        data = base64.b64encode((FONTS / f"chakra-petch-{weight}.woff2").read_bytes()).decode()
        rules.append(
            f"@font-face{{font-family:CP;font-weight:{weight};font-display:swap;"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    rules.append("text{font-family:CP,'Trebuchet MS',sans-serif;font-weight:500}.b{font-weight:700}")
    return "".join(rules)


def text(x: float, y: float, value: str, size: float, fill: str = INK,
         bold: bool = False, anchor: str = "start", extra: str = "") -> str:
    """Return one line of text. The value is escaped."""
    cls = ' class="b"' if bold else ""
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{fill}" '
            f'text-anchor="{anchor}"{cls} {extra}>{escape(value)}</text>')


def sprite(rows: list[str], palette: Mapping[str, str], unit: float) -> str:
    """Turn a character map into one <path> per colour. '.' is transparent."""
    width = max(map(len, rows))
    paths: dict[str, list[str]] = {}
    for y, row in enumerate(rows):
        x = 0
        row = row.ljust(width, ".")
        while x < width:
            char, start = row[x], x
            while x < width and row[x] == char:
                x += 1
            if char != ".":
                paths.setdefault(palette[char], []).append(
                    f"M{start * unit:g} {y * unit:g}h{(x - start) * unit:g}v{unit:g}h-{(x - start) * unit:g}z")
    return "".join(f'<path fill="{colour}" d="{"".join(d)}"/>' for colour, d in paths.items())


def document(width: int, height: int, title: str, css: str, body: str, defs: str = "") -> str:
    """Wrap a drawing in a rounded card with a title for screen readers."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{escape(title, quote=True)}">'
        f"<title>{escape(title)}</title><style>{font_css()}{css}"
        "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f'<defs><clipPath id="card"><rect width="{width}" height="{height}" rx="22"/></clipPath>{defs}</defs>'
        f'<g clip-path="url(#card)"><rect width="{width}" height="{height}" fill="{NIGHT}"/>{body}</g></svg>\n'
    )
