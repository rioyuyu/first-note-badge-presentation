#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 rioyuyu
"""FIRST NOTE: Badge Presentation Sprint - entry renderer.

Writes one 1024x1024 PNG to /output/entry.png: a screenshot-style
presentation of the FIRST NOTE stamp in the Detail Passport section of a
SYMPHONY Prelude profile page, with the entrant's name, Prelude Pass number
and personal 8-note melody legible.

Standard library only (zlib for the PNG deflate stream). Deterministic:
no clock, no randomness, no environment input other than the output dir.
"""
import math
import os
import zlib

OUT = 1024
S = 2
D = OUT * S
STRIDE = D * 3

OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
OUT_FILE = os.path.join(OUT_DIR, "entry.png")

# ---------------------------------------------------------------- palette
BG_TOP = (11, 14, 27)
BG_BOT = (20, 26, 47)
GLOW = (92, 74, 200)
CARD = (23, 29, 48)
CARD_EDGE = (49, 61, 92)
PANEL = (29, 36, 58)
PANEL_EDGE = (52, 65, 99)
INK = (11, 15, 26)
GOLD = (231, 180, 84)
GOLD_LT = (246, 216, 146)
GOLD_DK = (168, 122, 48)
TXT = (241, 246, 253)
TXT2 = (152, 167, 198)
TXT3 = (105, 119, 151)


def color_of(row, col):
    return (row, col, 0)


# ---------------------------------------------------------------- primitives
def fill_poly(buf, pts, col):
    n = len(pts)
    ys = [p[1] for p in pts]
    y0 = int(math.floor(min(ys)))
    y1 = int(math.ceil(max(ys)))
    if y0 < 0:
        y0 = 0
    if y1 > D - 1:
        y1 = D - 1
    col3 = bytes(col)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        j = n - 1
        for i in range(n):
            yi = pts[i][1]
            yj = pts[j][1]
            if (yi <= yc) != (yj <= yc):
                xi = pts[i][0]
                xj = pts[j][0]
                xs.append(xi + (yc - yi) * (xj - xi) / (yj - yi))
            j = i
        if len(xs) < 2:
            continue
        xs.sort()
        base = y * STRIDE
        for k in range(0, len(xs) - 1, 2):
            a = int(math.floor(xs[k] + 0.5))
            b = int(math.ceil(xs[k + 1] - 0.5))
            if a < 0:
                a = 0
            if b > D:
                b = D
            if b > a:
                buf[base + a * 3:base + b * 3] = col3 * (b - a)


def fill_disc(buf, cx, cy, r, col):
    y0 = int(math.floor(cy - r))
    y1 = int(math.ceil(cy + r))
    if y0 < 0:
        y0 = 0
    if y1 > D - 1:
        y1 = D - 1
    col3 = bytes(col)
    rr = r * r
    for y in range(y0, y1 + 1):
        dy = y + 0.5 - cy
        t = rr - dy * dy
        if t <= 0:
            continue
        dx = math.sqrt(t)
        a = int(math.floor(cx - dx + 0.5))
        b = int(math.ceil(cx + dx - 0.5))
        if a < 0:
            a = 0
        if b > D:
            b = D
        if b > a:
            base = y * STRIDE
            buf[base + a * 3:base + b * 3] = col3 * (b - a)


def ring(buf, cx, cy, rx, ry, w, col, a0=0.0, a1=360.0, n=96):
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    stroke(buf, pts, w, col)


