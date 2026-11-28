"""Reel 9 (Love): She says "I'm fine".  Sunset park bench. Emotion roller-coaster:
cute -> 'I'm fine' (FINE-O-METER to NOT FINE, storm cloud) -> 'Nothing' (freeze) -> 'k?' checklist ->
'So NOW you remember!' (fire) -> panic offer -> '...Both' (peace, hearts) -> twist 'still not fine' (hero faints)."""
import cairo, math, sys, subprocess, random
from render import (W, H, FPS, FLOOR, SIT_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)
from render2 import bubble, banner

DUR = 27.4
HERO_X, GF_X = 238, 478
T_FINE, T_COLD, T_LIST0, T_LIST1, T_FIRE, T_OFFER, T_BOTH, T_TWIST, T_END = 2.0, 5.0, 6.7, 8.5, 10.3, 19.7, 21.4, 22.6, 24.6
T_SAD, T_BREAK, T_SORRY, T_MAKEUP = 12.4, 15.0, 15.7, 18.3

def mood_storm(t):   # 0..1 how stormy (cloud over her)
    return ease(seg(t, T_FINE, T_FINE + 0.4)) * (1 - ease(seg(t, T_MAKEUP, T_MAKEUP + 0.5))) * (1 + 0.5 * ease(seg(t, T_SAD, T_SAD + 0.5)) * (1 - ease(seg(t, T_SORRY, T_MAKEUP)))) + ease(seg(t, T_TWIST, T_TWIST + 0.2))

# ---------------- set ----------------
def draw_set(c, t):
    cold = ease(seg(t, T_COLD, T_COLD + 0.3)) * (1 - ease(seg(t, T_LIST0 + 0.4, T_LIST0 + 0.9)))
    g = cairo.LinearGradient(0, 0, 0, 900)
    top, mid = hexc("#FF8A5B"), hexc("#FFC1D6")
    if T_MAKEUP <= t < T_TWIST: top, mid = hexc("#FFB067"), hexc("#FFE3C2")
    sad = ease(seg(t, T_SAD, T_SAD + 0.6)) * (1 - ease(seg(t, T_SORRY + 1.0, T_MAKEUP + 0.2)))
    if sad > 0:
        mix = lambda a, b: tuple(x + (y - x) * sad for x, y in zip(a, b))
        top, mid = mix(top, hexc("#4E5A73")), mix(mid, hexc("#8C97AD"))
    g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *mid)
    c.set_source(g); c.rectangle(0, 0, W, FLOOR); c.fill()
    sad0 = ease(seg(t, T_SAD, T_SAD + 0.6)) * (1 - ease(seg(t, T_SORRY + 1.0, T_MAKEUP + 0.2)))
    c.set_source_rgba(*hexc("#FFE680", 1 - 0.9 * sad0)); c.arc(560, 560, 70, 0, 2 * math.pi); c.fill()          # sunset
    c.set_source_rgba(*hexc("#B56AA8"))                                                         # hills
    c.move_to(0, 760); c.curve_to(160, 640, 330, 700, 420, 730); c.curve_to(520, 690, 640, 660, W, 720)
    c.line_to(W, 900); c.line_to(0, 900); c.close_path(); c.fill()
    c.set_source_rgba(*hexc("#8E4F8C")); c.move_to(0, 820); c.curve_to(200, 760, 420, 800, W, 780); c.line_to(W, 900); c.line_to(0, 900); c.close_path(); c.fill()
    # grass + path
    c.set_source_rgba(*hexc("#6CC46A")); c.rectangle(0, 880, W, H - 880); c.fill()
    c.set_source_rgba(*hexc("#5AAE58"))
    for i in range(30):
        x = (i * 53) % W; y = 920 + (i * 37) % 300
        limb(c, [(x, y), (x + 4, y - 14)], 3); c.set_source_rgba(*hexc("#5AAE58"))
    c.set_source_rgba(*hexc("#E8C99A")); c.move_to(0, FLOOR + 40); c.curve_to(240, FLOOR - 10, 480, FLOOR + 10, W, FLOOR - 20)
    c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    # tree (left) + lamp post (right)
    rrect(c, 40, 560, 34, 360, 8); fill_stroke(c, hexc("#7A4E33"), 5)
    for dx, dy, r in ((57, 520, 95), (0, 580, 70), (115, 590, 70)):
        c.arc(dx, dy, r, 0, 2 * math.pi); fill_stroke(c, hexc("#3E9B4F"), 5)
    limb(c, [(670, 1100), (670, 560)], 9)
    c.set_source_rgba(1, 0.92, 0.6, 0.35 + 0.1 * math.sin(t * 3)); c.arc(670, 545, 60, 0, 2 * math.pi); c.fill()
    rrect(c, 648, 520, 44, 48, 10); fill_stroke(c, hexc("#FFE9A8"), 5)
    # flowers
    for i, (x, col) in enumerate(((120, "#FF4F8B"), (160, "#FFD23F"), (640, "#FF4F8B"), (600, "#C77DFF"))):
        y = 1150 + (i % 2) * 20
        limb(c, [(x, y), (x, y - 40)], 3)
        for k in range(5):
            a = k * 2 * math.pi / 5 + t * 0.5
            c.set_source_rgba(*hexc(col)); c.arc(x + 10 * math.cos(a), y - 46 + 10 * math.sin(a), 7, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*hexc("#FFF4B0")); c.arc(x, y - 46, 5, 0, 2 * math.pi); c.fill()
    if cold > 0:
        c.set_source_rgba(0.55, 0.75, 1.0, 0.45 * cold); c.paint()
    if sad > 0:
        c.set_source_rgba(0.15, 0.2, 0.32, 0.35 * sad); c.paint()

