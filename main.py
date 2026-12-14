#!/usr/bin/env python3
"""LOCK THE LOOK: one reusable AI-video formula, <=1000 chars.

Writes the judged formula to /output/entry.txt (copy: out/entry.txt)
and renders screenshots/01-locked-character.png -- the same original
character, Pip, in three expressions with identical identity anchors
(copper bob, teal bow, left-cheek freckle triangle, red scarf, mustard
overalls) -- using only the Python standard library.
"""
import os
import struct
import zlib

ENTRY = """LOCK THE LOOK: 1 character, 6 shots, 1 voice.
1) REF SHEET: front/3-4/profile, full-body, 6 expressions; hero. ID BLOCK verbatim: "Pip,8,round face,copper bob,teal bow right,3-freckle triangle left cheek,red scarf,mustard overalls,3.5-head,flat 2D."
2) SHOT TEMPLATE: [ID]+[action/pose/expression]+[CU/MS/WS,move]+[lighting]+[style]+[bg/props]+"same face/hair/outfit/palette." NEG: new face/hair/outfit, extra fingers/limbs, morph, flicker, watermark, text.
3) CONTINUITY: lock seed+hero ref (.75; LoRA/adapter if any); end frame N=start ref N+1; 1 change/shot; reject missing bow/freckles/scarf; outfit/prop colours+light fixed.
4) SOUND: 1 voice profile, same mic/EQ; dialogue first, ~130wpm, pauses marked; mouth to phonemes, lip-sync ±2 frames; ambience low, music ducked, SFX on action frame.
5) FINISH: deflicker/denoise, inpaint face/hands, 12->24fps interp, 2x upscale last; out 1920x1080 H.264, -14 LUFS. FIX: drift=raise ref; flicker=lower motion; lip drift=re-time audio, never re-roll."""

# ---------------------------------------------------------------- PNG art
W, H = 1200, 800
buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                px(x, y, c)


def tri(ax, ay, bx, by, cx, cy, c):
    minx, maxx = min(ax, bx, cx), max(ax, bx, cx)
    miny, maxy = min(ay, by, cy), max(ay, by, cy)
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if d == 0:
        return
    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            a = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
            b = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                px(x, y, c)


CREAM = (250, 241, 222)
SKIN = (255, 205, 168)
COPPER = (196, 90, 38)
COPPER_D = (160, 66, 28)
TEAL = (0, 150, 150)
TEAL_D = (0, 118, 122)
RED = (214, 48, 49)
MUSTARD = (238, 176, 32)
INK = (38, 32, 40)
WHITE = (255, 255, 255)
PANELS = [(214, 238, 232), (252, 226, 196), (226, 222, 250)]


def pip(cx, mood):
    """One Pip bust centred at cx; only the expression changes."""
    # mustard overalls + shirt
    rect(cx - 118, 598, cx + 118, 800, MUSTARD)
    rect(cx - 118, 598, cx - 78, 800, TEAL)
    rect(cx + 78, 598, cx + 118, 800, TEAL)
    ellipse(cx - 58, 668, 13, 13, INK)
    ellipse(cx + 58, 668, 13, 13, INK)
    rect(cx - 70, 706, cx + 70, 800, (222, 158, 24))
    # copper bob (big silhouette) then face
    ellipse(cx, 360, 178, 218, COPPER)
    rect(cx - 178, 360, cx + 178, 560, COPPER)
    ellipse(cx, 392, 138, 150, SKIN)
    # fringe: copper cap over the forehead, straight bob edge
    ellipse(cx, 268, 142, 74, COPPER)
    rect(cx - 142, 238, cx + 142, 292, COPPER)
    ellipse(cx - 158, 440, 22, 112, COPPER)
    ellipse(cx + 158, 440, 22, 112, COPPER)
    # teal bow, always on Pip's right (viewer's right)
    tri(cx + 96, 196, cx + 196, 140, cx + 190, 238, TEAL)
    tri(cx + 96, 196, cx + 20, 132, cx + 26, 240, TEAL)
    ellipse(cx + 96, 196, 30, 30, TEAL_D)
    ellipse(cx + 96, 196, 15, 15, TEAL)
    # eyes by mood
    if mood == "wink":
        ellipse(cx - 54, 392, 17, 24, INK)
        ellipse(cx - 48, 383, 6, 8, WHITE)
        rect(cx + 34, 388, cx + 76, 398, INK)
    elif mood == "wow":
        ellipse(cx - 54, 390, 20, 28, INK)
        ellipse(cx + 54, 390, 20, 28, INK)
        ellipse(cx - 47, 380, 7, 9, WHITE)
        ellipse(cx + 61, 380, 7, 9, WHITE)
    else:
        ellipse(cx - 54, 392, 17, 24, INK)
        ellipse(cx + 54, 392, 17, 24, INK)
        ellipse(cx - 48, 383, 6, 8, WHITE)
        ellipse(cx + 60, 383, 6, 8, WHITE)
    # brows, nose, blush
    rect(cx - 78, 348, cx - 32, 358, COPPER_D)
    rect(cx + 32, 348, cx + 78, 358, COPPER_D)
    ellipse(cx, 438, 9, 13, (238, 170, 128))
    ellipse(cx - 96, 452, 24, 13, (250, 160, 140))
    ellipse(cx + 96, 452, 24, 13, (250, 160, 140))
    # the locked 3-freckle triangle, left cheek (viewer's left)
    for fx, fy in [(-88, 428), (-66, 428), (-77, 446)]:
        ellipse(cx + fx, fy, 6, 6, COPPER_D)
    # mouth by mood
    if mood == "wow":
        ellipse(cx, 492, 26, 32, (146, 52, 44))
        ellipse(cx, 508, 17, 13, (232, 116, 110))
    elif mood == "wink":
        for x in range(-42, 43):
            y = 496 - int(0.011 * x * x)
            ellipse(cx + x, y, 5, 5, (146, 52, 44))
    else:
        for x in range(-46, 47):
            y = 500 - int(0.013 * x * x)
            ellipse(cx + x, y, 6, 6, (146, 52, 44))
    # red scarf, always knotted centre-front
    rect(cx - 112, 536, cx + 112, 592, RED)
    rect(cx - 112, 576, cx + 112, 592, (178, 34, 38))
    tri(cx - 40, 592, cx + 44, 592, cx + 44, 706, RED)
    tri(cx - 40, 592, cx - 40, 706, cx + 44, 706, RED)
    rect(cx - 40, 682, cx + 44, 706, (178, 34, 38))
    ellipse(cx + 2, 588, 24, 18, (178, 34, 38))


def render(path):
    rect(0, 0, W, H, CREAM)
    for i, c in enumerate(PANELS):
        rect(24 + i * 392, 24, 392 + i * 392, 776, c)
    for i, mood in enumerate(["smile", "wow", "wink"]):
        pip(208 + i * 392, mood)
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    assert 1 <= len(ENTRY) <= 1000, len(ENTRY)
    for target in ("/output/entry.txt", os.path.join(here, "out", "entry.txt")):
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "w", encoding="utf-8") as f:
                f.write(ENTRY)
        except OSError:
            pass
    os.makedirs(os.path.join(here, "screenshots"), exist_ok=True)
    render(os.path.join(here, "screenshots", "01-locked-character.png"))
    print(f"entry: {len(ENTRY)} chars, {len(ENTRY.encode())} bytes")


if __name__ == "__main__":
    main()
