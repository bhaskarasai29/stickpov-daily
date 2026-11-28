import cairo, math, sys, subprocess, numpy as np
from PIL import Image

W, H, FPS = 720, 1280, 30
DUR = 17.5
FLOOR = 1180
DESK_TOP = 990
SIT_Y, STAND_Y = 790, 680
FONT = "Poppins"

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def lerp(a, b, k): return a + (b - a) * k
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(k): return k * k * (3 - 2 * k)
def ease_out(k): return 1 - (1 - k) ** 3
def back_out(k):
    s = 1.70158
    k -= 1
    return k * k * ((s + 1) * k + s) + 1
def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)
def mixc(c1, c2, k): return tuple(lerp(a, b, k) for a, b in zip(c1, c2))

_emoji = {}
def emoji(name):
    if name not in _emoji:
        im = Image.open(f"emoji_{name}.png").convert("RGBA")
        a = np.asarray(im).astype(np.float32)
        al = a[..., 3:4] / 255.0
        bgra = np.concatenate([a[..., 2:3] * al, a[..., 1:2] * al, a[..., 0:1] * al, a[..., 3:4]], axis=2).astype(np.uint8)
        h, w = bgra.shape[:2]
        stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
        buf = np.zeros((h, stride // 4, 4), np.uint8)
        buf[:, :w] = bgra
        surf = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_ARGB32, w, h, stride)
        _emoji[name] = (surf, w, h)
    return _emoji[name]

def draw_emoji(c, name, x, y, size):
    surf, w, h = emoji(name)
    s = size / h
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_surface(surf, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BEST)
    c.paint(); c.restore()
    return w * s

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def fill_stroke(c, fill, lw=6, stroke=(0, 0, 0, 1)):
    c.set_source_rgba(*fill); c.fill_preserve()
    c.set_source_rgba(*stroke); c.set_line_width(lw); c.stroke()

def text(c, s, x, y, size, color=(0, 0, 0, 1), anchor="c", weight=cairo.FONT_WEIGHT_BOLD, font=FONT):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, weight)
    c.set_font_size(size)
    ext = c.text_extents(s)
    if anchor == "c": tx = x - ext.width / 2 - ext.x_bearing
    elif anchor == "l": tx = x - ext.x_bearing
    else: tx = x - ext.width - ext.x_bearing
    c.move_to(tx, y)
    c.set_source_rgba(*color); c.show_text(s)
    return ext.width

def text_width(c, s, size, font=FONT):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    return c.text_extents(s).x_advance

def ik(S, Hd, L1, L2, outward):
    dx, dy = Hd[0] - S[0], Hd[1] - S[1]
    d = math.hypot(dx, dy)
    d = clamp(d, 1, L1 + L2 - 0.5)
    a = math.atan2(dy, dx)
    ca = clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)
    al = math.acos(ca)
    c1 = (S[0] + L1 * math.cos(a + al), S[1] + L1 * math.sin(a + al))
    c2 = (S[0] + L1 * math.cos(a - al), S[1] + L1 * math.sin(a - al))
    E = c1 if (c1[0] - c2[0]) * outward > 0 else c2
    H2 = (S[0] + d * math.cos(a), S[1] + d * math.sin(a))
    return E, H2

# ---------------- timeline ----------------
T_FLIP = 2.5
T_RING = 7.0
T_ANSWER = 12.3

def clock_minutes(t):
    if t < T_FLIP: return 18 * 60 + 59
    if t < 13.6: return 19 * 60
    k = ease(seg(t, 13.6, 16.2))
    return int(19 * 60 + k * (23 * 60 + 59 - 19 * 60))

def fmt_clock(m):
    h, mm = divmod(m, 60)
    h12 = h - 12 if h > 12 else h
    return f"{h12}:{mm:02d} PM"

def night(t): return ease(seg(t, 13.6, 16.2))

def lid_h(t):
    if t < 3.45: return 85
    if t < 3.7: return lerp(85, 6, ease(seg(t, 3.45, 3.62)))
    if t < 12.7: return 6
    return lerp(6, 85, ease(seg(t, 12.7, 13.1)))

def bag_on_desk(t): return t < 4.45 or t >= 12.15

def phone_in_hand(t): return t >= T_ANSWER

