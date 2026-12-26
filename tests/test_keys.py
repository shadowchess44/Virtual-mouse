"""Tuş ve sistem işleri testleri: gerçek tuş basılmaz, komutlar kaydedilir.

Çalıştır:  python -m unittest tests.test_keys
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import keys


class Recorder:
    def __init__(self, ok=True):
        self.calls = []
        self.ok = ok

    def __call__(self, cmd):
        self.calls.append(cmd)
        return self.ok


class LinuxKeys(unittest.TestCase):
    def test_single_key(self):
        run = Recorder()
        ok, text = keys.execute(("key", "enter"), platform="linux", run=run)
        self.assertTrue(ok)
        self.assertEqual(run.calls, [["xdotool", "key", "--clearmodifiers", "Return"]])
        self.assertEqual(text, "enter")

    def test_combo(self):
        run = Recorder()
        ok, text = keys.execute(("combo", "ctrl", "c"), platform="linux", run=run)
        self.assertTrue(ok)
        self.assertEqual(run.calls, [["xdotool", "key", "--clearmodifiers", "ctrl+c"]])
        self.assertEqual(text, "ctrl+c")

    def test_alt_tab(self):
        run = Recorder()
        keys.execute(("combo", "alt", "tab"), platform="linux", run=run)
        self.assertEqual(run.calls[0][-1], "alt+Tab")

    def test_screenshot_tries_in_order(self):
        run = Recorder(ok=False)
        ok, _ = keys.execute(("action", "screenshot"), platform="linux", run=run)
        self.assertFalse(ok)
        self.assertGreaterEqual(len(run.calls), 2)
        self.assertEqual(run.calls[0][0], "gnome-screenshot")

    def test_sleep(self):
        run = Recorder()
        ok, _ = keys.execute(("action", "sleep"), platform="linux", run=run)
        self.assertTrue(ok)
        self.assertEqual(run.calls, [["systemctl", "suspend"]])

    def test_stt_toggle_callback(self):
        calls = []

        def toggle():
            calls.append(1)
            return "kayıt başladı"

        ok, text = keys.execute(("action", "stt_toggle"), platform="linux",
                                run=Recorder(), stt_toggle=toggle)
        self.assertTrue(ok)
        self.assertEqual(calls, [1])
        self.assertEqual(text, "kayıt başladı")

    def test_stt_missing(self):
        ok, text = keys.execute(("action", "stt_toggle"), platform="linux",
                                run=Recorder())
        self.assertFalse(ok)
        self.assertTrue(text)


class EdgeCases(unittest.TestCase):
    def test_unknown_work(self):
        self.assertEqual(keys.execute(None, platform="linux", run=Recorder()),
                         (False, ""))
        self.assertEqual(keys.execute(("nope", "x"), platform="linux", run=Recorder()),
                         (False, ""))

    def test_unknown_action(self):
        ok, _ = keys.execute(("action", "olmayan-is"), platform="linux", run=Recorder())
        self.assertFalse(ok)

    def test_windows_keys_do_not_crash_elsewhere(self):
        # Linux'ta pywin32 yok: sessizce False dönmeli, hata fırlatmamalı.
        ok, _ = keys.execute(("key", "enter"), platform="win32", run=Recorder())
        self.assertFalse(ok)

    def test_describe(self):
        self.assertEqual(keys.describe(("key", "enter")), "enter")
        self.assertEqual(keys.describe(("combo", "ctrl", "c")), "ctrl c")
        self.assertEqual(keys.describe(("action", "lock")), "lock")


class EveryWheelOptionWorks(unittest.TestCase):
    def test_all_options_are_executable(self):
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        import wheel
        for name, data in wheel.WHEELS.items():
            for option in data["options"]:
                with self.subTest(wheel=name, option=option[0]):
                    run = Recorder()
                    ok, _ = keys.execute(option[2], platform="linux", run=run,
                                         stt_toggle=lambda: "ok")
                    self.assertTrue(ok)
                    self.assertTrue(run.calls or option[2][1] == "stt_toggle")


if __name__ == "__main__":
    unittest.main()