def draw_bench_back(c):
    rrect(c, 90, 930, 540, 28, 8); fill_stroke(c, hexc("#B5653E"), 5)
    rrect(c, 90, 975, 540, 24, 8); fill_stroke(c, hexc("#B5653E"), 5)
def draw_bench_front(c, chars):
    for s in chars:
        if s is None: continue
        for side in (-1, 1): limb(c, [(s["x"] + 18 * side, 1058), (s["x"] + 30 * side, FLOOR - 4)], 7)
    rrect(c, 80, 1040, 560, 30, 8); fill_stroke(c, hexc("#C97847"), 5)
    for x in (110, 610): limb(c, [(x, 1070), (x, FLOOR - 2)], 10)

def fire(c, t):
    a = ease(seg(t, T_FIRE, T_FIRE + 0.3)) * (1 - ease(seg(t, T_SAD - 0.2, T_SAD + 0.4)))
    if a <= 0: return
    rnd = random.Random(1)
    for i in range(14):
        x = GF_X - 140 + i * 22
        h = 160 + 90 * abs(math.sin(t * 9 + i * 1.3)) + 40 * rnd.random()
        for col, sc in (("#FF5A1F", 1.0), ("#FFB020", 0.65), ("#FFF07A", 0.35)):
            c.set_source_rgba(*hexc(col, 0.9 * a))
            c.move_to(x - 16 * sc, 1000); c.curve_to(x - 20 * sc, 1000 - h * sc * 0.6, x + 8 * math.sin(t * 7 + i), 1000 - h * sc, x, 1000 - h * sc)
            c.curve_to(x + 8, 1000 - h * sc * 0.7, x + 20 * sc, 1000 - h * sc * 0.4, x + 16 * sc, 1000); c.close_path(); c.fill()

