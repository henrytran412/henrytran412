"""Run with: python -m unittest discover -s tests"""

import sys
import unittest
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import build_skyline as sky  # noqa: E402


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


class SkylineTest(unittest.TestCase):
    def test_numbers(self):
        stats = sky.parse(payload([0, 1, 2, 0, 5, 1, 1, 1, 0], {"Python": 75, "C++": 25}))
        self.assertEqual((stats.total, stats.active_days, stats.longest_streak, stats.projects), (11, 6, 4, 2))
        self.assertEqual(stats.languages, [("Python", 0.75), ("C++", 0.25)])

    def test_streak_needs_consecutive_dates(self):
        self.assertEqual(sky.longest_streak([(date(2026, 1, 1), 1), (date(2026, 1, 3), 1)]), 1)

    def test_pictures_are_valid_and_escape_names(self):
        full = sky.render(sky.parse(payload([i % 6 for i in range(371)], {"<script>&": 10})))
        for svg in (full, sky.render(None), sky.render(sky.parse(payload([0] * 371, {})))):
            ET.fromstring(svg)
        self.assertNotIn("<script", full)

    def test_api_errors_are_reported(self):
        with self.assertRaises(ValueError):
            sky.parse({"errors": [{"message": "nope"}]})
        with self.assertRaises(ValueError):
            sky.parse({"data": {"user": None}})

    def test_bad_input_and_missing_token_stop_early(self):
        with mock.patch.dict("os.environ", {}, clear=True), self.assertLogs("skyline", "ERROR"):
            self.assertEqual(sky.main(["bad name; rm"]), 2)
            self.assertEqual(sky.main(["henrytran412"]), 2)


if __name__ == "__main__":
    unittest.main()