def stroke(buf, pts, w, col):
    hw = w * 0.5
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        dx = x2 - x1
        dy = y2 - y1
        L = math.hypot(dx, dy)
        if L < 1e-9:
            continue
        nx = -dy / L * hw
        ny = dx / L * hw
        fill_poly(buf, [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                        (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col)
    for x, y in pts:
        fill_disc(buf, x, y, hw, col)


def round_rect(buf, x0, y0, x1, y1, r, col, n=10):
    pts = []
    for i in range(n + 1):
        a = math.radians(180 + 90 * i / n)
        pts.append((x0 + r + r * math.cos(a), y0 + r + r * math.sin(a)))
    for i in range(n + 1):
        a = math.radians(270 + 90 * i / n)
        pts.append((x1 - r + r * math.cos(a), y0 + r + r * math.sin(a)))
    for i in range(n + 1):
        a = math.radians(0 + 90 * i / n)
        pts.append((x1 - r + r * math.cos(a), y1 - r + r * math.sin(a)))
    for i in range(n + 1):
        a = math.radians(90 + 90 * i / n)
        pts.append((x0 + r + r * math.cos(a), y1 - r + r * math.sin(a)))
    fill_poly(buf, pts, col)


# ---------------------------------------------------------------- png writer
def write_png(path, width, height, rgb):
    raw = bytearray()
    step = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * step:(y + 1) * step]
    def chunk(tag, data):
        return (len(data).to_bytes(4, "big") + tag + data
                + (zlib.crc32(tag + data) & 0xFFFFFFFF).to_bytes(4, "big"))
    ihdr = (width.to_bytes(4, "big") + height.to_bytes(4, "big")
            + bytes([8, 2, 0, 0, 0]))
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---------------------------------------------------------------- font
def _a(cx, cy, rx, ry, a0, a1, n=14):
    out = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        out.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
    return out


def _el(cx, cy, rx, ry, n=24):
    return _a(cx, cy, rx, ry, 0.0, 360.0, n)


def _g(adv, *polys):
    return (adv, list(polys))


F = {}
F[" "] = _g(0.42)
F["."] = _g(0.30, [(0.15, 0.055), (0.15, 0.055)])
F["\u00b7"] = _g(0.40, [(0.20, 0.52), (0.20, 0.52)])
F["-"] = _g(0.54, [(0.10, 0.45), (0.44, 0.45)])
F["/"] = _g(0.50, [(0.08, 0.0), (0.42, 1.0)])
F[":"] = _g(0.30, [(0.15, 0.12), (0.15, 0.12)], [(0.15, 0.62), (0.15, 0.62)])
F["@"] = _g(0.98, _el(0.40, 0.50, 0.32, 0.50, 30), _el(0.36, 0.44, 0.12, 0.16, 20),
           [(0.48, 0.28), (0.58, 0.28), (0.58, 0.62)])
F["A"] = _g(0.66, [(0.08, 0.0), (0.33, 1.0), (0.58, 0.0)], [(0.17, 0.36), (0.49, 0.36)])
F["B"] = _g(0.68, [(0.12, 0.0), (0.12, 1.0)],
           _a(0.12, 0.755, 0.34, 0.245, 90, -90),
           _a(0.12, 0.255, 0.38, 0.255, 90, -90))
F["C"] = _g(0.68, _a(0.33, 0.50, 0.30, 0.50, 52, 308, 22))
F["D"] = _g(0.72, [(0.12, 0.0), (0.12, 1.0)], _a(0.12, 0.50, 0.48, 0.50, 90, -90, 22))
F["E"] = _g(0.64, [(0.12, 0.0), (0.12, 1.0), (0.56, 1.0)], [(0.12, 0.52), (0.50, 0.52)],
           [(0.12, 0.0), (0.56, 0.0)])
F["F"] = _g(0.62, [(0.12, 0.0), (0.12, 1.0), (0.56, 1.0)], [(0.12, 0.52), (0.48, 0.52)])
F["G"] = _g(0.74, _a(0.33, 0.50, 0.30, 0.50, 52, 340, 24),
           [(0.63, 0.42), (0.63, 0.42)], [(0.45, 0.42), (0.63, 0.42)],
           [(0.63, 0.42), (0.63, 0.26)])
F["H"] = _g(0.70, [(0.12, 0.0), (0.12, 1.0)], [(0.58, 0.0), (0.58, 1.0)],
           [(0.12, 0.50), (0.58, 0.50)])
F["I"] = _g(0.30, [(0.15, 0.0), (0.15, 1.0)])
F["J"] = _g(0.62, [(0.46, 1.0), (0.46, 0.22)] + _a(0.24, 0.22, 0.22, 0.22, 0, -90, 12))
F["K"] = _g(0.66, [(0.12, 0.0), (0.12, 1.0)], [(0.12, 0.54), (0.26, 0.54)],
           [(0.26, 0.54), (0.58, 1.0)], [(0.26, 0.54), (0.60, 0.0)])
F["L"] = _g(0.60, [(0.12, 1.0), (0.12, 0.0), (0.54, 0.0)])
F["M"] = _g(0.94, [(0.08, 0.0), (0.08, 1.0), (0.47, 0.30), (0.86, 1.0), (0.86, 0.0)])
F["N"] = _g(0.72, [(0.12, 0.0), (0.12, 1.0), (0.62, 0.0), (0.62, 1.0)])
F["O"] = _g(0.76, _el(0.38, 0.50, 0.30, 0.50, 30))
F["P"] = _g(0.66, [(0.12, 0.0), (0.12, 1.0)], _a(0.12, 0.745, 0.36, 0.255, 90, -90))
F["Q"] = _g(0.76, _el(0.38, 0.50, 0.30, 0.50, 30), [(0.48, 0.20), (0.70, -0.06)])
F["R"] = _g(0.68, [(0.12, 0.0), (0.12, 1.0)], _a(0.12, 0.745, 0.36, 0.255, 90, -90),
           [(0.44, 0.49), (0.64, 0.0)])
F["S"] = _g(0.66, [(0.56, 0.84), (0.49, 0.95), (0.33, 1.0), (0.16, 0.96), (0.09, 0.84),
                   (0.11, 0.71), (0.19, 0.61), (0.35, 0.53), (0.48, 0.45), (0.56, 0.34),
                   (0.55, 0.18), (0.46, 0.05), (0.29, 0.0), (0.12, 0.03), (0.07, 0.12)])
F["T"] = _g(0.64, [(0.08, 1.0), (0.56, 1.0)], [(0.32, 1.0), (0.32, 0.0)])
F["U"] = _g(0.72, [(0.12, 1.0), (0.12, 0.34)] + _a(0.37, 0.34, 0.25, 0.34, 180, 360, 14)
           + [(0.62, 0.34), (0.62, 1.0)])
F["V"] = _g(0.66, [(0.09, 1.0), (0.33, 0.0), (0.57, 1.0)])
F["W"] = _g(0.98, [(0.06, 1.0), (0.27, 0.0), (0.48, 0.68), (0.69, 0.0), (0.90, 1.0)])
F["X"] = _g(0.68, [(0.12, 1.0), (0.58, 0.0)], [(0.12, 0.0), (0.58, 1.0)])
F["Y"] = _g(0.68, [(0.12, 1.0), (0.34, 0.52), (0.56, 1.0)], [(0.34, 0.52), (0.34, 0.0)])
F["Z"] = _g(0.66, [(0.10, 1.0), (0.56, 1.0), (0.10, 0.0), (0.56, 0.0)])
F["0"] = _g(0.68, _el(0.34, 0.50, 0.25, 0.50, 26))
F["1"] = _g(0.54, [(0.15, 0.78), (0.31, 1.0), (0.31, 0.0)], [(0.12, 0.0), (0.50, 0.0)])
F["2"] = _g(0.66, [(0.09, 0.78), (0.13, 0.92), (0.27, 1.0), (0.44, 1.0), (0.57, 0.90),
                   (0.60, 0.74), (0.54, 0.58), (0.36, 0.38), (0.08, 0.0), (0.60, 0.0)])
F["3"] = _g(0.66, [(0.11, 0.86), (0.19, 0.96), (0.34, 1.0), (0.49, 0.97), (0.57, 0.86),
                   (0.54, 0.70), (0.42, 0.59), (0.26, 0.57), (0.42, 0.51), (0.55, 0.41),
                   (0.59, 0.25), (0.53, 0.10), (0.39, 0.01), (0.23, 0.0), (0.10, 0.05),
                   (0.05, 0.14)])
F["4"] = _g(0.68, [(0.45, 0.0), (0.45, 1.0), (0.07, 0.30), (0.62, 0.30)])
F["5"] = _g(0.66, [(0.56, 1.0), (0.15, 1.0), (0.11, 0.60), (0.29, 0.66), (0.45, 0.60),
                   (0.56, 0.46), (0.58, 0.28), (0.49, 0.09), (0.32, 0.0), (0.15, 0.03),
                   (0.07, 0.12)])
F["6"] = _g(0.66, [(0.54, 0.93), (0.42, 1.0), (0.27, 1.0), (0.15, 0.90), (0.08, 0.70),
                   (0.07, 0.44), (0.11, 0.18), (0.21, 0.03), (0.35, 0.0), (0.49, 0.05),
                   (0.56, 0.19), (0.54, 0.34), (0.43, 0.45), (0.27, 0.46), (0.14, 0.38)])
F["7"] = _g(0.64, [(0.09, 1.0), (0.60, 1.0), (0.27, 0.0)])
F["8"] = _g(0.68, _el(0.34, 0.775, 0.23, 0.225, 22), _el(0.34, 0.235, 0.27, 0.235, 22))
F["9"] = _g(0.66, [(0.13, 0.07), (0.25, 0.0), (0.39, 0.0), (0.52, 0.10), (0.59, 0.30),
                   (0.60, 0.56), (0.55, 0.82), (0.45, 0.97), (0.31, 1.0), (0.17, 0.95),
                   (0.10, 0.81), (0.12, 0.66), (0.23, 0.55), (0.39, 0.54), (0.52, 0.62)])

DOT_CHARS = ". \u00b7:".split()


def text_width(s, cap, track=0.0):
    w = 0.0
    for ch in s:
        g = F.get(ch)
        w += ((g[0] if g else F[" "][0]) * cap) + track
    return w - track if s else 0.0


def draw_text(buf, s, x, by, cap, col, track=0.0, weight=None, align="left"):
    total = text_width(s, cap, track)
    if align == "center":
        x -= total * 0.5
    elif align == "right":
        x -= total
    w = weight if weight is not None else cap * 0.105
    for ch in s:
        g = F.get(ch)
        if g is None:
            g = F[" "]
        for poly in g[1]:
            pts = [(x + gx * cap, by - gy * cap) for gx, gy in poly]
            if len(pts) == 2 and abs(pts[0][0] - pts[1][0]) < 1e-9 and abs(pts[0][1] - pts[1][1]) < 1e-9:
                fill_disc(buf, pts[0][0], pts[0][1], max(w * 0.62, cap * 0.055), col)
            else:
                stroke(buf, pts, w, col)
        x += (g[0] * cap) + track
    return total


# ---------------------------------------------------------------- pen
class Pen:
    """Draws in 1024-unit design space onto the supersampled canvas."""

    def __init__(self, buf):
        self.buf = buf

    def poly(self, pts, col):
        fill_poly(self.buf, [(p[0] * S, p[1] * S) for p in pts], col)

    def disc(self, cx, cy, r, col):
        fill_disc(self.buf, cx * S, cy * S, r * S, col)

    def stroke(self, pts, w, col):
        stroke(self.buf, [(p[0] * S, p[1] * S) for p in pts], w * S, col)

    def ring(self, cx, cy, r, w, col, a0=0.0, a1=360.0, n=96):
        ring(self.buf, cx * S, cy * S, r * S, r * S, w * S, col, a0, a1, n)

    def rrect(self, x0, y0, x1, y1, r, col):
        round_rect(self.buf, x0 * S, y0 * S, x1 * S, y1 * S, r * S, col)

    def frame(self, x0, y0, x1, y1, r, w, col):
        self.rrect(x0, y0, x1, y1, r, col)
        self.rrect(x0 + w, y0 + w, x1 - w, y1 - w, max(0.0, r - w), INK)

    def text(self, s, x, by, cap, col, track=0.0, weight=None, align="left"):
        draw_text(self.buf, s, x * S, by * S, cap * S, col, track * S,
                  None if weight is None else weight * S, align)


# ---------------------------------------------------------------- background
def build_canvas():
    """A 2048x2048 canvas: smooth background upsampled, then crisp art drawn on."""
    base = bytearray(OUT * OUT * 3)
    gx, gy, gr = 512.0, 330.0, 640.0
    for y in range(OUT):
        t = y / (OUT - 1.0)
        br = BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t
        bg = BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t
        bb = BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t
        dy = y + 0.5 - gy
        dy2 = dy * dy
        row = bytearray(OUT * 3)
        for x in range(OUT):
            dx = x + 0.5 - gx
            d2 = dx * dx + dy2
            d = math.sqrt(d2)
            g = 1.0 - d / gr
            if g <= 0.0:
                g = 0.0
            else:
                g = g * g * 0.60
            v = 1.0 - 0.34 * (d2 / 490000.0 if d2 < 490000.0 else 1.0)
            o = x * 3
            r = br * v + GLOW[0] * g
            gg = bg * v + GLOW[1] * g
            b = bb * v + GLOW[2] * g
            row[o] = 255 if r > 255.0 else int(r)
            row[o + 1] = 255 if gg > 255.0 else int(gg)
            row[o + 2] = 255 if b > 255.0 else int(b)
        base[y * OUT * 3:(y + 1) * OUT * 3] = row
    # 2x nearest upsample, done with strided slice copies.
    buf = bytearray(D * STRIDE)
    for y in range(OUT):
        src = base[y * OUT * 3:(y + 1) * OUT * 3]
        out = bytearray(STRIDE)
        for c in range(3):
            ch = src[c::3]
            out[c::6] = ch
            out[c + 3::6] = ch
        off = (2 * y) * STRIDE
        buf[off:off + STRIDE] = out
        buf[off + STRIDE:off + 2 * STRIDE] = out
    return buf


def downsample(buf):
    out = bytearray(OUT * OUT * 3)
    for yo in range(OUT):
        r0 = (2 * yo) * STRIDE
        r1 = r0 + STRIDE
        row = bytearray(OUT * 3)
        for c in range(3):
            a = buf[r0 + c:r0 + STRIDE:6]
            b = buf[r0 + c + 3:r0 + STRIDE:6]
            cc = buf[r1 + c:r1 + STRIDE:6]
            d = buf[r1 + c + 3:r1 + STRIDE:6]
            row[c::3] = bytes((p + q + r + s) >> 2 for p, q, r, s in zip(a, b, cc, d))
        out[yo * OUT * 3:(yo + 1) * OUT * 3] = row
    return out


# ---------------------------------------------------------------- artwork
ENTRANT = "RIO AGUS GUNAWAN"
HANDLE = "@RIOAGUS"
PASS_NO = "NO. 004217"
MELODY = "C4 E4 G4 A4 C5 B4 G4 E4"
SEMIS = [0, 4, 7, 9, 12, 11, 7, 4]
GOLD_MID = (206, 158, 74)
RULE = (44, 54, 82)


HILITE = (62, 76, 112)


def panel(p, x0, y0, x1, y1, r=22):
    p.rrect(x0, y0, x1, y1, r, PANEL_EDGE)
    p.rrect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, r - 1.4, PANEL)
    p.stroke([(x0 + r, y0 + 3.6), (x1 - r, y0 + 3.6)], 1.3, HILITE)


