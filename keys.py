"""Tuş basma ve sistem işleri: çark seçeneklerinin arkasındaki katman.

Çark bir seçenek seçtiğinde işi bu modül yapar. Windows'ta pywin32,
Linux'ta xdotool kullanılır. Hiçbiri yoksa iş sessizce atlanır ve
durum satırına yazılır.

Test için `platform` ve `run` parametreleri dışarıdan verilebilir.
"""

import subprocess
import sys

__all__ = ["execute", "describe", "ACTIONS"]

# Windows sanal tuş kodları (yalnızca gerekenler).
VK = {
    "enter": 0x0D, "tab": 0x09, "esc": 0x1B, "space": 0x20, "backspace": 0x08,
    "shift": 0x10, "ctrl": 0x11, "alt": 0x12, "win": 0x5B,
    "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27,
    "f4": 0x73, "f5": 0x74,
    "c": 0x43, "x": 0x58, "v": 0x56, "z": 0x5A, "y": 0x59, "a": 0x41,
    "f": 0x46, "t": 0x54, "w": 0x57, "l": 0x4C, "d": 0x44, "s": 0x53,
}

# Linux (X11) tuş adları, xdotool biçimi.
LINUX_KEY = {
    "enter": "Return", "tab": "Tab", "esc": "Escape", "space": "space",
    "backspace": "BackSpace", "shift": "shift", "ctrl": "ctrl", "alt": "alt",
    "win": "super", "up": "Up", "down": "Down", "left": "Left", "right": "Right",
    "f4": "F4", "f5": "F5",
}

# Sistem işleri: platforma göre komut listesi (ilk çalışan kullanılır).
ACTIONS = {
    "win32": {
        "screenshot": [("combo", "win", "shift", "s")],
        "lock": [["rundll32.exe", "user32.dll,LockWorkStation"]],
        "notepad": [["notepad.exe"]],
        "calculator": [["calc.exe"]],
        "files": [["explorer.exe"]],
        "sleep": [["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"]],
    },
    "linux": {
        "screenshot": [["gnome-screenshot", "-a"], ["spectacle", "-r"],
                       ["xfce4-screenshooter", "-r"], ["scrot", "-s"]],
        "lock": [["loginctl", "lock-session"], ["xdg-screensaver", "lock"]],
        "notepad": [["gedit"], ["kate"], ["mousepad"], ["xed"]],
        "calculator": [["gnome-calculator"], ["kcalc"], ["galculator"]],
        "files": [["nautilus"], ["dolphin"], ["thunar"], ["xdg-open", "~"]],
        "sleep": [["systemctl", "suspend"]],
    },
}


def _platform():
    return "win32" if sys.platform.startswith("win") else "linux"


def _run(cmd):
    """Komutu başlat, bekleme. Başladıysa True."""
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
        return True
    except Exception:
        return False


def _key_down(name):
    import win32api
    import win32con
    win32api.keybd_event(VK[name], 0, 0, 0)


def _key_up(name):
    import win32api
    import win32con
    win32api.keybd_event(VK[name], 0, win32con.KEYEVENTF_KEYUP, 0)


def _windows_keys(names, run):
    if not names:
        return False
    try:
        for name in names:
            _key_down(name)
        for name in reversed(names):
            _key_up(name)
        return True
    except Exception:
        return False


def _linux_keys(names, run):
    combo = "+".join(LINUX_KEY.get(n, n) for n in names)
    return run(["xdotool", "key", "--clearmodifiers", combo])


def _on_linux_system_action(name, run):
    for cmd in ACTIONS["linux"].get(name, []):
        if isinstance(cmd, tuple) and cmd[0] == "combo":
            if _linux_keys(cmd[1:], run):
                return True
            continue
        if run(cmd):
            return True
    return False


def _on_windows_system_action(name, run):
    for cmd in ACTIONS["win32"].get(name, []):
        if isinstance(cmd, tuple) and cmd[0] == "combo":
            if _windows_keys(cmd[1:], run):
                return True
            continue
        if run(cmd):
            return True
    return False


def execute(work, platform=None, run=None, stt_toggle=None):
    """Çark işini çalıştır. work: ("key", "enter") / ("combo", "ctrl", "c") /
    ("hold", "shift") / ("action", "screenshot").

    Başarılıysa True döner. Durum satırı için kısa bir metin de dönebilir:
    (ok, metin) biçiminde.
    """
    platform = platform or _platform()
    run = run or _run
    if not work:
        return False, ""
    kind = work[0]
    if kind == "key":
        name = work[1]
        ok = (_windows_keys([name], run) if platform == "win32"
              else _linux_keys([name], run))
        return ok, name
    if kind == "combo":
        names = work[1:]
        ok = (_windows_keys(names, run) if platform == "win32"
              else _linux_keys(names, run))
        return ok, "+".join(names)
    if kind == "hold":
        name = work[1]
        if platform == "win32":
            return _windows_keys([name], run), name
        return _linux_keys([name], run), name
    if kind == "action":
        name = work[1]
        if name == "stt_toggle":
            if stt_toggle is None:
                return False, "STT yok"
            try:
                return True, stt_toggle()
            except Exception as exc:
                return False, f"STT hatası: {exc}"
        ok = (_on_windows_system_action(name, run) if platform == "win32"
              else _on_linux_system_action(name, run))
        return ok, name
    return False, ""


def describe(work):
    """İşin kısa adı (durum satırı için)."""
    if not work:
        return ""
    if work[0] == "action":
        return work[1]
    return " ".join(str(p) for p in work[1:])
