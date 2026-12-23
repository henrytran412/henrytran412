"""Run with: python -m unittest discover -s tests"""

import sys
import unittest
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build_activity as activity  # noqa: E402


def payload(counts: list[int], languages: dict[str, int]) -> dict:
    """Build an invented GitHub API answer. For tests only."""
    start = date(2026, 1, 4)
    days = [{"date": str(start + timedelta(days=i)), "contributionCount": c} for i, c in enumerate(counts)]
    return {"data": {"user": {
        "contributionsCollection": {"contributionCalendar": {
            "totalContributions": sum(counts),
            "weeks": [{"contributionDays": days[i:i + 7]} for i in range(0, len(days), 7)]}},
        "repositories": {"totalCount": 2, "nodes": [
            {"languages": {"edges": [{"size": s, "node": {"name": n}} for n, s in languages.items()]}}]}}}}


class ActivityTest(unittest.TestCase):
    def test_numbers(self):
        stats = activity.parse(payload([0, 1, 2, 0, 5, 1, 1, 1, 0], {"Python": 75, "C++": 25}))
        self.assertEqual((stats.total, stats.active_days, stats.longest_streak, stats.projects), (11, 6, 4, 2))
        self.assertEqual(stats.languages, [("Python", 0.75), ("C++", 0.25)])

    def test_streak_needs_consecutive_dates(self):
        self.assertEqual(activity.longest_streak([(date(2026, 1, 1), 1), (date(2026, 1, 3), 1)]), 1)

    def test_pictures_are_valid_and_escape_names(self):
        full = activity.render(activity.parse(payload([i % 6 for i in range(371)], {"<script>&": 10})))
        for svg in (full, activity.render(None), activity.render(activity.parse(payload([0] * 371, {})))):
            ET.fromstring(svg)
        self.assertNotIn("<script", full)

    def test_busier_weeks_hatch_bigger_monsters(self):
        names = [activity.species_for(count).name for count in (1, 2, 3, 9, 10, 19, 20, 39, 40, 900)]
        expected = [kind.name for kind in activity.SPECIES for _ in range(2)]
        self.assertEqual(names, expected)

    def test_monster_maps_are_square_and_use_known_colours(self):
        for kind in (*activity.SPECIES, activity.EGG):
            self.assertEqual({len(row) for row in kind.rows}, {16}, kind.name)
            self.assertEqual(len(kind.rows), 14, kind.name)
            self.assertLessEqual(set("".join(kind.rows)) - {"."}, set(kind.palette), kind.name)

    def test_api_errors_are_reported(self):
        with self.assertRaises(ValueError):
            activity.parse({"errors": [{"message": "nope"}]})
        with self.assertRaises(ValueError):
            activity.parse({"data": {"user": None}})

    def test_bad_input_and_missing_token_stop_early(self):
        with mock.patch.dict("os.environ", {}, clear=True), self.assertLogs("activity", "ERROR"):
            self.assertEqual(activity.main(["bad name; rm"]), 2)
            self.assertEqual(activity.main(["henrytran412"]), 2)


if __name__ == "__main__":
    unittest.main()
