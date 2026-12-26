"""Konusmadan gelen yaziyi imlecin oldugu yere yazar.

Windows'ta SendInput ile tek tek karakter (unicode) gonderir; boylece Turkce
harfler de calisir. Linux'ta xdotool type kullanir.

Test icin `platform` ve `run` parametreleri disaridan verilebilir.
"""

import subprocess
import sys

__all__ = ["type_text"]


def _platform():
    return "win32" if sys.platform.startswith("win") else "linux"


def _run(cmd):
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
        return True
    except Exception:
        return False


def _linux_type(text, run):
    return run(["xdotool", "type", "--clearmodifiers", "--delay", "12", text])


def _windows_type(text):
    """Unicode karakterleri tek tek tusa basar (Turkce harfler dahil)."""
    try:
        import ctypes
        from ctypes import wintypes
    except Exception:
        return False
    try:
        ulong_ptr = ctypes.c_size_t

        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                        ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                        ("dwExtraInfo", ulong_ptr)]

        class _INPUTUNION(ctypes.Union):
            _fields_ = [("ki", KEYBDINPUT)]

        class INPUT(ctypes.Structure):
            _fields_ = [("type", wintypes.DWORD), ("u", _INPUTUNION)]

        keyeventf_unicode = 0x0004
        keyeventf_keyup = 0x0002
        data = text.encode("utf-16-le")
        for i in range(0, len(data), 2):
            code = int.from_bytes(data[i:i + 2], "little")
            for flags in (keyeventf_unicode, keyeventf_unicode | keyeventf_keyup):
                inp = INPUT(type=1, u=_INPUTUNION(ki=KEYBDINPUT(0, code, flags, 0, 0)))
                ctypes.windll.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
        return True
    except Exception:
        return False


def type_text(text, platform=None, run=None):
    """Yaziyi yaz. Basladiysa True doner."""
    if not text:
        return False
    platform = platform or _platform()
    if platform == "win32":
        return _windows_type(text)
    run = run or _run
    return _linux_type(text, run)