def storm_cloud(c, t):
    m = mood_storm(t)
    if m <= 0.01: return
    cx, cy = GF_X + 10, 648 + 8 * math.sin(t * 2)
    c.save(); c.translate(cx, cy); c.scale(m, m)
    for dx, dy, r in ((-60, 10, 42), (-20, -16, 54), (34, -6, 48), (70, 14, 36), (0, 22, 46)):
        c.arc(dx, dy, r, 0, 2 * math.pi); c.set_source_rgba(*hexc("#4A4F5C")); c.fill_preserve()
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); c.stroke()
    for dx, dy, r in ((-60, 10, 38), (-20, -16, 50), (34, -6, 44), (70, 14, 32), (0, 22, 42)):
        c.arc(dx, dy, r, 0, 2 * math.pi); c.set_source_rgba(*hexc("#5B6170")); c.fill()
    if int(t * 5) % 3 == 0 or (T_FIRE <= t < T_OFFER):       # lightning
        c.save(); c.translate(95, 0); c.scale(0.7, 0.7)
        c.set_source_rgba(*hexc("#FFE45C")); c.move_to(-10, 50); c.line_to(-30, 100); c.line_to(-8, 98); c.line_to(-24, 150)
        c.line_to(18, 88); c.line_to(-2, 90); c.line_to(14, 50); c.close_path(); c.fill_preserve()
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(3); c.stroke(); c.restore()
    for i in range(6):                                          # rain drops
        ph = (t * 2.2 + i / 6) % 1
        c.set_source_rgba(0.35, 0.6, 1, 0.8 * (1 - ph)); c.set_line_width(4)
        x = -70 + i * 28; c.move_to(x, 60 + 90 * ph); c.line_to(x - 4, 76 + 90 * ph); c.stroke()
    c.restore()

def snow(c, t):
    a = ease(seg(t, T_COLD, T_COLD + 0.3)) * (1 - ease(seg(t, T_LIST0 + 0.3, T_LIST0 + 0.8)))
    if a <= 0: return
    rnd = random.Random(4)
    for i in range(40):
        x0 = rnd.random() * W; sp = 80 + rnd.random() * 120; ph0 = rnd.random() * 1300
        y = (ph0 + (t - T_COLD) * sp) % 1300
        x = x0 + 20 * math.sin(t * 2 + i)
        c.set_source_rgba(1, 1, 1, 0.95 * a); c.arc(x, y, 4 + (i % 3) * 2, 0, 2 * math.pi); c.fill()
    for i in range(12):                                         # frost at the edges
        c.set_source_rgba(1, 1, 1, 0.5 * a)
        c.arc(0, 100 + i * 100, 30 + 12 * (i % 3), 0, 2 * math.pi); c.fill()
        c.arc(W, 150 + i * 100, 30 + 12 * ((i + 1) % 3), 0, 2 * math.pi); c.fill()

def hearts(c, t):
    for t0, t1 in ((0.0, T_FINE), (T_MAKEUP, T_OFFER), (T_BOTH, T_TWIST)):
        if not (t0 <= t < t1): continue
        rnd = random.Random(int(t0 * 10) + 3)
        for i in range(10):
            st = t0 + rnd.random() * (t1 - t0 - 0.8); life = 1.4
            if not (st <= t < st + life): rnd.random(); continue
            ph = (t - st) / life
            x = 260 + rnd.random() * 220 + 20 * math.sin(ph * 6 + i)
            y = 760 - 260 * ph; s = 30 + 22 * math.sin(ph * math.pi)
            c.save(); c.translate(x, y); c.push_group(); draw_emoji(c, "heart", -s / 2, -s / 2, s); c.pop_group_to_source()
            c.paint_with_alpha(1 - ph ** 2); c.restore()

