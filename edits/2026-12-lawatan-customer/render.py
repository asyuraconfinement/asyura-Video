#!/usr/bin/env python3
"""Render "asyura confinement - on the scenes" edit of the customer-visit clip.

Usage: python3 render.py <input.mov> <output.mp4> [--preview t1,t2,...]

Effects (from EFFECT_REFERENCES.md):
  hook top title  - "asyura confinement" / "on the scenes", pop-in, stays on top
  digital zoom    - punch-in when the fruit hamper is revealed, slow push on the hug
  doodle boil     - hand-drawn hearts & sparkles that wobble around the hamper
  zoom-through cut- fast zoom + radial blur across the main scene cuts
  checklist       - dark UI card ticking off the visit as it happens
  pull-back       - video shrinks into a rounded card on a blurred background at the end
"""
import math
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
YELLOW = (246, 226, 122)
WHITE = (255, 255, 255)
FONT_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"

# ---- timeline (seconds, measured on the source clip) -----------------------
HAMPER_IN = 3.42           # basket swings into frame
DOODLE_IN, DOODLE_OUT = 3.55, 8.70
ZOOM_CUTS = [8.883, 16.55, 24.75]   # cuts that get the zoom-through treatment
ZT_HALF = 0.20                      # seconds each side of the cut
HUG_PUSH = (25.6, 28.6)
CHECK_IN, CHECK_OUT = 16.75, 28.4
CHECK_ITEMS = [("Ziarah mommy Edlin", 17.2), ("short feedback interview", 18.85)]
PULL_START, PULL_END = 28.7, 29.5
TAIL_HOLD = 1.0                     # freeze last frame for this long


def ease_out_back(x, k=1.70158):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def ease_in_out(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_in(x):
    x = min(max(x, 0.0), 1.0)
    return x ** 3


# ---- zoom helpers -----------------------------------------------------------
def zoom(img, s, cx=0.5, cy=0.5):
    if s <= 1.0001:
        return img
    w, h = W / s, H / s
    x0 = min(max(cx * W - w / 2, 0), W - w)
    y0 = min(max(cy * H - h / 2, 0), H - h)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))


def zoom_blur(img, s, strength, cx=0.5, cy=0.5, taps=6):
    if strength <= 0.01:
        return zoom(img, s, cx, cy)
    acc = np.zeros((H, W, 3), np.float32)
    for k in range(taps):
        acc += np.asarray(zoom(img, s * (1 + 0.035 * strength * k), cx, cy), np.float32)
    return Image.fromarray((acc / taps).astype(np.uint8))


# ---- text layers --------------------------------------------------------------
def text_layer(text, font_path, size, fill, shadow=True, tracking=-2):
    font = ImageFont.truetype(font_path, size)
    # measure with manual tracking
    widths = [font.getlength(c) for c in text]
    tw = int(sum(widths) + tracking * (len(text) - 1)) + 40
    asc, desc = font.getmetrics()
    th = asc + desc + 40
    layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = 20
    for c, cw in zip(text, widths):
        d.text((x, 20), c, font=font, fill=fill + (255,))
        x += cw + tracking
    if not shadow:
        return layer
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda a: int(a * 0.55)))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 4))
    out.alpha_composite(layer)
    return out


def paste_center(base, layer, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.01 or scale <= 0.01:
        return
    if abs(scale - 1) > 0.005:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda a: int(a * alpha)))
    base.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


HOOK1 = text_layer("asyura confinement", FONT_BLACK, 90, YELLOW, tracking=-3)
HOOK2 = text_layer("on the scenes", FONT_BOLD, 54, WHITE, tracking=-1)


def top_gradient():
    g = np.zeros((H, W, 4), np.uint8)
    rows = np.clip(1 - np.arange(560) / 560, 0, 1) ** 1.6 * 120
    g[:560, :, 3] = rows[:, None].astype(np.uint8)
    return Image.fromarray(g, "RGBA")


TOP_GRAD = top_gradient()


def draw_hook(canvas, t, fade=1.0):
    a1 = min(max(t / 0.25, 0), 1) * fade
    s1 = 0.6 + 0.4 * ease_out_back(t / 0.45, 1.0)
    paste_center(canvas, HOOK1, W / 2, 160, s1, a1)
    t2 = t - 0.3
    a2 = min(max(t2 / 0.3, 0), 1) * fade
    paste_center(canvas, HOOK2, W / 2, 256 + 24 * (1 - ease_in_out(t2 / 0.35)), 1.0, a2)