def accent(p, x, cy, h=34.0):
    p.rrect(x, cy - h * 0.5, x + 3.5, cy + h * 0.5, 1.75, GOLD)


def badge(p, cx, cy):
    p.ring(cx, cy, 196.0, 2.5, GOLD_DK)
    p.ring(cx, cy, 189.0, 7.0, GOLD)
    p.disc(cx, cy, 184.0, INK)
    p.ring(cx, cy, 175.0, 1.8, GOLD_DK)

    p.text("SOUNDCHECK", cx, 286, 12.0, GOLD_MID, 5.0, 1.5, "center")

    # beamed quaver mark
    p.stroke([(493.0, 350.0), (503.0, 306.0)], 4.8, GOLD_LT)
    p.disc(487.0, 346.0, 10.5, GOLD_LT)
    p.stroke([(539.0, 341.0), (549.0, 297.0)], 4.8, GOLD_LT)
    p.disc(533.0, 337.0, 10.5, GOLD_LT)
    p.stroke([(500.0, 304.0), (552.0, 296.0)], 10.0, GOLD_LT)

    p.text("FIRST NOTE", cx, 448, 42.0, GOLD_LT, 3.0, 4.2, "center")
    p.stroke([(452.0, 468.0), (572.0, 468.0)], 2.5, GOLD_DK)
    p.text("SYMPHONY PRELUDE", cx, 502, 14.0, GOLD, 5.0, 1.6, "center")


