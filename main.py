#!/usr/bin/env python3
"""Draw the cutest puppy, entirely with code, to /output/entry.png.

Pure Python standard library only (math, os, struct, zlib). A tiny
rasterizer -- discs, ellipses, rotated ellipses, scanline polygons, thick
polylines and alpha-blended shapes -- draws a sitting golden puppy with
floppy ears, big shiny eyes, a pink tongue and a red bandana on a warm
pastel background. The scene is rendered supersampled 2x (2048x2048),
downsampled to 1024x1024 for smooth edges, and encoded as PNG by hand.

Run:  python3 main.py        (writes /output/entry.png, <= 1 MiB)
"""

import math
import os
import struct
import zlib

W = H = 1024          # output size
SS = 2                # supersampling factor
IW = IH = W * SS      # internal buffer size (2048x2048)

buf = bytearray(IW * IH * 3)


def _hex(rgb):
    rgb = rgb.lstrip("#")
    return (int(rgb[0:2], 16), int(rgb[2:4], 16), int(rgb[4:6], 16))


# Palette
BG_TOP = _hex("#FFF7EA")
BG_BOTTOM = _hex("#FFDFB6")
SUN = _hex("#FFE9AD")
SHADOW = _hex("#DCA96B")
FUR = _hex("#F0C078")        # head golden
FUR_DARK = _hex("#E9B872")   # body golden
EAR = _hex("#A96F33")        # floppy ears
EAR_IN = _hex("#D9A05B")
CREAM = _hex("#FFF3DC")      # chest / legs / blaze
MUZZLE = _hex("#FFF6E2")
DARK = _hex("#3A2415")       # eyes, nose, mouth
NOSE = _hex("#4A2C17")
BROW = _hex("#8A5A28")
BLUSH = _hex("#F2A0AE")
TONGUE = _hex("#F49FB4")
TONGUE_LINE = _hex("#D96A8A")
BANDANA = _hex("#E4574A")
BANDANA_DARK = _hex("#C74338")
HEART = _hex("#F28BA0")
WHITE = (255, 255, 255)


def span(y, x0, x1, color):
    """Fill a horizontal run on internal row y (internal coords)."""
    if y < 0 or y >= IH:
        return
    x0 = max(0, int(x0))
    x1 = min(IW - 1, int(x1))
    if x1 < x0:
        return
    base = (y * IW + x0) * 3
    n = x1 - x0 + 1
    buf[base:base + n * 3] = bytes(color) * n


def disc(cx, cy, r, color):
    """Filled circle; centre/radius in output coords."""
    cx, cy, r = cx * SS, cy * SS, r * SS
    y0 = max(0, int(cy - r))
    y1 = min(IH - 1, int(cy + r))
    r2 = r * r
    for y in range(y0, y1 + 1):
        dy = y - cy
        dx = math.sqrt(max(0.0, r2 - dy * dy))
        span(y, cx - dx, cx + dx, color)


def blend_disc(cx, cy, r, color, alpha):
    """Filled circle alpha-blended over what is already drawn."""
    cx, cy, r = cx * SS, cy * SS, r * SS
    y0 = max(0, int(cy - r))
    y1 = min(IH - 1, int(cy + r))
    r2 = r * r
    for y in range(y0, y1 + 1):
        dy = y - cy
        dx = math.sqrt(max(0.0, r2 - dy * dy))
        x0 = max(0, int(cx - dx))
        x1 = min(IW - 1, int(cx + dx))
        for x in range(x0, x1 + 1):
            i = (y * IW + x) * 3
            for c in range(3):
                buf[i + c] = int(color[c] * alpha + buf[i + c] * (1.0 - alpha))


def ellipse(cx, cy, rx, ry, color):
    """Filled axis-aligned ellipse; sizes in output coords."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0 = max(0, int(cy - ry))
    y1 = min(IH - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1.0 - t * t))
        span(y, cx - dx, cx + dx, color)


def blend_ellipse(cx, cy, rx, ry, color, alpha):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    y0 = max(0, int(cy - ry))
    y1 = min(IH - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1.0 - t * t))
        x0 = max(0, int(cx - dx))
        x1 = min(IW - 1, int(cx + dx))
        for x in range(x0, x1 + 1):
            i = (y * IW + x) * 3
            for c in range(3):
                buf[i + c] = int(color[c] * alpha + buf[i + c] * (1.0 - alpha))


def poly(points, color):
    """Filled polygon (scanline); points in output coords."""
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0 = max(0, int(min(ys)))
    y1 = min(IH - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], color)


def rot_ellipse(cx, cy, rx, ry, angle_deg, color, n=72):
    """Filled ellipse rotated by angle_deg (clockwise, screen coords)."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x = rx * math.cos(t)
        y = ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    poly(pts, color)


