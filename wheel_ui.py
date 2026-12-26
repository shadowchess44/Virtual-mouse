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

# Palet: #0B132B, #1C2541, #3A506B, #5BC0BE  (BGR)
_BG = (43, 19, 11)
_PANEL = (65, 37, 28)
_MID = (107, 80, 58)
_ACCENT = (190, 192, 91)
_TEXT = (238, 242, 246)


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
            for px, py in ((x1 + r, y1 + r), (x2 - r, y1 + r), (x1 + r, y2 - r), (x2 - r, y2 - r)):
                cv2.circle(img, (px, py), r, color, -1)
        else:
            cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), color, thick)
            cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), color, thick)
            for px, py in ((x1 + r, y1 + r), (x2 - r, y1 + r), (x1 + r, y2 - r), (x2 - r, y2 - r)):
                cv2.circle(img, (px, py), r, color, thick)

    def render(self, size=520):
        """Çarkı dairesel sci-fi kadran olarak çiz. Resim döndürür."""
        if cv2 is None or not self.state.open:
            return None
        try:
            import numpy as np
        except Exception:
            return None

        S = int(size)
        img = np.empty((S, S, 3), np.uint8)
        img[:] = _BG
        cx = cy = S // 2
        R = S // 2 - 10
        name = ascii_tr(wheelmod.WHEELS[self.state.wheel]["name"])
        options = self.state.options
        index = self.state.index

        # dış halkalar (bezel)
        cv2.circle(img, (cx, cy), R, _MID, 3)
        cv2.circle(img, (cx, cy), R - 7, _PANEL, 9)
        cv2.circle(img, (cx, cy), R - 16, _MID, 2)
        cv2.circle(img, (cx, cy), R - 26, _ACCENT, 1)

        # 60 tik: kadran görünümü
        for k in range(60):
            ang = math.radians(90 - k * 6)
            major = k % 6 == 0
            r_out = R - 34
            r_in = r_out - (16 if major else 8)
            color = _ACCENT if major else _MID
            cv2.line(img,
                     (int(cx + r_in * math.cos(ang)), int(cy - r_in * math.sin(ang))),
                     (int(cx + r_out * math.cos(ang)), int(cy - r_out * math.sin(ang))),
                     color, 2 if major else 1)

        # 10 seçenek düğümü halkada (üstten saat yönünde)
        rn = R - 62
        for i in range(wheelmod.SLOTS):
            ang = math.radians(90 - i * 36)
            px = int(cx + rn * math.cos(ang))
            py = int(cy - rn * math.sin(ang))
            if i == index:
                cv2.circle(img, (px, py), 15, _ACCENT, 2)
                cv2.circle(img, (px, py), 8, _ACCENT, -1)
            else:
                cv2.circle(img, (px, py), 5, _MID, -1)

        # seçili dilimin parlak yayı (üst halkada)
        sel_ang = 90 - index * 36
        cv2.ellipse(img, (cx, cy), (R - 21, R - 21), 0, -(sel_ang + 12), -(sel_ang - 12), _ACCENT, 5)

        # iç kadran
        ri = int(R * 0.50)
        cv2.circle(img, (cx, cy), ri, _PANEL, -1)
        cv2.circle(img, (cx, cy), ri, _MID, 3)
        cv2.circle(img, (cx, cy), ri - 8, _BG, -1)
        cv2.circle(img, (cx, cy), ri - 8, _MID, 1)

        # çark adı
        tw = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, 0.75, 2)[0][0]
        cv2.putText(img, name, (cx - tw // 2, cy - int(ri * 0.42)), cv2.FONT_HERSHEY_SIMPLEX,
                    0.75, _ACCENT, 2)

        # seçili seçenek (ortada, büyük)
        label = ascii_tr(options[index][1])
        scale = 1.25
        max_w = int(ri * 1.55)
        while scale > 0.55 and cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, 3)[0][0] > max_w:
            scale -= 0.07
        tw, th = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, 3)[0]
        cv2.putText(img, label, (cx - tw // 2, cy + th // 2), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, _TEXT, 3)

        # sıra numarası
        count = f"{index + 1} / {wheelmod.SLOTS}"
        tw = cv2.getTextSize(count, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)[0][0]
        cv2.putText(img, count, (cx - tw // 2, cy + int(ri * 0.40)), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, _MID, 1)
        hint = "cimdik = sec"
        tw = cv2.getTextSize(hint, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)[0][0]
        cv2.putText(img, hint, (cx - tw // 2, cy + int(ri * 0.60)), cv2.FONT_HERSHEY_SIMPLEX,
                    0.45, _ACCENT, 1)

        # eğim çubuğu: eldeki dönüşü gösterir
        bx1, bx2, by = cx - int(ri * 0.62), cx + int(ri * 0.62), cy + int(R * 0.74)
        cv2.line(img, (bx1, by), (bx2, by), _MID, 3)
        cv2.line(img, (cx, by - 5), (cx, by + 5), _MID, 2)
        half = (bx2 - bx1) / 2.0
        rel = max(-1.0, min(1.0, self.state._rel / (wheelmod.SELECT_SPAN / 2.0)))
        ix = int((bx1 + bx2) / 2 - rel * half)
        cv2.circle(img, (ix, by), 7, _ACCENT, -1)
        cv2.circle(img, (ix, by), 11, _ACCENT, 1)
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
                cv2.resizeWindow(WHEEL_TITLE, 520, 520)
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
        text = ascii_tr(self.label())
        tw, th = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, text_scale, 1)[0]
        x1, y1 = 12, h - th - 28
        x2, y2 = x1 + tw + 24, h - 10
        self._round_rect(frame, x1, y1, x2, y2, _PANEL, -1, 8)
        self._round_rect(frame, x1, y1, x2, y2, _ACCENT, 1, 8)
        cv2.putText(frame, text, (x1 + 12, y2 - 9), cv2.FONT_HERSHEY_SIMPLEX,
                    text_scale, _ACCENT, 1)
        return True
