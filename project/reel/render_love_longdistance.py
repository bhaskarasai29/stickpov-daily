"""Love reel (emotional, no dialogue, 25 s): long distance -> surprise visit -> hug.
S1 split screen: him and her on a late-night video call, DAY 612 of long distance; the call ends, she hugs her pillow.
S2 her room: calendar full of crossed-out days, she looks at their photo, a tear.
S3 night bus in the rain: he is on his way with a rose; tells her "sleeping early, gn" and smiles.
S4 morning: her door, he rings the bell; she opens half-asleep -> shock -> happy tears, hands on her mouth.
S5 the hug: golden light, hearts, slow push-in.  End: fade to dark."""
import cairo, math, sys, subprocess, random
from render import (W, H, FPS, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)
from render12 import rain, GRAIN

DUR = 25.0
S = [0.0, 5.2, 9.2, 14.2, 19.6, 25.0]       # scene starts (S5 runs to the end, fades at T_DARK)
XF = 0.45                                    # crossfade
T_CALL_END = 3.9
T_BELL = 14.9
T_OPEN0, T_OPEN1 = 15.7, 16.2
T_SHOCK, T_TEARS = 16.7, 17.4
T_RUN = 19.0
T_DARK = 22.7

rnd = random.Random(7)
STARS = [(rnd.random() * 200, rnd.random() * 150, rnd.random() * 6) for _ in range(14)]
LIGHTS = [(rnd.random(), 560 + rnd.random() * 260, rnd.choice(["#FFD27A", "#FF8A5C", "#7FB2FF", "#FFE9A8"]), 18 + rnd.random() * 30) for _ in range(16)]
HEARTS = [(rnd.uniform(140, 580), rnd.uniform(0, 1), rnd.uniform(28, 48)) for _ in range(12)]

def person(x, hy, **kw):
    s = dict(x=x, hy=hy, legs="hidden", phase=0.0, bag=False, phone=False, expr="smirk", look=(0, 0),
             tears=0.0, sweat=0.0, twitch=0.0, slump=0.0)
    s.update(kw); return s

def him(x, hy, **kw): return person(x, hy, body="#5B8FD9", tie=None, **kw)
def her(x, hy, **kw): return person(x, hy, body="#FF6FA5", tie=None, hair="ponytail", **kw)

def rose(c, x, y, rot=0.0, sc=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    limb(c, [(0, 0), (4, 60), (0, 120)], 5)
    c.set_source_rgba(*hexc("#2E8B57")); c.set_line_width(5); c.move_to(0, 0); c.curve_to(4, 60, 4, 60, 0, 120); c.stroke()
    c.save(); c.translate(6, 60); c.rotate(-0.6); c.scale(18, 8); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    fill_stroke(c, hexc("#3FA36B"), 3)
    for dx, dy, r in ((0, -8, 18), (-10, 2, 14), (10, 2, 14), (0, 8, 13)):
        c.arc(dx, dy, r, 0, 2 * math.pi); fill_stroke(c, hexc("#E0314B"), 4)
    c.move_to(-6, -8); c.curve_to(0, -16, 8, -10, 4, -2); c.set_source_rgba(0.5, 0, 0.1, 1); c.set_line_width(3); c.stroke()
    c.restore()

def phone_glow(c, hand, a=0.4):
    x, y = hand
    g = cairo.RadialGradient(x, y - 30, 4, x - 30, y - 110, 230)
    g.add_color_stop_rgba(0, 0.6, 0.8, 1, a); g.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
    c.set_source(g); c.arc(x - 30, y - 110, 230, 0, 2 * math.pi); c.fill()

def night_room(c, t, wall, blanket):
    c.set_source_rgba(*hexc(wall)); c.rectangle(-300, 0, W + 600, 1400); c.fill()
    # window with moon + stars
    wx, wy = 470, 420
    rrect(c, wx, wy, 210, 230, 8); c.set_source_rgba(*hexc("#0E1630")); c.fill()
    for sx, sy, ph in STARS:
        c.set_source_rgba(1, 1, 0.9, 0.4 + 0.4 * math.sin(t * 3 + ph)); c.arc(wx + 6 + sx, wy + 10 + sy, 2.2, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 0.95, 0.8, 1); c.arc(wx + 150, wy + 60, 28, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc("#0E1630")); c.arc(wx + 136, wy + 52, 26, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hexc("#EDE3D1")); c.set_line_width(12); rrect(c, wx, wy, 210, 230, 8); c.stroke()
    # bed: headboard behind, blanket in front
    rrect(c, 90, 760, 520, 300, 30); fill_stroke(c, hexc("#6B4A36"), 6)
    rrect(c, 130, 900, 160, 70, 26); fill_stroke(c, hexc("#F5EFE6"), 5)
    # lamp glow
    g = cairo.RadialGradient(130, 700, 10, 130, 760, 420)
    g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.45); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.set_source(g); c.paint()
    c.move_to(95, 700); c.line_to(165, 700); c.line_to(150, 650); c.line_to(110, 650); c.close_path(); fill_stroke(c, hexc("#F2C46B"), 4)
    return blanket

