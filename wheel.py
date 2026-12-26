"""Çark sistemi (ikinci el).

İkinci elde başparmak başka bir parmağa değdiğinde bir çark açılır.
Hangi parmak çifti açıldığı çarkı seçer:

    başparmak + orta parmak   -> TUŞLAR   çarkı
    başparmak + yüzük parmağı -> METİN    çarkı
    başparmak + serçe parmağı -> MASAÜSTÜ çarkı

Her çarkta 10 seçenek vardır. Çark açıkken eli çevirince elin baktığı
seçenek seçili olur; çimdik (başparmak + işaret) seçimi çalıştırır.

Bu modül sadece mantık içerir: kamera, pencere ve tuş basma yoktur.
Böylece Windows'ta da Linux'ta da test edilebilir.
"""

import math

__all__ = [
    "WHEELS", "RING_BY_FINGER", "SLOTS", "RING_GAP",
    "ring_wheel", "pinching", "hand_angle", "WheelState",
]

# MediaPipe el noktaları (landmark) numaraları.
THUMB_TIP = 4
INDEX_TIP = 8
MIDDLE_TIP = 12
RING_TIP = 16
PINKY_TIP = 20
WRIST = 0
MIDDLE_MCP = 9

SLOTS = 10          # her çarkta kaç seçenek var
RING_GAP = 0.055    # başparmak ucu ile parmak ucu arası "değdi" sayılan mesafe
PINCH_GAP = 0.045   # çimdik sayılan mesafe
SELECT_SPAN = 120.0 # seçim yayı: eli açılış yönünden sağa/sola toplam bu kadar derece çevirmek yeter
SELECT_SMOOTH = 0.55  # açı yumuşatma (1 = hiç yumuşatma, 0 = hiç tepki yok)
SELECT_HYST = 0.62    # seçenek değişmesi için geçilmesi gereken oran (titremeyi önler)

# Hangi parmak çifti hangi çarkı açar.
RING_BY_FINGER = {
    MIDDLE_TIP: "keys",
    RING_TIP: "text",
    PINKY_TIP: "desktop",
}

# Her seçenek: (kimlik, ekranda görünen Türkçe ad, yapılacak iş).
# "iş" alanını virtual_mouse.py tuş basımına çevirir.
WHEELS = {
    "keys": {
        "name": "TUŞLAR",
        "options": [
            ("enter", "enter", ("key", "enter")),
            ("backspace", "sil", ("key", "backspace")),
            ("space", "boşluk", ("key", "space")),
            ("esc", "esc", ("key", "esc")),
            ("tab", "tab", ("key", "tab")),
            ("shift", "shift", ("hold", "shift")),
            ("up", "yukarı ok", ("key", "up")),
            ("down", "aşağı ok", ("key", "down")),
            ("reload", "yenile", ("key", "f5")),
            ("address", "adres çubuğu", ("combo", "ctrl", "l")),
        ],
    },
    "text": {
        "name": "METİN",
        "options": [
            ("copy", "kopyala", ("combo", "ctrl", "c")),
            ("cut", "kes", ("combo", "ctrl", "x")),
            ("paste", "yapıştır", ("combo", "ctrl", "v")),
            ("undo", "geri al", ("combo", "ctrl", "z")),
            ("redo", "ileri al", ("combo", "ctrl", "y")),
            ("selectall", "tümünü seç", ("combo", "ctrl", "a")),
            ("find", "sayfada ara", ("combo", "ctrl", "f")),
            ("newtab", "yeni sekme", ("combo", "ctrl", "t")),
            ("closetab", "sekmeyi kapat", ("combo", "ctrl", "w")),
            ("nexttab", "sekmeler arası geç", ("combo", "ctrl", "tab")),
        ],
    },
    "desktop": {
        "name": "MASAÜSTÜ",
        "options": [
            ("shot", "ekran görüntüsü", ("action", "screenshot")),
            ("switcher", "uygulama değiştir", ("combo", "alt", "tab")),
            ("closewin", "pencereyi kapat", ("combo", "alt", "f4")),
            ("showdesk", "masaüstünü göster", ("combo", "win", "d")),
            ("lock", "ekranı kilitle", ("action", "lock")),
            ("mic", "mikrofon aç/kapa", ("action", "stt_toggle")),
            ("notepad", "not defteri", ("action", "notepad")),
            ("calc", "hesap makinesi", ("action", "calculator")),
            ("files", "dosya gezgini", ("action", "files")),
            ("sleep", "uyku", ("action", "sleep")),
        ],
    },
}


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _tip(lm, i):
    """Noktanın (x, y) hali: MediaPipe noktası da, (x, y, z) dizisi de olur."""
    p = lm[i]
    try:
        return (p[0], p[1])
    except (TypeError, KeyError):        # MediaPipe NormalizedLandmark
        return (p.x, p.y)


