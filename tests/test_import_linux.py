"""Light import test for virtual_mouse on Linux (no OpenCV/MediaPipe/X server)."""

import os
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Fake Xlib so control_linux can be imported without python-xlib.
fake_x = types.ModuleType("Xlib")
fake_x.X = types.SimpleNamespace(MotionNotify=6, ButtonPress=4, ButtonRelease=5)
fake_display = types.ModuleType("Xlib.display")
fake_display.Display = lambda *a, **k: None
fake_x.display = fake_display
fake_xatom = types.ModuleType("Xlib.Xatom")
fake_x.Xatom = fake_xatom
fake_xutil = types.ModuleType("Xlib.Xutil")
fake_x.Xutil = fake_xutil
fake_ext = types.ModuleType("Xlib.ext")
fake_xtest = types.ModuleType("Xlib.ext.xtest")
fake_ext.xtest = fake_xtest
fake_x.ext = fake_ext
sys.modules["Xlib"] = fake_x
sys.modules["Xlib.display"] = fake_display
sys.modules["Xlib.Xatom"] = fake_xatom
sys.modules["Xlib.Xutil"] = fake_xutil
sys.modules["Xlib.ext"] = fake_ext
sys.modules["Xlib.ext.xtest"] = fake_xtest

# Stub heavy dependencies.
for name in ("cv2", "numpy", "mediapipe"):
    sys.modules.setdefault(name, types.ModuleType(name))
# numpy needs array? virtual_mouse uses np.zeros only at runtime; import ok.
import numpy as np
np.zeros = lambda *a, **k: None

mp_mod = sys.modules["mediapipe"]
mp_tasks = types.ModuleType("mediapipe.tasks")
mp_python = types.ModuleType("mediapipe.tasks.python")
mp_base = types.ModuleType("mediapipe.tasks.python.BaseOptions")
mp_vision = types.ModuleType("mediapipe.tasks.python.vision")
mp_python.BaseOptions = mp_base
mp_python.vision = mp_vision
mp_mod.tasks = mp_tasks
mp_tasks.python = mp_python
sys.modules["mediapipe.tasks"] = mp_tasks
sys.modules["mediapipe.tasks.python"] = mp_python
sys.modules["mediapipe.tasks.python.BaseOptions"] = mp_base
sys.modules["mediapipe.tasks.python.vision"] = mp_vision

import control_linux  # noqa: E402
import virtual_mouse as vm  # noqa: E402

assert vm.IS_WINDOWS is False
assert hasattr(vm, "control")
print("import ok")


import unittest


class TestImportLinux(unittest.TestCase):
    def test_import(self):
        self.assertFalse(__import__("virtual_mouse").IS_WINDOWS)
