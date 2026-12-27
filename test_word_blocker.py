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


if __name__ == "__main__":
    unittest.main()