def render():
    buf = build_canvas()
    p = Pen(buf)

    # app bar
    p.poly([(0, 0), (1024, 0), (1024, 92), (0, 92)], (25, 31, 52))
    for dx in (44.0, 70.0, 96.0):
        p.disc(dx, 46.0, 6.5, TXT3)
    p.text("SOUNDCHECK", 956, 54, 17.0, TXT3, 3.0, 1.7, "right")
    p.stroke([(0.0, 92.0), (1024.0, 92.0)], 1.6, PANEL_EDGE)

    # section header
    p.text("DETAIL PASSPORT", 72, 162, 30.0, GOLD, 5.0, 3.0)
    p.text(HANDLE, 956, 164, 21.0, TXT2, 2.5, 2.1, "right")

    badge(p, 512.0, 392.0)

    # name
    p.text(ENTRANT, 512, 676, 54.0, TXT, 3.0, 5.3, "center")
    p.stroke([(392.0, 702.0), (632.0, 702.0)], 2.0, GOLD_DK)

    # Prelude Pass
    panel(p, 72, 722, 952, 816)
    accent(p, 88, 769)
    p.text("PRELUDE PASS", 110, 774, 17.0, TXT3, 4.0, 1.7)
    p.text(PASS_NO, 914, 790, 40.0, TXT, 2.0, 4.0, "right")

    # melody
    panel(p, 72, 832, 952, 966)
    accent(p, 88, 899)
    p.text("MELODY", 110, 872, 17.0, TXT3, 4.0, 1.7)
    xs = [176.0 + i * 96.0 for i in range(8)]
    ys = [894.0 - (s - 4) * 3.2 for s in SEMIS]
    p.stroke([(xs[i], ys[i]) for i in range(8)], 2.0, GOLD_DK)
    for i in range(8):
        p.disc(xs[i], ys[i], 5.5, GOLD)
    for i, tok in enumerate(MELODY.split(" ")):
        p.text(tok, xs[i], 950, 30.0, TXT, 0.0, 3.3, "center")

    return downsample(buf)


def main():
    flat = render()
    size = write_png(OUT_FILE, OUT, OUT, flat)
    print("wrote %s (%d bytes)" % (OUT_FILE, size))


if __name__ == "__main__":
    main()