def blanket_front(c, col):
    rrect(c, 60, 1040, 600, 160, 30); fill_stroke(c, hexc(col), 6)
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(4)
    for k in range(3): c.move_to(90, 1080 + k * 34); c.curve_to(250, 1066 + k * 34, 450, 1094 + k * 34, 630, 1078 + k * 34); c.stroke()
    c.set_source_rgba(*hexc("#22262F")); c.rectangle(-300, 1200, W + 600, 300); c.fill()

# ---------------- scenes ----------------
def scene1(c, t):
    """split screen video call"""
    c.set_source_rgba(*hexc("#0B0E16")); c.paint()
    for half, (who, wall, blanket, label) in enumerate((("him", "#2B3557", "#3D6FB6", "HIM  •  11:40 PM"),
                                                         ("her", "#4A2F4F", "#C2577F", "HER  •  11:40 PM"))):
        y0 = 150 + half * 560
        c.save(); rrect(c, 20, y0, 680, 540, 22); c.clip()
        c.translate(360, y0 + 300); sc = 0.66; c.scale(sc, sc); c.translate(-360, -860)
        night_room(c, t, wall, blanket)
        hr = (440, 900)
        ended = t >= T_CALL_END
        if who == "him":
            ex = "joy" if t < 2.6 else ("smirk" if t < T_CALL_END else "sad")
            s = him(330, SIT_Y, phone=not ended, expr=ex, look=(10, 6), blush=1, hl=(280, 1000), hr=hr if not ended else (420, 1000))
        else:
            ex = "joy" if t < 2.6 else ("smirk" if t < T_CALL_END else "sad")
            s = her(330, SIT_Y, phone=not ended, expr=ex, look=(10, 6), blush=1 if t < T_CALL_END else 0,
                    hl=(280, 1000) if not ended else (300, 960), hr=hr if not ended else (380, 960))
            if ended:   # hugs the pillow
                rrect(c, 250, 900, 170, 80, 30); fill_stroke(c, hexc("#F5EFE6"), 5)
        draw_char(c, s, t)
        if not ended: phone_glow(c, hr, 0.35)
        blanket_front(c, blanket)
        if who == "him" and t < T_CALL_END:   # little heart from the phone
            p = (t * 0.6) % 1
            draw_emoji(c, "heart", 470 + 10 * math.sin(t * 3), 840 - 120 * p, 34)
        c.restore()
        rrect(c, 20, y0, 680, 540, 22); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(4); c.stroke()
        rrect(c, 40, y0 + 18, text_width(c, label, 20) + 30, 40, 20); c.set_source_rgba(0, 0, 0, 0.45); c.fill()
        text(c, label, 55, y0 + 45, 20, (1, 1, 1, 0.9), anchor="l")
    # call card: DAY 612
    k = back_out(seg(t, 0.4, 0.75))
    if k > 0.02:
        c.save(); c.translate(W / 2, 690); c.scale(k, k)
        rrect(c, -170, -30, 340, 60, 30); fill_stroke(c, hexc("#FFFFFF"), 4)
        text(c, "DAY 612 of long distance", -12, 9, 22, hexc("#C2185B"))
        draw_emoji(c, "heart", 128, -14, 28)
        c.restore()
    if t >= T_CALL_END:
        k2 = ease(seg(t, T_CALL_END, T_CALL_END + 0.3))
        c.save(); c.translate(W / 2, 1180); c.scale(k2, k2)
        rrect(c, -150, -28, 300, 56, 28); c.set_source_rgba(*hexc("#E5484D")); c.fill()
        text(c, "call ended  2:14:07", 0, 9, 22, (1, 1, 1, 1))
        c.restore()

