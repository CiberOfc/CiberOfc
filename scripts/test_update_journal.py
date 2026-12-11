"""Tests for update_journal.py. Run: python -m unittest discover -s scripts"""

import unittest
from datetime import date

import update_journal as j

SAMPLE = [
    {"title": "Older", "date": "2026-09-27", "published": True},
    {"title": "Draft", "date": "2026-12-11", "published": False},
    {"title": "Newest <b>*bold*</b> [link](x)", "date": "2026-12-10", "published": True},
    {"title": "Middle", "date": "2026-10-24", "published": True},
    {"title": "Oldest", "date": "2026-01-01", "published": True},
    {"title": "", "date": "2026-12-09", "published": True},
    {"title": "Bad date", "date": "soon", "published": True},
    "not an object",
]


class Entries(unittest.TestCase):
    def test_newest_published_first_and_limited(self):
        got = j.entries(SAMPLE)
        self.assertEqual([d for d, _ in got], [date(2026, 12, 10), date(2026, 10, 24), date(2026, 9, 27)])

    def test_title_cannot_inject_markup(self):
        title = j.entries(SAMPLE)[0][1]
        self.assertNotIn("<", title)
        self.assertIn("&lt;b&gt;", title)
        self.assertIn("\\*bold\\*", title)
        self.assertIn("\\[link\\]", title)

    def test_long_titles_are_shortened(self):
        got = j.entries([{"title": "x" * 200, "date": "2026-01-01", "published": True}])
        self.assertLessEqual(len(got[0][1]), j.MAX_TITLE)

    def test_rejects_unusable_data(self):
        for bad in ({}, [], [{"title": "t", "date": "2026-01-01", "published": False}]):
            with self.assertRaises(ValueError):
                j.entries(bad)


class Block(unittest.TestCase):
    README = f"top\n{j.START}\nold\n{j.END}\nbottom\n"

    def test_replaces_only_between_markers(self):
        out = j.replace_block(self.README, "new")
        self.assertEqual(out, f"top\n{j.START}\nnew\n{j.END}\nbottom\n")

    def test_is_stable_when_repeated(self):
        once = j.replace_block(self.README, "new")
        self.assertEqual(j.replace_block(once, "new"), once)

    def test_missing_or_duplicate_markers_fail(self):
        for bad in ("no markers", f"{j.END}{j.START}", self.README + j.START):
            with self.assertRaises(ValueError):
                j.replace_block(bad, "x")

    def test_render_format(self):
        self.assertEqual(j.render([(date(2026, 12, 10), "Fixed images c:")]), "- <code>10 Dec 2026</code>&nbsp; Fixed images c:")


if __name__ == "__main__":
    unittest.main()
