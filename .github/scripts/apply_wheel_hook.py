"""virtual_mouse.py'ye ikinci el cark kancasini ekler (tek seferlik betik).

GitHub Actions icinde calisir: buyuk dosyayi API ile gondermek yerine
depodaki dosyayi yerinde duzenler. Betik zaten uygulanmissa atlar.
"""

import sys
from pathlib import Path

P = Path("virtual_mouse.py")

EDITS = [
    (
        "from mediapipe.tasks.python import vision\n\n"
        "HERE = os.path.dirname(os.path.abspath(__file__))",
        "from mediapipe.tasks.python import vision\n\n"
        "import wheel_ui      # ikinci elin carki: cizim + secim (wheel.py ve keys.py ile calisir)\n\n"
        "HERE = os.path.dirname(os.path.abspath(__file__))",
    ),
    (
        "    print(__doc__)\n    if fit_hand:\n        start_setup()\n    while True:",
        "    print(__doc__)\n"
        "    wheel = wheel_ui.WheelUi()      # ikinci elin carki (basparmak + orta/yuzuk/serce)\n"
        "    if fit_hand:\n        start_setup()\n    while True:",
    ),
    (
        "        hands = [] if paused else detect(frame)\n        zooming = False\n",
        "        hands = [] if paused else detect(frame)\n"
        "        zooming = False\n"
        "        other_hand = None\n"
        "        if not hands:\n"
        "            wheel.step(None)        # el gitti: cark birkac kare sonra kapanir\n",
    ),
    (
        "            lm, wl = hands[0]\n"
        "            other = hands[1] if len(hands) > 1 else None\n"
        "            center = palm_center(lm)",
        "            lm, wl = hands[0]\n"
        "            other = hands[1] if len(hands) > 1 else None\n"
        "            other_hand = other[0] if other else None\n"
        "            wheel_work = wheel.step(other_hand)          # carki acar, secimi uygular\n"
        "            if wheel_work:\n"
        "                status = wheel.run_work(wheel_work)\n"
        "            elif wheel.open:\n"
        "                status = \"CARK \" + wheel.label()\n"
        "            center = palm_center(lm)",
    ),
    (
        "            for hand, color in ((lm, (0, 255, 120)), (other[0] if other else None, (255, 180, 0))):",
        "            for hand, color in ((lm, (0, 255, 120)), (other_hand, (255, 60, 0))):",
    ),
    (
        "        cv2.putText(frame, status, (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)",
        "        if other_hand is not None:\n"
        "            wheel.draw(frame, other_hand, w, h)          # ikinci elin carki (Turkce etiketler ASCII)\n"
        "        cv2.putText(frame, status, (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)",
    ),
]


def main():
    text = P.read_text(encoding="utf-8")
    if "import wheel_ui" in text:
        print("kanca zaten ekli, atlandi")
        return 0
    for old, new in EDITS:
        found = text.count(old)
        if found != 1:
            print("HATA: arama metni %d kez bulundu:\n%s" % (found, old[:100]))
            return 1
        text = text.replace(old, new, 1)
    P.write_text(text, encoding="utf-8")
    print("kanca eklendi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
