"""Çark ekran katmanı testleri. Kamera, pencere ve tuş basma yok.

Çalıştır:  python -m unittest tests.test_wheel_ui
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import wheel as w
import wheel_ui as ui


def hand(points=None):
    """21 noktalı sahte el (MediaPipe gibi yukarı bakıyor)."""
    lm = [(0.5, 0.7, 0.0)] * 21
    lm = list(lm)
    lm[w.WRIST] = (0.5, 0.75, 0.0)
    lm[w.MIDDLE_MCP] = (0.5, 0.55, 0.0)
    lm[w.THUMB_TIP] = (0.40, 0.50, 0.0)
    lm[w.INDEX_TIP] = (0.44, 0.36, 0.0)
    lm[w.MIDDLE_TIP] = (0.50, 0.32, 0.0)
    lm[w.RING_TIP] = (0.56, 0.34, 0.0)
    lm[w.PINKY_TIP] = (0.61, 0.38, 0.0)
    for i, p in (points or {}).items():
        lm[i] = p
    return lm


class Landmark:
    """MediaPipe noktası gibi davranan nesne (x, y, z öznitelikleri)."""

    def __init__(self, x, y, z=0.0):
        self.x, self.y, self.z = x, y, z


class MediaPipePoints(unittest.TestCase):
    def test_mediapipe_landmark_objects_work(self):
        lm = [Landmark(0.5, 0.7) for _ in range(21)]
        lm[w.WRIST] = Landmark(0.5, 0.75)
        lm[w.MIDDLE_MCP] = Landmark(0.5, 0.55)
        lm[w.THUMB_TIP] = Landmark(0.50, 0.325)
        lm[w.MIDDLE_TIP] = Landmark(0.50, 0.32)
        self.assertEqual(w.ring_wheel(lm), "keys")
        self.assertEqual(ui.point(lm, w.MIDDLE_MCP), (0.5, 0.55))


class AsciiLabels(unittest.TestCase):
    def test_turkish_letters_become_ascii(self):
        self.assertEqual(ui.ascii_tr("yukarı ok"), "yukari ok")
        self.assertEqual(ui.ascii_tr("MASAÜSTÜ"), "MASAUSTU")
        self.assertEqual(ui.ascii_tr("tümünü seç"), "tumunu sec")
        self.assertEqual(ui.ascii_tr("çğıöşü"), "cgiosu")

    def test_every_wheel_label_is_ascii(self):
        for data in w.WHEELS.values():
            ui.ascii_tr(data["name"])
            for option in data["options"]:
                label = ui.ascii_tr(option[1])
                self.assertTrue(label.isascii(), label)
                self.assertTrue(label, "boş etiket olmaz")


class StepTests(unittest.TestCase):
    def test_no_hand_opens_nothing(self):
        win = ui.WheelUi()
        self.assertIsNone(win.step(None))
        self.assertFalse(win.open)

    def test_open_hand_opens_nothing(self):
        win = ui.WheelUi()
        self.assertIsNone(win.step(hand()))
        self.assertFalse(win.open)

    def test_ring_opens_wheel_and_follows_angle(self):
        win = ui.WheelUi()
        lm = hand({w.THUMB_TIP: (0.50, 0.325, 0.0)})
        self.assertIsNone(win.step(lm))
        self.assertTrue(win.open)
        self.assertEqual(win.state.wheel, "keys")
        self.assertEqual(win.state.selected[0], "shift")
        self.assertEqual(win.label(), "TUŞLAR: shift")

    def test_pinch_picks_and_closes(self):
        win = ui.WheelUi()
        win.step(hand({w.THUMB_TIP: (0.50, 0.325, 0.0)}))      # çark açık
        pinch = hand({w.THUMB_TIP: (0.44, 0.365, 0.0)})       # başparmak + işaret
        self.assertTrue(w.pinching(pinch))
        work = win.step(pinch)
        self.assertEqual(work, ("hold", "shift"))
        self.assertFalse(win.open)

    def test_hand_lost_closes_after_grace(self):
        win = ui.WheelUi(release_frames=2)
        win.step(hand({w.THUMB_TIP: (0.50, 0.325, 0.0)}))
        win.step(None)
        self.assertTrue(win.open)
        win.step(None)
        win.step(None)
        self.assertFalse(win.open)

    def test_label_empty_when_closed(self):
        self.assertEqual(ui.WheelUi().label(), "")


class RunWork(unittest.TestCase):
    def test_work_runs_through_keys_layer(self):
        calls = []

        def run(cmd):
            calls.append(cmd)
            return True

        import keys
        ok, text = keys.execute(("key", "enter"), platform="linux", run=run)
        self.assertTrue(ok)
        self.assertEqual(calls, [["xdotool", "key", "--clearmodifiers", "Return"]])

    def test_missing_command_reports(self):
        win = ui.WheelUi()
        text = win.run_work(("action", "screenshot"), stt_toggle=None)
        self.assertIn("olmadı", text)


class DrawWithoutCv2(unittest.TestCase):
    def test_draw_is_safe_without_opencv(self):
        win = ui.WheelUi()
        if ui.cv2 is not None:
            self.skipTest("OpenCV kurulu, çizim yolu denenemez")
        win.state.open_wheel("keys")
        self.assertFalse(win.draw(None, hand(), 640, 480))


if __name__ == "__main__":
    unittest.main()
