"""Windows control layer for Virtual Mouse.

Wraps pywin32 so virtual_mouse.py can talk to one `control` module on every
platform. On Windows this module keeps the original behaviour; on Linux
control_linux.py provides the same small surface.
"""

from __future__ import annotations

import win32api
import win32con
import win32gui

# Re-export the raw modules under short names for callers that need constants.
api = win32api
con = win32con
gui = win32gui

for _m in (win32api, win32con, win32gui):
    for _n in dir(_m):
        if not _n.startswith("__"):
            globals().setdefault(_n, getattr(_m, _n))


def screen_size():
    m = win32api.GetSystemMetrics
    w, h = m(78), m(79)  # virtual screen
    if w <= 0 or h <= 0:
        return m(0), m(1)
    return w, h


def cursor_pos():
    return win32api.GetCursorPos()


def move_to(x, y):
    win32api.SetCursorPos((int(x), int(y)))


def mouse_event(flags, x=0, y=0, data=0):
    win32api.mouse_event(flags, x, y, data, 0)


def click(button="left", double=False):
    down, up = (win32con.MOUSEEVENTF_RIGHTDOWN, win32con.MOUSEEVENTF_RIGHTUP) if button == "right" \
        else (win32con.MOUSEEVENTF_LEFTDOWN, win32con.MOUSEEVENTF_LEFTUP)
    for n in range(2 if double else 1):
        if n:
            import time
            time.sleep(0.05)
        win32api.mouse_event(down, 0, 0, 0, 0)
        win32api.mouse_event(up, 0, 0, 0, 0)


def mouse_down():
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)


def mouse_up():
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)


def scroll(amount):
    win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, 0, 0, int(amount), 0)


def window_at(x, y, own_hwnd=None):
    hwnd = win32gui.WindowFromPoint((x, y))
    if not hwnd:
        return None
    hwnd = win32gui.GetAncestor(hwnd, win32con.GA_ROOT)
    if not hwnd or hwnd == own_hwnd:
        return None
    return hwnd


def ignored_class(hwnd):
    try:
        return win32gui.GetClassName(hwnd)
    except Exception:
        return ""


def restore_if_maximized(hwnd):
    try:
        if win32gui.GetWindowPlacement(hwnd)[1] == win32con.SW_SHOWMAXIMIZED:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
    except Exception:
        pass


def work_area(hwnd=None, point=None):
    try:
        mon = win32api.MonitorFromWindow(hwnd, win32con.MONITOR_DEFAULTTONEAREST) if hwnd else \
            win32api.MonitorFromPoint(point or (0, 0), win32con.MONITOR_DEFAULTTONEAREST)
        return win32api.GetMonitorInfo(mon)["Work"]
    except Exception:
        return None


def toggle_maximize(hwnd):
    try:
        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
    except Exception:
        pass


def title_of(hwnd):
    try:
        return win32gui.GetWindowText(hwnd)[:40] or "(untitled)"
    except Exception:
        return "?"


# Constants used by virtual_mouse.py
MOUSEEVENTF_MOVE = win32con.MOUSEEVENTF_MOVE
MOUSEEVENTF_ABSOLUTE = win32con.MOUSEEVENTF_ABSOLUTE
MOUSEEVENTF_LEFTDOWN = win32con.MOUSEEVENTF_LEFTDOWN
MOUSEEVENTF_LEFTUP = win32con.MOUSEEVENTF_LEFTUP
MOUSEEVENTF_RIGHTDOWN = win32con.MOUSEEVENTF_RIGHTDOWN
MOUSEEVENTF_RIGHTUP = win32con.MOUSEEVENTF_RIGHTUP
MOUSEEVENTF_WHEEL = win32con.MOUSEEVENTF_WHEEL
SW_SHOWMAXIMIZED = win32con.SW_SHOWMAXIMIZED
SW_RESTORE = win32con.SW_RESTORE
SW_MINIMIZE = win32con.SW_MINIMIZE
SW_MAXIMIZE = win32con.SW_MAXIMIZE
GA_ROOT = win32con.GA_ROOT
MONITOR_DEFAULTTONEAREST = win32con.MONITOR_DEFAULTTONEAREST
SWP_NOZORDER = win32con.SWP_NOZORDER
SWP_NOACTIVATE = win32con.SWP_NOACTIVATE
WM_SETICON = win32con.WM_SETICON
WM_CLOSE = win32con.WM_CLOSE
MB_OK = win32con.MB_OK
MB_YESNO = win32con.MB_YESNO
MB_ICONERROR = win32con.MB_ICONERROR
MB_ICONINFORMATION = win32con.MB_ICONINFORMATION
MB_ICONQUESTION = win32con.MB_ICONQUESTION
MB_SETFOREGROUND = win32con.MB_SETFOREGROUND
IDYES = win32con.IDYES
IMAGE_ICON = win32con.IMAGE_ICON
LR_LOADFROMFILE = win32con.LR_LOADFROMFILE
ICON_SMALL = win32con.ICON_SMALL
ICON_BIG = win32con.ICON_BIG
PROCESS_TERMINATE = win32con.PROCESS_TERMINATE
SYNCHRONIZE = win32con.SYNCHRONIZE
PROCESS_QUERY_INFORMATION = win32con.PROCESS_QUERY_INFORMATION
PROCESS_VM_READ = win32con.PROCESS_VM_READ
KEYEVENTF_EXTENDEDKEY = win32con.KEYEVENTF_EXTENDEDKEY
KEYEVENTF_KEYUP = win32con.KEYEVENTF_KEYUP
VK_LBUTTON = win32con.VK_LBUTTON
ERROR_ALREADY_EXISTS = 183  # winerror.ERROR_ALREADY_EXISTS
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF
VK_MEDIA_NEXT = 0xB0
VK_MEDIA_PREV = 0xB1
VK_MEDIA_PLAY_PAUSE = 0xB3
XBUTTON1 = 1
XBUTTON2 = 2
MOUSEEVENTF_XDOWN = 0x0080
MOUSEEVENTF_XUP = 0x0100

for _m in (win32api, win32con, win32gui):
    for _n in dir(_m):
        if not _n.startswith("__"):
            globals().setdefault(_n, getattr(_m, _n))


def type_text(text):
    """Type a string using SendInput with unicode (supports all chars incl. Turkish)."""
    import ctypes

    INPUT_KEYBOARD = 1
    KEYEVENTF_UNICODE = 0x0004
    KEYEVENTF_KEYUP = 0x0002

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort),
                    ("dwFlags", ctypes.c_ulong), ("time", ctypes.c_ulong),
                    ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", ctypes.c_ulong), ("ki", KEYBDINPUT)]

    for ch in str(text):
        # key down
        inp = INPUT(type=INPUT_KEYBOARD,
                    ki=KEYBDINPUT(wVk=0, wScan=ord(ch), dwFlags=KEYEVENTF_UNICODE,
                                 time=0, dwExtraInfo=None))
        ctypes.windll.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))
        # key up
        inp.ki.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP
        ctypes.windll.user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))
