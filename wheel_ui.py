"""İkinci elin çarkını önizlemeye çizen ve seçimi çalıştıran katman.

Bu modül kamera açmaz, pencere açmaz; verilen kareye çizer ve çark
seçimini `keys` katmanına devreder. Böylece test edilebilir.

Kullanım (virtual_mouse.py içinde, ikinci el bulunduğunda):

    ui = WheelUi()
    work = ui.step(other_lm)           # çarkı açar/günceller, çimdikte işi döndürür
    if work:
        ui.run_work(work)
    ui.draw(frame, other_lm, w, h)     # çarkı ve etiketleri çizer
"""

import math

import keys as keymod
import wheel as wheelmod

try:                      # testler ve sunucu kurulumları cv2 olmadan da çalışsın
    import cv2
except ImportError:       # pragma: no cover
    cv2 = None

__all__ = ["WheelUi", "ascii_tr", "point"]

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

    def draw(self, frame, lm, w, h, text_scale=0.55):
        """Açık çarkı kareye çiz. lm: ikinci elin noktaları."""
        if cv2 is None or not self.state.open or lm is None:
            return False
        mx, my = point(lm, wheelmod.MIDDLE_MCP)
        r = self.radius
        cx = max(r + 10, min(w - r - 10, int(mx * w)))
        cy = max(r + 10, min(h - r - 10, int(my * h)))

        cv2.circle(frame, (cx, cy), r + 18, (40, 40, 40), -1)
        cv2.circle(frame, (cx, cy), r + 18, (120, 120, 120), 1)

        options = self.state.options
        for i, angle in enumerate(self.state.slot_angles()):
            rad = math.radians(angle)
            selected = i == self.state.index
            cv2.circle(frame, (int(cx + r * math.cos(rad)), int(cy - r * math.sin(rad))),
                       9 if selected else 6, (0, 255, 255) if selected else (90, 90, 90), -1)

            label = ascii_tr(options[i][1]) if i < len(options) else ""
            lx = int(cx + (r + 46) * math.cos(rad))
            ly = int(cy - (r + 46) * math.sin(rad))
            tw = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, text_scale, 1)[0][0]
            cv2.putText(frame, label, (lx - tw // 2, ly + 6), cv2.FONT_HERSHEY_SIMPLEX,
                        text_scale, (0, 255, 255) if selected else (230, 230, 230),
                        2 if selected else 1)

        name = ascii_tr(wheelmod.WHEELS[self.state.wheel]["name"])
        tw = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0][0]
        cv2.putText(frame, name, (cx - tw // 2, cy + 8), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (0, 255, 255), 2)
        return True
