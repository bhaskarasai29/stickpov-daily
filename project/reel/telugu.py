"""Telugu text for reels. Cairo's toy text API can't shape Telugu conjuncts, so Telugu lines are
rendered with PIL + raqm (proper shaping) into a cached cairo surface and painted like emoji.
Font: ../fonts/NotoSansTelugu-Bold.ttf (SIL OFL)."""
import os, math
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFont
from render import draw_emoji, rrect, fill_stroke, back_out, seg

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "NotoSansTelugu-Bold.ttf")
_fonts, _cache = {}, {}

def _font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    return _fonts[size]

def _surface(s, size, color):
    key = (s, size, color)
    if key not in _cache:
        f = _font(size)
        l, t, r, b = f.getbbox(s)
        w, h = r - l + 8, b - t + 8
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        rgba = tuple(int(255 * v) for v in color[:3]) + (int(255 * (color[3] if len(color) > 3 else 1)),)
        ImageDraw.Draw(im).text((4 - l, 4 - t), s, font=f, fill=rgba)
        a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255.0
        bgra = np.concatenate([a[..., 2:3] * al, a[..., 1:2] * al, a[..., 0:1] * al, a[..., 3:4]], axis=2).astype(np.uint8)
        stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
        buf = np.zeros((h, stride // 4, 4), np.uint8); buf[:, :w] = bgra
        surf = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)
        _cache[key] = (surf, w, h, -t)
    return _cache[key]

def te_width(s, size):
    return _surface(s, size, (0, 0, 0, 1))[1] - 8

def te_text(c, s, x, y, size, color=(0, 0, 0, 1), anchor="c"):
    """Draw Telugu (or mixed) text with its baseline-ish centre at y (like render.text)."""
    surf, w, h, top = _surface(s, size, tuple(color))
    x0 = x - w / 2 if anchor == "c" else (x - w if anchor == "r" else x)
    c.save(); c.set_source_surface(surf, x0, y - size * 0.95); c.paint(); c.restore()
    return w

def te_bubble(c, t, t0, t1, cx, cy, lines, tail, emo=None, color=(1, 1, 1, 1), tcolor=(0, 0, 0, 1), size=30):
    """Same look as render2.bubble, for Telugu lines."""
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.25)) * (1 - seg(t, t1 - 0.15, t1))
    if k < 0.02: return
    c.save(); c.translate(cx, cy); c.scale(k, k)
    lh = size + 22
    wmax = max(te_width(l, size) for l in lines) + (50 if emo else 0)
    bw, bh = wmax + 50, len(lines) * lh + 30
    tx, ty = tail
    c.move_to(-25, bh / 2 - 6); c.line_to(tx, ty); c.line_to(25, bh / 2 - 6)
    c.set_source_rgba(*color); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.stroke()
    rrect(c, -bw / 2, -bh / 2, bw, bh, 24); fill_stroke(c, color, 5)
    c.set_source_rgba(*color); c.rectangle(-22, bh / 2 - 10, 44, 8); c.fill()
    y0 = -bh / 2 + 15 + size * 1.05
    off = -25 if emo else 0
    for i, l in enumerate(lines):
        te_text(c, l, off, y0 + i * lh, size, tcolor)
    if emo:
        draw_emoji(c, emo, wmax / 2 - 45, -22, 44)
    c.restore()
