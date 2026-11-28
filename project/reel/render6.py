"""Reel 6 (Family): Guest says "I already ate".  Living room: door (left), sofa, teapoy, wall clock.
Uncle comes in, says he already ate; amma brings 'just tea' + 4 plates; uncle eats everything,
including the son's samosa; asks for biryani; amma is thrilled."""
import cairo, math, sys, subprocess
from render import (W, H, FPS, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)
from render2 import bubble, banner

DUR = 22.0
T_BELL = 0.3
T_DOOR0, T_DOOR1 = 0.55, 0.85
T_UNC_IN0, T_UNC_IN1 = 0.85, 1.9
T_SIT = 1.9
T_AMMA_IN0, T_AMMA_IN1 = 4.55, 5.25
T_FF0, T_FF1 = 11.2, 13.6          # "30 mins later" fast-forward
T_BIRYANI = 17.4
T_END = 18.6

TEA_Y = 1004                       # teapoy top surface
# plates on the teapoy: name, x, y-offset (stack), time served, time eaten
ITEMS = [
    ("samosa_dev", 520, 0, 1.55, 13.05),
    ("tea",        205, 0, 6.85, 11.55),
    ("samosa",     285, 0, 7.25, 11.95),
    ("biscuits",   365, 0, 7.65, 12.35),
    ("laddu",      445, 0, 8.05, 12.7),
    ("jalebi",     325, -46, 8.45, 12.15),
]

