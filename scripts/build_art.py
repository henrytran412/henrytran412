"""Draw the animated banner and the project cards.

Run `python scripts/build_art.py` after changing any text or number below.
Only the Python standard library is needed.
"""

from __future__ import annotations

import math
import random

from theme import (AMBER, ASSETS, DIM, INK, LINE, MINT, NIGHT, PANEL, PINK, VIOLET,
                   document, sprite, text)

SEED = 412

# --- Original pixel characters -------------------------------------------------

HERO = {"m": MINT, "M": "#14A78E", "h": "#2A1D63", "v": PINK, "V": "#FFB3CD", "s": "#FFD6B8",
        "S": "#E3A387", "j": "#5B49C9", "J": "#4133A0", "r": AMBER, "R": "#E48A22",
        "p": "#8F86D9", "P": "#5F56A8", "w": INK, "c": "#9CFFEA"}

HERO_TOP = [
    ".....mmmmmm.....",
    "...mmmmmmmmm....",
    "..mmmmmmmmmmm...",
    "..mmmMhhhhhmm...",
    "..mmMhhhhhhhm...",
    "..mmMhvvvvvvvv..",
    "..mmMsvVVvvvvv..",
    "..mmMsssssssS...",
    "...mmMsssssS....",
    "....rrrrrrrr....",
    "...rrRrrrrrR....",
    "...jjjjjjjjj....",
]
HERO_HOLD_ARMS = ["..jjjjmjjjjj....", "..jjjjmjjjjjjss.", "..jJjjmjjjJJJss.", "..ssJjmjjJ......", "....JJJJJJ......"]
HERO_LEGS = [
    ["....PPpppp......", "...PPP..ppp.....", "..PPP....ppp....", ".ww.......pp....", ".w........www..."],
    ["....Ppppp.......", "....PPppp.......", "...PPP.pp.......", "...ww..pp.......", ".......www......"],
    ["....ppPPPP......", "...ppp..PPP.....", "..ppp....PPP....", ".ww.......PP....", ".w........www..."],
    ["....pPPPP.......", "....ppPPP.......", "...ppp.PP.......", "...ww..PP.......", ".......www......"],
]
HERO_STAND = ["....PPpppp......", "...PPP..ppp.....", "...PP....pp.....", "...PP....pp.....", "...www...www...."]
SCARF = [["....rrrr", "..rrRRr.", "rrRR....", "R......."],
         ["........", "rrr.rrrr", ".RRrrRR.", "...RR..."]]

DRONE_COLOURS = {"c": VIOLET, "W": INK, "k": "#1A1440", "r": PINK, "l": "#FFB3CD", "d": "#8F86D9"}
DRONE = ["ddddd...ddddd", "..c.......c..", "..ccccccccc..", ".cWWWWWWWWWc.", "cWWkkkkkkkWWc",
         "cWkkkrrrkkkWc", "cWkkkrlrkkkWc", "cWWkkkkkkkWWc", ".cWWWWWWWWWc.", "..ccccccccc..", "...d.....d..."]

RAIN = "#8CCBFF"
DROP = ["..a..", "..a..", ".aAa.", "aAaaa", "aAaaa", ".aaa."]


def light_umbrella() -> str:
    """An umbrella made of light: a clear dome with glowing ribs, held on a thin pole."""
    glass, ribs = [], []
    for y in range(9):
        half = 14.5 * math.sqrt(1 - ((8 - y) / 9) ** 2)
        row = [abs(x - 14) <= half for x in range(29)]
        glass.append("".join("i" if inside else "." for inside in row))
        ribs.append("".join(
            "o" if inside and (x == 0 or x == 28 or not row[x - 1] or not row[x + 1] or y in (0, 8)
                               or abs(abs(x - 14) - half * 0.42) < 0.5) else "."
            for x, inside in enumerate(row)))
    pole = "".join(f'<path fill="{INK}" d="M{14 * 6} {y * 6}h6v6h-6z"/>' for y in range(9, 24))
    return (f'{pole}<g opacity=".28">{sprite(glass, {"i": MINT}, 6)}</g>{sprite(ribs, {"o": MINT}, 6)}')


