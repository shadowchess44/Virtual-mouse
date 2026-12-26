"""Konusmadan gelen yaziyi imlecin oldugu yere yazar.

Windows'ta SendInput ile tek tek karakter (unicode) gonderir; boylece Turkce
harfler de calisir. SendInput hicbir sey yazamazsa panoya kopyalayip Ctrl+V
ile yapistirir. Linux'ta xdotool type kullanir.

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
        vk_return, vk_tab = 0x0D, 0x09
        # her karakter icin: (sanal tus kodu, tarama kodu)
        keys = []
        for ch in text:
            if ch == "\r":
                continue
            if ch == "\n":
                keys.append((vk_return, 0))
            elif ch == "\t":
                keys.append((vk_tab, 0))
            else:
                keys.append((0, ord(ch)))
        if not keys:
            return False
        send = ctypes.windll.user32.SendInput
        for vk, scan in keys:
            unicode_flag = keyeventf_unicode if vk == 0 else 0
            for flags in (unicode_flag, unicode_flag | keyeventf_keyup):
                inp = INPUT(type=1, u=_INPUTUNION(ki=KEYBDINPUT(vk, scan, flags, 0, 0)))
                sent = send(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
                if sent != 1:
                    return False
        return True
    except Exception:
        return False


def _windows_paste(text):
    """Yedek yol: yaziyi panoya koyup Ctrl+V ile yapistirir."""
    try:
        import ctypes
        from ctypes import wintypes
    except Exception:
        return False
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        kernel32.GlobalAlloc.restype = ctypes.c_void_p
        kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
        kernel32.GlobalLock.restype = ctypes.c_void_p
        kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
        kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
        user32.SetClipboardData.restype = ctypes.c_void_p
        user32.SetClipboardData.argtypes = [wintypes.UINT, ctypes.c_void_p]
        user32.OpenClipboard(0)
        try:
            user32.EmptyClipboard()
            data = (text + "\0").encode("utf-16-le")
            handle = kernel32.GlobalAlloc(0x0002, len(data))
            if not handle:
                return False
            ptr = kernel32.GlobalLock(handle)
            if not ptr:
                return False
            ctypes.memmove(ptr, data, len(data))
            kernel32.GlobalUnlock(handle)
            if not user32.SetClipboardData(13, handle):
                return False
        finally:
            user32.CloseClipboard()
        vk_control, vk_v = 0x11, 0x56
        for vk, flags in ((vk_control, 0), (vk_v, 0), (vk_v, 0x0002), (vk_control, 0x0002)):
            user32.keybd_event(vk, 0, flags, 0)
        return True
    except Exception:
        return False


def type_text(text, platform=None, run=None):
    """Yaziyi yaz. Basladiysa True doner."""
    if not text:
        return False
    platform = platform or _platform()
    if platform == "win32":
        if _windows_type(text):
            return True
        return _windows_paste(text)
    run = run or _run
    return _linux_type(text, run)