# ---------------- set ----------------
def draw_room(c, t):
    c.set_source_rgba(*hexc("#F6E3C8")); c.rectangle(0, 0, W, FLOOR); c.fill()
    c.set_source_rgba(*hexc("#EFD6B4"))                 # soft wallpaper diamonds
    for yy in range(0, 880, 90):
        for xx in range(-45 if (yy // 90) % 2 else 0, W + 90, 90):
            c.move_to(xx, yy - 14); c.line_to(xx + 12, yy); c.line_to(xx, yy + 14); c.line_to(xx - 12, yy); c.close_path(); c.fill()
    c.set_source_rgba(*hexc("#D9B48A")); c.rectangle(0, 880, W, FLOOR - 880); c.fill()
    c.set_source_rgba(*hexc("#FFF4E2")); c.rectangle(0, 868, W, 14); c.fill()
    # floor tiles
    c.set_source_rgba(*hexc("#E9E2D4")); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    c.set_source_rgba(*hexc("#CFC6B4")); c.set_line_width(3)
    for xx in range(-40, W + 120, 120):
        c.move_to(xx, FLOOR); c.line_to(xx - 60, H); c.stroke()
    c.move_to(0, 1232); c.line_to(W, 1232); c.stroke()
    c.set_source_rgba(*hexc("#8A6A4A")); c.rectangle(0, FLOOR - 6, W, 10); c.fill()

    # door (left) swings open
    dx0, dy0, dw, dh = 14, 560, 170, FLOOR - 560
    c.set_source_rgba(*hexc("#6B4A2E")); c.rectangle(dx0 - 12, dy0 - 12, dw + 24, dh + 12); c.fill()
    c.set_source_rgba(*hexc("#3A2A1E")); c.rectangle(dx0, dy0, dw, dh); c.fill()     # dark doorway
    op = ease(seg(t, T_DOOR0, T_DOOR1)) * (1 - ease(seg(t, 2.1, 2.5)))
    ww = dw * (1 - 0.78 * op)
    rrect(c, dx0, dy0, ww, dh, 4); fill_stroke(c, hexc("#A9743F"), 5)
    if ww > 60:
        c.set_source_rgba(*hexc("#8E5F32")); c.set_line_width(4)
        rrect(c, dx0 + ww * 0.15, dy0 + 40, ww * 0.7, 210, 6); c.stroke()
        rrect(c, dx0 + ww * 0.15, dy0 + 300, ww * 0.7, 250, 6); c.stroke()
        c.set_source_rgba(*hexc("#F2C14E")); c.arc(dx0 + ww - 22, dy0 + 300, 9, 0, 2 * math.pi); c.fill()
    # doorbell
    c.arc(dx0 + dw + 34, 700, 12, 0, 2 * math.pi); fill_stroke(c, hexc("#F5F5F5"), 4)
    c.set_source_rgba(*hexc("#E04A3F")); c.arc(dx0 + dw + 34, 700, 5, 0, 2 * math.pi); c.fill()

    # family photo
    c.save(); c.translate(560, 450); c.rotate(0.03)
    rrect(c, -70, -55, 140, 110, 6); fill_stroke(c, hexc("#C98B4F"), 5)
    c.set_source_rgba(*hexc("#BFE3F2")); c.rectangle(-56, -42, 112, 84); c.fill()
    for i, px in enumerate((-30, 0, 30)):
        c.set_source_rgba(0, 0, 0, 1); c.arc(px, -8 + (6 if i == 1 else 0), 12 - (3 if i == 1 else 0), 0, 2 * math.pi); c.fill()
        c.rectangle(px - 9, 6 + (3 if i == 1 else 0), 18, 30); c.fill()
    c.restore()

    # wall clock: hands spin during the fast-forward
    cx, cy, r = 360, 420, 62
    c.arc(cx, cy, r, 0, 2 * math.pi); fill_stroke(c, hexc("#FFFDF6"), 6)
    for i in range(12):
        a = i * math.pi / 6
        limb(c, [(cx + (r - 14) * math.cos(a), cy + (r - 14) * math.sin(a)), (cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a))], 3)
    spin = seg(t, T_FF0, T_FF1)
    mins = 5 + 30 * (t / 22) + 35 * ease(spin) * 6          # minute hand: several turns in the fast-forward
    am = -math.pi / 2 + mins / 60 * 2 * math.pi
    ah = -math.pi / 2 + (5 + mins / 60) / 12 * 2 * math.pi
    limb(c, [(cx, cy), (cx + 30 * math.cos(ah), cy + 30 * math.sin(ah))], 7)
    limb(c, [(cx, cy), (cx + 48 * math.cos(am), cy + 48 * math.sin(am))], 4)
    c.set_source_rgba(0, 0, 0, 1); c.arc(cx, cy, 6, 0, 2 * math.pi); c.fill()
    if 0 < spin < 1:
        c.set_source_rgba(0.2, 0.4, 0.9, 0.5 * math.sin(spin * math.pi)); c.set_line_width(6)
        c.arc(cx, cy, r + 14, am - 1.2, am); c.stroke()

    # plant (right corner)
    rrect(c, 660, FLOOR - 90, 56, 90, 8); fill_stroke(c, hexc("#C0673A"), 5)
    c.set_source_rgba(*hexc("#3E9B4F"))
    for a in (-1.2, -0.6, 0, 0.6, 1.2):
        c.save(); c.translate(688, FLOOR - 92); c.rotate(a * 0.6)
        c.save(); c.scale(16, 52); c.arc(0, -1, 1, 0, 2 * math.pi); c.restore(); c.fill(); c.restore()

def draw_sofa_back(c):
    rrect(c, 70, 820, 330, 250, 34); fill_stroke(c, hexc("#A8434B"), 6)
    for xx in (150, 250, 330):
        limb(c, [(xx, 850), (xx, 980)], 3)

def draw_sofa_front(c):
    rrect(c, 52, 960, 70, 150, 26); fill_stroke(c, hexc("#933840"), 6)
    rrect(c, 350, 960, 70, 150, 26); fill_stroke(c, hexc("#933840"), 6)
    rrect(c, 100, 1050, 270, 70, 18); fill_stroke(c, hexc("#B9505A"), 6)
    for xx in (90, 380):
        limb(c, [(xx, 1110), (xx, FLOOR - 2)], 10)

def draw_teapoy(c):
    rrect(c, 150, TEA_Y, 430, 26, 8); fill_stroke(c, hexc("#B97F55"), 5)
    c.set_source_rgba(*hexc("#8A5A3B")); c.rectangle(165, TEA_Y + 26, 400, 22); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); c.rectangle(165, TEA_Y + 26, 400, 22); c.stroke()
    for xx in (180, 550):
        rrect(c, xx - 10, TEA_Y + 46, 20, FLOOR - TEA_Y - 46, 4); fill_stroke(c, hexc("#8A5A3B"), 4)