# --- Scenery ---------------------------------------------------------------------

def skyline(rng: random.Random, base: int, low: int, high: int, fill: str,
            windows: str, density: float, width: int = 1200) -> str:
    """One tile of buildings that repeats without a seam."""
    shapes, lights, x = [], [], 0
    while x < width:
        w = min(rng.choice((48, 60, 72, 84, 96)), width - x)
        h = rng.randrange(low, high, 12)
        shapes.append(f"M{x} {base}v-{h}h{w}v{h}z")
        if w >= 48 and rng.random() < 0.3:
            shapes.append(f"M{x + w // 2} {base - h}v-30h4v30z")
        for wx in range(x + 12, x + w - 12, 18):
            for wy in range(base - h + 14, base - 12, 22):
                if rng.random() < density:
                    lights.append(f"M{wx} {wy}h7v9h-7z")
        x += w
    return f'<path fill="{fill}" d="{"".join(shapes)}"/><path fill="{windows}" d="{"".join(lights)}"/>'


def wire_box(x: float, y: float, w: float, h: float, dx: float, dy: float, colour: str,
             width: float = 3, extra: str = "") -> str:
    """A 3D bounding box in the style of a perception overlay."""
    d = (f"M{x} {y}h{w}v{h}h-{w}zM{x + dx} {y - dy}h{w}v{h}h-{w}z"
         f"M{x} {y}l{dx} -{dy}M{x + w} {y}l{dx} -{dy}M{x} {y + h}l{dx} -{dy}M{x + w} {y + h}l{dx} -{dy}")
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" {extra}/>'


# --- Banner ----------------------------------------------------------------------

LOOP = 16.0  # seconds in one banner loop
GROUND = 470
CLOUDS = 158  # rain starts below this line, so it never crosses the title
SPOTS = (330, 640, 950)  # where the coder can stand
ROUTE = (0, 1, 2, 1, 0)  # order of the spots
LANDINGS = (2.9, 6.9, 10.9, 14.9)  # when each burst of heavy rain reaches the ground
RUN_BEFORE, REST_BEFORE = 1.25, 0.35  # start and stop running this long before the burst lands
FALL = 0.65  # seconds a single drop takes to fall
UMBRELLA_TOP = GROUND - 32 * 6

LINES = ["I make AI run on small hardware, out in the real world.",
         "My drone tracks the rain, so I move before it lands.",
         "Main quest: 3D vision that survives a city it has never seen."]


def coder_x(t: float) -> float:
    """Where the coder stands at time t. The CSS below follows the same path."""
    t %= LOOP
    x = float(SPOTS[ROUTE[0]])
    for i, landing in enumerate(LANDINGS):
        start, stop = landing - RUN_BEFORE, landing - REST_BEFORE
        a, b = SPOTS[ROUTE[i]], SPOTS[ROUTE[i + 1]]
        if t >= start:
            x = a + (b - a) * min((t - start) / (stop - start), 1)
    return x


def umbrella_x(t: float) -> float:
    """Centre of the umbrella, which is held in front of the coder."""
    facing_left = LANDINGS[2] - RUN_BEFORE <= t % LOOP < LOOP - 0.3
    return coder_x(t) + (-39 if facing_left else 39)


def pct(t: float) -> str:
    return f"{t / LOOP * 100:.2f}%"


def loop_delay(start: float) -> str:
    """Delay that makes a looping animation begin its cycle at `start`."""
    return f"animation-delay:{start - LOOP:.2f}s"


def plan_drops(rng: random.Random, wanted: int) -> list[tuple[float, float, float]]:
    """Pick drops as (x, y, landing time). None may touch the coder."""
    drops: list[tuple[float, float, float]] = []
    while len(drops) < wanted:
        x, t = rng.uniform(20, 1180), rng.uniform(0, LOOP)
        offset = x - umbrella_x(t)
        if abs(offset) < 84:  # caught by the umbrella
            y = UMBRELLA_TOP + 54 * (1 - math.sqrt(1 - (offset / 88) ** 2))
        else:
            y = float(GROUND)
            near = [t - FALL * back / 20 for back in range(12)] + [t + 0.1]
            if any(abs(x - umbrella_x(moment)) < 112 for moment in near):
                continue
        if any(abs(x - other[0]) < 44 and abs(t - other[2]) < 0.5 for other in drops):
            continue
        drops.append((x, y, t))
    return drops


