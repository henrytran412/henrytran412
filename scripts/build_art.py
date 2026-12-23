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
LOOP = 18  # seconds in one banner loop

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
HERO_RUN_ARMS = [
    ["..jjjjmjjjjjj...", ".JJjjjmjjj.jjs..", ".ss.jjmjjj..ss..", "....JjmjjJ......", "....JJJJJJ......"],
    ["...jjjmjjjjj....", "...jJjmjjjj.....", "...jJJmjsjj.....", "....JJmssjJ.....", "....JJJJJJ......"],
]
HERO_CAST_ARMS = ["..jjjjmjjjjjjjcc", "..jjjjmjjjjjjscc", "..jJjjmjjj......", "..ssJjmjjJ......", "....JJJJJJ......"]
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

BOSS_HALF = [
    "..X.............", "..XX............", "...XX...........", "...XXX......XX..",
    "....XXX....XXXXX", "....XXXXXXXXXXXX", ".....XXXXXXXXXXX", ".....XXxxxxXXXXX",
    "....XXxxxxxxxXXX", "....XXEEExxxxxXX", "....XXEEEEExxxxx", "....XXxEWWEExxxx",
    "X...XXxxEEEExxxx", "XX..XXxxxxxxxxxx", "XXX.XXxTxTxTxTxT", ".XX.XXxtTtTtTtTt",
    ".XXXXXxttttttttt", ".XXXXXxTtTtTtTtT", "..XXXXXxxxxxxxxx", "...XXXXXXXXXXXXX",
    "X.XXXXXXXooooXXX", "XXXX.XXXoOOOOooo", "XXX..XXXoOOOOOOO", "X.X..XXXXoOOOOOO",
    ".....XXXXXooooOO", "......XXXXXXXooo", "......XXXX.XXXXX", ".......XXX..XXXX",
    ".......XX....XX.", "........X.....X.",
]


def boss(primary: str, face: str, glow: str, core: str) -> str:
    """Mirror the half-drawn boss and light its upper edges."""
    rows = [row + row[::-1] for row in BOSS_HALF]
    lit = []
    for y, row in enumerate(rows):
        lit.append("".join(
            "L" if char == "X" and (y == 0 or rows[y - 1][x] == ".") else char
            for x, char in enumerate(row)))
    colours = {"X": primary, "L": glow, "x": face, "E": AMBER, "W": "#FFFFFF", "T": INK,
               "t": "#0A0618", "o": glow, "O": core}
    return sprite(lit, colours, 7)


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


def lidar_moon(cx: int, cy: int) -> str:
    """A moon made of LiDAR rings: dotted circles that turn at different speeds."""
    rings = [f'<circle cx="{cx}" cy="{cy}" r="58" fill="{VIOLET}" opacity=".28"/>',
             f'<circle cx="{cx}" cy="{cy}" r="40" fill="{INK}" opacity=".9"/>']
    for i, radius in enumerate((74, 96, 122, 152, 186)):
        dash = "3 9" if i % 2 else "10 8 3 8"
        rings.append(f'<circle class="ring" style="animation-duration:{40 + i * 14}s;transform-origin:{cx}px {cy}px" '
                     f'cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{MINT if i % 2 else VIOLET}" '
                     f'stroke-width="3" stroke-dasharray="{dash}" opacity="{0.75 - i * 0.12:.2f}"/>')
    return "".join(rings)


def wire_box(x: float, y: float, w: float, h: float, dx: float, dy: float, colour: str,
             width: float = 3, extra: str = "") -> str:
    """A 3D bounding box in the style of a perception overlay."""
    d = (f"M{x} {y}h{w}v{h}h-{w}zM{x + dx} {y - dy}h{w}v{h}h-{w}z"
         f"M{x} {y}l{dx} -{dy}M{x + w} {y}l{dx} -{dy}M{x} {y + h}l{dx} -{dy}M{x + w} {y + h}l{dx} -{dy}")
    return f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" {extra}/>'


# --- Banner ----------------------------------------------------------------------

LINES = ["I make AI run on small hardware, out in the real world.",
         "Main quest: 3D vision that survives a city it has never seen.",
         "Side quest: a voice assistant that slows down when you are confused."]


