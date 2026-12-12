"""Unit tests for the optional local memory helper. Standard library only.

Run from the repository root:
    python3 -m unittest discover -s tests
"""
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills/lyric-to-caption/scripts/memory.py"
spec = importlib.util.spec_from_file_location("memory", SCRIPT)
memory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(memory)

V100_APPROVED = """# Approved captions

Captions the user explicitly saved or liked.

- caption: Time forgets to hurry around you.
  language: english
  genre: romance
  date: 2026-12-12
"""


class MemoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("LYRIC_TO_CAPTION_HOME")
        os.environ["LYRIC_TO_CAPTION_HOME"] = self.tmp.name
        self.quiet = redirect_stderr(io.StringIO())
        self.quiet.__enter__()

    def tearDown(self):
        self.quiet.__exit__(None, None, None)
        if self.old is None:
            os.environ.pop("LYRIC_TO_CAPTION_HOME", None)
        else:
            os.environ["LYRIC_TO_CAPTION_HOME"] = self.old
        self.tmp.cleanup()

    def path(self, kind):
        return Path(self.tmp.name) / f"{kind}.md"

    def read(self, kind):
        return self.path(kind).read_text(encoding="utf-8")

    # Location and empty memory
    def test_home_uses_env_and_default(self):
        self.assertEqual(memory.home(), Path(self.tmp.name))
        os.environ["LYRIC_TO_CAPTION_HOME"] = ""
        self.assertEqual(memory.home(), Path.home() / ".lyric-to-caption")

    def test_show_without_memory_creates_nothing(self):
        os.environ["LYRIC_TO_CAPTION_HOME"] = str(Path(self.tmp.name) / "missing")
        self.assertIn("No saved memory", memory.show())
        self.assertFalse(memory.remove("approved", "x"))
        self.assertFalse((Path(self.tmp.name) / "missing").exists())

    def test_home_must_be_a_folder(self):
        f = Path(self.tmp.name) / "file"
        f.write_text("x")
        os.environ["LYRIC_TO_CAPTION_HOME"] = str(f)
        with self.assertRaises(SystemExit):
            memory.home()

    # Saving
    def test_add_is_exact_and_deduplicated(self):
        text = "කිසිම දෙයක් නොකිව්වත්, I heard all of it."
        self.assertEqual(memory.add("approved", text, "Mixed", "romance", "short and warm"), "saved")
        self.assertEqual(memory.add("approved", "  " + text + "  "), "already saved")
        content = self.read("approved")
        self.assertIn(f"- caption: {text}", content)
        self.assertEqual(content.count("- caption:"), 1)
        self.assertIn("reason: short and warm", content)

    def test_punctuation_and_sinhala_joiners_are_significant(self):
        memory.add("posted", "Moved on.")
        self.assertEqual(memory.add("posted", "Moved on?"), "saved")
        self.assertEqual(memory.add("posted", "MOVED ON."), "already saved")
        memory.add("posted", "ශ්‍රී")          # with zero-width joiner
        self.assertEqual(memory.add("posted", "ශ්රී"), "saved")  # without joiner

    def test_verdict_reversal_keeps_posted_history(self):
        memory.add("posted", "Moved on. Kept the evidence.")
        memory.add("rejected", "Moved on. Kept the evidence.", reason="too cold")
        memory.add("approved", "Moved on. Kept the evidence.")
        self.assertNotIn("Moved on", self.read("rejected"))
        self.assertIn("Moved on", self.read("approved"))
        self.assertIn("Moved on", self.read("posted"))

    def test_authored_list(self):
        memory.add("authored", "My own line.")
        self.assertIn("My own line.", self.read("authored"))
        self.assertIn("never copy", self.read("authored"))

    def test_multiline_caption_kept_on_one_line(self):
        memory.add("approved", "Changing the locks\nwas the easy part.")
        self.assertIn("Changing the locks / was the easy part.", self.read("approved"))

    def test_empty_caption_rejected(self):
        with self.assertRaises(SystemExit):
            memory.add("approved", "  \n ")

    # File safety
    def test_v100_file_stays_compatible(self):
        self.path("approved").write_text(V100_APPROVED, encoding="utf-8")
        memory.add("approved", "New line.")
        content = self.read("approved")
        self.assertTrue(content.startswith(V100_APPROVED.rstrip()))
        self.assertIn("- caption: New line.", content)
        self.assertEqual(memory.check(["time forgets to hurry around you"]), [("time forgets to hurry around you", "approved")])

    def test_hand_written_notes_stay_in_place(self):
        memory.add("approved", "First.")
        with self.path("approved").open("a", encoding="utf-8") as f:
            f.write("\nMy note about the first one.\n")
        memory.add("approved", "Second.")
        memory.remove("approved", "First.")
        content = self.read("approved")
        self.assertLess(content.index("My note"), content.index("Second."))

    def test_no_temp_files_left(self):
        memory.add("approved", "A")
        memory.prefer("No hashtags.")
        leftovers = [p.name for p in Path(self.tmp.name).iterdir() if p.name.endswith(".tmp")]
        self.assertEqual(leftovers, [])

    def test_refuses_symlinked_files(self):
        memory.init()
        outside = Path(self.tmp.name) / "outside.txt"
        outside.write_text("keep me")
        self.path("rejected").unlink()
        self.path("rejected").symlink_to(outside)
        with self.assertRaises(SystemExit):
            memory.add("rejected", "x")
        self.assertEqual(outside.read_text(), "keep me")

    def test_concurrent_writers_do_not_lose_entries(self):
        memory.init()
        env = dict(os.environ)
        procs = [subprocess.Popen([sys.executable, str(SCRIPT), "add", "approved", "--text", f"line {i}"],
                                  env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i in range(12)]
        for p in procs:
            p.wait()
        self.assertEqual(self.read("approved").count("- caption: line "), 12)

    # Preferences
    def test_preferences_sections_and_dedupe(self):
        memory.prefer("No hashtags.")
        memory.prefer("Keep captions short.", genre="Romance")
        memory.prefer("Keep captions short.", genre="Romance")
        prefs = self.read("preferences")
        g, b = prefs.index("## Global"), prefs.index("## By genre")
        self.assertTrue(g < prefs.index("- No hashtags.") < b)
        self.assertTrue(b < prefs.index("- romance: Keep captions short."))
        self.assertEqual(prefs.count("Keep captions short."), 1)

    def test_unprefer_by_text_and_genre(self):
        memory.prefer("No hashtags.")
        memory.prefer("Under 8 words.", genre="romance")
        memory.prefer("Sinhala only.", genre="romance")
        memory.prefer("Under 6 words.", genre="rap")
        self.assertEqual(memory.unprefer("under 8 words.", "romance"), 1)
        self.assertEqual(memory.unprefer(genre="romance"), 1)
        prefs = self.read("preferences")
        self.assertNotIn("romance", prefs)
        self.assertIn("- rap: Under 6 words.", prefs)
        self.assertIn("- No hashtags.", prefs)
        self.assertEqual(memory.unprefer("No hashtags."), 1)
        self.assertNotIn("No hashtags", self.read("preferences"))

    def test_replace_preference(self):
        memory.prefer("Under 6 words.", genre="rap")
        memory.unprefer(genre="rap")
        memory.prefer("Under 10 words.", genre="rap")
        prefs = self.read("preferences")
        self.assertNotIn("Under 6", prefs)
        self.assertIn("- rap: Under 10 words.", prefs)

    # Reading
    def test_show_filters_and_limits(self):
        memory.add("approved", "A", genre="trap", language="English")
        memory.add("approved", "B", genre="romance", language="English")
        memory.add("approved", "C", genre="trap", language="Sinhala")
        shown = memory.show("approved", genre="trap")
        self.assertIn("caption: A", shown)
        self.assertNotIn("caption: B", shown)
        shown = memory.show("approved", genre="trap", language="sinhala")
        self.assertIn("caption: C", shown)
        self.assertNotIn("caption: A", shown)
        self.assertIn("caption: C", memory.show("approved", limit=1))
        self.assertNotIn("caption: A", memory.show("approved", limit=1))

    def test_show_preferences_for_genre(self):
        memory.prefer("No emojis.")
        memory.prefer("Short.", genre="rap")
        memory.prefer("Warm.", genre="romance")
        shown = memory.show("preferences", genre="rap")
        self.assertIn("No emojis.", shown)
        self.assertIn("rap: Short.", shown)
        self.assertNotIn("Warm.", shown)

    def test_check_and_export(self):
        memory.add("posted", "The storm left. The quiet stayed.", genre="heartbreak")
        memory.prefer("No hashtags.")
        self.assertEqual(memory.check(["the storm left.  the quiet stayed", "New line"]),
                         [("the storm left.  the quiet stayed", "posted")])
        data = json.loads(memory.export("json"))
        self.assertEqual(data["posted"][0]["caption"], "The storm left. The quiet stayed.")
        self.assertEqual(data["preferences"][0]["rule"], "No hashtags.")
        self.assertIn("Posted captions", memory.export("md"))


if __name__ == "__main__":
    unittest.main()
