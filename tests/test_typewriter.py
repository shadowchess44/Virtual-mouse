"""Yazi yazma testleri: gercek tus basilmaz, komutlar kaydedilir.

Calistir:  python -m unittest tests.test_typewriter
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import typewriter


class Recorder:
    def __init__(self, ok=True):
        self.calls = []
        self.ok = ok

    def __call__(self, cmd):
        self.calls.append(cmd)
        return self.ok


class LinuxTyping(unittest.TestCase):
    def test_xdotool_type(self):
        run = Recorder()
        ok = typewriter.type_text("merhaba dunya", platform="linux", run=run)
        self.assertTrue(ok)
        self.assertEqual(run.calls[0][:4], ["xdotool", "type", "--clearmodifiers", "--delay"])
        self.assertEqual(run.calls[0][-1], "merhaba dunya")

    def test_turkish_text_goes_through(self):
        run = Recorder()
        typewriter.type_text("çğıöşü", platform="linux", run=run)
        self.assertEqual(run.calls[0][-1], "çğıöşü")

    def test_empty_text_does_nothing(self):
        run = Recorder()
        self.assertFalse(typewriter.type_text("", platform="linux", run=run))
        self.assertEqual(run.calls, [])


class WindowsTyping(unittest.TestCase):
    def test_windows_without_win32_returns_false(self):
        # Linux'ta ctypes.windll yok: hata firlatmamali, False donmeli.
        self.assertFalse(typewriter.type_text("deneme", platform="win32"))


if __name__ == "__main__":
    unittest.main()