# ---- doodle boil --------------------------------------------------------------
def heart_pts(cx, cy, r, n=40):
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        x = 16 * math.sin(a) ** 3
        y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * r / 16, cy + y * r / 16))
    return pts


def star_pts(cx, cy, r):
    pts = []
    for i in range(9):
        a = -math.pi / 2 + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def jitter(pts, amt, rng):
    return [(x + rng.uniform(-amt, amt), y + rng.uniform(-amt, amt)) for x, y in pts]


# (kind, x, y, size, colour, appear offset)
DOODLES = [
    ("heart", 150, 800, 78, (255, 150, 190), 0.00),
    ("star", 945, 540, 66, YELLOW, 0.12),
    ("star", 230, 1060, 34, WHITE, 0.22),
    ("heart", 985, 1230, 44, (255, 150, 190), 0.30),
    ("star", 110, 1300, 40, YELLOW, 0.38),
]


def draw_doodles(canvas, t):
    lt = t - DOODLE_IN
    if lt < 0 or t > DOODLE_OUT + 0.25:
        return
    boil = int(t * 8)                      # redraw 8 times a second
    out = ease_in((t - DOODLE_OUT) / 0.25) if t > DOODLE_OUT else 0
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i, (kind, x, y, r, col, off) in enumerate(DOODLES):
        s = ease_out_back((lt - off) / 0.35, 2.4) * (1 - out)
        if s <= 0.02:
            continue
        rng = random.Random(boil * 31 + i)
        rr = r * s
        pts = heart_pts(x, y, rr) if kind == "heart" else star_pts(x, y, rr)
        pts = jitter(pts, 3.0, rng)
        if kind == "heart":
            d.polygon(pts, fill=col + (110,))
        d.line(pts + [pts[0]], fill=col + (255,), width=max(2, int(7 * s)), joint="curve")
        if kind == "heart":                 # little "pop" strokes
            for k in range(3):
                a = -2.4 + k * 0.55
                p1 = (x + math.cos(a) * rr * 1.35, y - rr * 0.2 + math.sin(a) * rr * 1.35)
                p2 = (x + math.cos(a) * rr * 1.75, y - rr * 0.2 + math.sin(a) * rr * 1.75)
                d.line(jitter([p1, p2], 2.0, rng), fill=col + (255,), width=max(2, int(6 * s)))
    canvas.alpha_composite(layer)


# ---- checklist card -------------------------------------------------------------
F_ITEM = ImageFont.truetype(FONT_SEMI, 36)
F_HEAD = ImageFont.truetype(FONT_BOLD, 24)
CARD_X, CARD_Y = 56, 380
CARD_W = int(max(F_ITEM.getlength(l) for l, _ in CHECK_ITEMS)) + 140
ROW_H = 64
CARD_H = 76 + ROW_H * len(CHECK_ITEMS) + 18


def draw_checklist(canvas, t):
    if t < CHECK_IN or t > CHECK_OUT + 0.3:
        return
    a = min((t - CHECK_IN) / 0.3, 1) * (1 - min(max((t - CHECK_OUT) / 0.3, 0), 1))
    slide = (1 - ease_in_out((t - CHECK_IN) / 0.35)) * -60
    layer = Image.new("RGBA", (CARD_W + 60, CARD_H + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 36, 30 + CARD_W, 36 + CARD_H), 30, fill=(0, 0, 0, 120))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((30, 30, 30 + CARD_W, 30 + CARD_H), 30, fill=(22, 24, 22, 225),
                        outline=(255, 255, 255, 40), width=2)
    d.text((62, 56), "LAWATAN HARI INI", font=F_HEAD, fill=(255, 255, 255, 140))
    for i, (label, tick_t) in enumerate(CHECK_ITEMS):
        y = 30 + 76 + i * ROW_H + 8
        cx, cy, r = 74, y + 22, 17
        p = min(max((t - tick_t) / 0.25, 0), 1)
        if p <= 0:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 110), width=3)
            col = (255, 255, 255, 130)
        else:
            rr = r * ease_out_back(p, 3)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=YELLOW + (255,))
            if p > 0.4:
                d.line([(cx - 8, cy + 1), (cx - 2, cy + 7), (cx + 9, cy - 7)], fill=(22, 24, 22, 255), width=5,
                       joint="curve")
            col = (255, 255, 255, 255)
        d.text((cx + 34, cy - 22), label, font=F_ITEM, fill=col)
    if a < 0.999:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    canvas.alpha_composite(layer, (int(CARD_X - 30 + slide), CARD_Y - 30))


