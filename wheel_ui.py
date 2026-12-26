"""İkinci elin çarkını ayrı bir pencerede gösteren ve seçimi çalıştıran katman.

Bu modül kamera açmaz; verilen el noktalarıyla çarkı yönetir, çarkı kendi
penceresine çizer ve seçimi `keys` katmanına devreder. Böylece test edilebilir.

Kullanım (virtual_mouse.py içinde, ikinci el bulunduğunda):

    ui = WheelUi()
    work = ui.step(other_lm)           # çarkı açar/günceller, çimdikte işi döndürür
    if work:
        ui.run_work(work)
    ui.show_window()                   # çark açıksa kendi penceresinde göster, kapalıysa kapat
"""

import math

import keys as keymod
import wheel as wheelmod

try:                      # testler ve sunucu kurulumları cv2 olmadan da çalışsın
    import cv2
except ImportError:       # pragma: no cover
    cv2 = None

__all__ = ["WheelUi", "ascii_tr", "point", "WHEEL_TITLE"]

WHEEL_TITLE = "Virtual Mouse - Cark (cimdik: sec)"

# cv2.putText Türkçe harfleri çizemez: etiketler ASCII'ye çevrilir.
_TR_MAP = str.maketrans({
    "ç": "c", "Ç": "C",
    "ğ": "g", "Ğ": "G",
    "ı": "i", "İ": "I",
    "ö": "o", "Ö": "O",
    "ş": "s", "Ş": "S",
    "ü": "u", "Ü": "U",
    "â": "a", "î": "i", "û": "u",
})


def ascii_tr(text):
    """Türkçe metni önizlemede çizilebilen ASCII'ye çevir."""
    return str(text).translate(_TR_MAP)


def point(lm, i):
    """Noktanın (x, y) hali: MediaPipe noktası da, (x, y, z) dizisi de olur."""
    p = lm[i]
    try:
        return (p[0], p[1])
    except (TypeError, KeyError):        # MediaPipe NormalizedLandmark
        return (p.x, p.y)


class WheelUi:
    """Açık çarkın ekrandaki hali ve seçim mantığı."""

    def __init__(self, radius=110, release_frames=6):
        self.state = wheelmod.WheelState()
        self.radius = radius
        # çark açıkken el birkaç kare görünmezse hemen kapanmasın
        self.release_frames = release_frames
        self._missing = 0
        self._window_shown = False

    @property
    def open(self):
        return self.state.open

    def label(self):
        """Durum satırı için kısa metin: 'TUŞLAR: enter' gibi."""
        if not self.state.open:
            return ""
        name = wheelmod.WHEELS[self.state.wheel]["name"]
        option = self.state.selected
        return f"{name}: {option[1]}" if option else name

    def step(self, lm):
        """İkinci elin noktalarından çarkı yönet.

        Çarkı açar, seçili seçeneği günceller ve çimdikte seçimin işini
        döndürür. İş yoksa None döner.
        """
        if lm is None:
            self._missing += 1
            if self._missing > self.release_frames and self.state.open:
                self.state.close()
            return None
        self._missing = 0

        opened = wheelmod.ring_wheel(lm)
        if opened:
            self.state.open_wheel(opened)
        if not self.state.open:
            return None

        self.state.update_from_hand(lm)
        if wheelmod.pinching(lm):
            return self.state.pick()
        return None

    def run_work(self, work, stt_toggle=None):
        """Çark işini `keys` katmanıyla çalıştır, durum metnini döndür."""
        ok, text = keymod.execute(work, stt_toggle=stt_toggle)
        if ok:
            return text
        return f"{text} olmadı" if text else "olmadı"

    def _draw_wheel(self, img, cx, cy, r, text_scale):
        cv2.circle(img, (cx, cy), r + int(r * 0.45), (32, 34, 38), -1)
        cv2.circle(img, (cx, cy), r + int(r * 0.45), (110, 110, 110), 2)
        options = self.state.options
        for i, angle in enumerate(self.state.slot_angles()):
            rad = math.radians(angle)
            selected = i == self.state.index
            px, py = int(cx + r * math.cos(rad)), int(cy - r * math.sin(rad))
            cv2.circle(img, (px, py), 12 if selected else 7,
                       (0, 255, 255) if selected else (110, 110, 110), -1)
            label = ascii_tr(options[i][1]) if i < len(options) else ""
            lx = int(cx + (r + int(r * 0.30)) * math.cos(rad))
            ly = int(cy - (r + int(r * 0.30)) * math.sin(rad))
            tw = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, text_scale, 1)[0][0]
            cv2.putText(img, label, (lx - tw // 2, ly + 6), cv2.FONT_HERSHEY_SIMPLEX,
                        text_scale, (0, 255, 255) if selected else (230, 230, 230),
                        2 if selected else 1)

        name = ascii_tr(wheelmod.WHEELS[self.state.wheel]["name"])
        tw = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, text_scale * 1.3, 2)[0][0]
        cv2.putText(img, name, (cx - tw // 2, cy + 8), cv2.FONT_HERSHEY_SIMPLEX,
                    text_scale * 1.3, (0, 255, 255), 2)
        option = self.state.selected
        if option:
            cur = ascii_tr(option[1])
            tw = cv2.getTextSize(cur, cv2.FONT_HERSHEY_SIMPLEX, text_scale * 1.1, 2)[0][0]
            cv2.putText(img, cur, (cx - tw // 2, cy + int(r * 0.55)), cv2.FONT_HERSHEY_SIMPLEX,
                        text_scale * 1.1, (255, 255, 255), 2)

    def render(self, size=460, text_scale=0.62):
        """Çarkı kendi penceresi için ayrı bir resme çiz. Resim döndürür."""
        if cv2 is None or not self.state.open:
            return None
        try:
            import numpy as np
        except Exception:
            return None
        img = np.zeros((size, size, 3), np.uint8)
        img[:] = (20, 22, 26)
        cx, cy = size // 2, int(size * 0.62)
        r = int(size * 0.24)
        self._draw_wheel(img, cx, cy, r, text_scale)
        return img

    def show_window(self):
        """Çark açıksa kendi penceresinde göster. Açık mı, onu döndürür."""
        if cv2 is None:
            return False
        if not self.state.open:
            self._hide_window()
            return False
        img = self.render()
        if img is None:
            return False
        try:
            if not self._window_shown:
                cv2.namedWindow(WHEEL_TITLE, cv2.WINDOW_NORMAL)
                cv2.resizeWindow(WHEEL_TITLE, 460, 460)
                cv2.setWindowProperty(WHEEL_TITLE, cv2.WND_PROP_TOPMOST, 1)
                self._window_shown = True
            cv2.imshow(WHEEL_TITLE, img)
        except Exception:
            self._window_shown = False
            return False
        return True

    def _hide_window(self):
        if self._window_shown and cv2 is not None:
            try:
                cv2.destroyWindow(WHEEL_TITLE)
            except Exception:
                pass
        self._window_shown = False

    def draw(self, frame, lm, w, h, text_scale=0.55):
        """Açık çarkı önizleme karesine küçük çiz. lm: ikinci elin noktaları."""
        if cv2 is None or not self.state.open or lm is None:
            return False
        mx, my = point(lm, wheelmod.MIDDLE_MCP)
        r = self.radius
        cx = max(r + 10, min(w - r - 10, int(mx * w)))
        cy = max(r + 10, min(h - r - 10, int(my * h)))
        self._draw_wheel(frame, cx, cy, r, text_scale)
        return True
