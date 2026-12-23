"""Original pixel monsters for the activity card. Each one is a computing pun."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from theme import AMBER, INK, MINT, PINK, VIOLET, sprite


@dataclass(frozen=True)
class Species:
    """A monster, drawn on a 16 x 14 grid. `least` is the smallest week that hatches it."""

    name: str
    least: int
    colour: str
    palette: Mapping[str, str]
    rows: tuple[str, ...]


def draw(kind: Species, unit: float) -> str:
    return sprite(list(kind.rows), kind.palette, unit)


EGG = Species("Egg", 0, INK, {"e": "#D9D3F5", "E": "#A79EDB", "s": VIOLET}, (
    "................", "......eeee......", ".....eeeeee.....", "....eesseeee....",
    "....eesseeEe....", "...eeeeeeeeEe...", "...eeeeessseE...", "...eseeesssEE...",
    "...esseeeeeEE...", "...eeeeeeeeEE...", "....eeesseEE....", "....EeesEEEE....",
    ".....EEEEEE.....", "................"))

SPECIES = (
    # A walking cube of memory with one antenna.
    Species("Bitling", 1, MINT, {"c": MINT, "C": "#14A78E", "k": "#0C0A1D", "w": INK, "a": AMBER, "d": "#0E7A69"}, (
        "................", "................", ".........aa.....", ".........aa.....",
        "........d.......", "...cccccccccc...", "...cccccccccC...", "...cwkccwkccC...",
        "...ckkcckkccC...", "...cccccccccC...", "...ccckkccccC...", "...CCCCCCCCCC...",
        "....dd....dd....", "...ddd....ddd...")),
    # A chipmunk that hoards microchips.
    Species("Cachemunk", 3, AMBER, {"b": AMBER, "B": "#D88A2A", "k": "#2B1606", "w": "#FFF3D6", "t": "#A85A1C",
                                     "g": "#0E7A69", "G": MINT}, (
        "..bb....bb......", "..bBb..bBb..tt..", "..bbbbbbbb.tBBt.", ".bbwkbbwkbbtBwBt",
        ".bbkkbbkkbbtBwBt", ".wwbbkkbbwwtBwBt", ".wwwbwwbwwwtBwBt", "..wbbbbbbw.tBwBt",
        "..bggggggb.tBBt.", "..bgGGGGgbttBt..", "..bgGGGGgbBBt...", "..bggggggbtt....",
        "...bb..bb.......", "..bbb..bbb......")),
    # An owl whose eyes are two terminal windows.
    Species("Kernowl", 10, "#A99BFF", {"v": VIOLET, "V": "#5438C9", "w": INK, "k": "#0C0A1D", "m": MINT, "y": AMBER, "l": "#B5A6FF"}, (
        ".V............V.", ".VVV........VVV.", "..vvvvvvvvvvvv..", ".vwwwwwvvwwwwwv.",
        ".vwkkkwvvwkkkwv.", ".vwkmkwyywkmkwv.", ".vwkkmwyywkkmwv.", ".vwwwwwvvwwwwwv.",
        "VVvvlvvllvvlvvVV", "VVvlvllvvllvlvVV", "VVvvlvvllvvlvvVV", ".V.vvvvvvvvvv.V.",
        "....yy....yy....", "...yyy....yyy...")),
    # A moth with circuit traces on its wings.
    Species("Mothboard", 20, "#5BE37D", {"g": "#1F8F4E", "G": "#2FBF68", "a": AMBER, "m": "#E9E2FF", "M": "#A79EDB", "k": "#0C0A1D", "r": PINK}, (
        "...a........a...", "....a......a....", "gggg.a.mm.a.gggg", "gGGGgg.mm.ggGGGg",
        "gGaaGGgkkgGGaaGg", "gGaGGrGmmGrGGaGg", "gGaaaaGMMGaaaaGg", ".gGGGaGmmGaGGGg.",
        "..ggGGGMMGGGgg..", "..gGaaGmmGaaGg..", ".gGaGGgMMgGGaGg.", ".gGrGg.mm.gGrGg.",
        "..ggg..MM..ggg..", ".......mm.......")),
    # A long-tailed giant that carries a stack of tensors on its back.
    Species("Tensaur", 40, PINK, {"p": PINK, "P": "#B81F58", "k": "#0C0A1D", "w": "#FFD0E0", "c": MINT, "C": "#14A78E", "a": AMBER, "A": "#D88A2A"}, (
        "...........ppp..", "..........ppppp.", "....aaA...pwkppp", "....aaA...pkkppp",
        ".ccCaaAccCpppppp", ".ccCAAAccCppwwww", ".ccCccCccCppp...", ".CCCccCCCCpppp..",
        "p.ppppppppppwp.p", "pppppppppppwwppp", ".pppppppppwwwp..", "..ppppPpppwwp...",
        "...ppp.P.ppp.P..", "...PPP...PPP....")),
)