# ---------------- characters ----------------
def hero_state(t):
    s = dict(x=HERO_X, hy=SIT_Y, legs="hidden", phase=0.0, bag=False, phone=False,
             expr="joy", look=(12, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    x, hy = HERO_X, SIT_Y
    hl, hr = (x - 70, hy + 200), (x + 70, hy + 190)
    if t < T_FINE:
        s["expr"] = "joy" if t < 0.6 else "grin"; s["look"] = (14, 0)
        hr = (x + 150, hy + 70)                                    # arm around her
    elif t < 3.8:
        s["expr"] = "innocent"; s["look"] = (14, -4)
    elif t < T_COLD:
        s["expr"] = "worried"; s["look"] = (14, 0); s["sweat"] = 1
    elif t < T_LIST0:                                             # frozen + shivering
        s["expr"] = "worried"; s["look"] = (12, 0); s["sweat"] = 0
        s["x"] = x + 4 * math.sin(t * 60); hl = (x - 30, hy + 120); hr = (x + 30, hy + 120)
    elif t < T_LIST1:                                             # thinking hard
        s["expr"] = "innocent"; s["look"] = (-6, -14)
        hr = (x + 40, hy + 40)
    elif t < T_FIRE:
        s["expr"] = "shock"; s["look"] = (14, -4); s["sweat"] = 1
    elif t < T_SAD:                                               # scared of the fire
        s["expr"] = "worried"; s["look"] = (14, 0); s["sweat"] = 1; s["twitch"] = 1
        s["x"] = x - 18 * ease(seg(t, T_FIRE, T_FIRE + 0.3)); hl = (s["x"] - 90, hy + 20); hr = (s["x"] + 90, hy + 20)
    elif t < T_SORRY:                                             # she cries -> his heart breaks
        s["expr"] = "sad" if t < T_BREAK else "cry"; s["look"] = (14, 2); s["slump"] = 0.6
        s["tears"] = seg(t, T_BREAK, T_BREAK + 0.5)
    elif t < T_MAKEUP:                                            # sincere apology with a rose
        s["expr"] = "sad"; s["look"] = (14, 0); s["tears"] = 1 - seg(t, T_SORRY + 1.2, T_MAKEUP)
        k = ease(seg(t, T_SORRY, T_SORRY + 0.4)); hr = (lerp(x + 70, x + 150, k), lerp(hy + 190, hy + 60, k))
    elif t < T_OFFER:                                             # makeup hug
        k = ease(seg(t, T_MAKEUP, T_MAKEUP + 0.4))
        s["x"] = x + 40 * k; s["expr"] = "joy"; s["look"] = (14, 0)
        hr = (s["x"] + 150, hy + 70)
    elif t < T_BOTH:                                              # panic offer
        s["x"] = x + 40; s["expr"] = "grin"; s["look"] = (14, 0); s["sweat"] = 1
        hl = (x + 80, hy + 30); hr = (x + 190, hy + 10 + 10 * math.sin(t * 10))
    elif t < T_TWIST:
        s["x"] = x + 40; s["expr"] = "joy"; s["look"] = (14, 0)
        hr = (x + 190, hy + 70)
    else:                                                         # faints
        k = ease(seg(t, T_TWIST + 0.5, T_TWIST + 0.9))
        s["expr"] = "shock" if t < T_TWIST + 0.5 else "dizzy"; s["look"] = (12, 0); s["slump"] = k
        s["x"] = x + 40 - 45 * k; hl = (s["x"] - 80, hy + 230); hr = (s["x"] + 80, hy + 230)
    s["hl"], s["hr"] = hl, hr
    return s

def gf_state(t):
    s = dict(x=GF_X, hy=SIT_Y, legs="hidden", phase=0.0, bag=False, phone=False,
             expr="joy", look=(-12, 0), tears=0.0, sweat=0.0, twitch=0.0, slump=0.0,
             body="#FF6FA5", tie=None, hair="ponytail", blush=0.0, steam=0.0)
    x, hy = GF_X, SIT_Y
    hl, hr = (x - 70, hy + 190), (x + 70, hy + 200)
    if t < T_FINE:
        s["expr"] = "joy"; s["blush"] = 1; s["look"] = (-14, 0)
    elif t < T_COLD:
        s["expr"] = "smirk"; s["look"] = (14, 0)                 # fake smile, looking away
        hl = (x - 40, hy + 120); hr = (x + 40, hy + 120)         # arms crossed
    elif t < T_LIST1:
        s["expr"] = "angry_closed"; s["look"] = (14, 0)
        hl = (x - 40, hy + 120); hr = (x + 40, hy + 120)
    elif t < T_FIRE:
        s["expr"] = "angry_smirk"; s["look"] = (-14, 0)
        hl = (x - 40, hy + 120); hr = (x + 40, hy + 120)
    elif t < T_SAD:
        s["expr"] = "angry"; s["look"] = (-14, 0); s["steam"] = 1
        hl = (x - 120, hy + 20 + 10 * math.sin(t * 12)); hr = (x + 120, hy + 20 - 10 * math.sin(t * 12))
    elif t < T_SORRY:                                             # turns away, crying
        s["expr"] = "cry"; s["look"] = (14, 4); s["tears"] = seg(t, T_SAD + 0.2, T_SAD + 0.8); s["slump"] = 0.8
        hl = (x - 30, hy + 60); hr = (x + 40, hy + 50)
    elif t < T_MAKEUP:                                            # listens, teary
        s["expr"] = "sad"; s["look"] = (-14, 2); s["tears"] = 1; s["slump"] = 0.4
        hl = (x - 40, hy + 120); hr = (x + 40, hy + 120)
    elif t < T_OFFER:                                             # teary smile, leans in
        k = ease(seg(t, T_MAKEUP, T_MAKEUP + 0.4))
        s["x"] = x - 40 * k; s["expr"] = "joy"; s["blush"] = 1; s["look"] = (-14, 0); s["tears"] = 1 - seg(t, T_MAKEUP, T_OFFER)
        hl = (s["x"] - 90, hy + 60); hr = (s["x"] - 20, hy + 70)
    elif t < T_BOTH:
        s["x"] = x - 40; s["expr"] = "smirk"; s["look"] = (-14, 0); s["blush"] = 0.6
        hl = (s["x"] - 40, hy + 120); hr = (s["x"] + 40, hy + 120)
    elif t < T_TWIST:
        s["x"] = x - 40; s["expr"] = "joy"; s["blush"] = 1; s["look"] = (-14, 0)
        hl = (s["x"] - 80, hy + 60); hr = (s["x"] - 20, hy + 70)
    else:
        s["x"] = x - 40; s["expr"] = "smirk"; s["look"] = (-14, 0)
        hl = (s["x"] - 80, hy + 60); hr = (s["x"] - 20, hy + 70)
    s["hl"], s["hr"] = hl, hr
    return s

def offer_items(c, t, h):
    if not (T_OFFER + 0.1 <= t < T_TWIST): return
    for i, (t0, emo, dx, dy) in enumerate(((T_OFFER + 0.15, "curry", 0, -10), (T_OFFER + 0.7, "icecream", 60, -70))):
        if t < t0: continue
        k = back_out(seg(t, t0, t0 + 0.25))
        if t >= T_BOTH:                                             # handed over to her lap
            kk = ease(seg(t, T_BOTH, T_BOTH + 0.4))
            x = lerp(h["hr"][0] + dx, GF_X - 110 + i * 60, kk); y = lerp(h["hr"][1] + dy, SIT_Y + 40, kk)
        else:
            x, y = h["hr"][0] + dx, h["hr"][1] + dy + 6 * math.sin(t * 10 + i)
        c.save(); c.translate(x, y); c.scale(k, k); draw_emoji(c, emo, -32, -40, 64); c.restore()

def rain(c, t):
    a = ease(seg(t, T_SAD, T_SAD + 0.5)) * (1 - 0.6 * ease(seg(t, T_SORRY, T_SORRY + 1.0))) * (1 - ease(seg(t, T_MAKEUP, T_MAKEUP + 0.5)))
    if a <= 0.01: return
    rnd = random.Random(8)
    c.set_line_width(3)
    for i in range(90):
        x0 = rnd.random() * (W + 200) - 100; sp = 900 + rnd.random() * 500; ph0 = rnd.random() * 1400
        y = (ph0 + t * sp) % 1400 - 60
        c.set_source_rgba(0.75, 0.85, 1, 0.55 * a); c.move_to(x0 - 0.12 * y, y); c.line_to(x0 - 0.12 * y - 5, y + 34); c.stroke()

def heartbreak(c, t, h):
    if not (T_BREAK <= t < T_SORRY + 0.3): return
    k = back_out(seg(t, T_BREAK, T_BREAK + 0.3)) * (1 - seg(t, T_SORRY, T_SORRY + 0.3))
    c.save(); c.translate(h["x"], h["hy"] - 150 + 4 * math.sin(t * 6)); c.scale(k, k)
    draw_emoji(c, "broken_heart", -40, -40, 80); c.restore()

def rose(c, t, h, gf):
    if not (T_SORRY + 0.2 <= t < T_OFFER): return
    k = back_out(seg(t, T_SORRY + 0.2, T_SORRY + 0.5))
    if t < T_MAKEUP + 0.3:
        x, y = h["hr"]
    else:
        kk = ease(seg(t, T_MAKEUP + 0.3, T_MAKEUP + 0.7)); x = lerp(h["hr"][0], gf["hr"][0], kk); y = lerp(h["hr"][1], gf["hr"][1], kk)
    c.save(); c.translate(x, y); c.scale(k, k); c.rotate(-0.3); draw_emoji(c, "rose", -26, -60, 64); c.restore()

def vignette(c, t):
    a = ease(seg(t, T_SAD, T_SAD + 0.6)) * (1 - ease(seg(t, T_MAKEUP - 0.3, T_MAKEUP + 0.3)))
    if a <= 0: return
    g = cairo.RadialGradient(W / 2, H * 0.62, 260, W / 2, H * 0.62, 820)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55 * a)
    c.set_source(g); c.paint()

def big_heart(c, t):
    if not (T_MAKEUP + 0.2 <= t < T_MAKEUP + 1.3): return
    k = back_out(seg(t, T_MAKEUP + 0.2, T_MAKEUP + 0.55)) * (1 - seg(t, T_MAKEUP + 1.0, T_MAKEUP + 1.3))
    c.save(); c.translate(W / 2 - 10, 700); c.scale(k, k); draw_emoji(c, "heart", -70, -70, 140); c.restore()

# ---------------- overlays ----------------
def fine_meter(c, t):
    if not (T_FINE + 0.15 <= t < T_COLD): return
    k = back_out(seg(t, T_FINE + 0.15, T_FINE + 0.45)) * (1 - seg(t, T_COLD - 0.2, T_COLD))
    c.save(); c.translate(W / 2, 478); c.scale(k, k)
    rrect(c, -200, -120, 400, 160, 22); fill_stroke(c, hexc("#FFFFFF"), 5)
    text(c, "FINE-O-METER", 0, -92, 22, hexc("#333333"))
    for i, col in enumerate(("#2FB463", "#9BD34B", "#FFD23F", "#FF9F1C", "#D93A3A")):
        a0 = math.pi + i * math.pi / 5; a1 = a0 + math.pi / 5
        c.set_source_rgba(*hexc(col)); c.set_line_width(22); c.arc(0, 30, 92, a0, a1); c.stroke()
    text(c, "FINE", -125, 36, 16, hexc("#2FB463")); text(c, "NOT FINE", 118, 36, 16, hexc("#D93A3A"))
    sw = ease(seg(t, T_FINE + 0.5, T_FINE + 0.8))
    ang = math.pi + 0.25 + (math.pi - 0.4) * sw + 0.06 * math.sin(t * 40) * sw
    limb(c, [(0, 30), (80 * math.cos(ang), 30 + 80 * math.sin(ang))], 7)
    c.set_source_rgba(0, 0, 0, 1); c.arc(0, 30, 12, 0, 2 * math.pi); c.fill()
    c.restore()

CHECK = [("Forgot anniversary?", "cross", 6.9), ("Liked ex's photo?", "cross", 7.3), ("Replied just \"k\"??", "check", 7.8)]
def checklist(c, t):
    if not (T_LIST0 <= t < T_LIST1): return
    k = back_out(seg(t, T_LIST0, T_LIST0 + 0.3)) * (1 - seg(t, T_LIST1 - 0.2, T_LIST1))
    c.save(); c.translate(W / 2, 440); c.scale(k, k)
    rrect(c, -260, -120, 520, 240, 22); fill_stroke(c, hexc("#FFFDF2"), 5)
    draw_emoji(c, "think", -240, -108, 44)
    text(c, "What did I do?!", 10, -78, 28, hexc("#222222"))
    for i, (label, emo, t0) in enumerate(CHECK):
        if t < t0: continue
        kk = back_out(seg(t, t0, t0 + 0.2))
        y = -26 + i * 52
        c.save(); c.translate(0, y); c.scale(kk, kk)
        text(c, label, -215, 10, 26, hexc("#D93A3A") if emo == "check" else hexc("#333333"), anchor="l")
        draw_emoji(c, emo, 175, -22, 40)
        c.restore()
    c.restore()

def caption(c):
    label = "POV: She says “I'm fine”"
    size = 31
    tw = text_width(c, label, size)
    bw = tw + 84
    rrect(c, W / 2 - bw / 2, 80, bw, 84, 18); c.set_source_rgba(1, 1, 1, 1); c.fill()
    text(c, label, W / 2 - 22, 134, size, (0, 0, 0, 1))
    draw_emoji(c, "slight_smile", W / 2 + tw / 2 - 6, 102, 40)

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.4))
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.25, 0.03, 0.15, 0.9 * a); g.add_color_stop_rgba(1, 0.08, 0.02, 0.12, 0.9 * a)
    c.set_source(g); c.paint()
    k = back_out(seg(t, T_END + 0.15, T_END + 0.5))
    if k > 0.02:
        c.save(); c.translate(W / 2, 450); c.scale(k, k)
        text(c, "“I'm fine”", 0, -14, 64, (1, 1, 1, 1))
        text(c, "= she's NOT fine", 0, 62, 50, hexc("#FF6FA5"))
        c.restore()
    k1 = back_out(seg(t, T_END + 0.5, T_END + 0.85))
    if k1 > 0.02:
        c.save(); c.translate(W / 2, 640 + 8 * math.sin(t * 4)); c.scale(k1, k1)
        draw_emoji(c, "broken_heart", -100, -45, 90); draw_emoji(c, "skull", 10, -45, 90)
        c.restore()
    k3 = back_out(seg(t, T_END + 1.1, T_END + 1.5))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 800); c.scale(k3, k3); c.rotate(-0.03)
        label = "Tag your partner"
        w = text_width(c, label, 32) + 90
        rrect(c, -w / 2, -38, w, 76, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 12, 32, (0, 0, 0, 1))
        draw_emoji(c, "point", w / 2 - 62, -26, 48)
        c.restore()
    k4 = seg(t, T_END + 1.7, T_END + 2.1)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 940); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k4))
        c.restore()