def state(t):
    s = dict(x=400.0, hy=SIT_Y, legs="hidden", phase=0.0, bag=False, phone=False,
             expr="tired", look=(0, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    bob = math.sin(t * 22)
    # typing
    hl = (488, 962 + 6 * bob); hr = (540, 962 - 6 * bob)
    if t < T_FLIP:
        s["expr"] = "tired"; s["look"] = (4, 3)
    elif t < 3.2:
        k = seg(t, T_FLIP, 2.7)
        s["expr"] = "shock"; s["look"] = (10 * (1 - k), -6 * k)
        hl = (lerp(488, 470, k), lerp(962, 930, k)); hr = (lerp(540, 560, k), lerp(962, 930, k))
    elif t < 4.0:
        s["expr"] = "grin"
        k = seg(t, 3.25, 3.45); k2 = seg(t, 3.45, 3.62)
        hr = (lerp(560, 525, k), lerp(930, 900, k) + 80 * ease(k2))
        hl = (470, 930)
    if t >= 4.0:
        s["expr"] = "grin"
        k = ease(seg(t, 4.0, 4.6))
        s["hy"] = lerp(SIT_Y, STAND_Y, k)
        s["legs"] = "stand"
        kg = seg(t, 4.1, 4.45)
        hl = (lerp(470, 305, ease(kg)), lerp(930, 935, kg))
        hr = (lerp(525, 470, k), lerp(980, 860, k))
        if t >= 4.45:
            s["bag"] = True
            hl = (lerp(305, 330, seg(t, 4.45, 4.7)), lerp(935, s["hy"] + 250, seg(t, 4.45, 4.7)))
    if 4.7 <= t < T_RING:
        k = seg(t, 4.7, T_RING)
        s["x"] = lerp(400, 170, ease(k))
        s["legs"] = "walk"; s["phase"] = (t - 4.7) * 11
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 14
        s["expr"] = "joy" if t > 5.0 else "grin"
        x, hy = s["x"], s["hy"]
        hl = (x - 70 + 10 * math.sin(s["phase"]), hy + 250)
        wave = math.sin(t * 14)
        hr = (x + 85 + 15 * wave, hy - 60 + 10 * wave)
    if t >= T_RING:
        tf = min(t, 10.6)
        ph_freeze = (T_RING - 4.7) * 11
        s["x"] = 170; s["legs"] = "walk"; s["phase"] = ph_freeze
        s["hy"] = STAND_Y - abs(math.sin(ph_freeze)) * 14
        x, hy = s["x"], s["hy"]
        hl = (x - 70 + 10 * math.sin(ph_freeze), hy + 250)
        wf = math.sin(T_RING * 14)
        hr = (x + 85 + 15 * wf, hy - 60 + 10 * wf)
        s["bag"] = True
        if tf < 7.6:
            s["expr"] = "frozen"; s["look"] = (0, 0)
        elif tf < 9.0:
            k = seg(tf, 7.6, 8.6)
            s["expr"] = "fade"; s["fade"] = k; s["look"] = (12 * ease(seg(tf, 7.6, 8.0)), 4)
            hr = (lerp(x + 85 + 15 * wf, x + 55, ease(k)), lerp(hy - 60 + 10 * wf, hy + 230, ease(k)))
            s["sweat"] = seg(tf, 8.3, 8.8)
        else:
            s["expr"] = "worried"; s["look"] = (12, 4); s["sweat"] = 1
            s["twitch"] = 1 if 9.4 < tf < 10.3 else 0
            hr = (x + 55, hy + 230)
    if t >= 10.6:
        k = seg(t, 10.6, 12.0)
        s["x"] = lerp(170, 400, ease(k))
        s["slump"] = 1
        s["expr"] = "sad"; s["look"] = (6, 8); s["sweat"] = 0
        if t < 12.0:
            s["legs"] = "walk"; s["phase"] = (t - 10.6) * 7
            s["hy"] = STAND_Y + 12 - abs(math.sin(s["phase"])) * 5
        else:
            s["legs"] = "stand"
            s["hy"] = lerp(STAND_Y + 12, SIT_Y, ease(seg(t, 12.0, 12.4)))
        x, hy = s["x"], s["hy"]
        hl = (x - 45, hy + 255); hr = (x + 45, hy + 255)
        s["bag"] = t < 12.15
        if t >= 12.0:
            kk = seg(t, 12.0, 12.15)
            hl = (lerp(x - 45, 310, kk), lerp(hy + 255, 945, kk))
            if t >= 12.15:
                k2 = seg(t, 12.15, 12.5)
                hl = (lerp(310, 470, ease(k2)), lerp(945, 930, k2))
            k3 = seg(t, 12.05, T_ANSWER)
            hr = (lerp(x + 45, 375, ease(k3)), lerp(hy + 255, 975, ease(k3)))
            if t >= T_ANSWER:
                k4 = ease(seg(t, T_ANSWER, 12.6))
                hr = (lerp(375, x + 78, k4), lerp(975, hy + 15, k4))
    if t >= 12.5:
        x, hy = s["x"], s["hy"]
        k = seg(t, 12.7, 13.1)
        if t < 13.1:
            hl = (lerp(470, 490, k), lerp(930, 905 - 40 * math.sin(k * math.pi), k))
        else:
            hl = (490, 962 + 5 * math.sin(t * 9))
        hr = (x + 78, hy + 15)
        s["expr"] = "sad" if t < 13.5 else "cry"
        s["look"] = (8, 6)
        s["tears"] = seg(t, 13.5, 14.3)
    s["hl"], s["hr"] = hl, hr
    s["phone"] = phone_in_hand(t)
    return s

# ---------------- drawing ----------------
def draw_room(c, t):
    n = night(t)
    wall = mixc(hexc("#D3E9EF"), hexc("#B9CFD8"), n * 0.3)
    c.set_source_rgba(*wall); c.rectangle(0, 0, W, FLOOR); c.fill()
    stripe = mixc(hexc("#C4DFE8"), hexc("#ABC3CE"), n * 0.3)
    c.set_source_rgba(*stripe)
    for x in range(0, W, 80):
        c.rectangle(x, 0, 36, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#9FC2CF")); c.rectangle(0, 880, W, FLOOR - 880); c.fill()
    c.set_source_rgba(*hexc("#F2EEE3")); c.rectangle(0, 868, W, 14); c.fill()
    c.set_source_rgba(*hexc("#C79A6C")); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    c.set_source_rgba(*hexc("#B0845A")); c.set_line_width(3)
    for y in (1210, 1245):
        c.move_to(0, y); c.line_to(W, y); c.stroke()
    c.set_source_rgba(*hexc("#7A5636")); c.rectangle(0, FLOOR - 6, W, 10); c.fill()

    # window
    wx, wy, ww, wh = 40, 330, 200, 270
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    g = cairo.LinearGradient(0, wy, 0, wy + wh)
    g.add_color_stop_rgba(0, *mixc(hexc("#FF8A5B"), hexc("#0D1636"), n))
    g.add_color_stop_rgba(1, *mixc(hexc("#FFD59A"), hexc("#24345E"), n))
    c.set_source(g); c.paint()
    sy = wy + 190 + 90 * n
    c.set_source_rgba(*hexc("#FFF1B8", 1 - n)); c.arc(wx + 120, sy, 34, 0, 2 * math.pi); c.fill()
    if n > 0:
        c.set_source_rgba(*hexc("#F4F1DE", n)); c.arc(wx + 70, wy + 70, 24, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*mixc(hexc("#0D1636"), hexc("#1A2A55"), 0.3)[:3], n); c.arc(wx + 82, wy + 62, 22, 0, 2 * math.pi); c.fill()
        for i, (sx, sy2) in enumerate([(150, 60), (40, 140), (170, 130), (110, 40), (30, 50), (130, 170)]):
            tw = 0.6 + 0.4 * math.sin(t * 5 + i)
            c.set_source_rgba(1, 1, 0.9, n * tw); c.arc(wx + sx, wy + sy2, 3, 0, 2 * math.pi); c.fill()
    bld = mixc(hexc("#6B5B7A"), hexc("#151B33"), n)
    c.set_source_rgba(*bld)
    for bx, bw, bh in [(0, 50, 80), (48, 40, 120), (86, 55, 60), (140, 35, 100), (172, 40, 75)]:
        c.rectangle(wx + bx, wy + wh - bh, bw, bh); c.fill()
    if n > 0.2:
        c.set_source_rgba(1, 0.9, 0.5, (n - 0.2))
        for bx, by in [(60, 220), (70, 245), (100, 235), (150, 200), (155, 230), (185, 225)]:
            c.rectangle(wx + bx, wy + by, 7, 9); c.fill()
    c.restore()
    c.set_source_rgba(*hexc("#F6F2E6")); c.set_line_width(14)
    c.rectangle(wx, wy, ww, wh); c.stroke()
    c.set_line_width(8); c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.stroke()
    c.move_to(wx, wy + wh / 2); c.line_to(wx + ww, wy + wh / 2); c.stroke()
    c.set_source_rgba(*hexc("#E6DFCC")); c.rectangle(wx - 16, wy + wh + 4, ww + 32, 14); c.fill()

    # poster
    px, py = 280, 420
    c.save(); c.translate(px + 60, py + 70); c.rotate(-0.04)
    rrect(c, -62, -72, 124, 144, 6); fill_stroke(c, hexc("#FFF8E7"), 4, hexc("#5A4A3A"))
    c.set_source_rgba(*hexc("#E04A3F")); c.set_line_width(6)
    c.arc(0, -25, 26, 0, 2 * math.pi); c.stroke()
    c.move_to(-18, -7); c.line_to(18, -43); c.stroke()
    text(c, "</>", 0, -16, 22, hexc("#333333"), font="DejaVu Sans Mono")
    text(c, "NO DEPLOY", 0, 30, 19, hexc("#222222"))
    text(c, "ON FRIDAY", 0, 54, 19, hexc("#E04A3F"))
    c.restore()

    # wall clock
    cx, cy = 450, 300
    rrect(c, cx, cy, 240, 96, 16); fill_stroke(c, hexc("#262A33"), 6, hexc("#111111"))
    rrect(c, cx + 12, cy + 12, 216, 72, 10); c.set_source_rgba(*hexc("#14161C")); c.fill()
    flash = 0.0
    if T_FLIP <= t < T_FLIP + 0.8:
        flash = 0.5 + 0.5 * math.cos((t - T_FLIP) * 20)
    col = mixc(hexc("#FF4444"), hexc("#7DFF8A"), flash) if t < T_FLIP + 0.8 and t >= T_FLIP else hexc("#FF4444")
    if flash > 0:
        g = cairo.RadialGradient(cx + 120, cy + 48, 10, cx + 120, cy + 48, 180)
        g.add_color_stop_rgba(0, 0.5, 1, 0.55, 0.35 * flash); g.add_color_stop_rgba(1, 0.5, 1, 0.55, 0)
        c.set_source(g); c.arc(cx + 120, cy + 48, 180, 0, 2 * math.pi); c.fill()
    text(c, fmt_clock(clock_minutes(t)), cx + 120, cy + 67, 46, col, font="DejaVu Sans Mono")

def draw_chair(c):
    rrect(c, 345, 870, 110, 190, 22); fill_stroke(c, hexc("#3B4252"), 6, hexc("#111111"))
    rrect(c, 360, 885, 80, 150, 16); c.set_source_rgba(*hexc("#4C5568")); c.fill()

def draw_desk(c, t):
    c.set_source_rgba(*hexc("#8A5A3B")); rrect(c, 270, DESK_TOP + 20, 380, FLOOR - DESK_TOP - 20, 4); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); rrect(c, 270, DESK_TOP + 20, 380, FLOOR - DESK_TOP - 20, 4); c.stroke()
    c.set_source_rgba(*hexc("#7A4E33")); c.set_line_width(3)
    rrect(c, 300, DESK_TOP + 55, 150, 95, 6); c.stroke()
    rrect(c, 470, DESK_TOP + 55, 150, 95, 6); c.stroke()
    for hx in (375, 545):
        c.set_source_rgba(*hexc("#D9B26F")); rrect(c, hx - 18, DESK_TOP + 96, 36, 10, 5); c.fill()
    rrect(c, 255, DESK_TOP - 4, 410, 28, 8); fill_stroke(c, hexc("#B97F55"), 5)

    # laptop (back view)
    lh = lid_h(t)
    rrect(c, 445, DESK_TOP - 12, 160, 12, 4); fill_stroke(c, hexc("#9AA1AD"), 4)
    if lh > 8:
        rrect(c, 455, DESK_TOP - 10 - lh, 140, lh, 8); fill_stroke(c, hexc("#6E7684"), 5)
        if lh > 40:
            c.save(); c.translate(525, DESK_TOP - 10 - lh / 2); c.scale(1, lh / 85)
            c.set_source_rgba(*hexc("#F5C542")); c.arc(0, 0, 20, 0, 2 * math.pi); c.fill()
            text(c, "</>", 0, 6, 16, hexc("#222222"), font="DejaVu Sans Mono")
            c.restore()
        if t >= 13.1:
            g = cairo.RadialGradient(525, DESK_TOP - 60, 10, 525, DESK_TOP - 60, 150)
            g.add_color_stop_rgba(0, 0.6, 0.8, 1, 0.25 * night(t)); g.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
            c.set_source(g); c.arc(525, DESK_TOP - 60, 150, 0, 2 * math.pi); c.fill()

    # bag on desk
    if bag_on_desk(t):
        draw_bag(c, 305, DESK_TOP - 30)

    # phone on desk
    if not phone_in_hand(t):
        ringing = T_RING <= t < T_ANSWER
        jx = 3 * math.sin(t * 90) if ringing else 0
        rrect(c, 350 + jx, DESK_TOP - 12, 48, 12, 4); fill_stroke(c, hexc("#20222A"), 4)
        if ringing:
            c.set_source_rgba(*hexc("#4FC3F7", 0.9)); c.rectangle(356 + jx, DESK_TOP - 10, 36, 4); c.fill()
            for i in range(3):
                ph = ((t - T_RING) * 2.5 + i / 3) % 1
                c.set_source_rgba(0.1, 0.1, 0.1, 1 - ph); c.set_line_width(4)
                r = 20 + ph * 45
                c.arc(374, DESK_TOP - 12, r, -math.pi * 0.85, -math.pi * 0.62); c.stroke()
                c.arc(374, DESK_TOP - 12, r, -math.pi * 0.38, -math.pi * 0.15); c.stroke()

def draw_bag(c, cx, cy):
    c.set_line_width(5); c.set_source_rgba(0, 0, 0, 1)
    c.arc(cx, cy - 22, 13, math.pi, 2 * math.pi); c.stroke()
    rrect(c, cx - 34, cy - 22, 68, 48, 7); fill_stroke(c, hexc("#7B4A2A"), 5)
    c.set_source_rgba(*hexc("#5E3720")); c.rectangle(cx - 34, cy - 6, 68, 5); c.fill()
    c.set_source_rgba(*hexc("#E2B85C")); c.rectangle(cx - 6, cy - 9, 12, 10); c.fill()

def limb(c, pts, lw=7):
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(lw)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()

def draw_eye(c, ex, ey, kind, look, side, t, s):
    lx, ly = look
    if kind == "tired":
        c.set_source_rgba(0, 0, 0, 1)
        c.save(); c.translate(ex + lx * 0.4, ey + 4); c.scale(8, 11); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(*hexc("#CFCFCF")); c.rectangle(ex - 14, ey - 16, 28, 16); c.fill()
        limb(c, [(ex - 13, ey), (ex + 13, ey)], 5)
        limb(c, [(ex - 12, ey + 18), (ex, ey + 21), (ex + 12, ey + 18)], 3)
    elif kind in ("dot", "shock"):
        r = 21 if kind == "shock" else 18
        if s.get("twitch") and side > 0:
            r += 3 * math.sin(t * 60)
        c.arc(ex, ey, r, 0, 2 * math.pi); fill_stroke(c, (1, 1, 1, 1), 4)
        pr = 6 if kind == "shock" else 5
        c.set_source_rgba(0, 0, 0, 1); c.arc(ex + lx * 0.7, ey + ly * 0.7, pr, 0, 2 * math.pi); c.fill()
    elif kind == "happy":
        limb(c, [(ex - 14, ey + 6), (ex, ey - 9), (ex + 14, ey + 6)], 6)
    elif kind == "x":
        limb(c, [(ex - 13, ey - 13), (ex + 13, ey + 13)], 6); limb(c, [(ex - 13, ey + 13), (ex + 13, ey - 13)], 6)
    elif kind == "squeeze":
        limb(c, [(ex - 14 * side, ey - 9), (ex + 10 * side, ey), (ex - 14 * side, ey + 9)], 6)
    else:
        c.set_source_rgba(0, 0, 0, 1)
        c.save(); c.translate(ex + lx * 0.5, ey + ly * 0.5); c.scale(9, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgba(1, 1, 1, 1); c.arc(ex + lx * 0.5 + 3, ey + ly * 0.5 - 5, 3, 0, 2 * math.pi); c.fill()

def draw_mouth(c, x, y, kind, k=0.0, t=0):
    if kind == "flat":
        limb(c, [(x - 16, y + 2), (x + 16, y)], 5)
    elif kind == "O":
        c.save(); c.translate(x, y + 4); c.scale(13, 17); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        fill_stroke(c, hexc("#3A0C0C"), 5)
    elif kind == "grin":
        c.move_to(x - 36, y - 6)
        c.curve_to(x - 30, y + 40, x + 30, y + 40, x + 36, y - 6)
        c.close_path(); fill_stroke(c, hexc("#3A0C0C"), 5)
        c.save(); c.move_to(x - 36, y - 6); c.curve_to(x - 30, y + 40, x + 30, y + 40, x + 36, y - 6); c.close_path(); c.clip()
        c.set_source_rgba(1, 1, 1, 1); c.rectangle(x - 40, y - 8, 80, 12); c.fill()
        c.set_source_rgba(*hexc("#E8636B")); c.arc(x, y + 34, 18, 0, 2 * math.pi); c.fill()
        c.restore()
        c.move_to(x - 36, y - 6); c.curve_to(x - 30, y + 40, x + 30, y + 40, x + 36, y - 6); c.close_path()
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.stroke()
    elif kind == "fade":
        w = lerp(36, 22, k); dep = lerp(40, 4, k)
        c.move_to(x - w, y - 6 + 4 * k)
        c.curve_to(x - w * 0.8, y + dep, x + w * 0.8, y + dep, x + w, y - 6 + 4 * k)
        if k < 0.6:
            c.close_path(); fill_stroke(c, hexc("#3A0C0C"), 5)
            c.save(); c.move_to(x - w, y - 6); c.curve_to(x - w * 0.8, y + dep, x + w * 0.8, y + dep, x + w, y - 6); c.close_path(); c.clip()
            c.set_source_rgba(1, 1, 1, 1); c.rectangle(x - 40, y - 8, 80, 10); c.fill(); c.restore()
        else:
            c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.stroke()
    elif kind == "wobbly":
        pts = []
        for i in range(9):
            pts.append((x - 22 + i * 5.5, y + 8 + (5 if i % 2 else -5) + 1.5 * math.sin(t * 30 + i)))
        limb(c, pts, 4)
    elif kind == "frown":
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5)
        c.arc(x, y + 26, 18, -math.pi * 0.82, -math.pi * 0.18); c.stroke()
    elif kind == "smile":
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5)
        c.arc(x, y - 14, 22, math.pi * 0.2, math.pi * 0.8); c.stroke()
    elif kind == "shout":
        sh = 1 + 0.08 * math.sin(t * 40)
        c.save(); c.translate(x, y + 8); c.scale(28 * sh, 22 * sh); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        fill_stroke(c, hexc("#3A0C0C"), 5)
        c.save(); c.translate(x, y + 8); c.scale(28 * sh, 22 * sh); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.clip()
        c.set_source_rgba(1, 1, 1, 1); c.rectangle(x - 30, y - 16, 60, 10); c.fill()
        c.set_source_rgba(*hexc("#E8636B")); c.arc(x, y + 30, 14, 0, 2 * math.pi); c.fill()
        c.reset_clip()
    elif kind == "cry":
        wob = 2 * math.sin(t * 25)
        c.move_to(x - 26, y + 22 + wob)
        c.curve_to(x - 20, y - 6, x + 20, y - 6, x + 26, y + 22 + wob)
        c.close_path(); fill_stroke(c, hexc("#3A0C0C"), 5)

def draw_brows(c, x, y, kind, t):
    def br(x1, y1, x2, y2): limb(c, [(x1, y1), (x2, y2)], 6)
    if kind == "tired":
        br(x - 44, y - 30, x - 18, y - 28); br(x + 18, y - 28, x + 44, y - 30)
    elif kind == "up":
        br(x - 46, y - 46, x - 18, y - 52); br(x + 18, y - 52, x + 46, y - 46)
    elif kind == "worried":
        br(x - 46, y - 36, x - 18, y - 46); br(x + 18, y - 46, x + 46, y - 36)
    elif kind == "happy":
        br(x - 44, y - 40, x - 18, y - 44); br(x + 18, y - 44, x + 44, y - 40)
    elif kind == "angry":
        br(x - 48, y - 46, x - 14, y - 28); br(x + 14, y - 28, x + 48, y - 46)

def draw_char(c, s, t):
    x, hy = s["x"], s["hy"]
    slump = s.get("slump", 0)
    # legs
    if s["legs"] != "hidden":
        hipy = hy + 262
        for side in (-1, 1):
            hip = (x + 18 * side, hipy)
            if s["legs"] == "walk":
                sw = math.sin(s["phase"]) * side
                fx = x + 26 * side + 32 * sw
                fy = FLOOR - 4 - max(0, sw) * 22
            else:
                fx, fy = x + 30 * side, FLOOR - 4
            E, F = ik(hip, (fx, fy), 120, 120, side)
            limb(c, [hip, E, F], 7)
            c.set_source_rgba(0, 0, 0, 1)
            c.save(); c.translate(F[0] + 8 * side, F[1]); c.scale(14, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    # body
    top, bot = hy + 82, hy + 268
    bl = s.get("belly", 0.0)   # 0 = normal, 1 = very full
    def body_path():
        c.move_to(x - 30, top)
        c.curve_to(x - 46 - 10 * bl, top + 60, x - 50 - 46 * bl, bot - 40, x - 46 - 14 * bl, bot)
        c.line_to(x + 46 + 14 * bl, bot)
        c.curve_to(x + 50 + 46 * bl, bot - 40, x + 46 + 10 * bl, top + 60, x + 30, top)
        c.close_path()
    body_path(); fill_stroke(c, hexc(s.get("body", "#B8B8B8")), 6)
    if s.get("saree"):   # pallu sash over the left shoulder + gold border at the hem
        c.save(); body_path(); c.clip()
        c.set_source_rgba(*hexc(s["saree"]))
        c.move_to(x - 40, top - 4); c.line_to(x - 6, top - 4); c.line_to(x + 70, bot); c.line_to(x + 20, bot); c.close_path(); c.fill()
        c.set_source_rgba(*hexc("#F2C14E")); c.set_line_width(7)
        c.move_to(x - 6, top - 4); c.line_to(x + 70, bot); c.stroke()
        c.rectangle(x - 120, bot - 16, 240, 16); c.fill()
        c.restore()
        body_path(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()
    if s.get("kurta"):   # placket + buttons
        limb(c, [(x, top + 6), (x, top + 92)], 3)
        c.set_source_rgba(*hexc("#B08D57"))
        for by in (top + 30, top + 55, top + 80):
            c.arc(x + 9, by, 5, 0, 2 * math.pi); c.fill()
    # tie
    if s.get("tie", "#2F6FDB"):
        c.move_to(x, top + 8); c.line_to(x - 9, top + 22); c.line_to(x, top + 85); c.line_to(x + 9, top + 22); c.close_path()
        fill_stroke(c, hexc(s.get("tie", "#2F6FDB")), 3)

    # head
    head_dy = 6 * slump
    hcx, hcy = x, hy + head_dy
    # hair curls
    if s.get("hair") == "bun":
        c.arc(hcx + 40, hcy - 72, 34, 0, 2 * math.pi); fill_stroke(c, hexc("#1E1A1A"), 5)
        c.set_source_rgba(*hexc("#F5F5F0"))   # jasmine string on the bun
        for i in range(6):
            a = math.pi * (0.95 + i * 0.15)
            c.arc(hcx + 40 + 36 * math.cos(a), hcy - 72 + 36 * math.sin(a), 6, 0, 2 * math.pi); c.fill()
    elif s.get("hair") == "ponytail":
        sw = 0.12 * math.sin(t * 3)
        c.save(); c.translate(hcx + 78, hcy - 30); c.rotate(0.5 + sw)
        c.move_to(0, -10); c.curve_to(40, 10, 46, 90, 14, 130); c.curve_to(0, 90, -20, 30, 0, -10); c.close_path()
        fill_stroke(c, hexc(s.get("hair_color", "#3B2418")), 5); c.restore()
        c.arc(hcx + 72, hcy - 44, 13, 0, 2 * math.pi); fill_stroke(c, hexc(s.get("scrunchie", "#FF4F8B")), 4)
    elif not s.get("bald"):
        limb(c, [(hcx - 6, hcy - 82), (hcx - 14, hcy - 104), (hcx - 2, hcy - 116)], 4)
        limb(c, [(hcx + 8, hcy - 83), (hcx + 10, hcy - 102)], 4)
    c.arc(hcx, hcy, 85, 0, 2 * math.pi); fill_stroke(c, hexc("#CFCFCF"), 6)
    if s.get("hair") == "bun":   # hair cap with a middle parting
        c.save(); c.arc(hcx, hcy, 85, 0, 2 * math.pi); c.clip()
        c.set_source_rgba(*hexc("#1E1A1A"))
        c.move_to(hcx - 90, hcy - 10); c.curve_to(hcx - 70, hcy - 70, hcx - 20, hcy - 62, hcx, hcy - 52)
        c.curve_to(hcx + 20, hcy - 62, hcx + 70, hcy - 70, hcx + 90, hcy - 10)
        c.line_to(hcx + 90, hcy - 100); c.line_to(hcx - 90, hcy - 100); c.close_path(); c.fill()
        c.set_source_rgba(*hexc("#C0392B")); c.set_line_width(4)   # sindoor in the parting
        c.move_to(hcx, hcy - 54); c.line_to(hcx, hcy - 86); c.stroke()
        c.restore()
        c.arc(hcx, hcy, 85, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()
    if s.get("hair") == "ponytail":   # hair cap with a side-swept fringe
        c.save(); c.arc(hcx, hcy, 85, 0, 2 * math.pi); c.clip()
        c.set_source_rgba(*hexc(s.get("hair_color", "#3B2418")))
        c.move_to(hcx - 90, hcy + 10); c.curve_to(hcx - 80, hcy - 40, hcx - 40, hcy - 40, hcx - 10, hcy - 58)
        c.curve_to(hcx + 30, hcy - 40, hcx + 60, hcy - 50, hcx + 90, hcy - 20)
        c.line_to(hcx + 90, hcy - 100); c.line_to(hcx - 90, hcy - 100); c.close_path(); c.fill()
        c.restore()
        c.arc(hcx, hcy, 85, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()
        for side in (-1, 1):   # little earrings
            c.arc(hcx + 84 * side, hcy + 22, 6, 0, 2 * math.pi); fill_stroke(c, hexc("#F2C14E"), 3)
        if s.get("blush"):
            c.set_source_rgba(1, 0.45, 0.55, 0.45 * s["blush"])
            for side in (-1, 1): c.arc(hcx + 50 * side, hcy + 22, 14, 0, 2 * math.pi); c.fill()
    if s.get("bindi"):
        c.set_source_rgba(*hexc("#D62828")); c.arc(hcx, hcy - 44, 7, 0, 2 * math.pi); c.fill()
    if s.get("bald"):
        for side in (-1, 1):
            c.save(); c.arc(hcx, hcy, 85, 0, 2 * math.pi); c.clip()
            c.set_source_rgba(*hexc(s.get("side_hair", "#555555")))
            c.save(); c.translate(hcx + 80 * side, hcy - 20); c.scale(22, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
            c.restore()
        c.arc(hcx, hcy, 85, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(6); c.stroke()

    expr = s["expr"]; look = s["look"]
    ey = hcy - 8
    if expr == "tired":
        eyes, brows, mouth = "tired", "tired", "flat"
    elif expr == "shock":
        eyes, brows, mouth = "shock", "up", "O"
    elif expr == "grin":
        eyes, brows, mouth = "normal", "happy", "grin"
    elif expr == "joy":
        eyes, brows, mouth = "happy", "happy", "grin"
    elif expr == "frozen":
        eyes, brows, mouth = "dot", "happy", "grin"
    elif expr == "fade":
        eyes, brows, mouth = "dot", ("happy" if s["fade"] < 0.4 else "worried"), "fade"
    elif expr == "worried":
        eyes, brows, mouth = "dot", "worried", "wobbly"
    elif expr == "sad":
        eyes, brows, mouth = "normal", "worried", "frown"
    elif expr == "dizzy":
        eyes, brows, mouth = "x", "none", "wobbly"
    elif expr == "flinch":
        eyes, brows, mouth = "squeeze", "worried", "wobbly"
    elif expr == "smirk":
        eyes, brows, mouth = "normal", "happy", "smile"
    elif expr == "innocent":
        eyes, brows, mouth = "normal", "up", "smile"
    elif expr == "angry":
        eyes, brows, mouth = "normal", "angry", "shout"
    elif expr == "angry_closed":
        eyes, brows, mouth = "normal", "angry", "frown"
    elif expr == "angry_smirk":
        eyes, brows, mouth = "normal", "angry", "smile"
    elif expr == "chew":
        eyes, brows, mouth = "happy", "happy", ("O" if int(t * 8) % 2 else "flat")
    elif expr == "content":
        eyes, brows, mouth = "happy", "happy", "smile"
    else:
        eyes, brows, mouth = "squeeze", "worried", "cry"
    draw_brows(c, hcx, ey, brows, t)
    for side in (-1, 1):
        draw_eye(c, hcx + 32 * side, ey, eyes, look, side, t, s)
    draw_mouth(c, hcx + look[0] * 0.3, hcy + 36, mouth, s.get("fade", 0), t)
    if s.get("glasses"):
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5)
        for side in (-1, 1):
            rrect(c, hcx + 32 * side - 24, ey - 20, 48, 38, 10); c.stroke()
        limb(c, [(hcx - 8, ey - 4), (hcx + 8, ey - 4)], 5)
        limb(c, [(hcx - 56, ey - 6), (hcx - 82, ey - 14)], 5); limb(c, [(hcx + 56, ey - 6), (hcx + 82, ey - 14)], 5)
    if s.get("mustache"):
        mx, my = hcx + look[0] * 0.3, hcy + 26
        c.set_source_rgba(*hexc(s.get("mustache_color", "#333333")))
        c.move_to(mx, my - 4); c.curve_to(mx - 14, my - 14, mx - 34, my - 8, mx - 36, my + 6)
        c.curve_to(mx - 22, my + 2, mx - 10, my + 4, mx, my + 2)
        c.curve_to(mx + 10, my + 4, mx + 22, my + 2, mx + 36, my + 6)
        c.curve_to(mx + 34, my - 8, mx + 14, my - 14, mx, my - 4); c.fill()
    if s.get("steam", 0) > 0:
        a = s["steam"]
        for side in (-1, 1):
            for i in range(3):
                ph = (t * 1.8 + i / 3) % 1
                px = hcx + side * (60 + 30 * ph); py = hcy - 60 - 90 * ph
                c.set_source_rgba(1, 1, 1, a * (1 - ph) * 0.95)
                c.arc(px, py, 12 + 16 * ph, 0, 2 * math.pi); c.fill()
                c.set_source_rgba(0.6, 0.6, 0.6, a * (1 - ph) * 0.8); c.set_line_width(3)
                c.arc(px, py, 12 + 16 * ph, 0, 2 * math.pi); c.stroke()

    if s.get("sweat", 0) > 0:
        a = s["sweat"]
        sx, sy = hcx + 62, hcy - 52 + 20 * ((t * 0.8) % 1) * a
        c.move_to(sx, sy - 18); c.curve_to(sx + 12, sy, sx + 10, sy + 12, sx, sy + 12)
        c.curve_to(sx - 10, sy + 12, sx - 12, sy, sx, sy - 18)
        c.set_source_rgba(*hexc("#5BC0F8", a)); c.fill_preserve()
        c.set_source_rgba(0, 0, 0, a); c.set_line_width(3); c.stroke()

    if s.get("tears", 0) > 0:
        a = s["tears"]
        for side in (-1, 1):
            ex = hcx + 32 * side
            c.set_source_rgba(*hexc("#4FB3F6", 0.9 * a))
            c.move_to(ex - 7, ey + 10)
            c.curve_to(ex - 10, ey + 50, ex - 6 + 4 * side, ey + 70, ex - 8 + 6 * side, ey + 75 * a)
            c.line_to(ex + 8 + 6 * side, ey + 75 * a)
            c.curve_to(ex + 6 + 4 * side, ey + 70, ex + 10, ey + 50, ex + 7, ey + 10)
            c.close_path(); c.fill()
            for i in range(2):
                ph = (t * 1.6 + i * 0.5 + (0.25 if side > 0 else 0)) % 1
                dx = ex + side * (16 + 40 * ph)
                dy = ey + 30 - 30 * math.sin(ph * math.pi) + 60 * ph * ph
                c.set_source_rgba(*hexc("#4FB3F6", a * (1 - ph)))
                c.arc(dx, dy, 6, 0, 2 * math.pi); c.fill()

    # arms
    sl = (x - 34, hy + 108 + 4 * slump); sr = (x + 34, hy + 108 + 4 * slump)
    E, Hh = ik(sl, s["hl"], 82, 82, -1)
    limb(c, [sl, E, Hh])
    c.set_source_rgba(0, 0, 0, 1); c.arc(Hh[0], Hh[1], 9, 0, 2 * math.pi); c.fill()
    if s["bag"]:
        draw_bag(c, Hh[0], Hh[1] + 34)
    E2, H2 = ik(sr, s["hr"], 82, 82, 1)
    limb(c, [sr, E2, H2])
    c.set_source_rgba(0, 0, 0, 1); c.arc(H2[0], H2[1], 9, 0, 2 * math.pi); c.fill()
    if s.get("carry_laptop"):
        c.save(); c.translate(H2[0] + 10, H2[1] + 22); c.rotate(0.15)
        rrect(c, -40, -10, 80, 20, 4); fill_stroke(c, hexc("#6E7684"), 4)
        c.set_source_rgba(*hexc("#F5C542")); c.arc(0, 0, 6, 0, 2 * math.pi); c.fill()
        c.restore()
        c.set_source_rgba(0, 0, 0, 1); c.arc(H2[0], H2[1], 9, 0, 2 * math.pi); c.fill()
    if s.get("phone"):
        c.save(); c.translate(H2[0] - 4, H2[1] - 6); c.rotate(-0.25)
        rrect(c, -11, -32, 22, 50, 5); fill_stroke(c, hexc("#20222A"), 4)
        c.restore()
        c.arc(H2[0], H2[1], 9, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 1); c.fill()

def draw_popup(c, t):
    if not (T_RING + 0.15 <= t < T_ANSWER): return
    k = back_out(seg(t, T_RING + 0.15, T_RING + 0.5))
    if k < 0.02: return
    out = 1 - seg(t, T_ANSWER - 0.2, T_ANSWER)
    hide = 1 - seg(t, 9.0, 9.25) + seg(t, 10.3, 10.55)
    a = clamp(out * clamp(hide))
    if a <= 0: return
    cx, cy = 572, 640
    c.save(); c.translate(cx, cy)
    c.rotate(0.05 * math.sin(t * 40)); c.scale(k * (0.6 + 0.4 * a), k * (0.6 + 0.4 * a))
    c.push_group()
    rrect(c, -110, -170, 220, 340, 30); fill_stroke(c, hexc("#15161B"), 6)
    g = cairo.LinearGradient(0, -155, 0, 155)
    g.add_color_stop_rgba(0, *hexc("#3A2D5C")); g.add_color_stop_rgba(1, *hexc("#1E2747"))
    rrect(c, -98, -156, 196, 312, 22); c.set_source(g); c.fill()
    # avatar: grumpy manager
    c.arc(0, -78, 42, 0, 2 * math.pi); fill_stroke(c, hexc("#CFCFCF"), 4)
    limb(c, [(-26, -96), (-8, -88)], 5); limb(c, [(8, -88), (26, -96)], 5)
    c.set_source_rgba(0, 0, 0, 1); c.arc(-15, -80, 5, 0, 2 * math.pi); c.fill(); c.arc(15, -80, 5, 0, 2 * math.pi); c.fill()
    c.set_line_width(4); c.arc(0, -46, 13, -math.pi * 0.8, -math.pi * 0.2); c.stroke()
    limb(c, [(-12, -126), (0, -122), (12, -126)], 4)
    text(c, "Manager", 0, 10, 34, (1, 1, 1, 1))
    dots = "." * (1 + int(t * 3) % 3)
    text(c, "calling" + dots, -42, 42, 20, hexc("#B9C0D8"), anchor="l", weight=cairo.FONT_WEIGHT_NORMAL)
    for bx, colr, rot in ((-50, "#E5484D", 2.36), (50, "#30C46B", 0)):
        pulse = 1 + (0.08 * math.sin(t * 12) if bx > 0 else 0)
        c.save(); c.translate(bx, 108); c.scale(pulse, pulse)
        c.arc(0, 0, 28, 0, 2 * math.pi); c.set_source_rgba(*hexc(colr)); c.fill()
        c.rotate(rot)
        c.set_source_rgba(1, 1, 1, 1); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(0, 0, 12, math.pi * 0.75, math.pi * 1.75); c.stroke()
        c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def draw_banner(c, t, label, emo, color, t0, t1, drop=False):
    if not (t0 <= t < t1): return
    k = back_out(seg(t, t0, t0 + 0.3))
    if k < 0.02: return
    c.save(); c.translate(W / 2, 250)
    c.scale(k, k); c.rotate(-0.03)
    tw = text_width(c, label, 34) + 60
    rrect(c, -tw / 2 - 20, -36, tw + 40, 72, 16); fill_stroke(c, color, 5)
    text(c, label, -30, 12, 34, (1, 1, 1, 1))
    c.restore()
    c.save(); c.translate(W / 2, 250); c.scale(k, k); c.rotate(-0.03)
    draw_emoji(c, emo, tw / 2 - 40, -26, 50)
    c.restore()

def draw_bubble(c, t):
    if not (12.6 <= t < 14.3): return
    k = back_out(seg(t, 12.6, 12.85)) * (1 - seg(t, 14.1, 14.3))
    if k < 0.02: return
    c.save(); c.translate(560, 610); c.scale(k, k)
    rrect(c, -125, -45, 250, 84, 26); fill_stroke(c, (1, 1, 1, 1), 5)
    c.move_to(-70, 37); c.line_to(-105, 85); c.line_to(-35, 37)
    c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.stroke()
    c.set_source_rgba(1, 1, 1, 1); c.rectangle(-75, 30, 45, 10); c.fill()
    text(c, "Yes sir...", -30, 12, 32, (0, 0, 0, 1))
    draw_emoji(c, "smile", 62, -20, 42)
    c.restore()

def draw_caption(c):
    label = "POV: Friday 6:59 PM"
    tw = text_width(c, label, 36)
    bw = tw + 90
    rrect(c, W / 2 - bw / 2, 80, bw, 86, 18)
    c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 25, 136, 36, (0, 0, 0, 1))
    draw_emoji(c, "skull", W / 2 + tw / 2 - 12, 102, 42)

def camera(t, s):
    z = 1.0
    zi = ease(seg(t, 9.0, 9.35)); zo = ease(seg(t, 10.25, 10.6))
    k = zi * (1 - zo)
    z = 1 + 0.9 * k
    fx, fy = 170, s["hy"] + 20
    shake = 0
    if 9.0 <= t < 9.5: shake = 6 * (1 - seg(t, 9.0, 9.5))
    if T_RING <= t < T_RING + 0.25: shake = 5
    return z, fx, fy, k, shake

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    s = state(t)
    z, fx, fy, k, shake = camera(t, s)
    c.save()
    sx = shake * math.sin(t * 97); sy = shake * math.cos(t * 83)
    tx = lerp(0, W / 2 - fx * z, k) if k > 0 else 0
    ty = lerp(0, H / 2 + 60 - fy * z, k) if k > 0 else 0
    tx = clamp(tx, W - W * z, 0); ty = clamp(ty, H - H * z, 0)
    c.translate(tx + sx, ty + sy); c.scale(z, z)
    draw_room(c, t)
    draw_chair(c)
    draw_char(c, s, t)
    draw_desk(c, t)
    c.restore()
    n = night(t)
    if n > 0:
        c.set_source_rgba(0.05, 0.08, 0.2, 0.28 * n); c.paint()
    if 9.0 <= t < 10.6:
        v = k
        g = cairo.RadialGradient(W / 2, H / 2, 200, W / 2, H / 2, 800)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55 * v)
        c.set_source(g); c.paint()
    draw_popup(c, t)
    draw_banner(c, t, "WEEKEND MODE: ON", "party", hexc("#2FB463"), 4.9, T_RING)
    draw_banner(c, t, "WEEKEND MODE: OFF", "skull", hexc("#D93A3A"), 14.4, DUR + 1)
    draw_bubble(c, t)
    draw_caption(c)
    return surf

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"still_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    nf = int(DUR * FPS)
    for i in range(nf):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