def pinching(lm, gap=PINCH_GAP):
    """Başparmak ucu işaret parmağı ucuna değiyor mu (çimdik)."""
    return _dist(_tip(lm, THUMB_TIP), _tip(lm, INDEX_TIP)) < gap


def ring_wheel(lm, gap=RING_GAP):
    """Hangi çark açılmalı: başparmak hangi parmağa değiyorsa onun çarkı.

    Çimdik (başparmak + işaret) çark açmaz, o tıklama içindir.
    Hiçbir parmağa değmiyorsa None döner.
    """
    if lm is None or len(lm) <= PINKY_TIP:
        return None
    thumb = _tip(lm, THUMB_TIP)
    best_wheel = None
    best_gap = gap
    for finger, wheel in RING_BY_FINGER.items():
        d = _dist(thumb, _tip(lm, finger))
        if d < best_gap:
            best_gap = d
            best_wheel = wheel
    return best_wheel


def hand_angle(lm):
    """Elin baktığı yön, derece (0 = sağ, 90 = yukarı)."""
    wrist = _tip(lm, WRIST)
    mid = _tip(lm, MIDDLE_MCP)
    return math.degrees(math.atan2(-(mid[1] - wrist[1]), mid[0] - wrist[0])) % 360


class WheelState:
    """Açık çarkın durumu: hangi çark, hangi seçenek seçili."""

    def __init__(self):
        self.wheel = None      # "keys" / "text" / "desktop"
        self.index = SLOTS // 2
        self.angle = 0.0
        self.start_angle = None   # çarkın açıldığı el yönü
        self._rel = 0.0           # açılıştan bu yana dönüş, yumuşatılmış

    @property
    def open(self):
        return self.wheel is not None

    @property
    def options(self):
        return WHEELS[self.wheel]["options"] if self.wheel else []

    @property
    def selected(self):
        if not self.open:
            return None
        return WHEELS[self.wheel]["options"][self.index]

    def open_wheel(self, wheel):
        """Çarkı aç. Değişiklik olduysa True döner."""
        if wheel not in WHEELS:
            return False
        if wheel == self.wheel:
            return False
        self.wheel = wheel
        self.angle = 0.0
        self.start_angle = None
        self._rel = 0.0
        self.index = SLOTS // 2
        return True

    def close(self):
        self.wheel = None
        self.index = 0
        self.angle = 0.0
        self.start_angle = None
        self._rel = 0.0

    def update(self, angle):
        """El yönüne göre seçili seçeneği güncelle.

        El, çarkın açıldığı yöne göre sağa/sola çevrilir. Toplam 120 derecelik
yay 10 seçeneğe bölünür: her seçenek arası 13 derece. Tam tur gerekmez.
        """
        if not self.open:
            return self.index
        self.angle = angle % 360
        if self.start_angle is None:
            self.start_angle = self.angle
            self._rel = 0.0
        delta = (self.angle - self.start_angle + 180.0) % 360.0 - 180.0
        self._rel += SELECT_SMOOTH * (delta - self._rel)
        step = SELECT_SPAN / (SLOTS - 1)
        pos = (SELECT_SPAN / 2 - self._rel) / step          # 0..9 arası sürekli
        pos = min(max(pos, 0.0), float(SLOTS - 1))
        target = int(pos + 0.5)
        if target != self.index and abs(pos - self.index) >= SELECT_HYST:
            self.index = target
        return self.index

    def update_from_hand(self, lm):
        if lm is None:
            return self.index
        return self.update(hand_angle(lm))

    def pick(self):
        """Seçili seçeneğin işini döndür ve çarkı kapat."""
        if not self.open:
            return None
        option = self.selected
        self.close()
        return option[2] if option else None

    def slot_angles(self):
        """Ekranda her seçeneğin çizileceği açı: soldan sağa yelpaze (180 -> 0)."""
        step = 180.0 / (SLOTS - 1)
        return [180.0 - i * step for i in range(SLOTS)]