def capsule(x0, y0, x1, y1, width, color):
    """Thick line with round caps; width in output coords."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    steps = max(2, int(length / (width / 3.0)) + 1)
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + dx * t, y0 + dy * t, width / 2.0, color)


def quad_bezier(p0, p1, p2, width, color, steps=24):
    """Thick quadratic bezier curve."""
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        disc(x, y, width / 2.0, color)


def heart(cx, cy, s, color):
    """Small heart; s is roughly its half-width."""
    disc(cx - s * 0.36, cy - s * 0.28, s * 0.40, color)
    disc(cx + s * 0.36, cy - s * 0.28, s * 0.40, color)
    poly([(cx - s * 0.74, cy - s * 0.02),
          (cx + s * 0.74, cy - s * 0.02),
          (cx, cy + s * 0.78)], color)


def sparkle(cx, cy, r, color):
    """Four-point star."""
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    poly(pts, color)


def background():
    for y in range(IH):
        t = y / (IH - 1)
        color = tuple(int(BG_TOP[c] + (BG_BOTTOM[c] - BG_TOP[c]) * t)
                      for c in range(3))
        base = y * IW * 3
        buf[base:base + IW * 3] = bytes(color) * IW


def draw_puppy():
    # Soft sun glow, top right.
    blend_disc(855, 145, 90, SUN, 0.55)
    blend_disc(855, 145, 55, SUN, 0.45)

    # Ground shadow under the puppy.
    blend_ellipse(512, 998, 305, 26, SHADOW, 0.38)

    # Wagging tail, right side (drawn first so the body overlaps its base).
    rot_ellipse(830, 720, 34, 95, -25, FUR_DARK)
    rot_ellipse(858, 640, 24, 60, -25, EAR)

    # Body and chest.
    ellipse(512, 800, 265, 185, FUR_DARK)
    ellipse(512, 812, 165, 140, CREAM)
    # Haunches.
    ellipse(302, 862, 95, 80, FUR_DARK)
    ellipse(722, 862, 95, 80, FUR_DARK)

    # Front legs and paws.
    capsule(420, 830, 420, 950, 96, CREAM)
    capsule(604, 830, 604, 950, 96, CREAM)
    disc(420, 952, 49, CREAM)
    disc(604, 952, 49, CREAM)
    # Toe lines.
    capsule(404, 930, 404, 968, 5, _hex("#D9A05B"))
    capsule(436, 930, 436, 968, 5, _hex("#D9A05B"))
    capsule(588, 930, 588, 968, 5, _hex("#D9A05B"))
    capsule(620, 930, 620, 968, 5, _hex("#D9A05B"))

    # Floppy ears (behind the head).
    rot_ellipse(315, 500, 88, 175, 18, EAR)
    rot_ellipse(330, 512, 54, 128, 18, EAR_IN)
    rot_ellipse(709, 500, 88, 175, -18, EAR)
    rot_ellipse(694, 512, 54, 128, -18, EAR_IN)

    # Head and forehead blaze.
    disc(512, 470, 245, FUR)
    ellipse(512, 318, 135, 95, CREAM)

    # Eyebrows.
    rot_ellipse(408, 402, 34, 10, -12, BROW)
    rot_ellipse(616, 402, 34, 10, 12, BROW)

    # Big shiny eyes.
    disc(408, 468, 44, DARK)
    disc(616, 468, 44, DARK)
    disc(392, 450, 15, WHITE)
    disc(600, 450, 15, WHITE)
    disc(422, 484, 7, WHITE)
    disc(630, 484, 7, WHITE)

    # Muzzle.
    ellipse(512, 585, 135, 88, MUZZLE)

    # Tongue sticking out (under the mouth lines).
    ellipse(512, 656, 42, 55, TONGUE)
    capsule(512, 624, 512, 668, 5, TONGUE_LINE)

    # Nose: soft rounded triangle with a highlight.
    poly([(466, 530), (558, 530), (540, 572), (512, 584), (484, 572)], NOSE)
    disc(495, 540, 10, WHITE)

    # Philtrum and smile.
    capsule(512, 584, 512, 612, 7, NOSE)
    quad_bezier((512, 612), (478, 640), (448, 632), 7, NOSE)
    quad_bezier((512, 612), (546, 640), (576, 632), 7, NOSE)

    # Blushing cheeks.
    blend_disc(348, 578, 46, BLUSH, 0.40)
    blend_disc(676, 578, 46, BLUSH, 0.40)

    # Red bandana around the neck.
    poly([(345, 718), (679, 718), (640, 800), (512, 845), (384, 800)], BANDANA)
    disc(512, 726, 24, BANDANA_DARK)
    for (dx, dy) in [(-110, 745), (110, 745), (-58, 772), (58, 772),
                     (0, 792), (-130, 724), (130, 724)]:
        disc(512 + dx, dy, 9, WHITE)

    # Floating hearts and sparkles.
    heart(178, 218, 26, HEART)
    heart(768, 318, 20, HEART)
    heart(884, 332, 15, HEART)
    sparkle(148, 408, 30, _hex("#F2B705"))
    sparkle(872, 470, 24, _hex("#F2B705"))


def downsample():
    out = bytearray(W * H * 3)
    src = buf
    for y in range(H):
        r0 = (2 * y) * IW * 3
        r1 = (2 * y + 1) * IW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + x * 6
            i1 = r1 + x * 6
            out[o] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) // 4
            out[o + 1] = (src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) // 4
            out[o + 2] = (src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) // 4
            o += 3
    return out


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3] for y in range(H))

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        return out + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    background()
    draw_puppy()
    rgb = downsample()
    size = write_png("/output/entry.png", rgb)
    print(f"wrote /output/entry.png ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
