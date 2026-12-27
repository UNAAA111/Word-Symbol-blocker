import importlib.util
import tempfile
import tkinter as tk
import unittest
from pathlib import Path

from PIL import Image

APP = Path(__file__).with_name("UNAAA word blocker.py")
spec = importlib.util.spec_from_file_location("word_blocker", APP)
word_blocker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(word_blocker)


class AppTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(setattr, word_blocker, "LOGO_PATH", word_blocker.LOGO_PATH)
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)


class StartupTest(AppTest):
    def test_starts_without_a_logo(self):
        word_blocker.LOGO_PATH = Path("no such logo.png")
        word_blocker.ClipboardBlockerApp(self.root)
        self.assertFalse(hasattr(self.root, "logo"))

    def test_shows_the_logo_when_present(self):
        with tempfile.TemporaryDirectory() as folder:
            word_blocker.LOGO_PATH = Path(folder) / "ulogo.png"
            Image.new("RGB", (10, 10), "red").save(word_blocker.LOGO_PATH)
            word_blocker.ClipboardBlockerApp(self.root)
        self.assertEqual(self.root.logo.width(), 80)


class CleanTextTest(AppTest):
    def clean(self, text, *blocked, case_sensitive=False):
        app = word_blocker.ClipboardBlockerApp(self.root)
        app.blocked_items = list(blocked)
        app.case_sensitive.set(case_sensitive)
        return app.clean_text(text)

    def test_removes_words_and_symbols(self):
        self.assertEqual(self.clean("a;b secret c", ";", "secret"), "ab  c")

    def test_removes_a_word_wrapped_inside_itself(self):
        self.assertEqual(self.clean("babadd", "bad"), "")

    def test_removes_a_word_joined_by_removing_another(self):
        self.assertEqual(self.clean("se;cret", "secret", ";"), "")

    def test_ignores_case_by_default(self):
        self.assertEqual(self.clean("BaBADd x", "bad"), " x")

    def test_case_sensitive_keeps_other_cases(self):
        self.assertEqual(self.clean("Bad bad", "bad", case_sensitive=True), "Bad ")

    def test_treats_regex_symbols_as_text(self):
        self.assertEqual(self.clean("a.b*c", ".", "*"), "abc")


if __name__ == "__main__":
    unittest.main()