def calendar(c, t, x, y):
    rrect(c, x, y, 200, 230, 8); fill_stroke(c, hexc("#FFFFFF"), 5)
    c.rectangle(x, y, 200, 44); c.set_source_rgba(*hexc("#E5484D")); c.fill()
    text(c, "DECEMBER", x + 100, y + 32, 22, (1, 1, 1, 1))
    n_cross = int(clamp((t - S[1] - 0.3) / 1.6) * 27) + 1
    for i in range(30):
        cx, cy = x + 18 + (i % 6) * 32, y + 66 + (i // 6) * 34
        c.set_source_rgba(0.3, 0.3, 0.3, 1); c.arc(cx + 6, cy, 2, 0, 2 * math.pi); c.fill()
        if i < n_cross:
            c.set_source_rgba(*hexc("#E5484D")); c.set_line_width(4)
            c.move_to(cx - 4, cy - 10); c.line_to(cx + 16, cy + 10); c.move_to(cx + 16, cy - 10); c.line_to(cx - 4, cy + 10); c.stroke()
    c.arc(x + 18 + (29 % 6) * 32 + 6, y + 66 + (29 // 6) * 34, 14, 0, 2 * math.pi)
    c.set_source_rgba(*hexc("#E5484D")); c.set_line_width(3); c.stroke()

def photo_frame(c, x, y, rot):
    c.save(); c.translate(x, y); c.rotate(rot)
    rrect(c, -50, -40, 100, 80, 6); fill_stroke(c, hexc("#F2E6C8"), 4)
    c.rectangle(-40, -30, 80, 60); c.set_source_rgba(*hexc("#FFD9A8")); c.fill()
    for dx, col in ((-14, "#5B8FD9"), (14, "#FF6FA5")):
        c.arc(dx, -8, 10, 0, 2 * math.pi); fill_stroke(c, hexc("#CFCFCF"), 2)
        c.rectangle(dx - 8, 4, 16, 22); c.set_source_rgba(*hexc(col)); c.fill()
    draw_emoji(c, "heart", -8, -32, 16)
    c.restore()

def scene2(c, t):
    lt = t - S[1]
    z = 1.05 + 0.08 * ease(clamp(lt / 4.0))
    c.save(); c.translate(360 - 360 * z, 900 - 160 - 900 * z); c.scale(z, z)
    night_room(c, t, "#4A2F4F", "#C2577F")
    calendar(c, t, 60, 430)
    look_photo = lt > 2.0
    hand = (420, 930) if look_photo else (300, 1000)
    s = her(330, SIT_Y, expr="sad" if lt < 2.8 else "cry", look=(-14, -8) if not look_photo else (12, 10),
            tears=seg(lt, 2.8, 3.4), hl=(380, 950) if look_photo else (280, 1000), hr=hand)
    draw_char(c, s, t)
    if look_photo: photo_frame(c, 430, 905, -0.1)
    blanket_front(c, "#C2577F")
    c.restore()

def scene3(c, t):
    lt = t - S[2]
    c.set_source_rgba(*hexc("#141A2A")); c.paint()
    # window on the right with passing lights + rain
    wx, wy, ww, wh = 330, 300, 380, 560
    c.save(); rrect(c, wx, wy, ww, wh, 30); c.clip()
    g = cairo.LinearGradient(0, wy, 0, wy + wh); g.add_color_stop_rgba(0, *hexc("#0F1730")); g.add_color_stop_rgba(1, *hexc("#24304E"))
    c.set_source(g); c.paint()
    for u, y, col, r in LIGHTS:
        x = wx + ww + 60 - ((u * 900 + lt * 520) % 900)
        gg = cairo.RadialGradient(x, y, 0, x, y, r)
        gg.add_color_stop_rgba(0, *hexc(col, 0.8)); gg.add_color_stop_rgba(1, *hexc(col, 0))
        c.set_source(gg); c.save(); c.translate(x, y); c.scale(3, 1); c.translate(-x, -y); c.arc(x, y, r, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_line_width(2)
    for i in range(40):
        x = wx + (i * 37 % ww); y = wy + ((i * 91 + lt * 700) % wh)
        c.set_source_rgba(0.8, 0.9, 1, 0.35); c.move_to(x, y); c.line_to(x - 14, y + 18); c.stroke()
    c.restore()
    rrect(c, wx, wy, ww, wh, 30); c.set_source_rgba(*hexc("#2C3448")); c.set_line_width(18); c.stroke()
    # seat back
    rrect(c, 60, 640, 300, 560, 40); fill_stroke(c, hexc("#3C5A8A"), 6)
    rrect(c, 90, 620, 240, 120, 30); fill_stroke(c, hexc("#EDE3D1"), 5)
    bump = 3 * math.sin(lt * 9)
    phone_up = lt < 3.6
    s = him(250, SIT_Y + bump, phone=phone_up, expr="smirk" if lt > 2.6 else "sad", look=(14, 6) if phone_up else (16, -6),
            blush=1 if lt > 2.6 else 0, hl=(200, 1010 + bump), hr=(360, 900 + bump) if phone_up else (300, 1010 + bump))
    draw_char(c, s, t)
    if phone_up: phone_glow(c, (360, 900), 0.35)
    rose(c, 180, 940 + bump, -0.5, 1.1)
    rrect(c, 250, 1000 + bump, 90, 70, 8); fill_stroke(c, hexc("#E0314B"), 5)                     # gift box
    c.set_source_rgba(*hexc("#FFD23F")); c.rectangle(288, 1000 + bump, 14, 70); c.fill()
    c.set_source_rgba(*hexc("#3C5A8A")); c.rectangle(0, 1100, W, 200); c.fill()
    # ticket chip
    k = back_out(seg(lt, 0.2, 0.5)) * (1 - seg(lt, 2.4, 2.7))
    if k > 0.02:
        c.save(); c.translate(W / 2, 220); c.scale(k, k)
        rrect(c, -220, -34, 440, 68, 20); fill_stroke(c, hexc("#FFFFFF"), 4)
        draw_emoji(c, "bus", -206, -22, 44)
        text(c, "night bus  •  10:30 PM", 30, 10, 24, hexc("#333333"))
        c.restore()
    # chat card
    if 1.0 <= lt < 4.6:
        a = ease(seg(lt, 1.0, 1.3)) * (1 - ease(seg(lt, 4.2, 4.6)))
        c.save(); c.translate(W / 2, 430)
        c.push_group()
        rrect(c, -230, -110, 460, 220, 24); fill_stroke(c, hexc("#1C1F26"), 5, hexc("#3A3F4B"))
        text(c, "Her", -200, -72, 22, (1, 1, 1, 1), anchor="l"); draw_emoji(c, "heart", -150, -92, 24)
        rrect(c, -205, -50, 250, 48, 16); c.set_source_rgba(*hexc("#2C313C")); c.fill()
        text(c, "missing you so much", -190, -18, 20, hexc("#E6E6E6"), anchor="l")
        if lt > 2.0:
            rrect(c, -40, 14, 250, 48, 16); c.set_source_rgba(*hexc("#2F6FDB")); c.fill()
            txt = "sleeping early today, gn"
            n = int(len(txt) * clamp((lt - 2.0) / 0.8))
            text(c, txt[:n], -26, 46, 19, (1, 1, 1, 1), anchor="l")
            if lt > 2.9: draw_emoji(c, "moon", 176, 22, 26)
        c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def corridor(c, t, door_open):
    g = cairo.LinearGradient(0, 0, 0, 1200); g.add_color_stop_rgba(0, *hexc("#F3D9B1")); g.add_color_stop_rgba(1, *hexc("#E2B98A"))
    c.set_source(g); c.rectangle(-300, 0, W + 600, 1400); c.fill()
    c.set_source_rgba(*hexc("#C99A6B")); c.rectangle(-300, 1170, W + 600, 300); c.fill()
    # sunrise light from the left
    gg = cairo.RadialGradient(-60, 380, 20, -60, 380, 700)
    gg.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.8); gg.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    c.set_source(gg); c.paint()
    # door frame
    rrect(c, 410, 470, 270, 710, 6); fill_stroke(c, hexc("#7A5232"), 6)
    c.rectangle(428, 488, 234, 692); c.set_source_rgba(*hexc("#2A1E16")); c.fill()              # dark inside
    rrect(c, 360, 780, 26, 40, 6); fill_stroke(c, hexc("#F2F2F2"), 3)                           # bell
    c.arc(373, 800, 6, 0, 2 * math.pi); c.set_source_rgba(*hexc("#E5484D")); c.fill()
    text(c, "402", 545, 455, 26, hexc("#7A5232"))

def door_panel(c, open_k):
    w = 234 * (1 - 0.82 * open_k)
    c.save(); c.translate(662, 0)
    c.move_to(0, 488); c.line_to(-w, 488 + 30 * open_k); c.line_to(-w, 1180 - 30 * open_k); c.line_to(0, 1180); c.close_path()
    fill_stroke(c, hexc("#A0703F"), 5)
    if w > 60:
        c.arc(-w + 26, 840, 8, 0, 2 * math.pi); c.set_source_rgba(*hexc("#F2C94C")); c.fill()
    c.restore()

def scene4(c, t):
    lt = t - S[3]
    z = 1.04 + 0.06 * ease(clamp(lt / 5))
    c.save(); c.translate(360 - 360 * z, 880 - 120 - 880 * z); c.scale(z, z)
    corridor(c, t, 0)
    ok = ease(seg(t, T_OPEN0, T_OPEN1))
    if ok > 0:
        if t < T_SHOCK: ex, tears, hl, hr, lk = "tired", 0, (480, 1010), (620, 1010), (-10, 0)
        elif t < T_TEARS: ex, tears, hl, hr, lk = "shock", 0, (480, 860), (620, 860), (-12, 0)
        else: ex, tears, hl, hr, lk = "joy", seg(t, T_TEARS, T_TEARS + 0.6), (515, 836), (585, 836), (-12, 0)
        draw_char(c, her(550, STAND_Y, legs="stand", expr=ex, tears=tears, look=lk, blush=1 if t > T_TEARS else 0, hl=hl, hr=hr), t)
    door_panel(c, ok)
    ring = T_BELL - 0.4 <= t < T_BELL + 0.2
    nerv = t < T_OPEN1
    hs = him(220, STAND_Y, legs="stand", expr="worried" if nerv else ("joy" if t > T_TEARS else "smirk"),
             sweat=1 if nerv else 0, look=(14, 0), blush=0 if nerv else 1,
             hl=(110, 910), hr=(365, 800) if ring else (340, 860))
    draw_char(c, hs, t)
    if not ring: rose(c, 350, 800, 0.35, 1.15)
    else: rose(c, 90, 860, -0.4, 1.0)
    if T_BELL <= t < T_BELL + 1.0:   # ding dong
        k = seg(t, T_BELL, T_BELL + 1.0)
        for i in range(2):
            draw_emoji(c, "bell", 330 + i * 40, 720 - 60 * k - i * 20, 34)
    c.restore()

def scene5(c, t):
    lt = t - S[4]
    z = 1.1 + 0.16 * ease(clamp(lt / 5.4))
    c.save(); c.translate(380 - 380 * z, 820 - 120 - 820 * z); c.scale(z, z)
    corridor(c, t, 1)
    door_panel(c, 1)
    k = ease(clamp(lt / 0.5))
    hx, gx = lerp(220, 300, k), lerp(550, 400, k)
    sway = 3 * math.sin(t * 2)
    draw_char(c, her(gx + sway, STAND_Y + 6, legs="stand", expr="joy", tears=0.8, look=(-12, 0), blush=1,
                     hl=(gx - 150, STAND_Y + 140), hr=(gx + 30, STAND_Y + 150)), t)
    draw_char(c, him(hx + sway, STAND_Y, legs="stand", expr="joy", tears=0.5, look=(12, 0), blush=1,
                     hl=(hx - 40, STAND_Y + 150), hr=(hx + 150, STAND_Y + 140)), t)
    # her near arm over his shoulder (drawn on top)
    limb(c, [(gx - 34, STAND_Y + 108), (gx - 90, STAND_Y + 110), (hx + 10, STAND_Y + 100)], 7)
    c.set_source_rgba(0, 0, 0, 1); c.arc(hx + 10, STAND_Y + 100, 9, 0, 2 * math.pi); c.fill()
    rose(c, hx + 150, STAND_Y + 150, 0.9, 1.0)
    c.restore()
    # golden glow + hearts
    g = cairo.RadialGradient(360, 620, 40, 360, 620, 640)
    g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.35 * ease(clamp(lt / 1.0))); g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
    c.set_source(g); c.paint()
    for x, ph, size in HEARTS:
        p = (lt * 0.35 + ph) % 1
        if lt > 0.4: draw_emoji(c, "heart", x + 20 * math.sin(t * 2 + ph * 6), 900 - 600 * p, size * (0.6 + 0.4 * (1 - p)))

SCENES = [scene1, scene2, scene3, scene4, scene5]

def bottom_caption(c, t):
    a = ease(seg(t, 0.6, 1.4)) * (1 - 0.65 * ease(seg(t, T_DARK, T_DARK + 0.8)))
    if t < S[1]: a *= 0.0          # split screen is busy at the bottom; caption joins from scene 2
    a = max(a, 0) if t >= S[1] else 0
    a *= ease(seg(t, S[1] + 0.3, S[1] + 1.0)) if t >= S[1] else 0
    if a <= 0: return
    lines = ("612 days of goodnight calls...", "all for this one hug.")
    for i, line in enumerate(lines):
        y = 1150 + i * 44
        for dx, dy in ((2, 3), (-1, 2), (0, 4)):
            text(c, line, W / 2 + dx, y + dy, 31, (0, 0, 0, 0.55 * a))
        text(c, line, W / 2, y, 31, (1, 1, 1, a))
    tw = text_width(c, lines[1], 31)
    if a > 0.05: draw_emoji(c, "holding_tears", W / 2 + tw / 2 + 8, 1164, 34)

def end_overlay(c, t):
    a = ease(seg(t, T_DARK, T_DARK + 0.8))
    if a <= 0: return
    c.set_source_rgba(0.02, 0.02, 0.04, 0.72 * a); c.paint()
    k = ease(seg(t, T_DARK + 0.5, T_DARK + 1.1))
    if k > 0:
        text(c, "@stickpov.daily", W / 2, 640, 34, (1, 1, 1, k))
        text(c, "distance means so little when someone means so much", W / 2, 690, 19, (0.85, 0.85, 0.92, k))
    k2 = ease(seg(t, T_DARK + 1.1, T_DARK + 1.7))
    if k2 > 0:
        pulse = 1 + 0.03 * math.sin(t * 5)
        c.save(); c.translate(W / 2, 770); c.scale(pulse, pulse)
        rrect(c, -110, -30, 220, 60, 30); c.set_source_rgba(1, 1, 1, 0.12 * k2); c.fill()
        text(c, "Follow", -18, 10, 26, (1, 1, 1, k2))
        if k2 > 0.5: draw_emoji(c, "heart", 40, -14, 26)
        c.restore()

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    i = max(k for k in range(5) if t >= S[k])
    SCENES[i](c, t)
    if i + 1 < 5 and t >= S[i + 1] - XF:
        c.push_group(); SCENES[i + 1](c, t); c.pop_group_to_source()
        c.paint_with_alpha(ease(seg(t, S[i + 1] - XF, S[i + 1])))
    # mood grade: cool at night, warm in the morning
    warm = ease(seg(t, S[3] - XF, S[3]))
    c.set_source_rgba(0.3, 0.5, 1, 0.06 * (1 - warm)); c.paint()
    c.set_source_rgba(1, 0.7, 0.35, 0.07 * warm); c.paint()
    g = cairo.RadialGradient(W / 2, H * 0.5, 260, W / 2, H * 0.5, 900)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    c.set_source(g); c.paint()
    if S[2] - XF <= t < S[3]: rain(c, t, "far")
    c.save(); c.scale(2, 2); c.set_source_surface(GRAIN[int(t * 12) % len(GRAIN)], 0, 0); c.paint(); c.restore()
    if t < 0.5:
        c.set_source_rgba(0, 0, 0, 1 - ease(seg(t, 0, 0.5))); c.paint()
    bottom_caption(c, t)
    end_overlay(c, t)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s_love_ld_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
