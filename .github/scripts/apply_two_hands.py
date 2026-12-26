"""Tek seferlik: iki eli her karede birlikte algila (ikinci el hep gorunsun)."""

from pathlib import Path

p = Path("virtual_mouse.py")
s = p.read_text(encoding="utf-8")

old_const = (
    "TWO_HAND_AFTER_S = 0.20     # look for a second hand (resize) only once a pinch lasts this long: quick\n"
    "                            # pinches keep the fast one-hand detector\n"
)
old_det = (
    "    detect_one = Detector(1)   # fast: used most of the time\n"
    "    detect_two = Detector(2)   # slower: only while pinching, to find a second hand for zoom\n"
)
old_loop = (
    "        # two-hand detection (slower) only while pinching without the mouse button held:\n"
    "        # a drag can't turn into a two-hand resize, so dragging gets the faster one-hand detector\n"
    "        dragging = pinch is not None and pinch[\"down\"]\n"
    "        detect = detect_two if pinch is not None and not dragging and now - pinch[\"t\"] > TWO_HAND_AFTER_S else detect_one\n"
    "        hands = [] if paused else detect(frame)"
)

new_det = "    detect = Detector(2)       # iki el birlikte: kontrol eden el ve ikinci el (cark / boyutlandirma)\n"
new_loop = (
    "        # both hands are detected every frame, so the second hand is always seen\n"
    "        hands = [] if paused else detect(frame)"
)

for old in (old_const, old_det, old_loop):
    if old not in s:
        raise SystemExit("expected text not found:\n" + old)

s = s.replace(old_const, "", 1).replace(old_det, new_det, 1).replace(old_loop, new_loop, 1)
p.write_text(s, encoding="utf-8")
print("patched")
