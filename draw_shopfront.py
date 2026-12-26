#!/usr/bin/env python3
"""Draw the Goldfish shopfront, 600x800 portrait.

The shop sells goldfish, so the building is the tank: a deep teal and
brass frame, one huge orange goldfish behind the glass, the name on
the sign band, the number on a plaque by the door. Drawn at double
size with gradients, glass shine and grain, then downscaled.
Pillow is only needed here, at draw time. main.py copies the PNG.
"""

import math
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1200, 1600  # drawn at 2x, saved at 600x800
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Black.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"

CREAM = (250, 238, 210)
TEAL_DARK = (10, 58, 66)
TEAL = (14, 84, 92)
TEAL_LIGHT = (31, 122, 128)
BRASS = (196, 141, 62)
BRASS_LIGHT = (232, 184, 102)
INK = (16, 40, 44)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(size[1]):
        c = lerp(top, bottom, y / max(1, size[1] - 1))
        for x in range(size[0]):
            px[x, y] = c
    return img


def bez(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def glow(base, cx, cy, r, colour, alpha):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.55))
    base.alpha_composite(layer)


def plant(d, x, base_y, height, sway, colour, width=13):
    for k in range(5):
        dx = (k - 2) * 16
        h = height * (0.72 + 0.09 * k)
        pts = bez((x + dx, base_y), (x + dx + sway * 0.2, base_y - h * 0.4),
                  (x + dx - sway * 0.5, base_y - h * 0.75),
                  (x + dx + sway, base_y - h), 30)
        d.line(pts, fill=colour + (235,), width=max(5, width - k), joint="curve")


def small_fish(img, cx, cy, s, colour, flip=1):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    body = bez((cx - 60 * s * flip, cy), (cx - 20 * s * flip, cy - 34 * s),
               (cx + 34 * s * flip, cy - 30 * s), (cx + 62 * s * flip, cy), 24)
    body += bez((cx + 62 * s * flip, cy), (cx + 34 * s * flip, cy + 30 * s),
                (cx - 20 * s * flip, cy + 34 * s), (cx - 60 * s * flip, cy), 24)
    tail = [(cx - 58 * s * flip, cy), (cx - 104 * s * flip, cy - 40 * s),
            (cx - 96 * s * flip, cy), (cx - 104 * s * flip, cy + 40 * s)]
    d.polygon(tail, fill=colour + (200,))
    d.polygon(body, fill=colour + (235,))
    d.ellipse([cx + 34 * s * flip - 6 * s, cy - 10 * s,
               cx + 34 * s * flip + 6 * s, cy + 2 * s], fill=INK + (255,))
    img.alpha_composite(layer)


