"""Linux (X11) mouse control for Virtual Mouse.

Uses the XTEST extension through python-xlib. Only X11 sessions are supported:
on a pure Wayland session this module reports that control is unavailable and
asks for an X11 session instead of pretending to work.

Importing this module does not open a display. A display is opened lazily when a
controller is created, so unit tests can pass a fake display and a fake XTEST
module.
"""

import os
import time

__all__ = [
    "X11Unavailable",
    "is_wayland",
    "is_x11_available",
    "get_display",
    "X11Mouse",
    "move", "move_relative", "position", "click", "double_click",
    "right_click", "button_down", "button_up", "drag", "scroll",
    "scroll_horizontal", "screen_size",
]


class X11Unavailable(RuntimeError):
    """Raised when X11 / XTEST control cannot be used."""


def is_wayland():
    """True when running on a pure Wayland session (no X11 display)."""
    return bool(os.environ.get("WAYLAND_DISPLAY")) and not os.environ.get("DISPLAY")


def is_x11_available():
    """Best-effort check that an X display can be opened."""
    if is_wayland():
        return False
    try:
        from Xlib import display as _display
    except Exception:
        return False
    try:
        d = _display.Display()
        try:
            d.close()
        except Exception:
            pass
        return True
    except Exception:
        return False


def get_display():
    """Open and return an X display, or raise X11Unavailable."""
    if is_wayland():
        raise X11Unavailable("Wayland desteklenmiyor, X11 oturumu gerekli")
    try:
        from Xlib import display as _display
    except ImportError as exc:
        raise X11Unavailable("python-xlib is not installed.") from exc
    try:
        return _display.Display()
    except Exception as exc:
        raise X11Unavailable("Cannot open X display: %s" % exc) from exc


def _load_xtest():
    try:
        from Xlib.ext import xtest as _xtest
        return _xtest
    except Exception:
        return None


def _load_X():
    try:
        from Xlib import X as _X
        return _X
    except Exception:
        class _X:
            MotionNotify = 6
            ButtonPress = 4
            ButtonRelease = 5
        return _X


_MISSING = object()


class X11Mouse:
    """Mouse controller backed by the X11 XTEST extension."""

    BUTTON_LEFT = 1
    BUTTON_MIDDLE = 2
    BUTTON_RIGHT = 3
    SCROLL_UP = 4
    SCROLL_DOWN = 5
    SCROLL_LEFT = 6
    SCROLL_RIGHT = 7

    def __init__(self, display=None, xtest=_MISSING, X=_MISSING):
        self.display = display if display is not None else get_display()
        if xtest is _MISSING:
            self.xtest = _load_xtest()
        elif xtest is None:
            self.xtest = None
        else:
            self.xtest = xtest
        if X is _MISSING:
            self.X = _load_X()
        elif X is None:
            self.X = None
        else:
            self.X = X
        if self.xtest is None:
            try:
                self.display.close()
            except Exception:
                pass
            raise X11Unavailable("XTEST extension is not available.")
        if self.X is None:
            try:
                self.display.close()
            except Exception:
                pass
            raise X11Unavailable("X11 constants are not available.")

    def _sync(self):
        try:
            self.display.sync()
        except Exception:
            pass

    def screen_size(self):
        screen = self.display.screen()
        return int(screen.width_in_pixels), int(screen.height_in_pixels)

    def position(self):
        root = self.display.screen().root
        qp = root.query_pointer()
        return int(qp.root_x), int(qp.root_y)

    def move(self, x, y):
        self.xtest.fake_input(self.display, self.X.MotionNotify, x=int(x), y=int(y))
        self._sync()

    def move_relative(self, dx, dy):
        x, y = self.position()
        self.move(x + int(dx), y + int(dy))

    def button_down(self, button=BUTTON_LEFT):
        self.xtest.fake_input(self.display, self.X.ButtonPress, int(button))
        self._sync()

    def button_up(self, button=BUTTON_LEFT):
        self.xtest.fake_input(self.display, self.X.ButtonRelease, int(button))
        self._sync()

    def click(self, button=BUTTON_LEFT):
        self.button_down(button)
        self.button_up(button)

    def double_click(self, button=BUTTON_LEFT, delay=0.05):
        self.click(button)
        time.sleep(delay)
        self.click(button)

    def right_click(self):
        self.click(self.BUTTON_RIGHT)

    def drag(self, x1, y1, x2, y2, button=BUTTON_LEFT):
        self.move(x1, y1)
        self.button_down(button)
        self.move(x2, y2)
        self.button_up(button)

    def scroll(self, amount):
        """Scroll vertically. Positive = up, negative = down (number of notches)."""
        if amount == 0:
            return
        button = self.SCROLL_UP if amount > 0 else self.SCROLL_DOWN
        for _ in range(abs(int(amount))):
            self.xtest.fake_input(self.display, self.X.ButtonPress, int(button))
            self._sync()
            self.xtest.fake_input(self.display, self.X.ButtonRelease, int(button))
            self._sync()

    def scroll_horizontal(self, amount):
        if amount == 0:
            return
        button = self.SCROLL_RIGHT if amount > 0 else self.SCROLL_LEFT
        for _ in range(abs(int(amount))):
            self.xtest.fake_input(self.display, self.X.ButtonPress, int(button))
            self._sync()
            self.xtest.fake_input(self.display, self.X.ButtonRelease, int(button))
            self._sync()


