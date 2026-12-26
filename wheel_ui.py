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

WHEEL_TITLE = "Virtual Mouse - Cark"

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

# Her çarkın kendi vurgu rengi (BGR).
_ACCENTS = {
    "keys": (128, 176, 156),       # yesil
    "text": (220, 168, 111),       # mavi
    "desktop": (88, 164, 224),     # turuncu
}

_BG = (24, 22, 20)
_CARD = (46, 44, 42)
_DIM = (150, 150, 150)
_TEXT = (240, 240, 240)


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

    @staticmethod
    def _round_rect(img, x1, y1, x2, y2, color, thick=-1, radius=14):
        r = min(radius, (x2 - x1) // 2, (y2 - y1) // 2)
        if thick == -1:
            cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), color, -1)
            cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), color, -1)
            for cx, cy in ((x1 + r, y1 + r), (x2 - r, y1 + r), (x1 + r, y2 - r), (x2 - r, y2 - r)):
                cv2.circle(img, (cx, cy), r, color, -1)
        else:
            cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), color, thick)
            cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), color, thick)
            for cx, cy in ((x1 + r, y1 + r), (x2 - r, y1 + r), (x1 + r, y2 - r), (x2 - r, y2 - r)):
                cv2.circle(img, (cx, cy), r, color, thick)

    def render(self, size=540, text_scale=1.2):
        """Çarkı kendi penceresi için ayrı bir resme çiz. Resim döndürür."""
        if cv2 is None or not self.state.open:
            return None
        try:
            import numpy as np
        except Exception:
            return None
        W, H = int(size), 300
        img = np.empty((H, W, 3), np.uint8)
        img[:] = _BG
        accent = _ACCENTS.get(self.state.wheel, (128, 176, 156))
        name = ascii_tr(wheelmod.WHEELS[self.state.wheel]["name"])
        options = self.state.options
        index = self.state.index

        # ust baslik + ipucu
        cv2.putText(img, name, (34, 48), cv2.FONT_HERSHEY_SIMPLEX, 1.0, accent, 2)
        hint = "cimdik = sec"
        hw = cv2.getTextSize(hint, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)[0][0]
        cv2.putText(img, hint, (W - 34 - hw, 44), cv2.FONT_HERSHEY_SIMPLEX, 0.55, _DIM, 1)
        cv2.line(img, (30, 62), (W - 30, 62), (70, 70, 70), 1)

        # secili secenek karti
        x1, y1, x2, y2 = 46, 82, W - 46, 186
        self._round_rect(img, x1, y1, x2, y2, _CARD, -1, 18)
        self._round_rect(img, x1, y1, x2, y2, accent, 2, 18)
        label = ascii_tr(options[index][1])
        scale = text_scale
        max_w = (x2 - x1) - 110
        while scale > 0.6 and cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, 3)[0][0] > max_w:
            scale -= 0.08
        tw, th = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, 3)[0]
        cv2.putText(img, label, ((x1 + x2 - tw) // 2, (y1 + y2 + th) // 2 - 2),
                    cv2.FONT_HERSHEY_SIMPLEX, scale, _TEXT, 3)
        if index > 0:
            cv2.putText(img, "<", (x1 + 22, (y1 + y2) // 2 + 14), cv2.FONT_HERSHEY_SIMPLEX, 1.1, _DIM, 2)
        if index < wheelmod.SLOTS - 1:
            cv2.putText(img, ">", (x2 - 42, (y1 + y2) // 2 + 14), cv2.FONT_HERSHEY_SIMPLEX, 1.1, _DIM, 2)

        # komsu secenekler (kartin altinda, ayri yerlerde: ust uste binmez)
        if index > 0:
            prev = "< " + ascii_tr(options[index - 1][1])
            cv2.putText(img, prev, (x1, 222), cv2.FONT_HERSHEY_SIMPLEX, 0.6, _DIM, 1)
        if index < wheelmod.SLOTS - 1:
            nxt = ascii_tr(options[index + 1][1]) + " >"
            nw = cv2.getTextSize(nxt, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 1)[0][0]
            cv2.putText(img, nxt, (x2 - nw, 222), cv2.FONT_HERSHEY_SIMPLEX, 0.6, _DIM, 1)

        # nokta gostergesi
        gap = 26
        start_x = W // 2 - (wheelmod.SLOTS - 1) * gap // 2
        for i in range(wheelmod.SLOTS):
            px = start_x + i * gap
            if i == index:
                cv2.circle(img, (px, 248), 6, accent, -1)
            else:
                cv2.circle(img, (px, 248), 4, (95, 95, 95), -1)

        # egim cubugu: elin açılış yönünden ne kadar sağa/sola döndüğünü gösterir
        bx1, bx2, by = 80, W - 80, 276
        cv2.line(img, (bx1, by), (bx2, by), (75, 75, 75), 4)
        cv2.line(img, ((bx1 + bx2) // 2, by - 6), ((bx1 + bx2) // 2, by + 6), (120, 120, 120), 2)
        half = (bx2 - bx1) / 2.0
        rel = max(-1.0, min(1.0, self.state._rel / (wheelmod.SELECT_SPAN / 2.0)))
        ix = int((bx1 + bx2) / 2 - rel * half)
        cv2.circle(img, (ix, by), 8, accent, -1)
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
                cv2.resizeWindow(WHEEL_TITLE, 540, 300)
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
        """Açık çarkı önizlemenin köşesinde küçük bir rozet olarak göster."""
        if cv2 is None or not self.state.open or lm is None:
            return False
        accent = _ACCENTS.get(self.state.wheel, (128, 176, 156))
        text = ascii_tr(self.label())
        tw, th = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, text_scale, 1)[0]
        x1, y1 = 12, h - th - 28
        x2, y2 = x1 + tw + 24, h - 10
        self._round_rect(frame, x1, y1, x2, y2, _BG, -1, 8)
        self._round_rect(frame, x1, y1, x2, y2, accent, 1, 8)
        cv2.putText(frame, text, (x1 + 12, y2 - 9), cv2.FONT_HERSHEY_SIMPLEX,
                    text_scale, accent, 1)
        return True