def banner() -> str:
    rng = random.Random(SEED)
    unit = 6
    far = skyline(rng, GROUND, 90, 220, "#1B1545", "#4D3FA6", 0.35)
    near = skyline(rng, GROUND, 40, 140, "#120D30", AMBER, 0.16)

    def cloud_bank(low: int, high: int, fill: str) -> str:
        return f'<path fill="{fill}" d="' + "".join(
            f"M{x} 0h40v{rng.randrange(low, high, 6)}h-40z" for x in range(-80, 1280, 40)) + '"/>'

    clouds = (f'<g class="drift"><g transform="translate(0 {CLOUDS})">{cloud_bank(30, 60, "#2A2069")}'
              f'<g transform="translate(0 30) scale(1 -1)">{cloud_bank(12, 42, "#2A2069")}</g>'
              f'<g transform="translate(20 4)">{cloud_bank(12, 36, "#3B2E8C")}</g></g></g>')

    def streaks(count: int, length: int, name: str) -> str:
        d = "".join(f"M{rng.randrange(1200)} {rng.randrange(GROUND)}v{length}" for _ in range(count))
        path = f'<path id="{name}" d="{d}" stroke="{RAIN}" stroke-width="3"/>'
        return f'<g class="{name}">{path}<use href="#{name}" y="-{GROUND}"/></g>'

    # Single drops. The drone draws a box around each one.
    drop = sprite(DROP, {"a": RAIN, "A": "#FFFFFF"}, 4)
    splash_shape = "M-22 -10h6v6h-6zM16 -10h6v6h-6zM-12 -20h6v6h-6zM8 -20h6v6h-6zM-4 -6h8v4h-8z"
    drops, splashes = "", ""
    box = f'<rect x="-6" y="-6" width="32" height="36" fill="none" stroke="{MINT}" stroke-width="3"/>'
    for x, y, t in plan_drops(rng, 92):
        drops += (f'<g transform="translate({x - 10:.0f} {y - 24:.0f})"><g class="drop" style="{loop_delay(t - FALL)}">'
                  f"{drop}{box}</g></g>")
        splashes += (f'<g transform="translate({x:.0f} {y:.0f})"><path class="splash" style="{loop_delay(t)}" '
                     f'fill="{RAIN}" d="{splash_shape}"/></g>')

    # Bursts of heavy rain, with the predicted landing zone and the safe spot.
    bursts, zones, marks, crashes = "", "", "", ""
    for i, landing in enumerate(LANDINGS):
        x, safe = SPOTS[ROUTE[i]], SPOTS[ROUTE[i + 1]]
        cells = [(col * 34 - 85 + rng.randrange(-4, 5), row * 38 + rng.randrange(-5, 6)) for col in range(5) for row in range(4)]
        heavy = "".join(f'<g transform="translate({cx} {cy})">{drop}</g>' for cx, cy in cells)
        bursts += (f'<g transform="translate({x} {GROUND - 150})"><g class="burst" style="{loop_delay(landing - 1.5)}">{heavy}'
                   f'{wire_box(-102, -12, 196, 166, 26, 18, PINK, 4)}'
                   f'<rect x="-102" y="-44" width="92" height="28" fill="{PINK}"/>{text(-94, -23, "HEAVY", 22, NIGHT, True)}</g></g>')
        zones += (f'<g class="zone" style="{loop_delay(landing - 1.9)}">'
                  f'<rect x="{x - 104}" y="{CLOUDS}" width="208" height="{GROUND - CLOUDS}" fill="url(#danger)"/>'
                  f'<path d="M{x - 104} {CLOUDS}V{GROUND}M{x + 104} {CLOUDS}V{GROUND}" stroke="{PINK}" stroke-width="3" stroke-dasharray="12 12"/></g>')
        marks += (f'<rect class="zone" style="{loop_delay(landing - 1.9)}" x="{x - 104}" y="{GROUND + 8}" width="208" height="16" fill="{PINK}"/>'
                  f'<g class="safe" style="{loop_delay(landing - 1.5)}"><rect x="{safe - 80}" y="{GROUND + 8}" width="160" height="16" '
                  f'fill="none" stroke="{MINT}" stroke-width="4"/></g>')
        jets = "".join(f"M{x + dx} {GROUND}v-{h}h10v{h}z" for dx, h in
                       ((-100, 26), (-78, 48), (-56, 34), (-32, 66), (-8, 52), (16, 72), (40, 38), (62, 54), (84, 24)))
        crashes += (f'<path class="crash" style="{loop_delay(landing - .05)};transform-origin:0 {GROUND}px" fill="{RAIN}" d="{jets}"/>')

    # The coder, the umbrella and the drone.
    def pose(cls: str, legs: list[str], lift: int = 0) -> str:
        return (f'<g class="{cls}"><g transform="translate(0 {-lift})">{sprite(HERO_TOP + HERO_HOLD_ARMS, HERO, unit)}</g>'
                f'<g transform="translate(0 {17 * unit})">{sprite(legs, HERO, unit)}</g></g>')

    scarf = "".join(f'<g class="flap s{i}" transform="translate({-5 * unit} {9 * unit})">{sprite(rows, HERO, unit)}</g>'
                    for i, rows in enumerate(SCARF))
    coder = (f'<g transform="translate(0 {GROUND - 22 * unit})"><g class="move"><g class="face"><g transform="translate(-48 0)">'
             f'{scarf}<g class="tilt"><g transform="translate(0 {-10 * unit})">{light_umbrella()}</g></g>'
             f'<g class="running">{"".join(pose(f"run f{i}", legs, unit if i % 2 else 0) for i, legs in enumerate(HERO_LEGS))}</g>'
             f'{pose("standing", HERO_STAND)}</g></g></g></g>')
    drone = (f'<g class="move late"><g class="bob"><g transform="translate(152 {GROUND - 226})">'
             f'<path class="scan" fill="url(#beam)" d="M32 20L-24 -76H88z"/>{sprite(DRONE, DRONE_COLOURS, 5)}</g></g></g>')

    hud = (f'<g class="hudA">{text(1152, 62, "RAIN TRACKER", 34, MINT, True, "end")}{text(1152, 92, "one box per drop", 23, INK, False, "end")}</g>'
           f'<g class="hudB">{text(1152, 62, "HEAVY RAIN", 34, PINK, True, "end")}{text(1152, 92, "moving to a dry spot", 23, INK, False, "end")}</g>')
    title = (text(46, 96, "THUC BAO TRAN", 82, INK, True, extra='letter-spacing="1"')
             + text(50, 138, "Computer Engineering at San José State", 27, "#C9C2EE")
             + text(594, 138, "Edge AI and 3D perception", 27, MINT))

    dialog = (f'<rect y="{GROUND + 44}" width="1200" height="112" fill="{NIGHT}"/>'
              f'<rect x="40" y="{GROUND + 60}" width="1120" height="76" rx="6" fill="{PANEL}" stroke="{VIOLET}" stroke-width="3"/>'
              f'<rect x="64" y="{GROUND + 46}" width="74" height="30" fill="{AMBER}"/>'
              + text(101, GROUND + 69, "BAO", 23, NIGHT, True, "middle"))
    clips = ""
    for i, line in enumerate(LINES):
        begin = loop_delay(i * LOOP / 3 - 1.4)
        clips += (f'<clipPath id="t{i}"><rect class="type" style="{begin}" x="60" y="{GROUND + 78}" width="1090" height="54"/></clipPath>')
        dialog += f'<g class="line{" first" if i == 0 else ""}" style="{begin}" clip-path="url(#t{i})">{text(72, GROUND + 112, line, 31)}</g>'

    # Keyframes for the route, worked out from the same numbers as coder_x().
    path, runs, stands, tilt = [f"0%{{transform:translateX({SPOTS[ROUTE[0]]}px)}}"], ["0%{opacity:0}"], ["0%{opacity:1}"], ["0%{transform:none}"]
    for i, landing in enumerate(LANDINGS):
        start, stop = landing - RUN_BEFORE, landing - REST_BEFORE
        path += [f"{pct(start)}{{transform:translateX({SPOTS[ROUTE[i]]}px)}}", f"{pct(stop)}{{transform:translateX({SPOTS[ROUTE[i + 1]]}px)}}"]
        runs += [f"{pct(start)}{{opacity:1}}", f"{pct(stop)}{{opacity:0}}"]
        stands += [f"{pct(start)}{{opacity:0}}", f"{pct(stop)}{{opacity:1}}"]
        tilt += [f"{pct(start)}{{transform:none}}", f"{pct(start + .15)},{pct(stop - .1)}{{transform:rotate(9deg)}}", f"{pct(stop + .1)}{{transform:none}}"]
    path.append(f"100%{{transform:translateX({SPOTS[ROUTE[-1]]}px)}}")
    turn, back = LANDINGS[2] - RUN_BEFORE, LOOP - 0.3
    beat = LANDINGS[1] - LANDINGS[0]
    warn, calm = (LANDINGS[0] - 1.9) / beat * 100, (LANDINGS[0] + .4) / beat * 100
    fall = FALL / LOOP * 100
    css = f"""
.move{{transform:translateX({SPOTS[0]}px);animation:move {LOOP}s linear infinite}}.late{{animation-delay:.12s}}@keyframes move{{{"".join(path)}}}
.running{{opacity:0;animation:runs {LOOP}s step-end infinite}}@keyframes runs{{{"".join(runs)}}}
.standing{{animation:stands {LOOP}s step-end infinite}}@keyframes stands{{{"".join(stands)}}}
.tilt{{transform-origin:87px 90px;animation:tilt {LOOP}s linear infinite}}@keyframes tilt{{{"".join(tilt)}}}
.face{{animation:face {LOOP}s step-end infinite}}@keyframes face{{0%{{transform:none}}{pct(turn)}{{transform:scaleX(-1)}}{pct(back)}{{transform:none}}}}
.run{{opacity:0;animation:frame .4s step-end infinite}}.f1{{animation-delay:-.3s}}.f2{{animation-delay:-.2s}}.f3{{animation-delay:-.1s}}@keyframes frame{{0%{{opacity:1}}25.5%{{opacity:0}}}}
.flap{{animation:flap .4s step-end infinite}}.s1{{opacity:0;animation-delay:-.2s}}@keyframes flap{{0%{{opacity:1}}50%{{opacity:0}}}}
.bob{{animation:bob 2.4s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(-10px)}}}}
.scan{{transform-origin:32px 20px;animation:scan 2.6s ease-in-out infinite alternate}}@keyframes scan{{from{{transform:rotate(-16deg)}}to{{transform:rotate(16deg)}}}}
.drift{{animation:drift 24s ease-in-out infinite alternate}}@keyframes drift{{to{{transform:translateX(60px)}}}}
.rainA{{opacity:.22;animation:pour 1.1s linear infinite}}.rainB{{opacity:.34;animation:pour .7s linear infinite}}@keyframes pour{{to{{transform:translateY({GROUND}px)}}}}
.drop{{opacity:0;animation:drop {LOOP}s linear infinite}}@keyframes drop{{0%{{opacity:1;transform:translateY(-430px)}}{fall:.2f}%{{opacity:1;transform:none}}{fall + .01:.2f}%,100%{{opacity:0;transform:none}}}}
.splash{{opacity:0;animation:splash {LOOP}s linear infinite}}@keyframes splash{{0%{{opacity:1;transform:scale(.4)}}1.8%{{opacity:.9;transform:scale(1.15)}}2.4%,100%{{opacity:0}}}}
.burst{{opacity:0;animation:burst {LOOP}s linear infinite}}@keyframes burst{{0%{{opacity:1;transform:translateY(-440px)}}{1.5 / LOOP * 100:.2f}%{{opacity:1;transform:none}}{1.95 / LOOP * 100:.2f}%{{opacity:1;transform:translateY(190px)}}{1.96 / LOOP * 100:.2f}%,100%{{opacity:0;transform:translateY(190px)}}}}
.zone{{opacity:0;animation:zone {LOOP}s linear infinite}}@keyframes zone{{0%{{opacity:0}}1%{{opacity:1}}2.2%{{opacity:.4}}3.4%{{opacity:1}}4.6%{{opacity:.5}}5.8%,13.5%{{opacity:1}}15%,100%{{opacity:0}}}}
.safe{{opacity:0;animation:safe {LOOP}s linear infinite}}@keyframes safe{{0%{{opacity:0}}1%,12%{{opacity:1}}14%,100%{{opacity:0}}}}
.crash{{opacity:0;animation:crash {LOOP}s ease-out infinite}}@keyframes crash{{0%{{opacity:1;transform:scaleY(.1)}}1.4%{{opacity:1;transform:scaleY(1.2)}}3.6%{{opacity:.8;transform:scaleY(.6)}}4.6%,100%{{opacity:0;transform:scaleY(0)}}}}
.hudA,.hudB{{animation:hudA {beat}s step-end infinite}}.hudB{{opacity:0;animation-name:hudB}}@keyframes hudA{{0%{{opacity:1}}{warn:.1f}%{{opacity:0}}{calm:.1f}%{{opacity:1}}}}@keyframes hudB{{0%{{opacity:0}}{warn:.1f}%{{opacity:1}}{calm:.1f}%{{opacity:0}}}}
.line{{opacity:0;animation:line {LOOP}s step-end infinite}}.first{{opacity:1}}@keyframes line{{0%{{opacity:1}}33.3%{{opacity:0}}}}
.type{{transform-origin:60px 0;animation:type {LOOP}s linear infinite}}@keyframes type{{0%{{transform:scaleX(0);animation-timing-function:steps(56)}}12%,100%{{transform:scaleX(1)}}}}
""".replace("\n", "")

    defs = (f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset=".6" stop-color="#1C1548"/>'
            f'<stop offset="1" stop-color="#4A1F5E"/></linearGradient>'
            f'<linearGradient id="beam" x2="0" y2="1"><stop stop-color="{MINT}" stop-opacity="0"/><stop offset="1" stop-color="{MINT}" stop-opacity=".5"/></linearGradient>'
            f'<linearGradient id="danger" x2="0" y2="1"><stop stop-color="{PINK}" stop-opacity=".04"/><stop offset="1" stop-color="{PINK}" stop-opacity=".34"/></linearGradient>'
            f'<clipPath id="air"><rect y="{CLOUDS + 18}" width="1200" height="{GROUND}"/></clipPath>' + clips)
    shine = "".join(f'<path fill="{rng.choice((AMBER, VIOLET, MINT))}" opacity=".3" d="M{rng.randrange(1150)} {GROUND + rng.randrange(28, 38)}h44v4h-44z"/>'
                    for _ in range(16))
    road = (f'<rect y="{GROUND}" width="1200" height="60" fill="#0A0720"/><rect y="{GROUND}" width="1200" height="5" fill="{MINT}"/>{shine}')
    body = (f'<rect width="1200" height="{GROUND}" fill="url(#sky)"/>{far}<g clip-path="url(#air)">{streaks(90, 16, "rainA")}</g>{near}'
            f'<g clip-path="url(#air)">{streaks(70, 26, "rainB")}{zones}{drops}{bursts}</g>{clouds}{road}{marks}{crashes}{coder}{drone}{splashes}{title}{hud}{dialog}')
    return document(1200, GROUND + 154, "Thuc Bao Tran, Computer Engineering at San José State. Animated pixel scene: a hooded coder "
                    "with an umbrella of light dodges heavy rain while an eye-shaped drone tracks every drop.", css, body, defs)