# ---- module-level helpers (lazy default controller) -----------------------

_default = {"ctrl": None}


def _default_controller():
    if _default["ctrl"] is None:
        _default["ctrl"] = X11Mouse()
    return _default["ctrl"]


def set_default_controller(controller):
    _default["ctrl"] = controller


def move(x, y):
    return _default_controller().move(x, y)


def move_relative(dx, dy):
    return _default_controller().move_relative(dx, dy)


def position():
    return _default_controller().position()


def click(button=X11Mouse.BUTTON_LEFT):
    return _default_controller().click(button)


def double_click(button=X11Mouse.BUTTON_LEFT, delay=0.05):
    return _default_controller().double_click(button, delay)


def right_click():
    return _default_controller().right_click()


def button_down(button=X11Mouse.BUTTON_LEFT):
    return _default_controller().button_down(button)


def button_up(button=X11Mouse.BUTTON_LEFT):
    return _default_controller().button_up(button)


def drag(x1, y1, x2, y2, button=X11Mouse.BUTTON_LEFT):
    return _default_controller().drag(x1, y1, x2, y2, button)


def scroll(amount):
    return _default_controller().scroll(amount)


def scroll_horizontal(amount):
    return _default_controller().scroll_horizontal(amount)


def screen_size():
    return _default_controller().screen_size()


# ---- helpers shared with virtual_mouse.py ------------------------------------
def screen_size():
    d = get_display()
    s = d.screen()
    return int(s.width_in_pixels), int(s.height_in_pixels)


def cursor_pos():
    d = get_display()
    root = d.screen().root
    qp = root.query_pointer()
    return int(qp.root_x), int(qp.root_y)


def move_to(x, y):
    X11Mouse(display=get_display()).move(int(x), int(y))


def mouse_down():
    X11Mouse(display=get_display()).button_down()


def mouse_up():
    X11Mouse(display=get_display()).button_up()


def click(button="left", double=False):
    ctrl = X11Mouse(display=get_display())
    b = X11Mouse.BUTTON_RIGHT if button == "right" else X11Mouse.BUTTON_LEFT
    if double:
        ctrl.double_click(b)
    else:
        ctrl.click(b)


def scroll(amount):
    # amount is in wheel units (120 = one notch)
    try:
        notches = int(amount) // 120
    except Exception:
        notches = int(amount)
    if notches == 0 and amount:
        notches = 1 if amount > 0 else -1
    X11Mouse(display=get_display()).scroll(notches)


def window_at(x, y, own_hwnd=None):
    return None


def ignored_class(hwnd):
    return ""


def restore_if_maximized(hwnd):
    pass


def work_area(hwnd=None, point=None):
    w, h = screen_size()
    return (0, 0, w, h)


