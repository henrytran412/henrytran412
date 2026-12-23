"""Draw one year of GitHub activity as a collection of original pixel monsters.

Every week with a contribution hatches one monster. The busier the week, the
bigger the monster. GitHub Actions runs this file daily. To run it yourself,
set GITHUB_TOKEN and:

    python scripts/build_activity.py henrytran412
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from monsters import EGG, SPECIES, Species, draw
from theme import AMBER, ASSETS, DIM, INK, MINT, PANEL, PINK, VIOLET, document, text

API = "https://api.github.com/graphql"
OUTPUT = ASSETS / "activity.svg"
USERNAME = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?")
PER_ROW = 11
LANGUAGE_COLOURS = (MINT, PINK, AMBER, VIOLET, DIM)
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar {
      totalContributions
      weeks { contributionDays { date contributionCount } }
    } }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes { languages(first: 20) { edges { size node { name } } } }
    }
  }
}
"""

log = logging.getLogger("activity")


@dataclass(frozen=True)
class Stats:
    """Everything the picture shows."""

    weeks: list[list[int]]
    total: int
    active_days: int
    longest_streak: int
    projects: int
    languages: list[tuple[str, float]]


def longest_streak(days: list[tuple[date, int]]) -> int:
    """Return the longest run of consecutive days with a contribution."""
    best = run = 0
    previous: date | None = None
    for day, count in sorted(days):
        if count <= 0:
            run = 0
        else:
            run = run + 1 if previous == day - timedelta(days=1) else 1
        previous = day
        best = max(best, run)
    return best


def parse(payload: dict[str, Any]) -> Stats:
    """Turn the GitHub API answer into Stats."""
    if payload.get("errors"):
        raise ValueError("GitHub returned an error: " + "; ".join(e.get("message", "?") for e in payload["errors"]))
    user = (payload.get("data") or {}).get("user")
    if not user:
        raise ValueError("GitHub user not found")
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = [(date.fromisoformat(d["date"]), int(d["contributionCount"]))
            for week in calendar["weeks"] for d in week["contributionDays"]]
    sizes: dict[str, int] = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + int(edge["size"])
    whole = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda item: -item[1])[:len(LANGUAGE_COLOURS)]
    return Stats(
        weeks=[[int(d["contributionCount"]) for d in week["contributionDays"]] for week in calendar["weeks"]],
        total=int(calendar["totalContributions"]),
        active_days=sum(count > 0 for _, count in days),
        longest_streak=longest_streak(days),
        projects=int(user["repositories"]["totalCount"]),
        languages=[(name, size / whole) for name, size in top],
    )