# --- Project cards ---------------------------------------------------------------

CAR = ["....bbbbbbb.....", "...bgggbgggb....", "..bggggbggggb...", "bbbbbbbbbbbbbbb.",
       "ybbbbbbbbbbbbbbr", "bbbkkbbbbbbkkbbb", "..kwwk....kwwk..", "...kk......kk..."]


def god_eye_card() -> str:
    """Numbers: God-eye results, Car 3D AP at IoU 0.5 (see README for the source)."""
    rng = random.Random(SEED + 1)
    rows = [("Beijing, where it was trained", 69.70, DIM, "69.7"),
            ("New city, unchanged", 1.83, PINK, "1.8"),
            ("New city, with my method", 18.28, MINT, "18.3")]
    bars, x0, full = "", 52, 430
    for i, (label, value, colour, shown) in enumerate(rows):
        y = 214 + i * 62
        w = max(value / 70 * full, 6)
        bars += (text(x0, y, label, 23, INK) + f'<rect x="{x0}" y="{y + 10}" width="{full}" height="18" fill="{PANEL}"/>'
                 f'<rect class="grow g{i}" style="transform-origin:{x0}px 0" x="{x0}" y="{y + 10}" width="{w:.1f}" height="18" fill="{colour}"/>'
                 + text(x0 + full + 14, y + 28, shown, 27, colour, True))
    ground = 372
    towers = skyline(rng, ground, 60, 200, "#1B1545", "#4D3FA6", 0.3, 560)
    pole = (f'<path fill="{DIM}" d="M1096 124h10v{ground - 124}h-10zM1052 124h54v8h-54z"/>'
            f'<g transform="translate(1022 96)">{sprite(DRONE[2:10], DRONE_COLOURS, 5)}</g>')
    cars = ""
    for i, (cx, cy, colour) in enumerate(((676, 306, PINK), (838, 330, AMBER))):
        pixels = sprite(CAR, {"b": colour, "g": "#BFEFFF", "k": "#0A0618", "w": DIM, "y": "#FFF3C4", "r": "#FFFFFF"}, 7)
        dots = "".join(f'<path fill="{MINT}" d="M{rng.randrange(0, 108)} {rng.randrange(0, 54)}h3v3h-3z"/>' for _ in range(26))
        cars += (f'<g transform="translate({cx} {cy})">{pixels}<g class="found d{i}">{dots}'
                 f'{wire_box(-8, -8, 124, 66, 24, 18, MINT, 3)}</g></g>')
    sweep = f'<path class="sweep" fill="url(#fan)" d="M1054 120L640 {ground + 30}H880z"/>'
    css = """
.grow{animation:grow 9s cubic-bezier(.2,.8,.2,1) infinite}.g1{animation-delay:.25s}.g2{animation-delay:.5s}
@keyframes grow{0%{transform:scaleX(0)}14%,96%{transform:scaleX(1)}100%{transform:scaleX(0)}}
.sweep{transform-origin:1054px 120px;animation:sweep 4.5s ease-in-out infinite alternate}
@keyframes sweep{from{transform:rotate(-3deg)}to{transform:rotate(-24deg)}}
.found{animation:found 9s linear infinite}.d1{animation-delay:-.9s}
@keyframes found{0%,14%{opacity:0}15%{opacity:1}16%{opacity:.2}18%,84%{opacity:1}88%,100%{opacity:0}}
""".replace("\n", "")
    defs = (f'<linearGradient id="fan" x1="1" y1="0" x2="0" y2="1"><stop stop-color="{MINT}" stop-opacity=".6"/>'
            f'<stop offset="1" stop-color="{MINT}" stop-opacity=".05"/></linearGradient>'
            f'<linearGradient id="dusk" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="#3A1D5C"/></linearGradient>'
            f'<linearGradient id="fade"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT}" stop-opacity="0"/></linearGradient>'
            f'<clipPath id="scene"><rect x="580" y="0" width="620" height="450"/></clipPath>')
    body = (f'<g clip-path="url(#scene)"><rect x="580" width="620" height="{ground}" fill="url(#dusk)"/>'
            f'<g transform="translate(580 0)">{towers}</g>'
            f'<rect x="580" y="{ground}" width="620" height="80" fill="#0A0720"/><rect x="580" y="{ground}" width="620" height="4" fill="{MINT}"/>'
            f'{sweep}{pole}{cars}<rect x="580" width="90" height="450" fill="url(#fade)"/></g>'
            + text(50, 98, "GOD-EYE", 72, INK, True)
            + text(52, 142, "Teaching 3D vision to work in a new city", 27, MINT)
            + bars
            + text(52, 420, "Car 3D AP, higher is better. Development frames.", 21, DIM))
    return document(1200, 450, "God-eye: car 3D accuracy is 69.7 in Beijing where the detector was trained, 1.8 at a German "
                    "intersection unchanged, and 18.3 there with my method, on development frames.", css, body, defs)


