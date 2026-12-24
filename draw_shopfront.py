#!/usr/bin/env python3
"""Draw the FRESH TAKES toaster shopfront.

Original program-drawn illustration. Everything is drawn with PIL shapes
at 1200x1600 (2x), then downscaled to the 600x800 entry.png so edges
stay clean. Build-time only; main.py never imports PIL.

Run:  python3 draw_shopfront.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 1600  # 2x supersample of the 600x800 deliverable
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

INK = (74, 38, 24)          # warm dark brown outline
CREAM = (255, 246, 224)
RED = (184, 50, 42)
RED_DARK = (140, 34, 30)
AMBER = (255, 190, 84)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansDisplay-ExtraBold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-ExtraBold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def v_gradient(size, stops):
    """Vertical gradient; stops = [(pos0..1, rgb), ...]."""
    w, h = size
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                px[0, y] = lerp(c0, c1, (t - p0) / max(p1 - p0, 1e-6))
                break
        else:
            px[0, y] = stops[-1][1]
    return col.resize((w, h))


def rounded_mask(size, box, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(box, radius, fill=255)
    return mask


def paste_masked(base, layer, mask):
    base.paste(layer, (0, 0), mask)


def fit_font(draw, text, max_w, start):
    size = start
    while size > 20:
        f = font(size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 6
    return font(size)


def centred_text(draw, cx, cy, text, f, fill):
    box = draw.textbbox((0, 0), text, font=f)
    draw.text((cx - (box[2] - box[0]) / 2 - box[0],
               cy - (box[3] - box[1]) / 2 - box[1]), text, font=f, fill=fill)


def toast_slice(img, box, crust, crumb_top, crumb_bot, seed):
    """One loaf slice: crust rim, gradient crumb, a few toasted speckles."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 190, fill=crust, outline=INK, width=10)
    inset = 42
    inner = (x0 + inset, y0 + inset, x1 - inset, y1 - inset)
    grad = v_gradient((W, H), [(0.0, crumb_top), (1.0, crumb_bot)])
    paste_masked(img, grad, rounded_mask((W, H), inner, 155))
    d = ImageDraw.Draw(img)
    rng = random.Random(seed)
    for _ in range(24):
        sx = rng.uniform(inner[0] + 30, inner[2] - 30)
        sy = rng.uniform(inner[1] + 30, inner[3] - 30)
        r = rng.uniform(4, 9)
        tone = lerp(crumb_bot, crust, rng.uniform(0.10, 0.28))
        d.ellipse((sx - r, sy - r * 0.7, sx + r, sy + r * 0.7), fill=tone)


