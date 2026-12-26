"""Tek seferlik: STT yazisini hedef pencereye yaz, uyarilari sustur, full modu ac."""

from pathlib import Path

p = Path("virtual_mouse.py")
s = p.read_text(encoding="utf-8")

R = []

R.append((
    "from collections import deque\n\nimport cv2",
    "from collections import deque\n\n"
    "# Konsolda gereksiz uyarilari sustur (mediapipe / huggingface).\n"
    "os.environ.setdefault(\"GLOG_minloglevel\", \"2\")\n"
    "os.environ.setdefault(\"TF_CPP_MIN_LOG_LEVEL\", \"2\")\n"
    "os.environ.setdefault(\"HF_HUB_DISABLE_SYMLINKS_WARNING\", \"1\")\n"
    "os.environ.setdefault(\"HF_HUB_DISABLE_TELEMETRY\", \"1\")\n"
    "os.environ.setdefault(\"HF_HUB_DISABLE_PROGRESS_BARS\", \"1\")\n\n"
    "import cv2",
))

R.append((
    "    def __call__(self, frame_bgr):\n"
    "        ts = max(int((time.time() - self.t0) * 1000), self.last_ts + 1)\n"
    "        self.last_ts = ts\n"
    "        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)\n"
    "        res = self.landmarker.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)\n"
    "        return list(zip(res.hand_landmarks, res.hand_world_landmarks))",
    "    def __call__(self, frame_bgr):\n"
    "        ts = max(int((time.time() - self.t0) * 1000), self.last_ts + 1)\n"
    "        self.last_ts = ts\n"
    "        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)\n"
    "        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)\n"
    "        if not getattr(self, \"_warm\", False):\n"
    "            # ilk cagrida mediapipe'in C++ uyarisi (NORM_RECT) konsola dusmesin\n"
    "            self._warm = True\n"
    "            try:\n"
    "                saved = os.dup(2)\n"
    "                sink = os.open(os.devnull, os.O_WRONLY)\n"
    "            except Exception:\n"
    "                saved = sink = None\n"
    "            if sink is not None:\n"
    "                try:\n"
    "                    os.dup2(sink, 2)\n"
    "                    res = self.landmarker.detect_for_video(img, ts)\n"
    "                finally:\n"
    "                    os.dup2(saved, 2)\n"
    "                    os.close(saved)\n"
    "                    os.close(sink)\n"
    "            else:\n"
    "                res = self.landmarker.detect_for_video(img, ts)\n"
    "        else:\n"
    "            res = self.landmarker.detect_for_video(img, ts)\n"
    "        return list(zip(res.hand_landmarks, res.hand_world_landmarks))",
))

R.append((
    "    cv2.namedWindow(PREVIEW_TITLE, cv2.WINDOW_NORMAL)\n"
    "    cv2.resizeWindow(PREVIEW_TITLE, 400, 300)\n"
    "    cv2.setWindowProperty(PREVIEW_TITLE, cv2.WND_PROP_TOPMOST, 1)\n"
    "    own_hwnd = None\n",
    "    cv2.namedWindow(PREVIEW_TITLE, cv2.WINDOW_NORMAL)\n"
    "    cv2.resizeWindow(PREVIEW_TITLE, 400, 300)\n"
    "    cv2.setWindowProperty(PREVIEW_TITLE, cv2.WND_PROP_TOPMOST, 1)\n"
    "    own_hwnd = None\n"
    "    console_hwnd = ctypes.windll.kernel32.GetConsoleWindow()\n\n"
    "    def type_stt(text):\n"
    "        \"\"\"Yazdirmadan once hedef pencereyi one getir: odak onizleme ya da konsoldaysa\n"
    "        imlecin altindaki pencereye gec, yazi oraya yazilsin.\"\"\"\n"
    "        try:\n"
    "            fg = win32gui.GetForegroundWindow()\n"
    "            if fg in (own_hwnd, console_hwnd) and cursor is not None:\n"
    "                target = window_at(*cursor, own_hwnd)\n"
    "                if target:\n"
    "                    win32gui.SetForegroundWindow(target)\n"
    "                    time.sleep(0.15)\n"
    "        except Exception:\n"
    "            pass\n"
    "        return typewriter.type_text(text)\n",
))

R.append((
    "    stt_ctrl = stt.STTController(full_mode=FULL_MODE, type_fn=typewriter.type_text,\n"
    "                                 status_fn=lambda m: stt_msg.__setitem__(0, m))\n"
    "    stt_prev, stt_last = False, -9.0",
    "    stt_ctrl = stt.STTController(full_mode=FULL_MODE, type_fn=type_stt,\n"
    "                                 status_fn=lambda m: stt_msg.__setitem__(0, m))\n"
    "    if FULL_MODE:\n"
    "        stt_ctrl.start_full()\n"
    "    stt_prev, stt_last = False, -9.0",
))

for old, new in R:
    if old not in s:
        raise SystemExit("expected text not found:\n" + old)
for old, new in R:
    s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("patched")
