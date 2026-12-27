import math
import os
import struct
import zlib

W, H = 600, 800
px = bytearray(W * H * 3)

FONT = {
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
}


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i:i + 3] = bytes(color)
        else:
            for c in range(3):
                px[i + c] = int(px[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x1, y1, x2, y2, color, alpha=1.0):
    for y in range(max(0, y1), min(H, y2)):
        for x in range(max(0, x1), min(W, x2)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        span = int(rx * math.sqrt(max(0.0, 1 - t * t)))
        for x in range(max(0, cx - span), min(W, cx + span + 1)):
            blend(x, y, color, alpha)


def capsule(x1, y1, x2, y2, r, color, alpha=1.0):
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    for y in range(max(0, min(y1, y2) - r), min(H, max(y1, y2) + r + 1)):
        for x in range(max(0, min(x1, x2) - r), min(W, max(x1, x2) + r + 1)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            ddx, ddy = x - (x1 + t * dx), y - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                blend(x, y, color, alpha)


def text(word, cx, y, scale, color):
    width = len(word) * 6 * scale - scale
    x = cx - width // 2
    for ch in word:
        for row, line in enumerate(FONT[ch]):
            for col, bit in enumerate(line):
                if bit == '1':
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale, color)
        x += 6 * scale


def draw():
    for y in range(H):
        t = y / H
        color = (int(38 + 70 * t), int(52 + 55 * t), int(92 + 40 * t))
        px[y * W * 3:(y + 1) * W * 3] = bytes(color) * W
    ellipse(300, 360, 320, 300, (255, 190, 100), 0.16)
    # building shell
    rect(35, 55, 565, 730, (16, 92, 96))
    rect(35, 55, 565, 78, (240, 178, 84))
    # sign board
    rect(55, 88, 545, 185, (252, 240, 210))
    rect(55, 88, 545, 98, (214, 64, 64))
    text('GOLDFISH', 300, 108, 9, (14, 84, 92))
    # tank glass with water gradient
    for y in range(205, 700):
        t = (y - 205) / 495
        rect(60, y, 540, y + 1, (int(38 + 30 * t), int(150 - 45 * t), int(190 - 35 * t)))
    # seaweed and gravel
    for bx in (95, 130, 470, 505):
        for i in range(9):
            capsule(bx + int(14 * math.sin(i)), 690 - i * 34,
                    bx + int(14 * math.sin(i + 1)), 656 - i * 34, 11, (34, 150, 92), 0.85)
    for cx, cy, r in ((100, 682, 26), (165, 692, 30), (240, 684, 26), (320, 693, 30),
                      (395, 684, 26), (465, 692, 28), (520, 682, 22)):
        ellipse(cx, cy, r, 16, (238, 205, 150))
    # huge goldfish
    ellipse(155, 430, 78, 118, (244, 120, 40))
    ellipse(118, 345, 58, 82, (252, 150, 55))
    ellipse(118, 520, 58, 82, (252, 150, 55))
    ellipse(320, 435, 205, 138, (250, 138, 38))
    ellipse(345, 405, 180, 112, (255, 166, 62))
    ellipse(365, 478, 150, 72, (255, 196, 105), 0.85)
    ellipse(300, 330, 92, 42, (244, 120, 40), 0.9)
    ellipse(355, 540, 70, 34, (244, 120, 40), 0.9)
    for x in (255, 320, 385):
        capsule(x, 345, x - 28, 525, 9, (224, 100, 30), 0.55)
    ellipse(468, 408, 27, 27, (255, 255, 255))
    ellipse(472, 408, 14, 14, (30, 30, 40))
    ellipse(477, 402, 5, 5, (255, 255, 255))
    capsule(505, 462, 532, 452, 7, (190, 76, 28))
    capsule(505, 462, 532, 474, 7, (190, 76, 28))
    ellipse(438, 462, 34, 24, (255, 150, 130), 0.65)
    # bubbles
    for cx, cy, r in ((515, 300, 15), (492, 262, 11), (522, 228, 8), (105, 255, 10), (85, 300, 7)):
        ellipse(cx, cy, r, r, (220, 245, 255), 0.5)
        ellipse(cx - r // 3, cy - r // 3, max(2, r // 4), max(2, r // 4), (255, 255, 255), 0.8)
    # glass shine
    capsule(120, 690, 300, 215, 26, (255, 255, 255), 0.13)
    capsule(210, 690, 365, 230, 13, (255, 255, 255), 0.16)
    rect(60, 205, 540, 216, (180, 235, 250), 0.75)
    # arched red door, bottom right, plaque 7
    rect(428, 560, 548, 730, (196, 48, 48))
    ellipse(488, 560, 60, 60, (196, 48, 48))
    rect(442, 575, 534, 730, (220, 66, 56))
    ellipse(488, 575, 46, 46, (220, 66, 56))
    ellipse(522, 655, 9, 9, (252, 214, 110))
    rect(452, 500, 524, 568, (252, 240, 210))
    text('7', 488, 508, 8, (14, 84, 92))
    # warm lanterns flanking the sign
    for cx in (70, 530):
        capsule(cx, 55, cx, 92, 4, (60, 44, 40))
        ellipse(cx, 112, 20, 26, (255, 176, 72))
        ellipse(cx, 112, 11, 16, (255, 222, 150))
    # pavement
    rect(0, 730, W, H, (92, 84, 96))
    rect(0, 730, W, 742, (150, 140, 150))
    for x in range(0, W, 100):
        capsule(x, 742, x - 24, 800, 4, (70, 64, 76))


def png_bytes():
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')


def main():
    draw()
    data = png_bytes()
    targets = []
    env_dir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if env_dir:
        targets.append(os.path.join(env_dir, 'entry.png'))
    targets.extend(['/output/entry.png', 'output/entry.png',
                    os.path.join(os.path.dirname(os.path.abspath(__file__)), 'entry.png')])
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as fh:
                fh.write(data)
        except OSError:
            continue


if __name__ == '__main__':
    main()