# ---------------- food ----------------
def plate(c, x, y, w=76):
    c.save(); c.translate(x, y); c.scale(w / 2, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    fill_stroke(c, hexc("#FFFFFF"), 4)
    c.save(); c.translate(x, y - 1); c.scale(w / 2 - 12, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*hexc("#E6E6E6")); c.fill()

def samosa(c, x, y, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.move_to(-18, 12); c.line_to(0, -20); c.line_to(18, 12); c.close_path(); fill_stroke(c, hexc("#E3A541"), 4)
    limb(c, [(-6, 0), (4, 6)], 2); c.restore()

def draw_food(c, kind, x, y, amt):
    """amt 1 = full, 0 = eaten (crumbs)."""
    if kind == "tea":
        rrect(c, x - 18, y - 40, 36, 40, 6); fill_stroke(c, hexc("#FFFFFF"), 4)
        c.set_source_rgba(*hexc("#C2874B")); c.rectangle(x - 13, y - 34, 26, 8 * amt + 1); c.fill()
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); c.arc(x + 20, y - 22, 9, -math.pi / 2, math.pi / 2); c.stroke()
        if amt > 0.5:
            c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(3)
            for i in (-6, 6):
                c.move_to(x + i, y - 46); c.curve_to(x + i - 6, y - 56, x + i + 6, y - 62, x + i, y - 72); c.stroke()
        return
    plate(c, x, y)
    n = int(round(amt * 3))
    if kind in ("samosa", "samosa_dev"):
        for i in range(min(n, 3 if kind == "samosa" else 1)):
            samosa(c, x - 16 + i * 16 if kind == "samosa" else x, y - 14 - (8 if i == 1 else 0), (-0.2, 0.1, 0.25)[i])
    elif kind == "biscuits":
        for i in range(n * 2):
            c.save(); c.translate(x, y - 8 - i * 7); c.scale(24, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
            fill_stroke(c, hexc("#C98A4B"), 3)
    elif kind == "laddu":
        for i, (dx, dy) in enumerate([(-15, -14), (15, -14), (0, -34)][:n]):
            c.arc(x + dx, y + dy, 15, 0, 2 * math.pi); fill_stroke(c, hexc("#F29E1F"), 4)
            c.set_source_rgba(*hexc("#FFD27A")); c.arc(x + dx - 5, y + dy - 5, 3, 0, 2 * math.pi); c.fill()
    elif kind == "jalebi":
        for i in range(n):
            jx = x - 16 + i * 16
            c.set_source_rgba(0, 0, 0, 1); c.set_line_width(9)
            c.save(); c.translate(jx, y - 16); c.scale(1, 0.7)
            for k in range(2):
                c.new_sub_path(); c.arc(0, 0, 13 - k * 6, 0, 2 * math.pi * 0.9)
            c.stroke_preserve(); c.set_source_rgba(*hexc("#FF8A1F")); c.set_line_width(5); c.stroke(); c.restore()
    if amt < 0.05:   # crumbs
        c.set_source_rgba(*hexc("#C99A55"))
        for i in range(5):
            c.arc(x - 20 + i * 10, y - 4 - (i % 2) * 3, 2.5, 0, 2 * math.pi); c.fill()

def item_state(t, served, eaten):
    """returns (scale, amount) or None"""
    if t < served: return None
    sc = back_out(seg(t, served, served + 0.3))
    amt = 1 - seg(t, eaten - 0.3, eaten)
    return sc, amt

def draw_items(c, t, dev_holding):
    for name, x, dy, served, eaten in ITEMS:
        if name == "samosa_dev" and dev_holding: continue
        st = item_state(t, served, eaten)
        if not st: continue
        sc, amt = st
        c.save(); c.translate(x, TEA_Y + dy); c.scale(sc, sc)
        draw_food(c, name, 0, 0, amt); c.restore()

# ---------------- characters ----------------
UNC_X = 236
def unc_state(t):
    if t < T_UNC_IN0: return None
    s = dict(x=60.0, hy=STAND_Y, legs="walk", phase=0.0, bag=False, phone=False,
             expr="grin", look=(10, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#F3EBDD", tie=None, kurta=True, bald=True, side_hair="#9A9A9A",
             mustache=True, mustache_color="#6E6E6E", belly=0.15)
    s["belly"] = 0.15 + 0.85 * ease(seg(t, T_FF0, T_FF1 + 0.2))
    if t < T_SIT:
        k = seg(t, T_UNC_IN0, T_UNC_IN1)
        s["x"] = lerp(60, UNC_X, k); s["phase"] = (t - T_UNC_IN0) * 12
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8
        x, hy = s["x"], s["hy"]
        hl = (x - 60 - 20 * math.sin(s["phase"]), hy + 235); hr = (x + 60 + 20 * math.sin(s["phase"]), hy + 235)
        s["hl"], s["hr"] = hl, hr
        return s
    # seated on the sofa
    s["x"] = UNC_X; s["legs"] = "hidden"
    k = ease(seg(t, T_SIT, T_SIT + 0.25)); s["hy"] = lerp(STAND_Y, SIT_Y, k)
    x, hy = s["x"], s["hy"]
    rest_l, rest_r = (x - 70, hy + 200), (x + 70, hy + 200)
    hl, hr = rest_l, rest_r
    if t < 4.7:                                  # "I already ate!" - waving palm: no no
        s["expr"] = "grin"; s["look"] = (8, 0)
        if t > 2.1:
            w = math.sin(t * 10) * 18
            hr = (x + 120 + w, hy + 40)
    elif t < 6.85:                               # amma insists
        s["expr"] = "innocent"; s["look"] = (14, -4)
    elif t < 9.0:                                # plates pile up
        s["expr"] = "shock" if t < 7.7 else "grin"; s["look"] = (10, 10)
    elif t < T_FF0:                              # "okay okay... just one"
        s["expr"] = "content"; s["look"] = (10, 10)
        k = ease(seg(t, 10.2, 10.6)); hr = (lerp(rest_r[0], x + 60, k), lerp(rest_r[1], hy + 230, k))
    elif t < T_FF1:                              # eats everything: hand plate -> mouth, fast
        s["expr"] = "chew"; s["look"] = (6, 6)
        ph = (t - T_FF0) * 5
        targets = [i for i in ITEMS if i[4] > t - 0.05]
        nxt = min(targets, key=lambda i: i[4]) if targets else ITEMS[0]
        down = 0.5 + 0.5 * math.sin(ph * 2 * math.pi)
        hr = (lerp(x + 40, nxt[1], down), lerp(hy + 40, TEA_Y - 20, down))
        hl = (x - 40, hy + 50 + 20 * math.sin(ph * 2 * math.pi + 2))
    elif t < 15.5:                               # son complains
        s["expr"] = "content"; s["look"] = (14, 0)
        hl = (x - 30, hy + 210); hr = (x + 30, hy + 215)       # hands on full belly
    elif t < 16.9:                               # "any biryani left?"
        s["expr"] = "grin"; s["look"] = (14, -6)
        hl = (x - 30, hy + 210 + 6 * math.sin(t * 9)); hr = (x + 30, hy + 215 - 6 * math.sin(t * 9))
    else:
        s["expr"] = "joy"; s["look"] = (12, 0)
        k = ease(seg(t, T_BIRYANI, T_BIRYANI + 0.3))
        hl = (lerp(x - 30, x - 110, k), lerp(hy + 210, hy - 40, k)); hr = (lerp(x + 30, x + 110, k), lerp(hy + 215, hy - 40, k))
    s["hl"], s["hr"] = hl, hr
    return s

AMMA_X = 452
def amma_state(t):
    if t < T_AMMA_IN0: return None
    s = dict(x=AMMA_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False,
             expr="worried", look=(-14, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#E0407B", saree="#7B2CBF", tie=None, hair="bun", bindi=True)
    if t < T_AMMA_IN1:
        k = seg(t, T_AMMA_IN0, T_AMMA_IN1)
        s["x"] = lerp(800, AMMA_X, k); s["legs"] = "walk"; s["phase"] = (t - T_AMMA_IN0) * 13
        s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 8
    x, hy = s["x"], s["hy"]
    hl = (x - 60, hy + 210); hr = (x + 60, hy + 210)
    if s["legs"] == "walk":
        hl = (x - 60 - 20 * math.sin(s["phase"]), hy + 230); hr = (x + 60 + 20 * math.sin(s["phase"]), hy + 230)
    if T_AMMA_IN1 <= t < 6.85:                   # "Aiyo! at least have some tea!" - hands on hips -> wave
        s["expr"] = "angry_smirk" if t < 5.6 else "grin"
        hl = (x - 95, hy + 150); hr = (x + 120, hy + 20 + 14 * math.sin(t * 9))
    elif 6.6 <= t < 9.0:                         # serving: right hand goes to each plate
        s["expr"] = "joy"; s["look"] = (-14, 8)
        serve = [i for i in ITEMS if i[0] != "samosa_dev"]
        for name, ix, dy, served, eaten in serve:
            if served - 0.3 <= t < served + 0.25:
                k = math.sin(seg(t, served - 0.3, served + 0.25) * math.pi)
                hr = (lerp(x + 60, ix, k), lerp(hy + 210, TEA_Y + dy - 30, k))
                break
        hl = (x - 70, hy + 160)
    elif 9.0 <= t < T_FF0:
        s["expr"] = "content"; s["look"] = (-14, 0)
        hl = (x - 40, hy + 140); hr = (x + 40, hy + 140)       # hands clasped
    elif T_FF0 <= t < 15.5:
        s["expr"] = "content" if t < 13.7 else "smirk"; s["look"] = (-14, 4)
        hl = (x - 40, hy + 140); hr = (x + 40, hy + 140)
    elif 15.5 <= t < T_BIRYANI:
        s["expr"] = "shock" if t < 16.7 else "joy"; s["look"] = (-14, -4)
        if t >= 16.7:
            hl = (x - 110, hy - 30); hr = (x + 110, hy - 30)
    elif t >= T_BIRYANI:                         # brings a giant biryani pot
        s["expr"] = "joy"; s["look"] = (-14, 0)
        k = ease(seg(t, T_BIRYANI, T_BIRYANI + 0.35))
        hl = (lerp(x - 60, x - 70, k), lerp(hy + 210, hy + 110, k)); hr = (lerp(x + 60, x + 50, k), lerp(hy + 210, hy + 110, k))
    s["hl"], s["hr"] = hl, hr
    return s

DEV_X = 632
def dev_state(t):
    s = dict(x=DEV_X, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False,
             expr="smirk", look=(-10, 6), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    x, hy = DEV_X, STAND_Y
    hl = (x - 62, hy + 210); hr = (x + 62, hy + 210)
    if t < 1.55:                                 # holding his samosa
        hl = (x - 90, hy + 150); s["expr"] = "joy" if t < T_BELL + 0.1 else "shock"
        s["look"] = (-14, 0) if t >= T_BELL else (-6, 10)
    elif t < 2.1:                                # put it down, namaste
        k = ease(seg(t, 1.55, 1.85))
        hl = (lerp(x - 90, x - 18, k), lerp(hy + 150, hy + 120, k)); hr = (lerp(x + 62, x + 18, k), lerp(hy + 210, hy + 120, k))
        s["expr"] = "innocent"; s["look"] = (-14, 0)
    elif t < 6.85:
        hl = (x - 18, hy + 120); hr = (x + 18, hy + 120) if t < 3.2 else (x + 62, hy + 210)
        if t >= 3.2: hl = (x - 62, hy + 210)
        s["expr"] = "innocent" if t < 4.7 else "smirk"; s["look"] = (-14, 0)
    elif t < T_FF0:
        s["expr"] = "shock" if t < 9.0 else "worried"; s["look"] = (-14, 8)
        s["sweat"] = seg(t, 9.2, 9.6)
    elif t < 13.05:                              # watches his samosa get closer to danger
        s["expr"] = "worried"; s["look"] = (-14, 10); s["sweat"] = 1; s["twitch"] = 1
        if t > 12.6:
            k = ease(seg(t, 12.6, 12.9)); hl = (lerp(x - 62, x - 120, k), lerp(hy + 210, hy + 160, k))
    elif t < 15.5:                               # "that was MY samosa"
        s["expr"] = "shock" if t < 13.6 else "cry"; s["look"] = (-14, 0)
        s["tears"] = seg(t, 13.6, 14.2)
        hl = (x - 80, hy + 20); hr = (x + 80, hy + 20)
    elif t < T_BIRYANI:
        s["expr"] = "cry"; s["tears"] = 1; s["look"] = (-14, 0)
    else:
        s["expr"] = "tired"; s["look"] = (-10, 0)
    s["hl"], s["hr"] = hl, hr
    return s

def dev_holding(t): return t < 1.55
def draw_dev_plate(c, t, d):
    if not dev_holding(t): return
    hx, hy = d["hl"]
    plate(c, hx, hy + 6, 70); samosa(c, hx, hy - 8)

def draw_biryani(c, t, a):
    if t < T_BIRYANI or not a: return
    k = back_out(seg(t, T_BIRYANI, T_BIRYANI + 0.35))
    x, y = a["x"] - 10, a["hy"] + 100
    c.save(); c.translate(x, y); c.scale(k, k)
    rrect(c, -70, -10, 140, 70, 18); fill_stroke(c, hexc("#B8BCC4"), 5)
    c.save(); c.scale(1, 0.32); c.arc(0, -20, 74, 0, 2 * math.pi); c.restore(); fill_stroke(c, hexc("#F4C542"), 5)
    c.set_source_rgba(*hexc("#E07B1F"))
    for i in range(9):
        c.arc(-50 + i * 12, -10 - (i % 3) * 4, 4, 0, 2 * math.pi); c.fill()
    for side in (-1, 1):
        rrect(c, side * 78 - 10, 4, 20, 12, 4); fill_stroke(c, hexc("#9EA3AD"), 4)
    for i in range(3):   # steam
        ph = (t * 1.4 + i / 3) % 1
        c.set_source_rgba(1, 1, 1, 0.9 * (1 - ph))
        c.arc(-30 + i * 30 + 8 * math.sin(t * 4 + i), -30 - 70 * ph, 10 + 10 * ph, 0, 2 * math.pi); c.fill()
    c.restore()
    if seg(t, T_BIRYANI, T_BIRYANI + 0.6) < 1:   # sparkle
        kk = seg(t, T_BIRYANI, T_BIRYANI + 0.6)
        c.set_source_rgba(1, 0.85, 0.2, 1 - kk); c.set_line_width(5)
        for i in range(8):
            ang = i * math.pi / 4
            r1, r2 = 70 + 40 * kk, 100 + 60 * kk
            c.move_to(x + r1 * math.cos(ang), y + r1 * math.sin(ang)); c.line_to(x + r2 * math.cos(ang), y + r2 * math.sin(ang)); c.stroke()

# ---------------- overlays ----------------
def ding_dong(c, t):
    if not (T_BELL <= t < 1.4): return
    k = back_out(seg(t, T_BELL, T_BELL + 0.25)) * (1 - seg(t, 1.2, 1.4))
    c.save(); c.translate(230, 640); c.scale(k, k); c.rotate(-0.08 + 0.06 * math.sin(t * 30))
    label = "DING DONG!"
    w = text_width(c, label, 30) + 80
    rrect(c, -w / 2, -34, w, 68, 34); fill_stroke(c, hexc("#FFD23F"), 5)
    text(c, label, 22, 11, 30, (0, 0, 0, 1))
    draw_emoji(c, "bell", -w / 2 + 14, -22, 44)
    c.restore()

def ff_tag(c, t):
    if not (T_FF0 <= t < T_FF1): return
    k = back_out(seg(t, T_FF0, T_FF0 + 0.3)) * (1 - seg(t, T_FF1 - 0.2, T_FF1))
    c.save(); c.translate(W / 2, 250); c.scale(k, k); c.rotate(-0.03)
    label = "30 MINUTES LATER"
    tw = text_width(c, label, 34) + 60
    rrect(c, -tw / 2 - 20, -36, tw + 40, 72, 16); fill_stroke(c, hexc("#3B6FD8"), 5)
    text(c, label, -30, 12, 34, (1, 1, 1, 1))
    draw_emoji(c, "ff", tw / 2 - 40, -26, 50)
    c.restore()
    for i in range(6):   # speed lines
        ph = (t * 3 + i / 6) % 1
        c.set_source_rgba(1, 1, 1, 0.55 * (1 - ph)); c.set_line_width(6)
        y = 560 + i * 90
        c.move_to(W * (1 - ph) - 160, y); c.line_to(W * (1 - ph), y); c.stroke()

def plate_counter(c, t):
    """little "x1, x2..." tally next to the stack while amma serves"""
    if not (6.85 <= t < T_FF0): return
    n = sum(1 for i in ITEMS if i[0] != "samosa_dev" and t >= i[3])
    if n == 0: return
    k = back_out(seg(t, 6.85, 7.1))
    c.save(); c.translate(140, 900); c.scale(k, k); c.rotate(-0.08)
    rrect(c, -64, -30, 128, 60, 30); fill_stroke(c, hexc("#FFFFFF"), 4, hexc("#E04A3F"))
    text(c, f"x{n}", 22, 12, 34, hexc("#E04A3F"))
    draw_emoji(c, "plate", -54, -20, 40)
    c.restore()

def caption(c):
    label = "POV: Guest says “I already ate”"
    size = 30
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 133, size, (0, 0, 0, 1))
    draw_emoji(c, "yum", W / 2 + tw / 2 - 8, 104, 38)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.12, 0.04, 0.08, 0.88 * a); g.add_color_stop_rgba(1, 0.05, 0.03, 0.12, 0.88 * a)
    c.set_source(g); c.paint()
    k = back_out(seg(t, T_END + 0.15, T_END + 0.5))
    if k > 0.02:
        c.save(); c.translate(W / 2, 470); c.scale(k, k)
        text(c, "Every Indian", 0, -10, 62, (1, 1, 1, 1))
        text(c, "guest ever", 0, 66, 62, hexc("#FF9F1C"))
        c.restore()
    k1 = back_out(seg(t, T_END + 0.5, T_END + 0.85))
    if k1 > 0.02:
        c.save(); c.translate(W / 2, 640 + 8 * math.sin(t * 4)); c.scale(k1, k1)
        draw_emoji(c, "skull", -40, -50, 96)
        c.restore()
    k3 = back_out(seg(t, T_END + 1.3, T_END + 1.7))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 800); c.scale(k3, k3); c.rotate(-0.03)
        label = "Tag that uncle"
        w = text_width(c, label, 32) + 90
        rrect(c, -w / 2, -38, w, 76, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 12, 32, (0, 0, 0, 1))
        draw_emoji(c, "point", w / 2 - 62, -26, 48)
        c.restore()
    k4 = seg(t, T_END + 1.9, T_END + 2.3)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 940); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k4))
        c.restore()

