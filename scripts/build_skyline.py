"""Draw one year of GitHub activity as a city.

Each building is a week and each lit window is a day with a contribution.
GitHub Actions runs this file daily. To run it yourself, set GITHUB_TOKEN and:

    python scripts/build_skyline.py henrytran412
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

from theme import AMBER, ASSETS, DIM, INK, LINE, MINT, NIGHT, PINK, VIOLET, document, text

API = "https://api.github.com/graphql"
OUTPUT = ASSETS / "skyline.svg"
USERNAME = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?")
GROUND = 330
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

log = logging.getLogger("skyline")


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
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-skyline"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return parse(json.load(response))


def city(weeks: list[list[int]]) -> str:
    """Draw the buildings. Height follows the square root, so quiet weeks stay visible."""
    weeks = weeks[-53:]
    peak = max((sum(week) for week in weeks), default=0) or 1
    step = 1104 / 53
    width = step - 3
    parts = []
    for i, week in enumerate(weeks):
        x, count = 48 + i * step, sum(week)
        if not count:
            parts.append(f'<rect x="{x:.1f}" y="{GROUND - 6}" width="{width:.1f}" height="6" fill="{LINE}"/>')
            continue
        height = 34 + 166 * (count / peak) ** 0.5
        top = GROUND - height
        best = count == peak
        parts.append(f'<g class="rise" style="animation-delay:{i * 0.025:.2f}s">'
                     f'<rect x="{x:.1f}" y="{top:.1f}" width="{width:.1f}" height="{height:.1f}" fill="{"#5A1F5E" if best else "#2A2163"}"/>'
                     f'<rect x="{x:.1f}" y="{top:.1f}" width="{width:.1f}" height="3" fill="{PINK if best else VIOLET}"/>')
        for d, amount in enumerate(week):
            wx = x + 3 + (d % 2) * (width / 2 - 0.5)
            wy = top + 9 + (d // 2) * 6.2
            colour = NIGHT if not amount else AMBER if amount < 4 else INK
            parts.append(f'<rect x="{wx:.1f}" y="{wy:.1f}" width="4.6" height="4" fill="{colour}"/>')
        parts.append("</g>")
    return "".join(parts)


def render(stats: Stats | None) -> str:
    """Return the finished picture, or an honest empty city before the first sync."""
    css = (f".rise{{transform-origin:0 {GROUND}px;animation:rise .7s cubic-bezier(.2,.9,.2,1) both}}"
           "@keyframes rise{from{transform:scaleY(0)}}")
    body = (f'<circle cx="1060" cy="92" r="44" fill="{INK}" opacity=".92"/>'
            f'<circle cx="1060" cy="92" r="62" fill="none" stroke="{VIOLET}" stroke-width="3" stroke-dasharray="3 9"/>'
            + text(48, 72, "MY YEAR AS A CITY", 40, INK, True))
    if stats is None:
        lots = city([[0] * 7 for _ in range(53)])
        body += (text(48, 108, "Each building is a week. Each lit window is a day I contributed.", 23, DIM)
                 + text(600, 240, "Building starts at the first sync", 30, MINT, True, "middle") + lots
                 + f'<rect y="{GROUND}" width="1200" height="4" fill="{MINT}"/>')
        return document(1200, 390, "Contribution city. It fills in after the first sync.", css, body)

    figures = ((stats.total, "contribution"), (stats.active_days, "active day"),
               (stats.longest_streak, "day best streak"), (stats.projects, "public project"))
    body += (text(48, 106, "Each building is a week. Each lit window is a day I contributed.", 23, DIM)
             + city(stats.weeks) + f'<rect y="{GROUND}" width="1200" height="4" fill="{MINT}"/>')
    for i, (value, label) in enumerate(figures):
        x = 48 + i * 280
        label += "" if value == 1 or "streak" in label else "s"
        body += text(x, 390, f"{value:,}", 42, (MINT, AMBER, PINK, INK)[i], True) + text(x, 420, label, 23, INK)

    if stats.languages:
        shown = sum(share for _, share in stats.languages)
        x = 48.0
        for i, (_, share) in enumerate(stats.languages):
            w = 1104 * share / shown
            body += f'<rect x="{x:.1f}" y="448" width="{max(w - 3, 2):.1f}" height="14" fill="{LANGUAGE_COLOURS[i]}"/>'
            x += w
        for i, (name, share) in enumerate(stats.languages):
            lx = 48 + i * 222
            percent = "<1%" if share < 0.01 else f"{share:.0%}"
            body += (f'<rect x="{lx}" y="484" width="14" height="14" fill="{LANGUAGE_COLOURS[i]}"/>'
                     + text(lx + 22, 498, f"{name.replace("Jupyter Notebook", "Jupyter")[:12]} {percent}", 21, INK))
    height = 526 if stats.languages else 446
    title = (f"The past year on GitHub: {stats.total} contributions, {stats.active_days} active days, "
             f"best streak {stats.longest_streak} days, {stats.projects} public projects.")
    return document(1200, height, title, css, body)


def main(argv: list[str]) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if argv == ["--empty"]:
        OUTPUT.write_text(render(None), encoding="utf-8")
        log.info("Wrote the empty city")
        return 0
    if len(argv) != 1 or not USERNAME.fullmatch(argv[0]):
        log.error("Usage: python scripts/build_skyline.py <github-username>")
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