def banner() -> str:
    rng = random.Random(SEED)
    ground = 404
    unit = 6
    hero_x, hero_y = 214, ground - 22 * unit
    boss_x, boss_y = 820, ground - 30 * 7

    far = skyline(rng, ground, 70, 190, "#1B1545", "#4D3FA6", 0.35)
    near = skyline(rng, ground, 40, 130, "#120D30", AMBER, 0.16)
    road = (f'<path class="road" d="M0 {ground + 25}H4800" stroke="{LINE}" stroke-width="6" stroke-dasharray="70 80"/>')
    spots = [(rng.randrange(1200), rng.randrange(240)) for _ in range(130)]
    stars = "".join(f'<path fill="{INK}" opacity="{rng.choice((.3, .5, .8))}" d="M{x} {y}h3v3h-3z"/>'
                    for x, y in spots if not (x < 720 and y < 196) and not (x > 760 and y < 122))  # keep text clear

    def layer(cls: str, tile: str) -> str:
        copies = "".join(f'<use href="#{cls}" x="{x}"/>' for x in (1200, 2400))
        return f'<g class="{cls}"><g id="{cls}">{tile}</g>{copies}</g>'

    run_frames = "".join(
        f'<g class="run f{i}"><g transform="translate(0 {(-unit if i % 2 else 0)})">'
        + sprite(HERO_TOP + HERO_RUN_ARMS[i % 2], HERO, unit) + "</g>"
        + f'<g transform="translate(0 {17 * unit})">' + sprite(legs, HERO, unit) + "</g></g>"
        for i, legs in enumerate(HERO_LEGS))
    scarf = "".join(f'<g class="flap s{i}" transform="translate({-5 * unit} {9 * unit})">'
                    + sprite(rows, HERO, unit) + "</g>" for i, rows in enumerate(SCARF))
    hero = (f'<g transform="translate({hero_x} {hero_y})"><g class="scarf">{scarf}</g>'
            f'<g class="running">{run_frames}</g>'
            f'<g class="casting">{sprite(HERO_TOP + HERO_CAST_ARMS + HERO_STAND, HERO, unit)}</g></g>')

    drone_x, drone_y = 372, 216
    lens_x, lens_y = drone_x + 34, drone_y + 32
    scan = (f'<path class="scan" fill="url(#beam)" d="M{lens_x} {lens_y}L{boss_x + 10} {boss_y + 4}V{ground - 4}z"/>')
    drone = f'<g class="bob"><g transform="translate({drone_x} {drone_y})">{sprite(DRONE, DRONE_COLOURS, 5)}</g></g>'

    points = "".join(
        f'<path fill="{MINT}" d="M{boss_x + rng.randrange(0, 216)} {boss_y + rng.randrange(8, 206)}h4v4h-4z"/>'
        for _ in range(90))
    lock = (f'<g class="lock">{points}{wire_box(boss_x - 14, boss_y - 2, 226, 208, 34, 26, MINT, 4)}'
            f'<rect x="{boss_x - 14}" y="{ground + 4}" width="104" height="28" fill="{MINT}"/>'
            + text(boss_x - 4, ground + 25, "LOCKED", 21, NIGHT, True) + "</g>")

    blast_y = hero_y + 13 * unit
    blast_x = hero_x + 16 * unit
    reach = boss_x + 60 - blast_x
    beam = (f'<g class="beam"><rect x="{blast_x}" y="{blast_y - 18}" width="{reach}" height="36" fill="{PINK}" opacity=".45"/>'
            f'<rect x="{blast_x}" y="{blast_y - 11}" width="{reach}" height="22" fill="{PINK}"/>'
            f'<rect x="{blast_x}" y="{blast_y - 5}" width="{reach}" height="10" fill="#FFFFFF"/></g>')
    charge = (f'<g class="charge" style="transform-origin:{blast_x}px {blast_y}px">'
              f'<circle cx="{blast_x}" cy="{blast_y}" r="34" fill="{PINK}" opacity=".35"/>'
              f'<circle cx="{blast_x}" cy="{blast_y}" r="20" fill="{PINK}"/>'
              f'<circle cx="{blast_x}" cy="{blast_y}" r="10" fill="#FFFFFF"/></g>')

    monster = (f'<g class="enter"><g class="hit"><g transform="translate({boss_x} {boss_y})">'
               f'<g class="shiftA">{boss("#6B1546", "#8E1C5C", PINK, "#FFB3CD")}</g>'
               f'<g class="shiftB">{boss("#0F5A5E", "#147A78", MINT, "#C9FFF2")}</g></g></g></g>')

    bar_x, bar_w = 780, 372
    hud = (f'<g class="hud">{text(bar_x, 62, "BOSS", 22, PINK, True)}{text(bar_x + 66, 62, "DOMAIN SHIFT", 22, INK, True)}'
           f'<rect x="{bar_x}" y="74" width="{bar_w}" height="24" fill="{PANEL}" stroke="{INK}" stroke-width="3"/>'
           f'<rect class="hp" style="transform-origin:{bar_x + 5}px 0" x="{bar_x + 5}" y="79" width="{bar_w - 10}" height="14" fill="{PINK}"/></g>'
           f'<g class="clear">{text(966, 74, "STAGE CLEAR", 42, AMBER, True, "middle")}'
           f'{text(966, 106, "Next stage: data it has never seen", 21, INK, False, "middle")}</g>')

    dialog = (f'<rect y="{ground + 40}" width="1200" height="116" fill="{NIGHT}"/>'
              f'<rect x="40" y="{ground + 56}" width="1120" height="76" rx="6" fill="{PANEL}" stroke="{VIOLET}" stroke-width="3"/>'
              f'<rect x="64" y="{ground + 42}" width="74" height="30" fill="{AMBER}"/>'
              + text(101, ground + 65, "BAO", 23, NIGHT, True, "middle"))
    clips = ""
    for i, line in enumerate(LINES):
        clips += f'<clipPath id="t{i}"><rect class="type y{i}" x="60" y="{ground + 72}" width="1090" height="56"/></clipPath>'
        dialog += f'<g class="line l{i}" clip-path="url(#t{i})">{text(72, ground + 108, line, 31)}</g>'

    title = (text(46, 104, "THUC BAO TRAN", 82, INK, True, extra='letter-spacing="1"')
             + text(50, 146, "Computer Engineering at San José State", 27, DIM)
             + text(50, 180, "Edge AI and 3D perception", 27, MINT))

    t = f"{LOOP}s"
    delay = "-3.4s"  # open just before the boss arrives
    css = f"""
.ring{{animation:spin 40s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
.far,.near,.road,.enter,.running,.casting,.hud,.hp,.scan,.lock,.charge,.beam,.hit,.clear,.line,.type{{animation-duration:{t};animation-iteration-count:infinite;animation-delay:{delay};animation-timing-function:linear}}
.far{{animation-name:far}}.near{{animation-name:near}}.road{{animation-name:road}}
@keyframes far{{0%{{transform:none}}30%,88%{{transform:translateX(-857px)}}100%{{transform:translateX(-1200px)}}}}
@keyframes near{{0%{{transform:none}}30%,88%{{transform:translateX(-1714px)}}100%{{transform:translateX(-2400px)}}}}
@keyframes road{{0%{{transform:none}}30%,88%{{transform:translateX(-2571px)}}100%{{transform:translateX(-3600px)}}}}
.run{{opacity:0;animation:frame .48s step-end infinite}}.f1{{animation-delay:-.36s}}.f2{{animation-delay:-.24s}}.f3{{animation-delay:-.12s}}
@keyframes frame{{0%{{opacity:1}}25%{{opacity:0}}}}
.flap{{animation:flap .4s step-end infinite}}.s1{{opacity:0;animation-delay:-.2s}}@keyframes flap{{0%{{opacity:1}}50%{{opacity:0}}}}
.running{{opacity:0;animation-name:running}}@keyframes running{{0%,30%{{opacity:1}}30.01%,88%{{opacity:0}}88.01%,100%{{opacity:1}}}}
.casting{{animation-name:casting}}@keyframes casting{{0%,30%{{opacity:0}}30.01%,88%{{opacity:1}}88.01%,100%{{opacity:0}}}}
.bob{{animation:bob 2.4s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(-12px)}}}}
.enter{{animation-name:enter}}@keyframes enter{{0%,22%{{transform:translateX(686px)}}30%,100%{{transform:none}}}}
.shiftB{{opacity:0;animation:shift 1.6s step-end infinite}}@keyframes shift{{0%{{opacity:0}}55%{{opacity:1}}62%{{opacity:0}}68%{{opacity:1}}}}
.hud{{animation-name:hud}}@keyframes hud{{0%,29%{{opacity:0}}31%,74%{{opacity:1}}76%,100%{{opacity:0}}}}
.hp{{transform:scaleX(.62);animation-name:hp}}@keyframes hp{{0%,53%{{transform:scaleX(1)}}57%,64%{{transform:scaleX(.45)}}69%,100%{{transform:scaleX(0)}}}}
.scan{{animation-name:scan}}@keyframes scan{{0%,34%{{opacity:0}}35%,37%{{opacity:.9}}38%{{opacity:.4}}39%,46%{{opacity:.9}}48%,100%{{opacity:0}}}}
.lock{{animation-name:lock}}@keyframes lock{{0%,38%{{opacity:0}}38.5%{{opacity:1}}39.5%{{opacity:.2}}40.5%,70%{{opacity:1}}72%,100%{{opacity:0}}}}
.charge{{animation-name:charge}}@keyframes charge{{0%,46%{{transform:scale(0)}}52%{{transform:scale(1.25)}}57%{{transform:scale(.8)}}59%{{transform:scale(0)}}64%{{transform:scale(1.5)}}69%{{transform:scale(1)}}70%,100%{{transform:scale(0)}}}}
.beam{{opacity:0;animation-name:beam}}@keyframes beam{{0%,52.4%{{opacity:0}}52.5%,56.5%{{opacity:1}}57%,64.4%{{opacity:0}}64.5%,69%{{opacity:1}}69.5%,100%{{opacity:0}}}}
.hit{{animation-name:hit}}@keyframes hit{{0%,52.5%{{transform:none;opacity:1}}53%{{transform:translateX(12px)}}54%{{transform:translateX(-8px)}}55%{{transform:translateX(10px)}}56%{{transform:translateX(-6px)}}57%,64.5%{{transform:none;opacity:1}}65%{{transform:translateX(16px)}}66%{{transform:translateX(-12px)}}67%{{transform:translateX(14px);opacity:1}}68%{{opacity:.3}}69%{{opacity:1}}70%{{opacity:.2}}71%{{opacity:.8;transform:translateX(0)}}73%{{opacity:0;transform:translateY(-34px)}}74%,100%{{opacity:0;transform:none}}}}
.clear{{opacity:0;animation-name:clear}}@keyframes clear{{0%,76%{{opacity:0}}77%,92%{{opacity:1}}94%,100%{{opacity:0}}}}
.l0,.l2{{opacity:0}}.l0{{animation-name:l0}}.l1{{animation-name:l1}}.l2{{animation-name:l2}}
@keyframes l0{{0%,31%{{opacity:1}}32%,97%{{opacity:0}}98%,100%{{opacity:1}}}}
@keyframes l1{{0%,32%{{opacity:0}}32.5%,72%{{opacity:1}}73%,100%{{opacity:0}}}}
@keyframes l2{{0%,73%{{opacity:0}}73.5%,96.5%{{opacity:1}}97%,100%{{opacity:0}}}}
.type{{transform-origin:60px 0}}.y0{{animation-name:y0}}.y1{{animation-name:y1}}.y2{{animation-name:y2}}
@keyframes y0{{0%,97.5%{{transform:scaleX(0);animation-timing-function:steps(48)}}0%{{transform:scaleX(.18)}}10%,97%{{transform:scaleX(1)}}100%{{transform:scaleX(.18)}}}}
@keyframes y1{{0%,32.5%{{transform:scaleX(0);animation-timing-function:steps(60)}}46%,100%{{transform:scaleX(1)}}}}
@keyframes y2{{0%,73.5%{{transform:scaleX(0);animation-timing-function:steps(60)}}85%,100%{{transform:scaleX(1)}}}}
""".replace("\n", "")

    defs = (f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset=".62" stop-color="#22164F"/>'
            f'<stop offset="1" stop-color="#5A1F5E"/></linearGradient>'
            f'<linearGradient id="beam"><stop stop-color="{MINT}" stop-opacity=".75"/><stop offset="1" stop-color="{MINT}" stop-opacity=".12"/></linearGradient>'
            + clips)
    body = (f'<rect width="1200" height="{ground}" fill="url(#sky)"/>{stars}{lidar_moon(652, 236)}'
            f'{layer("far", far)}{layer("near", near)}'
            f'<rect y="{ground}" width="1200" height="60" fill="#0A0720"/><rect y="{ground}" width="1200" height="5" fill="{MINT}"/>'
            f'{road}{title}{scan}{monster}{lock}{drone}{hero}{beam}{charge}{hud}{dialog}')
    return document(1200, ground + 150, "Thuc Bao Tran, Computer Engineering at San José State. Animated pixel scene: "
                    "a hooded coder and a small eye-shaped drone scan and defeat a boss called Domain Shift.", css, body, defs)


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