def eq_card() -> str:
    """A frustrated pink voice gets a calm mint reply. Numbers: EQ.ai training/RESULTS.md."""
    rng = random.Random(SEED + 2)

    def voice(x: int, mid: int, count: int, tense: bool) -> str:
        bars = ""
        for i in range(count):
            wave = abs(math.sin(i * 0.55)) * math.sin(math.pi * (i + 1) / (count + 1))
            h = rng.randrange(24, 112) if tense else 16 + 62 * wave
            speed = rng.uniform(.35, .7) if tense else 2.6
            delay = -rng.uniform(0, 1) if tense else -i * .12
            bars += (f'<rect class="eq" style="animation-duration:{speed:.2f}s;animation-delay:{delay:.2f}s;transform-origin:0 {mid}px" '
                     f'x="{x + i * 18}" y="{mid - h / 2:.0f}" width="11" height="{h:.0f}" fill="{PINK if tense else MINT}"/>')
        return bars

    def bubble(x: int, y: int, w: int, h: int, colour: str, tail: int) -> str:
        return (f'<path fill="{PANEL}" stroke="{colour}" stroke-width="4" d="M{x + 12} {y}h{w - 24}v6h6v6h6v{h - 24}h-6v6h-6v6'
                f'h-{w - 24}v-6h-6v-6h-6v-{h - 24}h6v-6h6z"/><path fill="{colour}" d="M{tail} {y + h}h30v8h-10v8h-10v8h-10z"/>')

    student = (bubble(596, 44, 360, 156, PINK, 636) + voice(628, 104, 17, True)
               + text(626, 184, "student: confused, frustrated", 21, INK))
    reply = (f'<g class="reply">{bubble(790, 238, 360, 156, MINT, 1080)}{voice(822, 298, 17, False)}'
             + text(820, 378, "reply: simpler, slower, calmer", 21, INK) + "</g>")
    stats = ""
    for i, (value, label) in enumerate((("78.4%", "face model"), ("87.5%", "voice model"), ("19.6 ms", "per face, on a Jetson"))):
        x = 52 + (0, 158, 316)[i]
        stats += text(x, 334, value, 38, (MINT, MINT, AMBER)[i], True) + text(x, 366, label, 21, INK)
    css = """
.eq{animation:eq 1s ease-in-out infinite alternate}@keyframes eq{from{transform:scaleY(.35)}to{transform:scaleY(1)}}
.reply{animation:reply 8s ease-out -1.6s infinite}@keyframes reply{0%,12%{opacity:0;transform:translateY(14px)}18%,94%{opacity:1;transform:none}100%{opacity:0}}
""".replace("\n", "")
    body = (text(50, 98, "EQ.AI", 72, INK, True)
            + text(52, 142, "A voice assistant that hears frustration", 27, MINT)
            + text(52, 196, "Built solo at Cal Hacks 13.0", 25, INK)
            + text(52, 230, "Running live at eqai.study", 25, INK)
            + stats + text(52, 416, "Test accuracy, 7 emotions each. Voice test uses acted speech.", 21, DIM)
            + student + reply)
    return document(1200, 450, "EQ.ai: a voice assistant that hears frustration and replies in simpler, slower, calmer speech. "
                    "Face model 78.4 percent and voice model 87.5 percent test accuracy.", css, body)


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for name, svg in (("banner", banner()), ("god-eye", god_eye_card()), ("eq-ai", eq_card())):
        path = ASSETS / f"{name}.svg"
        path.write_text(svg, encoding="utf-8")
        print(f"{path.name}: {len(svg) // 1024} KB")


if __name__ == "__main__":
    main()
