"""Speech-to-text (STT) tests. Run: python -m unittest tests.test_stt

No real microphone or whisper model is used: sounddevice and faster_whisper are
stubbed, so these tests run anywhere.
"""

import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
sys.modules.setdefault("faster_whisper", types.ModuleType("faster_whisper"))
sys.modules.setdefault("numpy", types.ModuleType("numpy"))

import stt


class FakeTypeFn:
    def __init__(self):
        self.calls = []

    def __call__(self, text):
        self.calls.append(text)


class TestToggle(unittest.TestCase):
    def test_toggle_starts_then_stops(self):
        ctrl = stt.STTController(type_fn=lambda t: None)
        import types as _t
        fake_sd = _t.ModuleType("sounddevice")
        class _Stream:
            def __init__(self, **kw): pass
            def start(self): pass
            def stop(self): pass
            def close(self): pass
        fake_sd.InputStream = lambda **kw: _Stream()
        with __import__("unittest.mock", fromlist=["patch"]).patch.dict("sys.modules", {"sounddevice": fake_sd}), \
             __import__("unittest.mock", fromlist=["patch"]).patch.object(stt, "recording_available", return_value=True), \
             __import__("unittest.mock", fromlist=["patch"]).patch.object(stt, "transcribe_available", return_value=True):
            r1 = ctrl.toggle()
            self.assertEqual(r1, "started")
            self.assertTrue(ctrl.recording)
            r2 = ctrl.toggle()
            self.assertEqual(r2, "stopped")
            self.assertFalse(ctrl.recording)


class TestFullMode(unittest.TestCase):
    def test_full_mode_flag_stored(self):
        ctrl = stt.STTController(full_mode=True)
        self.assertTrue(ctrl.full_mode)

    def test_normal_mode_default_false(self):
        ctrl = stt.STTController()
        self.assertFalse(ctrl.full_mode)


class TestTypeCall(unittest.TestCase):
    def test_type_fn_called_with_transcribed_text(self):
        tf = FakeTypeFn()
        ctrl = stt.STTController(type_fn=tf)
        ctrl._audio = ["x"]
        with __import__("unittest.mock", fromlist=["patch"]).patch.object(ctrl, "_transcribe", return_value="hello world"), \
             __import__("unittest.mock", fromlist=["patch"]).patch.object(stt, "transcribe_available", return_value=True), \
             __import__("unittest.mock", fromlist=["patch"]).patch("numpy.concatenate", return_value=type("A", (), {"flatten": lambda self: [0.0]})(), create=True):
            ctrl._transcribe_and_type()
        self.assertEqual(tf.calls, ["hello world"])


class TestAvailability(unittest.TestCase):
    def test_available_false_when_missing(self):
        with __import__("unittest.mock", fromlist=["patch"]).patch.object(stt, "recording_available", return_value=False):
            self.assertFalse(stt.available())


if __name__ == "__main__":
    unittest.main()
