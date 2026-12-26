"""Çark sistemi testleri. Kamera ve tuş basma yok, her yerde çalışır.

Çalıştır:  python -m unittest tests.test_wheel
"""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import wheel as w


def hand(points=None):
    """21 noktalı sahte el. y aşağı doğru büyür, MediaPipe gibi."""
    lm = [(0.5, 0.7, 0.0)] * 21
    lm = list(lm)
    lm[w.WRIST] = (0.5, 0.75, 0.0)
    lm[w.MIDDLE_MCP] = (0.5, 0.55, 0.0)          # el yukarı bakıyor
    lm[w.THUMB_TIP] = (0.40, 0.50, 0.0)
    lm[w.INDEX_TIP] = (0.44, 0.36, 0.0)
    lm[w.MIDDLE_TIP] = (0.50, 0.32, 0.0)
    lm[w.RING_TIP] = (0.56, 0.34, 0.0)
    lm[w.PINKY_TIP] = (0.61, 0.38, 0.0)
    for i, p in (points or {}).items():
        lm[i] = p
    return lm


class RingDetection(unittest.TestCase):
    def test_thumb_and_middle_opens_keys(self):
        lm = hand({w.THUMB_TIP: (0.50, 0.325, 0.0)})
        self.assertEqual(w.ring_wheel(lm), "keys")

    def test_thumb_and_ring_opens_text(self):
        lm = hand({w.THUMB_TIP: (0.56, 0.345, 0.0)})
        self.assertEqual(w.ring_wheel(lm), "text")

    def test_thumb_and_pinky_opens_desktop(self):
        lm = hand({w.THUMB_TIP: (0.61, 0.385, 0.0)})
        self.assertEqual(w.ring_wheel(lm), "desktop")

    def test_pinch_does_not_open_wheel(self):
        lm = hand({w.THUMB_TIP: (0.44, 0.365, 0.0)})
        self.assertTrue(w.pinching(lm))
        self.assertIsNone(w.ring_wheel(lm))

    def test_open_hand_opens_nothing(self):
        self.assertIsNone(w.ring_wheel(hand()))

    def test_missing_landmarks_safe(self):
        self.assertIsNone(w.ring_wheel(None))
        self.assertIsNone(w.ring_wheel([(0.5, 0.5, 0.0)] * 5))


class HandAngle(unittest.TestCase):
    def test_up_is_90(self):
        self.assertAlmostEqual(w.hand_angle(hand()), 90.0, places=1)

    def test_right_is_0(self):
        lm = hand({w.MIDDLE_MCP: (0.75, 0.75, 0.0)})
        self.assertAlmostEqual(w.hand_angle(lm), 0.0, places=1)

    def test_left_is_180(self):
        lm = hand({w.MIDDLE_MCP: (0.25, 0.75, 0.0)})
        self.assertAlmostEqual(w.hand_angle(lm), 180.0, places=1)


class WheelStateTests(unittest.TestCase):
    def test_every_wheel_has_ten_unique_options(self):
        self.assertEqual(set(w.WHEELS), set(w.RING_BY_FINGER.values()))
        for key, data in w.WHEELS.items():
            with self.subTest(wheel=key):
                options = data["options"]
                self.assertEqual(len(options), w.SLOTS)
                ids = [o[0] for o in options]
                labels = [o[1] for o in options]
                self.assertEqual(len(set(ids)), w.SLOTS)
                self.assertEqual(len(set(labels)), w.SLOTS)
                for option in options:
                    self.assertTrue(option[1], "Türkçe ad boş olamaz")
                    self.assertIn(option[2][0], ("key", "hold", "combo", "action"))

    def _settle(self, state, angle, times=25):
        for _ in range(times):
            state.update(angle)

    def test_open_update_pick(self):
        state = w.WheelState()
        self.assertFalse(state.open)
        self.assertTrue(state.open_wheel("keys"))
        self.assertTrue(state.open)
        state.update(90)                       # açılış yönü: ortadaki seçenek
        self.assertEqual(state.selected[0], "shift")

        self._settle(state, 90 + 120 / 9)      # sola çevir: bir önceki seçenek
        self.assertEqual(state.selected[0], "tab")

        action = state.pick()
        self.assertEqual(action, ("key", "tab"))
        self.assertFalse(state.open)

    def test_small_turn_reaches_edges(self):
        state = w.WheelState()
        state.open_wheel("text")
        state.update(90)
        self._settle(state, 90 + 60)           # açılıştan sola 60 derece: ilk seçenek
        self.assertEqual(state.selected[0], "copy")
        state.open_wheel("text")
        state.close()
        state.open_wheel("text")
        state.update(90)
        self._settle(state, 90 - 60)           # sağa 60 derece: son seçenek
        self.assertEqual(state.selected[0], "nexttab")
        # 360 derece dönmek gerekmez, 120 derecelik yay yeter
        self.assertLessEqual(w.SELECT_SPAN, 150)

    def test_pick_without_open(self):
        self.assertIsNone(w.WheelState().pick())

    def test_reopen_same_wheel_keeps_state(self):
        state = w.WheelState()
        state.open_wheel("keys")
        state.update(90 - 72)
        index = state.index
        self.assertFalse(state.open_wheel("keys"))
        self.assertEqual(state.index, index)

    def test_switch_wheel_resets(self):
        state = w.WheelState()
        state.open_wheel("keys")
        state.update(90)
        self.assertTrue(state.open_wheel("desktop"))
        self.assertEqual(state.index, w.SLOTS // 2)

    def test_unknown_wheel_ignored(self):
        state = w.WheelState()
        self.assertFalse(state.open_wheel("nope"))
        self.assertFalse(state.open)

    def test_slot_angles(self):
        state = w.WheelState()
        angles = state.slot_angles()
        self.assertEqual(len(angles), w.SLOTS)
        self.assertAlmostEqual(angles[0], 180.0)      # ilk seçenek solda
        self.assertAlmostEqual(angles[-1], 0.0)       # son seçenek sağda

    def test_update_from_hand(self):
        state = w.WheelState()
        state.open_wheel("keys")
        state.update_from_hand(hand())
        self.assertEqual(state.selected[0], "shift")
        state.update_from_hand(None)
        self.assertEqual(state.selected[0], "shift")


if __name__ == "__main__":
    unittest.main()