def camera(t):
    sh = 0
    if T_FINE <= t < T_FINE + 0.3: sh = 6
    if T_FIRE <= t < T_FIRE + 0.5: sh = 9
    if T_TWIST <= t < T_TWIST + 0.35: sh = 7
    z = 1.0
    if T_FIRE <= t < T_SAD:                                       # zoom punch on her anger
        z = 1 + 0.25 * ease(seg(t, T_FIRE, T_FIRE + 0.2)) * (1 - ease(seg(t, T_SAD - 0.3, T_SAD)))
    if T_SAD <= t < T_MAKEUP + 0.5:                               # slow emotional push-in
        z = 1 + 0.16 * ease(seg(t, T_SAD, T_MAKEUP)) * (1 - ease(seg(t, T_MAKEUP, T_MAKEUP + 0.5)))
    return sh, z

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    h = hero_state(t); gf = gf_state(t)
    sh, z = camera(t)
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    if z > 1.0001:
        fx, fy = (GF_X - 40, SIT_Y + 40) if t < T_SAD else ((HERO_X + GF_X) / 2, SIT_Y + 30)
        c.translate(clamp(W / 2 - fx * z, W - W * z, 0), clamp(H / 2 + 60 - fy * z, H - H * z, 0)); c.scale(z, z)
    draw_set(c, t)
    fire(c, t)
    draw_bench_back(c)
    draw_char(c, gf, t)
    draw_char(c, h, t)
    draw_bench_front(c, [h, gf])
    offer_items(c, t, h)
    rose(c, t, h, gf)
    storm_cloud(c, t)
    heartbreak(c, t, h)
    hearts(c, t)
    big_heart(c, t)
    c.restore()
    rain(c, t)
    vignette(c, t)
    snow(c, t)
    if T_FIRE <= t < T_FIRE + 1.0:
        a = 0.2 * (0.5 + 0.5 * math.sin((t - T_FIRE) * 10)) * (1 - seg(t, T_FIRE + 0.5, T_FIRE + 1.0))
        c.set_source_rgba(1, 0, 0, a); c.paint()
    if T_TWIST <= t < T_TWIST + 0.15:
        c.set_source_rgba(1, 1, 1, 0.6); c.paint()
    fine_meter(c, t)
    checklist(c, t)
    bubble(c, t, 0.4, 1.9, 300, 560, ["Babe, are you okay?"], (-60, 110), emo="heart", size=28)
    banner(c, t, "SHE SAID \u201cFINE\u201d", "warning", hexc("#D93A3A"), T_FINE + 0.05, 3.4)
    bubble(c, t, T_FINE, 3.4, 470, 590, ["I'm fine."], (20, 100), emo="slight_smile", size=32, color=hexc("#FFE6F0"), tcolor=hexc("#9C1B53"))
    bubble(c, t, 3.45, 4.95, 300, 600, ["Did I... do", "something?"], (-60, 110), emo="sweat_smile", size=28)
    banner(c, t, "TEMP: -20\u00b0C", "snowflake", hexc("#3B6FD8"), T_COLD, T_LIST0)
    bubble(c, t, T_COLD, 6.6, 470, 590, ["Nothing."], (20, 100), size=34, color=hexc("#E6F2FF"), tcolor=hexc("#1E4FA8"))
    bubble(c, t, T_LIST1, T_FIRE, 320, 580, ["Is it because I", "replied just \u201ck\u201d?"], (-80, 110), size=28)
    banner(c, t, "DANGER LEVEL: MAX", "fire", hexc("#D93A3A"), T_FIRE, T_SAD - 0.1)
    bubble(c, t, T_FIRE + 0.05, 12.2, 430, 470, ["Oh! So NOW", "you remember!"], (40, 120), emo="angry", size=32, color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"))
    bubble(c, t, 12.8, 15.2, 470, 560, ["You never...", "have time for me."], (20, 120), emo="crying", size=28, color=hexc("#EEF1F7"), tcolor=hexc("#3B4660"))
    bubble(c, t, T_SORRY, 18.2, 300, 540, ["I'm sorry. You're my", "favorite notification."], (-40, 130), emo="rose", size=27)
    banner(c, t, "AWWW", "heart", hexc("#FF4F8B"), T_MAKEUP, T_OFFER)
    bubble(c, t, T_MAKEUP + 0.1, 19.6, 470, 600, ["...Idiot."], (-20, 100), emo="heart_eyes", size=34, color=hexc("#FFE6F0"), tcolor=hexc("#9C1B53"))
    bubble(c, t, T_OFFER, 21.3, 330, 560, ["Biryani? Ice cream?", "BOTH?"], (-60, 110), emo="pray", size=28)
    banner(c, t, "PEACE RESTORED", "heart_eyes", hexc("#2FB463"), T_BOTH, T_TWIST)
    bubble(c, t, T_BOTH + 0.05, 22.5, 450, 600, ["...Both."], (0, 100), emo="heart_eyes", size=34, color=hexc("#FFE6F0"), tcolor=hexc("#9C1B53"))
    banner(c, t, "...OR NOT", "skull", hexc("#D93A3A"), T_TWIST + 0.05, T_END)
    bubble(c, t, T_TWIST + 0.05, T_END, 430, 580, ["But I'm still", "not fine."], (30, 110), emo="slight_smile", size=30, color=hexc("#FFE6F0"), tcolor=hexc("#9C1B53"))
    end_card(c, t)
    caption(c)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s9_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