# ---- pull-back end card ---------------------------------------------------------
def pull_back(frame, p):
    if p <= 0:
        return frame.convert("RGBA")
    e = ease_in_out(p)
    s = 1 - 0.26 * e
    bg = frame.resize((W // 6, H // 6), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    bg = bg.resize((W, H), Image.BILINEAR)
    bg = Image.blend(frame, bg, e)
    bg = Image.eval(bg, lambda v: int(v * (1 - 0.45 * e))).convert("RGBA")
    cw, ch = int(W * s), int(H * s)
    card = frame.resize((cw, ch), Image.BILINEAR).convert("RGBA")
    rad = int(54 * e)
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), rad, fill=255)
    card.putalpha(mask)
    cx, cy = W / 2, H / 2 + 120 * e
    x0, y0 = int(cx - cw / 2), int(cy - ch / 2)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 16, x0 + cw, y0 + ch + 16), rad, fill=(0, 0, 0, int(150 * e)))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    bg.alpha_composite(card, (x0, y0))
    return bg


# ---- per-frame composition ------------------------------------------------------
def render_frame(src, t):
    """src: PIL RGB frame of the source at time t (frozen at end for the tail)."""
    # digital zoom: hamper punch-in + slow push on the hug
    s = 1.0
    if HAMPER_IN <= t < 5.6:
        s = 1 + 0.22 * ease_out_back((t - HAMPER_IN) / 0.22, 1.2) * (1 - ease_in_out((t - 5.0) / 0.6))
    if HUG_PUSH[0] <= t:
        s = 1 + 0.14 * ease_in_out((t - HUG_PUSH[0]) / (HUG_PUSH[1] - HUG_PUSH[0]))
    cy = 0.52 if t < 6 else 0.45

    # zoom-through cuts
    zt_s, zt_b = 1.0, 0.0
    for c in ZOOM_CUTS:
        if c - ZT_HALF <= t < c:
            p = (t - (c - ZT_HALF)) / ZT_HALF
            zt_s, zt_b = 1 + 0.9 * ease_in(p), p
        elif c <= t < c + ZT_HALF:
            p = 1 - (t - c) / ZT_HALF
            zt_s, zt_b = 1 + 0.9 * ease_in(p), p
    if zt_b > 0:
        frame = zoom_blur(src, s * zt_s, zt_b * 2.2, 0.5, cy)
    else:
        frame = zoom(src, s, 0.5, cy)

    canvas = pull_back(frame, (t - PULL_START) / (PULL_END - PULL_START))
    canvas.alpha_composite(TOP_GRAD)
    draw_doodles(canvas, t)
    draw_checklist(canvas, t)
    draw_hook(canvas, t)
    return canvas.convert("RGB")


def decode(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf",
           f"fps={FPS},scale={W}:{H}:flags=lanczos,format=rgb24", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    n = W * H * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1).copy()
    p.wait()


def main():
    src, out = sys.argv[1], sys.argv[2]
    preview = None
    if len(sys.argv) > 4 and sys.argv[3] == "--preview":
        preview = [float(x) for x in sys.argv[4].split(",")]

    if preview:
        frames = {}
        want = {round(x * FPS): x for x in preview}
        for i, fr in enumerate(decode(src)):
            if i in want:
                frames[i] = fr
            if i > max(want):
                break
        for i, x in want.items():
            render_frame(frames[i], x).save(f"{out}_{x:05.2f}.png")
        return

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", src, "-map", "0:v", "-map", "1:a",
                            "-af", f"apad=pad_dur={TAIL_HOLD},afade=t=out:st={PULL_END - 0.2}:d={TAIL_HOLD + 0.8}",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                           stdin=subprocess.PIPE)
    i, last = 0, None
    for fr in decode(src):
        enc.stdin.write(render_frame(fr, i / FPS).tobytes())
        last, i = fr, i + 1
        if i % 150 == 0:
            print(f"{i / FPS:.1f}s", flush=True)
    for _ in range(int(TAIL_HOLD * FPS)):
        enc.stdin.write(render_frame(last, i / FPS).tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    print("done", i, "frames")


if __name__ == "__main__":
    main()