def toggle_maximize(hwnd):
    if _wmctrl_available():
        try:
            import subprocess
            subprocess.run(["wmctrl", "-r", ":ACTIVE:", "-b", "toggle,maximized_vert,maximized_horz"],
                           check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass


def title_of(hwnd):
    return ""


# constants (dummy, Linux path does not use mouse_event)
MOUSEEVENTF_MOVE = 0
MOUSEEVENTF_ABSOLUTE = 0
MOUSEEVENTF_LEFTDOWN = 0
MOUSEEVENTF_LEFTUP = 0
MOUSEEVENTF_RIGHTDOWN = 0
MOUSEEVENTF_RIGHTUP = 0
MOUSEEVENTF_WHEEL = 0
SW_SHOWMAXIMIZED = 0
SW_RESTORE = 0
SW_MINIMIZE = 0
SW_MAXIMIZE = 0
GA_ROOT = 0
MONITOR_DEFAULTTONEAREST = 0
SWP_NOZORDER = 0
SWP_NOACTIVATE = 0
WM_SETICON = 0
WM_CLOSE = 0
MB_OK = 0
MB_YESNO = 0
MB_ICONERROR = 0
MB_ICONINFORMATION = 0
MB_ICONQUESTION = 0
MB_SETFOREGROUND = 0
IDYES = 0
IMAGE_ICON = 0
LR_LOADFROMFILE = 0
ICON_SMALL = 0
ICON_BIG = 0
PROCESS_TERMINATE = 0
SYNCHRONIZE = 0
PROCESS_QUERY_INFORMATION = 0
PROCESS_VM_READ = 0
KEYEVENTF_EXTENDEDKEY = 0
KEYEVENTF_KEYUP = 0
VK_LBUTTON = 0
ERROR_ALREADY_EXISTS = 0
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF
VK_MEDIA_NEXT = 0xB0
VK_MEDIA_PREV = 0xB1
VK_MEDIA_PLAY_PAUSE = 0xB3
XBUTTON1 = 1
XBUTTON2 = 2
MOUSEEVENTF_XDOWN = 0
MOUSEEVENTF_XUP = 0


# ---- extra helpers used by virtual_mouse.py / STT -----------------------------
def type_text(text):
    """Type a string via XTEST, best-effort for unicode (incl. Turkish)."""
    if is_wayland():
        raise X11Unavailable("Wayland desteklenmiyor, X11 oturumu gerekli")
    d = get_display()
    xtest = _load_xtest()
    X = _load_X()
    if xtest is None or X is None:
        raise X11Unavailable("XTEST extension is not available.")
    KP = getattr(X, "KeyPress", 2)
    KR = getattr(X, "KeyRelease", 3)
    for ch in str(text):
        # unicode keysym convention: 0x01000000 | code point for non-ascii
        ks = ord(ch) if ord(ch) < 0x80 else (0x01000000 | ord(ch))
        try:
            kc = d.keysym_to_keycode(ks)
        except Exception:
            kc = 0
        if not kc:
            # fall back to latin-1 keysym range
            if 0xA0 <= ord(ch) <= 0xFF:
                try:
                    kc = d.keysym_to_keycode(ord(ch))
                except Exception:
                    kc = 0
        if not kc:
            continue
        try:
            xtest.fake_input(d, KP, int(kc))
            d.sync()
            xtest.fake_input(d, KR, int(kc))
            d.sync()
        except Exception:
            continue


def keybd_event(vk, scan=0, flags=0, extra=0):
    """Best-effort media-key support on X11 via XF86 keysyms."""
    ks_map = {
        0xAE: 0x1008FF11,  # XF86AudioLowerVolume
        0xAF: 0x1008FF13,  # XF86AudioRaiseVolume
        0xB0: 0x1008FF17,  # XF86AudioNext
        0xB1: 0x1008FF16,  # XF86AudioPrev
        0xB3: 0x1008FF14,  # XF86AudioPlay
    }
    ks = ks_map.get(int(vk))
    if ks is None:
        return
    if is_wayland():
        return
    try:
        d = get_display()
    except Exception:
        return
    xtest = _load_xtest()
    X = _load_X()
    if xtest is None or X is None:
        return
    try:
        kc = d.keysym_to_keycode(ks)
    except Exception:
        kc = 0
    if not kc:
        return
    KP = getattr(X, "KeyPress", 2)
    KR = getattr(X, "KeyRelease", 3)
    down = not (int(flags) & KEYEVENTF_KEYUP)
    try:
        if down:
            xtest.fake_input(d, KP, int(kc))
            d.sync()
        else:
            xtest.fake_input(d, KR, int(kc))
            d.sync()
    except Exception:
        pass


# wmctrl helpers (optional)
def _wmctrl_available():
    import shutil
    return shutil.which("wmctrl") is not None


def toggle_maximize(hwnd=None):
    if _wmctrl_available():
        try:
            import subprocess
            subprocess.run(["wmctrl", "-r", ":ACTIVE:", "-b", "toggle,maximized_vert,maximized_horz"],
                           check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
