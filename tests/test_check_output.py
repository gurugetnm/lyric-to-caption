"""Unit tests for the mechanical output checker. Standard library only."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_output import evaluate, parse  # noqa: E402

BATCH = "1. One.\n2. Two.\n3. Three.\n4. Four.\n"


class PicksParsing(unittest.TestCase):
    def picks(self, line, batch=BATCH):
        return parse(batch + "\n" + line)[1]

    def test_common_forms(self):
        self.assertEqual(self.picks("**Top picks:** 4, 1, 3"), [4, 1, 3])
        self.assertEqual(self.picks("**Top picks** · 1, 2, 4"), [1, 2, 4])
        self.assertEqual(self.picks("**Top picks** — 1, 3, and 2."), [1, 3, 2])

    def test_localized_headings(self):
        self.assertEqual(self.picks("**හොඳම තේරීම්** 1, 2 සහ 4"), [1, 2, 4])
        self.assertEqual(self.picks("**Hodama 3:** 1, 3, 4"), [1, 3, 4])

    def test_picks_on_their_own_line(self):
        self.assertEqual(self.picks("**Top picks**\n1, 2, 4"), [1, 2, 4])

    def test_caption_with_a_number_is_not_picks(self):
        self.assertIsNone(parse("1. In 2024 I left.\n2. Gone by 9\n3. Back at 5")[1])

    def test_single_unnumbered_caption(self):
        self.assertEqual(parse("Nobody claps for the reps you did alone")[0], [(1, "Nobody claps for the reps you did alone")])


class Contract(unittest.TestCase):
    def test_pick_counts(self):
        self.assertEqual(evaluate({"count": 4, "picks": "auto"}, BATCH + "\nTop picks: 1, 2, 3")[1], [])
        self.assertTrue(evaluate({"count": 4, "picks": "auto"}, BATCH)[1])
        self.assertEqual(evaluate({"count": 2, "picks": "auto"}, "1. a\n2. b\n\nTop pick: 2")[1], [])
        self.assertTrue(evaluate({"count": 2, "picks": "auto"}, "1. a\n2. b\n\nTop picks: 1, 2")[1])
        self.assertEqual(evaluate({"count": 1, "picks": "auto"}, "Just one line")[1], [])

    def test_no_picks_requested(self):
        self.assertEqual(evaluate({"count": 4, "picks": "none"}, BATCH)[1], [])
        self.assertTrue(evaluate({"count": 4, "picks": "none"}, BATCH + "\nTop picks: 1, 2, 3")[1])

    def test_picks_must_exist(self):
        self.assertTrue(evaluate({"count": 4, "picks": "auto"}, BATCH + "\nTop picks: 1, 2, 9")[1])

    def test_numbering_continues_only_after_a_previous_batch(self):
        later = "7. x\n8. y\n9. z\n\nTop picks: 7, 8, 9"
        self.assertEqual(evaluate({"count": 3, "picks": "auto"}, later, ["1. q"])[1], [])
        self.assertTrue(evaluate({"count": 3, "picks": "auto"}, later)[1])

    def test_language_and_limits(self):
        exp = {"count": 2, "picks": "none", "languages": {"en": 1, "mixed": 1}, "max_words": 4}
        self.assertEqual(evaluate(exp, "1. Short line here.\n2. ගම still mine.")[1], [])
        self.assertTrue(evaluate(exp, "1. This one is far too long.\n2. ගම still mine.")[1])
        self.assertTrue(evaluate({"count": 1, "no_sinhala": True}, "1. ගම")[1])
        self.assertTrue(evaluate({"count": 1, "no_romanized_sinhala": True}, "1. mama thama here")[1])


if __name__ == "__main__":
    unittest.main()