def fetch(login: str, token: str) -> Stats:
    """Ask GitHub for public activity."""
    request = urllib.request.Request(
        API,
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-activity"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return parse(json.load(response))


def species_for(count: int) -> Species:
    """Choose the monster for a week with this many contributions."""
    return next(kind for kind in reversed(SPECIES) if count >= kind.least)


def header(note: str) -> str:
    return text(48, 72, "MY YEAR IN MONSTERS", 40, INK, True) + text(48, 108, note, 23, DIM)


def field(weeks: list[int]) -> tuple[str, int]:
    """Stand the hatched monsters in rows, oldest first. Returns the drawing and its bottom edge."""
    cell, row_height, top = 1104 / PER_ROW, 134, 150
    best = weeks.index(max(weeks))
    parts = []
    for i, count in enumerate(weeks):
        row, column = divmod(i, PER_ROW)
        in_row = min(PER_ROW, len(weeks) - row * PER_ROW)
        middle = 600 + (column - (in_row - 1) / 2) * cell
        floor = top + row * row_height + 84
        parts.append(f'<ellipse cx="{middle:.0f}" cy="{floor}" rx="38" ry="6" fill="{PANEL}"/>'
                     f'<g transform="translate({middle - 40:.0f} {floor - 70})">'
                     f'<g class="hop" style="animation-delay:{-(i * 7 % 10) / 10 * 1.6:.2f}s">{draw(species_for(count), 5)}</g></g>'
                     + text(middle, floor + 32, str(count), 22, AMBER if i == best else INK, True, "middle"))
        if i == best:
            parts.append(text(middle, floor - 84, "best week", 19, AMBER, True, "middle"))
    rows = (len(weeks) + PER_ROW - 1) // PER_ROW
    return "".join(parts), top + rows * row_height


def guide(weeks: list[int], top: int) -> str:
    """Show every species, the week size it needs, and how many have hatched."""
    parts = [f'<rect x="48" y="{top}" width="1104" height="168" rx="6" fill="{PANEL}"/>']
    step = 1104 / len(SPECIES)
    for i, kind in enumerate(SPECIES):
        middle = 48 + step * (i + 0.5)
        found = sum(species_for(count) is kind for count in weeks)
        needs = f"{kind.least}+" if i == len(SPECIES) - 1 else f"{kind.least} to {SPECIES[i + 1].least - 1}"
        parts.append(f'<g transform="translate({middle - 88:.0f} {top + 24})" opacity="{1 if found else .3}">{draw(kind, 4)}</g>'
                     + text(middle - 10, top + 50, f"x{found}", 32, kind.colour if found else DIM, True)
                     + text(middle, top + 114, kind.name, 23, INK, True, "middle")
                     + text(middle, top + 142, f"{needs} a week", 20, DIM, False, "middle"))
    return "".join(parts)


def render(stats: Stats | None) -> str:
    """Return the finished picture, or an egg before the first sync."""
    css = (".hop{animation:hop 1.6s steps(2) infinite}@keyframes hop{0%,45%{transform:none}50%,95%{transform:translateY(-10px)}}"
           ".egg{transform-origin:40px 70px;animation:egg 2.4s ease-in-out infinite}"
           "@keyframes egg{0%,60%,100%{transform:none}70%,90%{transform:rotate(-7deg)}80%{transform:rotate(7deg)}}")
    weeks = [] if stats is None else [sum(week) for week in stats.weeks[-53:]]
    hatched = [count for count in weeks if count]
    if stats is None or not hatched:
        body = (header("Each week I contribute hatches one. Bigger weeks hatch bigger monsters.")
                + f'<g transform="translate(560 170)"><g class="egg">{draw(EGG, 5)}</g></g>'
                + text(600, 290, "Hatching at the next sync", 28, MINT, True, "middle"))
        return document(1200, 340, "Monster collection. It hatches after the first sync.", css, body)

    crowd, bottom = field(hatched)
    quiet = len(weeks) - len(hatched)
    body = header("Each week I contributed hatched one. The number is that week's contributions.") + crowd
    if quiet:
        body += (f'<g transform="translate(1088 34) scale(.8)"><g class="egg">{draw(EGG, 5)}</g></g>'
                 + text(1080, 66, f"{quiet} still eggs", 24, INK, True, "end") + text(1080, 94, "quiet weeks", 20, DIM, False, "end"))
    body += guide(hatched, bottom + 6)

    top = bottom + 236
    figures = ((stats.total, "contribution"), (stats.active_days, "active day"),
               (stats.longest_streak, "day best streak"), (stats.projects, "public project"))
    for i, (value, label) in enumerate(figures):
        x = 48 + i * 280
        label += "" if value == 1 or "streak" in label else "s"
        body += text(x, top, f"{value:,}", 42, (MINT, AMBER, PINK, INK)[i], True) + text(x, top + 30, label, 23, INK)
    height = top + 56
    if stats.languages:
        shown = sum(share for _, share in stats.languages)
        x = 48.0
        for i, (_, share) in enumerate(stats.languages):
            w = 1104 * share / shown
            body += f'<rect x="{x:.1f}" y="{top + 58}" width="{max(w - 3, 2):.1f}" height="14" fill="{LANGUAGE_COLOURS[i]}"/>'
            x += w
        for i, (name, share) in enumerate(stats.languages):
            lx = 48 + i * 222
            percent = "<1%" if share < 0.01 else f"{share:.0%}"
            short = name.replace("Jupyter Notebook", "Jupyter")[:12]
            body += (f'<rect x="{lx}" y="{top + 94}" width="14" height="14" fill="{LANGUAGE_COLOURS[i]}"/>'
                     + text(lx + 22, top + 108, f"{short} {percent}", 21, INK))
        height = top + 136
    title = (f"My past year on GitHub as pixel monsters: {stats.total} contributions, {stats.active_days} active days, "
             f"best streak {stats.longest_streak} days, {stats.projects} public projects, {len(hatched)} monsters hatched.")
    return document(1200, height, title, css, body)


def main(argv: list[str]) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if argv == ["--empty"]:
        OUTPUT.write_text(render(None), encoding="utf-8")
        log.info("Wrote the empty collection")
        return 0
    if len(argv) != 1 or not USERNAME.fullmatch(argv[0]):
        log.error("Usage: python scripts/build_activity.py <github-username>")
        return 2
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        log.error("Set the GITHUB_TOKEN environment variable first")
        return 2
    try:
        stats = fetch(argv[0], token)
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError) as error:
        log.error("Kept the old picture. Could not read GitHub: %s", error)
        return 1
    OUTPUT.write_text(render(stats), encoding="utf-8")
    log.info("Drew %d contributions", stats.total)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