def camera(t):
    sh = 0
    if T_BELL <= t < T_BELL + 0.25: sh = 4
    if 13.05 <= t < 13.4: sh = 7
    if T_BIRYANI <= t < T_BIRYANI + 0.3: sh = 6
    return sh

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    u = unc_state(t); a = amma_state(t); d = dev_state(t)
    sh = camera(t)
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    draw_room(c, t)
    draw_sofa_back(c)
    if u and u["legs"] != "hidden": draw_char(c, u, t)     # walking in, in front of the sofa back
    if u and u["legs"] == "hidden":
        draw_char(c, u, t)
        draw_sofa_front(c)
    else:
        draw_sofa_front(c)
        if u: draw_char(c, u, t)
    if a: draw_char(c, a, t)
    draw_char(c, d, t)
    draw_dev_plate(c, t, d)
    draw_teapoy(c)
    draw_items(c, t, dev_holding(t))
    draw_biryani(c, t, a)
    c.restore()
    if 13.05 <= t < 13.9:   # red flash: the son's samosa is gone
        al = 0.16 * (0.5 + 0.5 * math.sin((t - 13.05) * 12)) * (1 - seg(t, 13.5, 13.9))
        c.set_source_rgba(1, 0, 0, al); c.paint()
    ding_dong(c, t)
    plate_counter(c, t)
    bubble(c, t, 2.1, 4.75, 330, 560, ["Just came to say hi!", "I already ate!"], (-80, 120), emo="smile", size=28)
    bubble(c, t, 5.0, 6.85, 420, 520, ["Aiyo! At least", "have some tea!"], (20, 120), emo="tea", size=28,
           color=hexc("#FFE6F0"), tcolor=hexc("#9C1B53"))
    banner(c, t, "“JUST TEA”", "tea", hexc("#2FB463"), 6.85, 9.0)
    bubble(c, t, 9.1, 11.15, 330, 560, ["Okay, okay...", "just one."], (-80, 120), emo="yum", size=30)
    ff_tag(c, t)
    banner(c, t, "SAMOSA GONE", "skull", hexc("#D93A3A"), 13.05, 15.45)
    bubble(c, t, 13.75, 15.45, 450, 470, ["Uncle... that was", "MY samosa!"], (130, 120), emo="crying", size=28)
    bubble(c, t, 15.5, 16.85, 330, 580, ["Any biryani left?"], (-80, 100), emo="yum", size=30)
    bubble(c, t, 16.9, T_END, 430, 470, ["Of course!", "Sit, sit!"], (20, 130), emo="heart_eyes", size=30,
           color=hexc("#FFE6F0"), tcolor=hexc("#9C1B53"))
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s6_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
