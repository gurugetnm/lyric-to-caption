"""Unit tests for the optional local memory helper. Standard library only.

Run from the repository root:
    python3 -m unittest discover -s tests
"""
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills/lyric-to-caption/scripts/memory.py"
spec = importlib.util.spec_from_file_location("memory", SCRIPT)
memory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(memory)


class MemoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("LYRIC_TO_CAPTION_HOME")
        os.environ["LYRIC_TO_CAPTION_HOME"] = self.tmp.name

    def tearDown(self):
        if self.old is None:
            os.environ.pop("LYRIC_TO_CAPTION_HOME", None)
        else:
            os.environ["LYRIC_TO_CAPTION_HOME"] = self.old
        self.tmp.cleanup()

    def read(self, kind):
        return (Path(self.tmp.name) / f"{kind}.md").read_text(encoding="utf-8")

    def test_home_uses_env_and_default(self):
        self.assertEqual(memory.home(), Path(self.tmp.name))
        os.environ["LYRIC_TO_CAPTION_HOME"] = ""
        self.assertEqual(memory.home(), Path.home() / ".lyric-to-caption")

    def test_show_without_memory(self):
        self.assertIn("No saved memory", memory.show())

    def test_add_is_exact_and_deduplicated(self):
        text = "කිසිම දෙයක් නොකිව්වත්, I heard all of it."
        self.assertEqual(memory.add("approved", text, "Mixed", "romance"), "saved")
        self.assertEqual(memory.add("approved", text + "  "), "already saved")
        content = self.read("approved")
        self.assertIn(f"- caption: {text}", content)
        self.assertEqual(content.count("- caption:"), 1)
        self.assertIn("genre: romance", content)

    def test_verdict_reversal(self):
        memory.add("rejected", "Moved on. Kept the evidence.", note="too cold")
        memory.add("approved", "Moved on. Kept the evidence.")
        self.assertNotIn("Moved on", self.read("rejected"))
        self.assertIn("Moved on", self.read("approved"))

    def test_posted_is_independent(self):
        memory.add("posted", "Alone, but never by myself.")
        memory.add("rejected", "Alone, but never by myself.")
        self.assertIn("Alone", self.read("posted"))

    def test_multiline_caption_kept_on_one_line(self):
        memory.add("approved", "Changing the locks\nwas the easy part.")
        self.assertIn("Changing the locks / was the easy part.", self.read("approved"))

    def test_preferences_sections(self):
        memory.prefer("No hashtags.")
        memory.prefer("Keep captions short.", genre="Romance")
        memory.prefer("Keep captions short.", genre="Romance")
        prefs = self.read("preferences")
        g, b = prefs.index("## Global"), prefs.index("## By genre")
        self.assertTrue(g < prefs.index("- No hashtags.") < b)
        self.assertTrue(b < prefs.index("- romance: Keep captions short."))
        self.assertEqual(prefs.count("Keep captions short."), 1)

    def test_genre_filter_and_remove(self):
        memory.add("approved", "A", genre="trap")
        memory.add("approved", "B", genre="romance")
        shown = memory.show("approved", "trap")
        self.assertIn("caption: A", shown)
        self.assertNotIn("caption: B", shown)
        self.assertTrue(memory.remove("approved", "A"))
        self.assertFalse(memory.remove("approved", "A"))
        self.assertIn("caption: B", self.read("approved"))


if __name__ == "__main__":
    unittest.main()
