import importlib.util
import os
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

import pyperclip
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


class MonitorTest(AppTest):
    """Uses a stand-in for the clipboard, so the real one is not touched."""

    def setUp(self):
        super().setUp()
        self.clipboard = "my secret"
        self.copy_errors = []
        for name in ("paste", "copy"):
            patch = mock.patch.object(pyperclip, name, getattr(self, name))
            patch.start()
            self.addCleanup(patch.stop)
        self.app = word_blocker.ClipboardBlockerApp(self.root)

    def paste(self):
        return self.clipboard

    def copy(self, text):
        if self.copy_errors:
            raise self.copy_errors.pop()
        self.clipboard = text

    def block(self, word):
        self.app.entry_var.set(word)
        self.app.add_blocked()

    def log(self):
        return self.app.log_text.get("1.0", "end")

    def test_cleans_the_clipboard(self):
        self.block("secret")
        self.app.toggle_monitoring()
        self.assertEqual(self.clipboard, "my ")
        self.assertIn('Blocked and cleaned: "secret"', self.log())

    def test_tries_again_when_the_clipboard_is_busy(self):
        self.copy_errors = [pyperclip.PyperclipException("in use")] * 2
        self.block("secret")
        self.app.toggle_monitoring()
        self.assertEqual(self.clipboard, "my secret")
        self.app.check_clipboard()
        self.app.check_clipboard()
        self.assertEqual(self.clipboard, "my ")
        self.assertEqual(self.log().count("Clipboard not available"), 1)

    def test_new_word_applies_to_text_already_copied(self):
        self.block("other")
        self.app.toggle_monitoring()
        self.block("secret")
        self.app.check_clipboard()
        self.assertEqual(self.clipboard, "my ")

    def test_case_setting_applies_to_text_already_copied(self):
        self.app.case_sensitive.set(True)
        self.block("SECRET")
        self.app.toggle_monitoring()
        self.assertEqual(self.clipboard, "my secret")
        self.app.case_sensitive.set(False)
        self.app.check_clipboard()
        self.assertEqual(self.clipboard, "my ")

    def test_stops_checking(self):
        self.block("secret")
        self.app.toggle_monitoring()
        self.app.toggle_monitoring()
        self.assertNotIn(self.app.next_check, self.root.tk.call("after", "info"))


@unittest.skipUnless(os.environ.get("CI"), "would overwrite your clipboard")
class RealClipboardTest(AppTest):
    def test_cleans_the_windows_clipboard(self):
        app = word_blocker.ClipboardBlockerApp(self.root)
        app.entry_var.set("secret")
        app.add_blocked()
        pyperclip.copy("my secret")
        app.toggle_monitoring()
        self.assertEqual(pyperclip.paste(), "my ")


if __name__ == "__main__":
    unittest.main()