def hero_fish(img):
    """One huge goldfish, head right, filling the tank glass."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = 610, 735  # body centre

    # flowing tail, two translucent fans behind the body
    for spread, alpha in ((300, 150), (235, 190)):
        fan = bez((cx - 300, cy - 30), (cx - 520, cy - spread),
                  (cx - 560, cy - 60), (cx - 470, cy + 40), 36)
        fan += bez((cx - 470, cy + 40), (cx - 560, cy + 150),
                   (cx - 500, cy + spread), (cx - 300, cy + 60), 36)
        d.polygon(fan, fill=(244, 120, 44, alpha))
        for t in (-0.7, -0.35, 0.0, 0.35, 0.7):
            d.line([(cx - 310, cy + 10), (cx - 520, cy + t * spread)],
                   fill=(255, 170, 90, 120), width=7)

    # dorsal and belly fins
    dorsal = bez((cx - 190, cy - 120), (cx - 60, cy - 290),
                 (cx + 150, cy - 282), (cx + 235, cy - 110), 36)
    dorsal += bez((cx + 235, cy - 110), (cx + 60, cy - 150),
                  (cx - 90, cy - 145), (cx - 190, cy - 120), 24)
    d.polygon(dorsal, fill=(238, 102, 34, 215))
    belly = bez((cx - 60, cy + 140), (cx + 30, cy + 300),
                (cx + 190, cy + 272), (cx + 230, cy + 120), 30)
    belly += bez((cx + 230, cy + 120), (cx + 90, cy + 175),
                 (cx - 10, cy + 168), (cx - 60, cy + 140), 20)
    d.polygon(belly, fill=(244, 128, 48, 200))

    # body: teardrop mask filled with an orange gradient
    body = bez((cx - 330, cy + 6), (cx - 210, cy - 185),
               (cx + 130, cy - 205), (cx + 330, cy - 58), 40)
    body += bez((cx + 330, cy - 58), (cx + 385, cy + 10),
                (cx + 330, cy + 95), (cx + 210, cy + 165), 30)
    body += bez((cx + 210, cy + 150), (cx + 20, cy + 200),
                (cx - 220, cy + 180), (cx - 330, cy + 6), 40)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(body, fill=255)
    grad = vgrad(img.size, (255, 166, 66), (226, 82, 26)).convert("RGBA")
    layer.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(layer)

    # pale belly sheen, clipped to the body
    sheen = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    sd.ellipse([cx - 260, cy + 40, cx + 300, cy + 300], fill=(255, 214, 150, 130))
    sheen.putalpha(Image.composite(sheen.split()[3], Image.new("L", img.size, 0), mask))
    layer.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(layer)

    # scale arcs
    scales = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sc = ImageDraw.Draw(scales)
    for row in range(7):
        for col in range(9):
            x = cx - 250 + col * 62 + (31 if row % 2 else 0)
            y = cy - 150 + row * 52
            sc.arc([x, y, x + 66, y + 66], start=15, end=165,
                   fill=(190, 62, 18, 110), width=6)
    scales.putalpha(Image.composite(scales.split()[3], Image.new("L", img.size, 0), mask))
    layer.alpha_composite(scales)
    d = ImageDraw.Draw(layer)

    # gill curve, pectoral fin, eye, mouth
    d.arc([cx + 120, cy - 165, cx + 330, cy + 185], start=95, end=262,
          fill=(176, 54, 16, 220), width=13)
    fin = bez((cx + 95, cy + 55), (cx + 10, cy + 210),
              (cx + 130, cy + 265), (cx + 205, cy + 120), 28)
    fin += bez((cx + 205, cy + 120), (cx + 150, cy + 80),
               (cx + 120, cy + 62), (cx + 95, cy + 55), 16)
    d.polygon(fin, fill=(250, 140, 52, 225))
    d.ellipse([cx + 215, cy - 92, cx + 285, cy - 22], fill=(255, 250, 238, 255))
    d.ellipse([cx + 232, cy - 78, cx + 272, cy - 38], fill=INK + (255,))
    d.ellipse([cx + 240, cy - 72, cx + 254, cy - 58], fill=(255, 255, 255, 255))
    d.arc([cx + 318, cy + 18, cx + 382, cy + 82], start=105, end=245,
          fill=(150, 44, 12, 255), width=11)
    d.line(body + [body[0]], fill=(168, 52, 14, 160), width=6, joint="curve")
    layer = layer.resize((1008, 1344), Image.LANCZOS)
    img.alpha_composite(layer, (168, 150))


def main():
    random.seed(7)
    img = vgrad((W, H), (247, 214, 164), (238, 178, 118)).convert("RGBA")
    d = ImageDraw.Draw(img)

    # low sun and soft clouds behind the building
    glow(img, 985, 235, 190, (255, 226, 160), 200)
    d = ImageDraw.Draw(img)
    d.ellipse([905, 155, 1065, 315], fill=(255, 236, 190, 255))
    for (x, y, s) in ((150, 150, 1.0), (300, 105, 0.7), (1010, 420, 0.8)):
        for dx, dy, r in ((0, 0, 62), (70, 14, 48), (-72, 16, 44)):
            d.ellipse([x + dx * s - r * s, y + dy * s - r * 0.42 * s,
                       x + dx * s + r * s, y + dy * s + r * 0.42 * s],
                      fill=(252, 232, 198, 215))

    for bx, by, bs in ((210, 300, 26), (292, 338, 19), (1006, 352, 22)):
        d.arc([bx - bs, by - bs * 0.55, bx, by + bs * 0.55], start=200, end=340,
              fill=(120, 84, 62, 220), width=6)
        d.arc([bx, by - bs * 0.55, bx + bs, by + bs * 0.55], start=200, end=340,
              fill=(120, 84, 62, 220), width=6)

    # pavement
    pave = vgrad((W, 300), (196, 164, 138), (150, 118, 96)).convert("RGBA")
    img.paste(pave, (0, H - 300))
    d = ImageDraw.Draw(img)
    d.rectangle([0, H - 300, W, H - 288], fill=(120, 92, 70, 255))
    for i in range(7):  # slab joints fanning out
        x_top = 90 + i * 170
        d.line([(x_top, H - 292), (x_top + (i - 3) * 55, H)],
               fill=(128, 100, 78, 255), width=7)
    for y in (H - 205, H - 105):
        d.line([(0, y), (W, y)], fill=(128, 100, 78, 200), width=6)
    # building shadow on the pavement
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([90, 1295, 1130, 1425], fill=(70, 44, 30, 120))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(26)))
    glow(img, 600, 1452, 330, (255, 178, 92), 66)
    d = ImageDraw.Draw(img)

    bx0, bx1 = 135, 1065          # building sides
    sign_y0, sign_y1 = 205, 395   # sign band
    glass_y0, glass_y1 = 395, 1105
    base_y1 = 1345                # plinth bottom

    # cornice and finials
    d.rounded_rectangle([bx0 - 26, sign_y0 - 42, bx1 + 26, sign_y0 + 6],
                        radius=16, fill=BRASS + (255,))
    d.rectangle([bx0 - 26, sign_y0 - 10, bx1 + 26, sign_y0 + 6], fill=(150, 104, 44, 255))
    for fx in (bx0 - 6, (bx0 + bx1) // 2, bx1 + 6):
        d.ellipse([fx - 24, sign_y0 - 92, fx + 24, sign_y0 - 44], fill=BRASS_LIGHT + (255,))
        d.rectangle([fx - 6, sign_y0 - 48, fx + 6, sign_y0 - 38], fill=BRASS + (255,))

    # sign band with the shop name
    sign = vgrad((bx1 - bx0, sign_y1 - sign_y0), TEAL_LIGHT, TEAL_DARK).convert("RGBA")
    img.paste(sign, (bx0, sign_y0))
    d = ImageDraw.Draw(img)
    d.rectangle([bx0, sign_y0, bx1, sign_y1], outline=INK + (255,), width=8)
    d.rectangle([bx0 + 18, sign_y0 + 18, bx1 - 18, sign_y1 - 18],
                outline=BRASS_LIGHT + (255,), width=5)
    font = ImageFont.truetype(SERIF, 128)
    word = "GOLDFISH"
    spacing = 14
    widths = [d.textlength(ch, font=font) for ch in word]
    total = sum(widths) + spacing * (len(word) - 1)
    x = (W - total) / 2
    for ch, wch in zip(word, widths):
        d.text((x + 4, sign_y0 + 44), ch, font=font, fill=(6, 34, 38, 255))
        d.text((x, sign_y0 + 40), ch, font=font, fill=CREAM + (255,))
        x += wch + spacing

    # tank frame posts
    d.rectangle([bx0, glass_y0, bx1, base_y1], fill=TEAL_DARK + (255,))
    gx0, gx1 = bx0 + 42, bx1 - 42
    # water
    water = vgrad((gx1 - gx0, glass_y1 - glass_y0), (64, 168, 170), (10, 92, 104))
    img.paste(water.convert("RGBA"), (gx0, glass_y0 + 26))
    d = ImageDraw.Draw(img)
    gy0, gy1 = glass_y0 + 26, glass_y1
    # light rays through the water
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    for rx in (300, 520, 760):
        rd.polygon([(rx, gy0), (rx + 130, gy0), (rx - 60, gy1), (rx - 190, gy1)],
                   fill=(220, 250, 240, 42))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    # waterline wave
    wave = [(gx0 + i * 8, gy0 + 16 + 9 * math.sin(i / 4.2)) for i in range((gx1 - gx0) // 8)]
    d.line(wave, fill=(215, 248, 240, 220), width=7, joint="curve")

    # gravel bed
    for _ in range(260):
        x = random.uniform(gx0 + 16, gx1 - 16)
        y = random.uniform(gy1 - 88, gy1 - 14)
        r = random.uniform(9, 24)
        c = random.choice([(222, 198, 158), (196, 168, 128), (238, 220, 182), (170, 150, 118)])
        d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.55], fill=c + (255,))
    # two smooth river stones among the gravel
    for sx, sy, sr in ((430, gy1 - 62, 58), (760, gy1 - 54, 44)):
        d.ellipse([sx - sr, sy - sr * 0.62, sx + sr, sy + sr * 0.62],
                  fill=(150, 158, 152, 255))
        d.ellipse([sx - sr * 0.55, sy - sr * 0.5, sx + sr * 0.2, sy - sr * 0.05],
                  fill=(186, 194, 186, 255))

    # plants at both ends of the tank
    plant(d, gx0 + 78, gy1 - 60, 520, 46, (24, 128, 84))
    plant(d, gx0 + 150, gy1 - 60, 380, -38, (36, 150, 96), width=11)
    plant(d, gx1 - 84, gy1 - 60, 470, -44, (24, 128, 84))
    plant(d, gx1 - 168, gy1 - 60, 320, 34, (44, 162, 104), width=11)

    small_fish(img, 380, 505, 0.8, (250, 196, 84), flip=1)
    small_fish(img, 905, 520, 0.7, (244, 140, 70), flip=-1)
    small_fish(img, 330, 930, 0.55, (252, 214, 120), flip=1)
    hero_fish(img)
    d = ImageDraw.Draw(img)

    # bubbles rising from the hero's mouth
    for bx, by, r in ((972, 668, 16), (946, 596, 12), (978, 528, 19),
                      (940, 458, 11), (300, 470, 11), (262, 400, 9)):
        d.ellipse([bx - r, by - r, bx + r, by + r], outline=(230, 252, 248, 235), width=5)
        d.ellipse([bx - r * 0.45, by - r * 0.55, bx - r * 0.05, by - r * 0.15],
                  fill=(255, 255, 255, 220))

    # glass shine, two soft diagonal streaks
    shine = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    sd.polygon([(300, gy0), (470, gy0), (250, gy1), (120, gy1)], fill=(255, 255, 255, 46))
    sd.polygon([(560, gy0), (640, gy0), (420, gy1), (360, gy1)], fill=(255, 255, 255, 34))
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).rectangle([gx0, gy0, gx1, gy1], fill=255)
    shine.putalpha(Image.composite(shine.split()[3], Image.new("L", (W, H), 0), clip))
    img.alpha_composite(shine.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)

    # brass frame trim and rivets
    d.rectangle([bx0, glass_y0, bx1, glass_y1], outline=BRASS + (255,), width=10)
    d.rectangle([gx0, gy0, gx1, gy1], outline=(8, 44, 50, 255), width=6)
    for rx in range(bx0 + 30, bx1, 92):
        d.ellipse([rx - 8, glass_y0 + 8, rx + 8, glass_y0 + 24], fill=BRASS_LIGHT + (255,))

    # plinth, arched door, number plaque
    plinth = vgrad((bx1 - bx0, base_y1 - glass_y1), TEAL, TEAL_DARK).convert("RGBA")
    img.paste(plinth, (bx0, glass_y1))
    d = ImageDraw.Draw(img)
    d.rectangle([bx0, glass_y1, bx1, base_y1], outline=INK + (255,), width=8)
    d.rectangle([bx0, glass_y1, bx1, glass_y1 + 16], fill=BRASS + (255,))
    door_cx, door_w, door_top = 600, 196, glass_y1 + 30
    for grow, colour in ((16, BRASS), (0, (168, 62, 40))):
        hw = door_w // 2 + grow
        d.pieslice([door_cx - hw, door_top - grow, door_cx + hw,
                    door_top + 2 * hw - grow], start=180, end=360,
                   fill=colour + (255,))
        d.rectangle([door_cx - hw, door_top + hw - grow, door_cx + hw, base_y1],
                    fill=colour + (255,))
    glow(img, door_cx, door_top + 92, 86, (255, 196, 96), 190)
    d = ImageDraw.Draw(img)
    d.ellipse([door_cx - 52, door_top + 40, door_cx + 52, door_top + 144],
              fill=(255, 214, 130, 255), outline=BRASS + (255,), width=9)
    d.line([(door_cx, door_top + 40), (door_cx, door_top + 144)], fill=BRASS + (255,), width=7)
    d.line([(door_cx - 52, door_top + 92), (door_cx + 52, door_top + 92)],
           fill=BRASS + (255,), width=7)
    d.ellipse([door_cx + 56, base_y1 - 78, door_cx + 80, base_y1 - 54],
              fill=BRASS_LIGHT + (255,))
    # the number, big, on a cream plaque right of the door
    px, py, pr = 792, glass_y1 + 104, 74
    d.ellipse([px - pr - 10, py - pr - 10, px + pr + 10, py + pr + 10], fill=BRASS + (255,))
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=CREAM + (255,))
    num_font = ImageFont.truetype(SANS, 118)
    d.text((px, py + 4), "7", font=num_font, fill=TEAL_DARK + (255,), anchor="mm")
    # small round window left of the door, lit
    wx, wy = 408, glass_y1 + 104
    glow(img, wx, wy, 80, (255, 196, 96), 170)
    d = ImageDraw.Draw(img)
    d.ellipse([wx - 62, wy - 62, wx + 62, wy + 62], fill=(255, 214, 130, 255),
              outline=BRASS + (255,), width=10)
    d.line([(wx, wy - 62), (wx, wy + 62)], fill=BRASS + (255,), width=7)
    d.line([(wx - 62, wy), (wx + 62, wy)], fill=BRASS + (255,), width=7)
    # step stone
    d.rounded_rectangle([door_cx - 150, base_y1, door_cx + 150, base_y1 + 34],
                        radius=12, fill=(168, 138, 110, 255), outline=(120, 94, 70, 255), width=5)

    # lanterns hanging from the sign corners
    for lx in (bx0 + 8, bx1 - 8):
        d.line([(lx, sign_y1), (lx, sign_y1 + 66)], fill=INK + (255,), width=7)
        glow(img, lx, sign_y1 + 112, 74, (255, 190, 92), 185)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([lx - 34, sign_y1 + 66, lx + 34, sign_y1 + 158],
                            radius=16, fill=(255, 206, 116, 255),
                            outline=INK + (255,), width=7)
        d.polygon([(lx - 44, sign_y1 + 70), (lx, sign_y1 + 34), (lx + 44, sign_y1 + 70)],
                  fill=TEAL_DARK + (255,))

    # plant pots on the pavement
    for pot_x in (212, 988):
        for k in range(6):
            ang = -math.pi / 2 + (k - 2.5) * 0.42
            ex = pot_x + 96 * math.cos(ang)
            ey = 1338 + 96 * math.sin(ang)
            d.line([(pot_x, 1338), (ex, ey)], fill=(30, 122, 74, 255), width=15)
            d.ellipse([ex - 26, ey - 16, ex + 26, ey + 16], fill=(44, 150, 88, 255))
        d.polygon([(pot_x - 62, 1332), (pot_x + 62, 1332),
                   (pot_x + 44, 1424), (pot_x - 44, 1424)], fill=(178, 92, 56, 255))
        d.rectangle([pot_x - 70, 1312, pot_x + 70, 1342], fill=(196, 108, 66, 255),
                    outline=(140, 66, 38, 255), width=5)

    # grain and vignette so it does not read as flat vector
    noise = Image.effect_noise((W, H), 26).convert("L")
    speckle = Image.new("RGBA", (W, H), (255, 244, 224, 255))
    speckle.putalpha(noise.point(lambda v: 12 if v > 170 else 0))
    img.alpha_composite(speckle)
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-300, -240, W + 300, H + 240], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(200))
    dark = Image.new("RGBA", (W, H), (52, 30, 20, 255))
    dark.putalpha(vig.point(lambda v: int((255 - v) * 0.38)))
    img.alpha_composite(dark)

    out = img.convert("RGB").resize((600, 800), Image.LANCZOS)
    out.save("entry.png", optimize=True)
    print("wrote entry.png 600x800")


if __name__ == "__main__":
    main()
