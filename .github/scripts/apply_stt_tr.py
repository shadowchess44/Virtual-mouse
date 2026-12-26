"""virtual_mouse.py'ye STT baglar ve durum yazilarini Turkcelestirir (tek seferlik).

GitHub Actions icinde calisir. Betik zaten uygulanmissa atlar.
"""

import sys
from pathlib import Path

P = Path("virtual_mouse.py")

EDITS = [
    # 1) ice aktarmalar + --full bayragi
    (
        "import wheel_ui      # ikinci elin carki: cizim + secim (wheel.py ve keys.py ile calisir)\n",
        "import wheel_ui      # ikinci elin carki: cizim + secim (wheel.py ve keys.py ile calisir)\n"
        "import stt           # konusmayi yaziya cevirme (faster-whisper; kurulu degilse sessizce yok)\n"
        "import typewriter    # cevrilen yaziyi imlecin oldugu yere yazar\n\n"
        "FULL_MODE = False    # --full: konusma surekli dinlenir, el isareti sadece ac/kapa\n",
    ),
    # 2) dugme etiketleri
    (
        'CLICK_POSES = {"three": ("left", True, "Double click"),\n'
        '               "rock": ("right", False, "Right click")}',
        'CLICK_POSES = {"three": ("left", True, "Cift tik"),\n'
        '               "rock": ("right", False, "Sag tik")}',
    ),
    (
        'LABELS = {"open": "OPEN", "point": "POINT", "pinch": "PINCH", "peace": "SCROLL DOWN",\n'
        '          "three": "DOUBLE CLICK", "rock": "RIGHT CLICK", "fist": "FIST", "other": "...",\n'
        '          "thumb_up": "SCROLL UP", "thumb_down": "...", "pinky": "MAXIMIZE", "media": "MEDIA"}',
        'LABELS = {"open": "ACIK", "point": "ISARET", "pinch": "CIMDIK", "peace": "ASAGI KAYDIR",\n'
        '          "three": "CIFT TIK", "rock": "SAG TIK", "fist": "YUMRUK", "other": "...",\n'
        '          "thumb_up": "YUKARI KAYDIR", "thumb_down": "...", "pinky": "BUYUT", "media": "MEDYA"}',
    ),
    # 3) STT denetleyicisi
    (
        "    wheel = wheel_ui.WheelUi()      # ikinci elin carki (basparmak + orta/yuzuk/serce)\n",
        "    wheel = wheel_ui.WheelUi()      # ikinci elin carki (basparmak + orta/yuzuk/serce)\n"
        '    stt_msg = [""]\n'
        "    stt_ctrl = stt.STTController(full_mode=FULL_MODE, type_fn=typewriter.type_text,\n"
        "                                 status_fn=lambda m: stt_msg.__setitem__(0, m))\n"
        "    stt_prev, stt_last = False, -9.0\n",
    ),
    # 4) L isaretiyle ac/kapa
    (
        "            pose = reader.read(wl, lm, now, w / h)\n",
        "            pose = reader.read(wl, lm, now, w / h)\n"
        "            # L isareti (basparmak + isaret acik, digerleri kapali): konusmayi yaziya cevirmeyi ac/kapa\n"
        '            stt_now = (reader.state["index"] == "S" and reader.state["middle"] == "F"\n'
        '                       and reader.state["ring"] == "F" and reader.state["pinky"] == "F"\n'
        '                       and feat["thumb_reach"] > THUMB_OUT_ON and feat["thumb_straight"] > 140\n'
        '                       and feat["gap"] > THUMB_AWAY)\n'
        "            if stt_now and not stt_prev and now - stt_last > 1.5:\n"
        "                stt_last = now\n"
        "                stt_ctrl.toggle()\n"
        "            stt_prev = stt_now\n",
    ),
    # 5) el gidince isaret durumu sifirlanir
    (
        "        if not hands:\n"
        "            wheel.step(None)        # el gitti: cark birkac kare sonra kapanir\n",
        "        if not hands:\n"
        "            wheel.step(None)        # el gitti: cark birkac kare sonra kapanir\n"
        "            stt_prev = False\n",
    ),
    # 6) STT durum yazisi ekranda
    (
        "        if other_hand is not None:\n"
        "            wheel.draw(frame, other_hand, w, h)          # ikinci elin carki (Turkce etiketler ASCII)\n",
        "        if stt_msg[0]:\n"
        '            status = "STT: " + wheel_ui.ascii_tr(stt_msg[0])\n'
        '            stt_msg[0] = ""\n'
        "        if other_hand is not None:\n"
        "            wheel.draw(frame, other_hand, w, h)          # ikinci elin carki (Turkce etiketler ASCII)\n",
    ),
    # 7) --full bayragi
    (
        '    ap.add_argument("--camera", type=int, default=None, help="camera number (default: the one last chosen with C, else 0)")\n',
        '    ap.add_argument("--camera", type=int, default=None, help="camera number (default: the one last chosen with C, else 0)")\n'
        '    ap.add_argument("--full", action="store_true", help="konusma surekli dinlensin; el isareti sadece ac/kapa")\n',
    ),
    (
        "    args = ap.parse_args()\n",
        "    args = ap.parse_args()\n"
        "    FULL_MODE = bool(args.full)\n",
    ),
    # 8) durum yazilari Turkce
    ('"Left click"', '"Sol tik"'),
    ('"Show your hand"', '"Elini goster"'),
    ('f"Camera {camera}" if camera != old else "No other camera found"',
     'f"Kamera {camera}" if camera != old else "Baska kamera yok"'),
    ('"PAUSED - press P" if paused else "Resumed"',
     '"DURAKLATILDI - P bas" if paused else "Devam"'),
    ('"Nothing to resize here"', '"Boyutlanacak pencere yok"'),
    ('f"Resizing: {title_of(target)}"', 'f"Boyutlaniyor: {title_of(target)}"'),
    ('"Release to MINIMIZE"', '"Birak: KUCULT"'),
    ('"Release to MAXIMIZE"', '"Birak: BUYUT"'),
    ('f"Resizing {scale * 100:.0f}%"', 'f"Boyut %{scale * 100:.0f}"'),
    ('f"Minimized: {title_of(hwnd)}"', 'f"Kucultuldu: {title_of(hwnd)}"'),
    ('f"Minimized: {title_of(target)}"', 'f"Kucultuldu: {title_of(target)}"'),
    ('f"Maximized: {title_of(hwnd)}"', 'f"Buyutuldu: {title_of(hwnd)}"'),
    ('f"Maximized: {title_of(target)}"', 'f"Buyutuldu: {title_of(target)}"'),
    ("f\"Resized to {resize['scale'] * 100:.0f}%\"", "f\"Boyut %{resize['scale'] * 100:.0f} yapildi\""),
    ('"Holding - move to drag, open fingers to let go"', '"Basili - surukle, birakmak icin parmaklari ac"'),
    ('"Dragging - open fingers to drop"', '"Surukleniyor - birakmak icin parmaklari ac"'),
    ('"Nothing to maximize here"', '"Buyutulecek pencere yok"'),
    ('"Media: up/down = volume, left/right = track, let go = play/pause"',
     '"Medya: yukari/asagi ses, sag/sol parca, birak: oynat/duraklat"'),
    ('"Next track" if dx > 0 else "Previous track"', '"Sonraki parca" if dx > 0 else "Onceki parca"'),
    ('"Volume up" if up else "Volume down"', '"Ses artti" if up else "Ses azaldi"'),
    ('"Play / pause"', '"Oynat / duraklat"'),
    ('"Forward" if dx > 0 else "Back"', '"Ileri" if dx > 0 else "Geri"'),
    ('"Scrolling up" if stable == "thumb_up" else "Scrolling down"',
     '"Yukari kaydiriyor" if stable == "thumb_up" else "Asagi kaydiriyor"'),
    ('f"Fist... {max(left, 0):.1f}s"', 'f"Yumruk... {max(left, 0):.1f}s"'),
    ('"Nothing to minimize here"', '"Kucultulecek pencere yok"'),
    ('"Released (hand lost)"', '"Birakildi (el kayboldu)"'),
    ('"Resize ended (hand lost)"', '"Boyutlandirma bitti (el kayboldu)"'),
    ('status = "PAUSED - press P"', 'status = "DURAKLATILDI - P bas"'),
    ('label = "RESIZE" if zooming else LABELS.get(stable, "...")',
     'label = "BOYUTLANDIR" if zooming else LABELS.get(stable, "...")'),
    ('"Released"', '"Birakildi"'),
]


def main():
    text = P.read_text(encoding="utf-8")
    if "import typewriter" in text:
        print("STT ve Turkce yazilar zaten ekli, atlandi")
        return 0
    missing = []
    for old, new in EDITS:
        if old not in text:
            missing.append(old[:90])
            continue
        text = text.replace(old, new)
    if missing:
        print("HATA: su parcalar bulunamadi:")
        for m in missing:
            print("  -", m)
        return 1
    P.write_text(text, encoding="utf-8")
    print("STT baglandi, durum yazilari Turkce")
    return 0


if __name__ == "__main__":
    sys.exit(main())