def draw():
    img = v_gradient((W, H), [
        (0.00, (10, 52, 66)),     # deep dusk teal
        (0.45, (23, 97, 107)),
        (0.78, (64, 140, 138)),
        (0.86, (232, 161, 92)),   # warm horizon glow
        (1.00, (232, 161, 92)),
    ])
    d = ImageDraw.Draw(img, "RGBA")

    # A few quiet stars / dust dots in the upper sky.
    rng = random.Random(7)
    for _ in range(38):
        sx, sy = rng.uniform(30, W - 30), rng.uniform(24, 430)
        r = rng.uniform(2.5, 5.5)
        d.ellipse((sx - r, sy - r, sx + r, sy + r), fill=(255, 240, 200, 130))

    # Pavement.
    pave_top = 1330
    pave = v_gradient((W, H), [(0.0, (146, 114, 96)), (1.0, (102, 78, 68))])
    paste_masked(img, pave, rounded_mask((W, H), (-40, pave_top, W + 40, H + 40), 1))
    d = ImageDraw.Draw(img, "RGBA")
    d.line((0, pave_top, W, pave_top), fill=(60, 42, 36, 255), width=8)
    for y in (1428, 1528):                       # slab joints, widening rows
        d.line((0, y, W, y), fill=(66, 48, 42, 200), width=6)
    for x in (150, 420, 780, 1050):
        d.line((x, pave_top, x - 46, H), fill=(66, 48, 42, 160), width=6)

    # Soft ground shadow under the building.
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((96, 1306, 1120, 1426), fill=(24, 16, 14, 150))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    shadow.filter(ImageFilter.GaussianBlur(26))),
              (0, 0))
    img = img.convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")

    # Toast slices first; the body overlaps their lower halves.
    toast_slice(img, (618, 108, 1012, 660), (146, 74, 28),
                (255, 214, 138), (238, 164, 74), seed=11)   # back slice
    toast_slice(img, (252, 168, 838, 720), (176, 92, 32),
                (255, 230, 168), (247, 185, 85), seed=23)   # front slice
    d = ImageDraw.Draw(img, "RGBA")

    # Toaster body: cream chrome gradient, big rounded top corners.
    body = (128, 566, 1036, 1352)
    body_mask = rounded_mask((W, H), body, 150)
    grad = v_gradient((W, H), [(0.0, (255, 248, 230)), (0.55, (250, 222, 178)),
                               (1.0, (233, 183, 124))])
    paste_masked(img, grad, body_mask)
    # Side shading + a bright highlight band, clipped to the body.
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = ImageDraw.Draw(shade)
    sh.rectangle((body[2] - 120, body[1], body[2], body[3]), fill=(150, 92, 44, 66))
    sh.rectangle((body[0], body[1], body[0] + 54, body[3]), fill=(150, 92, 44, 44))
    sh.rounded_rectangle((196, body[1] + 60, 268, body[3] - 120), 36,
                         fill=(255, 255, 255, 70))
    shade.putalpha(Image.composite(shade.split()[3],
                                   Image.new("L", (W, H), 0), body_mask))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    shade.filter(ImageFilter.GaussianBlur(18))),
              (0, 0))
    img = img.convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(body, 150, outline=INK, width=11)

    # Top slot the toast pops out of.
    d.rounded_rectangle((238, 540, 926, 616), 38, fill=(58, 34, 22),
                        outline=INK, width=8)
    d.rounded_rectangle((268, 558, 896, 596), 19, fill=(30, 18, 12))

    # Sign board on the front toast. Two lines so it reads at thumbnail size.
    sign = (336, 246, 754, 496)
    d.rounded_rectangle((sign[0] + 10, sign[1] + 14, sign[2] + 10, sign[3] + 14),
                        44, fill=(120, 62, 26, 160))          # board shadow
    d.rounded_rectangle(sign, 44, fill=CREAM, outline=RED_DARK, width=12)
    d.rounded_rectangle((sign[0] + 22, sign[1] + 22, sign[2] - 22, sign[3] - 22),
                        32, outline=(232, 161, 92), width=5)
    f_sign = fit_font(d, "FRESH", 356, 168)
    centred_text(d, 545, 322, "FRESH", f_sign, RED_DARK)
    centred_text(d, 545, 448, "TAKES", f_sign, RED_DARK)

    # Side lever with knob (right flank of the toaster).
    d.rounded_rectangle((1052, 700, 1086, 884), 17, fill=(58, 34, 22),
                        outline=INK, width=7)
    d.rectangle((1028, 758, 1072, 792), fill=(90, 56, 36), outline=INK, width=6)
    d.ellipse((1036, 716, 1136, 816), fill=RED, outline=INK, width=9)
    d.ellipse((1062, 738, 1096, 772), fill=(255, 170, 150, 220))

    # Striped awning with a scalloped hem over door and windows.
    awn = (196, 742, 968, 884)
    awn_mask = Image.new("L", (W, H), 0)
    am = ImageDraw.Draw(awn_mask)
    am.rectangle((awn[0], awn[1], awn[2], awn[3] - 34), fill=255)
    scallop = (awn[2] - awn[0]) / 8
    for i in range(8):
        cx = awn[0] + scallop * (i + 0.5)
        am.ellipse((cx - scallop / 2, awn[3] - 68, cx + scallop / 2, awn[3]),
                   fill=255)
    stripes = Image.new("RGB", (W, H), CREAM)
    st = ImageDraw.Draw(stripes)
    stripe_w = (awn[2] - awn[0]) / 8
    for i in range(8):
        if i % 2 == 0:
            st.rectangle((awn[0] + i * stripe_w, awn[1] - 10,
                          awn[0] + (i + 1) * stripe_w, awn[3] + 10), fill=RED)
    paste_masked(img, stripes, awn_mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.line((awn[0], awn[1], awn[2], awn[1]), fill=INK, width=10)
    for i in range(8):  # scallop outlines + warm bulb on each dip
        cx = awn[0] + scallop * (i + 0.5)
        d.arc((cx - scallop / 2, awn[3] - 68, cx + scallop / 2, awn[3]),
              0, 180, fill=INK, width=7)
        d.ellipse((cx - 13, awn[3] - 16, cx + 13, awn[3] + 10),
                  fill=AMBER, outline=INK, width=5)
    d.line((awn[0], awn[1], awn[0], awn[3] - 34), fill=INK, width=9)
    d.line((awn[2], awn[1], awn[2], awn[3] - 34), fill=INK, width=9)

    # Two round glowing windows with cross frames.
    for cx in (330, 834):
        cy, r = 1064, 116
        for rr, tone in ((r, (255, 176, 66)), (int(r * 0.78), (255, 198, 96)),
                         (int(r * 0.52), (255, 222, 140))):
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=tone)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=11)
        d.line((cx - r, cy, cx + r, cy), fill=INK, width=10)
        d.line((cx, cy - r, cx, cy + r), fill=INK, width=10)
        d.ellipse((cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16),
                  outline=(176, 92, 32), width=8)

    # Arched centre door, warm red, with a big clear 7 on a cream plaque.
    door = (452, 918, 712, 1352)
    door_mask = Image.new("L", (W, H), 0)
    dm = ImageDraw.Draw(door_mask)
    dm.rectangle((door[0], door[1] + 130, door[2], door[3]), fill=255)
    dm.pieslice((door[0], door[1], door[2], door[1] + 260), 180, 360, fill=255)
    door_grad = v_gradient((W, H), [(0.0, (205, 66, 52)), (1.0, (150, 38, 34))])
    paste_masked(img, door_grad, door_mask)
    d = ImageDraw.Draw(img, "RGBA")
    d.arc((door[0], door[1], door[2], door[1] + 260), 180, 360, fill=INK, width=11)
    d.line((door[0], door[1] + 130, door[0], door[3]), fill=INK, width=11)
    d.line((door[2], door[1] + 130, door[2], door[3]), fill=INK, width=11)
    d.rounded_rectangle((492, 1180, 672, 1316), 26, outline=(110, 26, 24), width=8)
    d.ellipse((508, 1006, 656, 1154), fill=CREAM, outline=INK, width=9)
    centred_text(d, 582, 1082, "7", font(132), RED_DARK)
    d.ellipse((662, 1172, 700, 1210), fill=(245, 197, 96), outline=INK, width=6)

    # Browning dial, low on the front: one more toaster tell, no words.
    dcx, dcy, dr = 834, 1252, 58
    d.ellipse((dcx - dr, dcy - dr, dcx + dr, dcy + dr),
              fill=(255, 246, 224), outline=INK, width=9)
    for ang in (-120, -60, 0, 60, 120):
        a = math.radians(ang - 90)
        d.line((dcx + (dr - 16) * math.cos(a), dcy + (dr - 16) * math.sin(a),
                dcx + (dr - 4) * math.cos(a), dcy + (dr - 4) * math.sin(a)),
               fill=INK, width=7)
    a = math.radians(-30)
    d.line((dcx, dcy, dcx + (dr - 18) * math.cos(a), dcy + (dr - 18) * math.sin(a)),
           fill=RED, width=11)
    d.ellipse((dcx - 13, dcy - 13, dcx + 13, dcy + 13), fill=INK)

    # Feet and the doorstep.
    for fx in (238, 852):
        d.rounded_rectangle((fx, 1340, fx + 116, 1392), 18,
                            fill=(58, 34, 22), outline=INK, width=7)
    d.rounded_rectangle((428, 1352, 736, 1406), 16, fill=(168, 132, 108),
                        outline=INK, width=8)
    d.line((428, 1378, 736, 1378), fill=(120, 92, 72), width=6)

    return img.resize((600, 800), Image.LANCZOS)


if __name__ == "__main__":
    entry = draw()
    entry.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} {entry.size[0]}x{entry.size[1]} "
          f"{os.path.getsize(OUT)} bytes")
