"""Linux (X11) control layer tests. Run: python -m unittest tests.test_linux

No real X server or python-xlib is required: a fake display and a fake XTEST
module are injected, so these tests run anywhere.
"""

import os
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import control_linux as cl


class FakeRoot:
    def __init__(self, x=100, y=200):
        self._x = x
        self._y = y

    def query_pointer(self):
        return types.SimpleNamespace(root_x=self._x, root_y=self._y)


class FakeScreen:
    def __init__(self, w=1920, h=1080, x=100, y=200):
        self.width_in_pixels = w
        self.height_in_pixels = h
        self.root = FakeRoot(x, y)


class FakeDisplay:
    def __init__(self, w=1920, h=1080, x=100, y=200):
        self._screen = FakeScreen(w, h, x, y)
        self.sync_calls = 0
        self.closed = False

    def screen(self):
        return self._screen

    def sync(self):
        self.sync_calls += 1

    def close(self):
        self.closed = True


class FakeX:
    MotionNotify = 6
    ButtonPress = 4
    ButtonRelease = 5


class FakeXTest:
    def __init__(self):
        self.calls = []

    def fake_input(self, display, event_type, detail=0, **kwargs):
        self.calls.append((event_type, int(detail), dict(kwargs)))


class TestWaylandDetection(unittest.TestCase):
    def test_pure_wayland_is_detected(self):
        with mock.patch.dict(os.environ, {"WAYLAND_DISPLAY": "wayland-0"}, clear=False):
            os.environ.pop("DISPLAY", None)
            self.assertTrue(cl.is_wayland())

    def test_x11_session_is_not_wayland(self):
        with mock.patch.dict(os.environ, {"DISPLAY": ":0"}, clear=False):
            os.environ.pop("WAYLAND_DISPLAY", None)
            self.assertFalse(cl.is_wayland())

    def test_wayland_raises_honest_error(self):
        with mock.patch.dict(os.environ, {"WAYLAND_DISPLAY": "wayland-0"}, clear=False):
            os.environ.pop("DISPLAY", None)
            with self.assertRaises(cl.X11Unavailable) as ctx:
                cl.get_display()
            self.assertIn("Wayland", str(ctx.exception))
            self.assertIn("X11", str(ctx.exception))


class TestController(unittest.TestCase):
    def setUp(self):
        self.display = FakeDisplay()
        self.xtest = FakeXTest()
        self.X = FakeX
        self.ctrl = cl.X11Mouse(display=self.display, xtest=self.xtest, X=self.X)

    def test_screen_size(self):
        self.assertEqual(self.ctrl.screen_size(), (1920, 1080))

    def test_position(self):
        self.assertEqual(self.ctrl.position(), (100, 200))

    def test_move_calls_xtest_motion_and_syncs(self):
        self.ctrl.move(50, 60)
        self.assertEqual(self.xtest.calls, [(self.X.MotionNotify, 0, {"x": 50, "y": 60})])
        self.assertEqual(self.display.sync_calls, 1)

    def test_move_relative_uses_current_position(self):
        self.ctrl.move_relative(10, -5)
        # first a MotionNotify at the original position? No: move_relative computes new pos then moves
        self.assertEqual(self.xtest.calls[-1], (self.X.MotionNotify, 0, {"x": 110, "y": 195}))

    def test_click_presses_and_releases(self):
        self.ctrl.click(1)
        self.assertEqual(self.xtest.calls, [
            (self.X.ButtonPress, 1, {}),
            (self.X.ButtonRelease, 1, {}),
        ])

    def test_double_click_clicks_twice(self):
        with mock.patch.object(cl.time, "sleep", lambda s: None):
            self.ctrl.double_click(1)
        presses = [c for c in self.xtest.calls if c[0] == self.X.ButtonPress]
        self.assertEqual(len(presses), 2)

    def test_right_click_uses_button_3(self):
        self.ctrl.right_click()
        self.assertEqual(self.xtest.calls[0][1], 3)

    def test_button_down_up(self):
        self.ctrl.button_down(2)
        self.ctrl.button_up(2)
        self.assertEqual(self.xtest.calls, [
            (self.X.ButtonPress, 2, {}),
            (self.X.ButtonRelease, 2, {}),
        ])

    def test_drag_presses_moves_releases(self):
        self.ctrl.drag(1, 2, 3, 4, button=1)
        types_seq = [c[0] for c in self.xtest.calls]
        self.assertEqual(types_seq, [
            self.X.MotionNotify,   # move to start
            self.X.ButtonPress,    # press
            self.X.MotionNotify,   # move to end
            self.X.ButtonRelease,  # release
        ])

    def test_scroll_up_uses_button_4(self):
        self.ctrl.scroll(2)
        presses = [c for c in self.xtest.calls if c[0] == self.X.ButtonPress]
        self.assertEqual([c[1] for c in presses], [4, 4])

    def test_scroll_down_uses_button_5(self):
        self.ctrl.scroll(-1)
        presses = [c for c in self.xtest.calls if c[0] == self.X.ButtonPress]
        self.assertEqual([c[1] for c in presses], [5])

    def test_scroll_zero_does_nothing(self):
        self.ctrl.scroll(0)
        self.assertEqual(self.xtest.calls, [])

    def test_horizontal_scroll(self):
        self.ctrl.scroll_horizontal(1)
        presses = [c for c in self.xtest.calls if c[0] == self.X.ButtonPress]
        self.assertEqual([c[1] for c in presses], [7])

    def test_missing_xtest_raises(self):
        with self.assertRaises(cl.X11Unavailable):
            cl.X11Mouse(display=FakeDisplay(), xtest=None, X=self.X)

    def test_set_default_controller_injection(self):
        injected = cl.X11Mouse(display=self.display, xtest=self.xtest, X=self.X)
        cl.set_default_controller(injected)
        self.assertIs(cl._default["ctrl"], injected)
        # restore
        cl.set_default_controller(None)


if __name__ == "__main__":
    unittest.main()
