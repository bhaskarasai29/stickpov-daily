"""Mood reel (no dialogue): "sold my bike last year. / still can't sell his scooter. 💔"
Rainy night, building parking under a tube light. A covered scooter. Hero pulls the cover off, wipes
the dust, a warm sepia memory plays (dad riding it, little hero standing in front, both laughing).
Back in the present he sits on it, hands on the handlebar, tears, then a small smile. Pats the
headlight, covers it again and walks away. Fade to dark."""
import cairo, math, sys, subprocess, random
from render import (W, H, FPS, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)
from render12 import city, rain, GRAIN

DUR = 15.5
T_PULL0, T_PULL1 = 2.6, 3.6
T_WIPE0, T_WIPE1 = 3.8, 5.0
T_MEM0, T_MEM1 = 5.2, 8.9
T_SIT0, T_SIT1 = 9.0, 9.6
T_SMILE = 11.2
T_UP = 12.0
T_COVER0, T_COVER1 = 12.4, 13.0
T_WALK0, T_WALK1 = 13.0, 14.4
T_DARK = 13.7
SC_X = 430                      # scooter centre
WR, WF = SC_X - 120, SC_X + 135  # rear / front wheel x
WY = FLOOR - 40
SEAT_Y = 968

rnd = random.Random(21)
DUST = [(rnd.uniform(-110, 60), rnd.uniform(-20, 140), rnd.uniform(2, 5)) for _ in range(40)]
PUFF = [(rnd.uniform(-1, 1), rnd.uniform(-1, 0.2), rnd.uniform(4, 9)) for _ in range(18)]

# ---------------- set ----------------
def parking(c, t):
    c.set_source_rgba(*hexc("#3A4152")); c.rectangle(-200, 400, W + 400, 640); c.fill()           # back wall
    c.set_source_rgba(*hexc("#333A4A")); c.rectangle(-200, 820, W + 400, 220); c.fill()           # lower band
    for x in (-40, 520):                                                                          # pillars
        c.set_source_rgba(*hexc("#4A5264")); c.rectangle(x, 400, 110, 780); c.fill()
        c.set_source_rgba(*hexc("#F2C94C"));
        for k in range(5): c.rectangle(x, 1040 + k * 28, 110, 14); c.fill()
    c.set_source_rgba(*hexc("#2A2F3B")); c.rectangle(-200, 1040, W + 400, 140); c.fill()           # floor far
    c.set_source_rgba(*hexc("#22262F")); c.rectangle(-200, FLOOR, W + 400, 400); c.fill()          # floor near
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(5)                                         # bay line
    c.move_to(140, FLOOR + 20); c.line_to(110, FLOOR + 200); c.stroke()
    text(c, "B-04", 260, 760, 54, (1, 1, 1, 0.12))
    # open side: window to the rainy street
    c.save(); c.rectangle(170, 430, 330, 300); c.clip(); city(c, t); c.restore()
    c.set_source_rgba(*hexc("#1C2029")); c.set_line_width(14); c.rectangle(170, 430, 330, 300); c.stroke()
    c.set_line_width(6)
    for x in (280, 390): c.move_to(x, 430); c.line_to(x, 730); c.stroke()

def tube(c, t):
    f = 0.3 if (1.2 <= t < 1.28 or 1.36 <= t < 1.42 or 12.1 <= t < 12.2) else 1.0
    rrect(c, 260, 360, 300, 14, 7); c.set_source_rgba(1, 0.95, 0.82, 0.35 + 0.65 * f); c.fill()
    g = cairo.RadialGradient(410, 380, 10, 410, 700, 640)
    g.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.4 * f); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.set_source(g); c.rectangle(-200, 370, W + 400, 900); c.fill()

# ---------------- scooter ----------------
def wheel(c, x, y):
    c.arc(x, y, 40, 0, 2 * math.pi); c.set_source_rgba(*hexc("#151515")); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(5); c.stroke()
    c.arc(x, y, 18, 0, 2 * math.pi); c.set_source_rgba(*hexc("#9AA1AD")); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(3); c.stroke()

def scooter(c, t, dust=1.0, lit=0.0):
    body = hexc("#4E86B8")
    wheel(c, WR, WY); wheel(c, WF, WY)
    # rear cowl
    c.move_to(WR - 95, 1080); c.curve_to(WR - 110, 1000, WR - 60, 960, WR + 20, 962)
    c.line_to(WR + 110, 975); c.curve_to(WR + 140, 1010, WR + 140, 1060, WR + 120, 1110)
    c.line_to(WR - 60, 1112); c.curve_to(WR - 90, 1105, WR - 96, 1095, WR - 95, 1080); c.close_path()
    fill_stroke(c, body, 6)
    c.move_to(WR - 40, 1000); c.curve_to(WR - 20, 990, WR + 30, 990, WR + 60, 1000)            # dent
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(4); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(6); c.move_to(WR - 70, 1020); c.curve_to(WR - 60, 990, WR - 30, 978, WR, 976); c.stroke()
    # floorboard + front apron
    rrect(c, WR + 100, 1090, 150, 26, 8); fill_stroke(c, hexc("#2E3440"), 5)
    c.move_to(WF - 40, 1100); c.curve_to(WF - 50, 1000, WF - 40, 920, WF - 10, 880)
    c.line_to(WF + 20, 884); c.curve_to(WF + 10, 960, WF + 20, 1040, WF + 40, 1080); c.close_path()
    fill_stroke(c, body, 6)
    # front mudguard
    c.arc(WF, WY - 4, 50, math.pi, 2 * math.pi); c.line_to(WF + 50, WY - 4); c.close_path(); fill_stroke(c, body, 5)
    # seat
    rrect(c, WR - 70, SEAT_Y - 26, 190, 36, 16); fill_stroke(c, hexc("#2A1F1A"), 5)
    # handlebar + headlight
    limb(c, [(WF - 40, 860), (WF + 40, 856)], 9)
    c.arc(WF + 6, 880, 24, 0, 2 * math.pi); fill_stroke(c, hexc("#E8E3D6"), 5)
    if lit > 0:
        g = cairo.RadialGradient(WF + 6, 880, 4, WF + 6, 880, 120)
        g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.8 * lit); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
        c.set_source(g); c.arc(WF + 6, 880, 120, 0, 2 * math.pi); c.fill()
    # keychain with a tiny photo
    sw = 0.35 * math.sin(t * 2.2)
    c.save(); c.translate(WF - 30, 900); c.rotate(sw)
    limb(c, [(0, 0), (0, 30)], 2)
    rrect(c, -14, 30, 28, 34, 4); fill_stroke(c, hexc("#F2E6C8"), 3)
    c.arc(-4, 42, 5, 0, 2 * math.pi); c.arc(6, 46, 3.5, 0, 2 * math.pi); c.set_source_rgba(0.4, 0.3, 0.2, 1); c.fill()
    c.restore()
    # dust
    if dust > 0:
        for dx, dy, r in DUST:
            c.arc(WR + 40 + dx * 1.6, 975 + dy, r, 0, 2 * math.pi)
        c.set_source_rgba(0.75, 0.72, 0.66, 0.55 * dust); c.fill()

def cover(c, t):
    """grey tarp over the scooter; slides off to the left, then back on at the end"""
    if T_PULL1 <= t < T_COVER0: return
    if t < T_PULL1:
        k = ease(seg(t, T_PULL0, T_PULL1)); off = -520 * k; lift = 60 * math.sin(math.pi * k)
    else:
        k = 1 - ease(seg(t, T_COVER0, T_COVER1)); off = -520 * k; lift = 60 * math.sin(math.pi * k)
    c.save(); c.translate(off, -lift)
    c.move_to(WR - 120, FLOOR - 4); c.curve_to(WR - 140, 980, WR - 60, 900, WF - 40, 840)
    c.curve_to(WF + 20, 820, WF + 70, 860, WF + 70, 900); c.curve_to(WF + 80, 1000, WF + 70, 1100, WF + 80, FLOOR - 4)
    c.close_path(); fill_stroke(c, hexc("#6E7484"), 6)
    c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(4)
    for k2 in range(4):
        x = WR - 60 + k2 * 70; c.move_to(x, 930 + k2 * 6); c.curve_to(x + 20, 1000, x - 10, 1080, x + 10, FLOOR - 10); c.stroke()
    c.restore()

def puff(c, t):
    if not (T_WIPE0 <= t < T_WIPE1 + 0.6): return
    p = seg(t, T_WIPE0, T_WIPE1 + 0.6)
    for dx, dy, r in PUFF:
        c.arc(WR + 40 + dx * 140 * p, 960 + dy * 120 * p, r * (1 + 2 * p), 0, 2 * math.pi)
    c.set_source_rgba(0.8, 0.77, 0.7, 0.45 * (1 - p)); c.fill()

# ---------------- people ----------------
def hero_state(t):
    s = dict(x=150.0, hy=STAND_Y, legs="stand", phase=0.0, bag=False, phone=False,
             expr="sad", look=(14, 8), tears=0.0, sweat=0.0, twitch=0.0, slump=0.4)
    x, hy = s["x"], s["hy"]
    hl, hr = (x - 58, hy + 230), (x + 58, hy + 230)
    if t < T_PULL0:
        k = ease(seg(t, 0.4, 2.2)); s["x"] = x = lerp(70, 150, k)
        if t < 2.2: s["legs"] = "walk"; s["phase"] = t * 7; s["hy"] = hy = STAND_Y - abs(math.sin(s["phase"])) * 5
        hl, hr = (x - 58, hy + 230), (x + 58, hy + 230)
    elif t < T_WIPE0:
        k = ease(seg(t, T_PULL0, T_PULL0 + 0.25))
        hl = (lerp(x - 58, x + 90, k), lerp(hy + 230, hy + 190, k)); hr = (lerp(x + 58, x + 120, k), lerp(hy + 230, hy + 180, k))
        if t > T_PULL1 - 0.2: hl, hr = (x - 70, hy + 160), (x - 20, hy + 170)
        s["look"] = (14, 10)
    elif t < T_SIT0:
        if t < T_WIPE1:
            w = math.sin((t - T_WIPE0) * 14)
            hr = (WR + 20 + 50 * w, SEAT_Y - 30); hl = (x - 58, hy + 230)
        else:
            hl, hr = (x - 58, hy + 230), (x + 58, hy + 230)
        s["look"] = (14, 10) if t < T_MEM0 else (10, -6)
        s["expr"] = "sad" if t < T_MEM0 + 1.2 else "smirk"
    elif t < T_UP:
        k = ease(seg(t, T_SIT0, T_SIT1))
        s["x"] = x = lerp(150, WR + 20, k); s["hy"] = hy = lerp(STAND_Y, SEAT_Y - 262, k)
        hl = hr = (WF - 40, 860)
        hl = (lerp(x - 58, WF - 36, k), lerp(hy + 230, 862, k)); hr = (lerp(x + 58, WF + 36, k), lerp(hy + 230, 858, k))
        s["look"] = (12, 0)
        s["expr"] = "cry" if t < T_SMILE else "smirk"
        s["tears"] = seg(t, T_SIT1 + 0.4, T_SIT1 + 1.2) * (1 if t < T_SMILE else 0.6)
    else:
        k = ease(seg(t, T_UP, T_UP + 0.4))
        s["x"] = x = lerp(WR + 20, WF - 120, k); s["hy"] = hy = lerp(SEAT_Y - 262, STAND_Y, k)
        s["tears"] = 0.5; s["expr"] = "smirk"
        if t < T_COVER0:
            hr = (WF + 6, 900 + 4 * math.sin(t * 9)); hl = (x - 58, hy + 230)   # pats the headlight
        elif t < T_WALK0:
            hl, hr = (x - 40, hy + 120), (x + 40, hy + 120)
        else:
            kk = seg(t, T_WALK0, T_WALK1)
            s["x"] = x = lerp(WF - 120, -160, kk); s["legs"] = "walk"; s["phase"] = (t - T_WALK0) * 7
            s["hy"] = hy = STAND_Y - abs(math.sin(s["phase"])) * 5; s["look"] = (-14, 0)
            hl, hr = (x - 58 - 12 * math.sin(s["phase"]), hy + 230), (x + 58 + 12 * math.sin(s["phase"]), hy + 230)
    s["hl"], s["hr"] = hl, hr
    return s

def seat_legs(c, s):
    x = s["x"]; hip_y = s["hy"] + 258
    for side in (-1, 1):
        hip = (x + 16 * side, hip_y); knee = (x + 80 + 10 * side, hip_y + 18); foot = (x + 112 + 12 * side, 1086)
        limb(c, [hip, knee, foot], 7)
        c.set_source_rgba(0, 0, 0, 1)
        c.save(); c.translate(foot[0] + 10, foot[1]); c.scale(14, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def memory(c, t):
    """sepia flashback: dad riding, little son standing in front, both laughing"""
    if not (T_MEM0 <= t < T_MEM1): return
    a = ease(seg(t, T_MEM0, T_MEM0 + 0.7)) * (1 - ease(seg(t, T_MEM1 - 0.7, T_MEM1)))
    c.push_group()
    c.set_source_rgba(*hexc("#E9C98F")); c.paint()
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 1, 0.86, 0.55, 0.6); g.add_color_stop_rgba(1, 0.75, 0.55, 0.3, 0.6)
    c.set_source(g); c.paint()
    c.set_source_rgba(1, 0.95, 0.8, 0.6); c.arc(560, 520, 90, 0, 2 * math.pi); c.fill()        # setting sun
    c.set_source_rgba(*hexc("#B89466")); c.rectangle(-200, 1000, W + 400, 400); c.fill()       # road
    for i in range(6):                                                                        # speed lines
        y = 600 + i * 70; x0 = ((t * 600 + i * 170) % 900) - 200
        c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(4); c.move_to(x0, y); c.line_to(x0 + 120, y); c.stroke()
    bob = 4 * math.sin(t * 16)
    c.save(); c.translate(0, bob - 170)
    scooter(c, t, dust=0, lit=0.6)
    dad = dict(x=WR + 20, hy=SEAT_Y - 262, legs="stand", phase=0, bag=False, phone=False, expr="joy", look=(12, 0),
               tears=0, sweat=0, twitch=0, slump=0, body="#7A6A55", tie=None, mustache=True, glasses=True,
               hl=(WF - 36, 862), hr=(WF + 36, 858))
    dad["legs"] = "hidden"; draw_char(c, dad, t); seat_legs(c, dad)
    c.save(); c.translate(WF - 70, 1090); c.scale(0.55, 0.55); c.translate(-(WF - 70), -1090)   # the kid (young hero)
    kid = dict(x=WF - 70, hy=1090 - 420, legs="stand", phase=0, bag=False, phone=False, expr="joy", look=(14, -4),
               tears=0, sweat=0, twitch=0, slump=0, body="#E0574F", tie=None, hl=(WF - 150, 760), hr=(WF + 10, 760))
    draw_char(c, kid, t)
    c.restore()
    c.restore()
    for i in range(3):   # little hearts drifting up
        p = (t * 0.5 + i / 3) % 1
        draw_emoji(c, "heart", 300 + i * 90 + 20 * math.sin(t * 2 + i), 820 - 300 * p, 30)
    c.pop_group_to_source(); c.paint_with_alpha(0.95 * a)
    # soft white flash at the cut
    for t0 in (T_MEM0, T_MEM1 - 0.25):
        if t0 <= t < t0 + 0.25:
            c.set_source_rgba(1, 0.95, 0.85, 0.35 * (1 - (t - t0) / 0.25)); c.paint()

def bottom_caption(c, t):
    a = ease(seg(t, 0.3, 1.0)) * (1 - 0.65 * ease(seg(t, T_DARK, T_DARK + 0.8)))
    if a <= 0: return
    lines = ("sold my bike last year.", "still can't sell his scooter.")
    for i, line in enumerate(lines):
        y = 1125 + i * 44
        for dx, dy in ((2, 3), (-1, 2), (0, 4)):
            text(c, line, W / 2 + dx, y + dy, 31, (0, 0, 0, 0.55 * a))
        text(c, line, W / 2, y, 31, (1, 1, 1, a))
    tw = text_width(c, lines[1], 31)
    if a > 0.05: draw_emoji(c, "broken_heart", W / 2 + tw / 2 + 8, 1141, 32)

def end_overlay(c, t):
    a = ease(seg(t, T_DARK, T_DARK + 0.8))
    if a <= 0: return
    c.set_source_rgba(0.02, 0.02, 0.04, 0.72 * a); c.paint()
    k = ease(seg(t, T_DARK + 0.5, T_DARK + 1.1))
    if k > 0:
        text(c, "@stickpov.daily", W / 2, 640, 34, (1, 1, 1, k))
        text(c, "for every dad who never said it out loud", W / 2, 690, 21, (0.8, 0.82, 0.9, k))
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
    z = 1.08 + 0.14 * ease(seg(t, 0, DUR))
    fx, fy = 380, 1000
    c.save(); c.translate(fx - fx * z, fy - 190 - fy * z); c.scale(z, z)
    parking(c, t)
    tube(c, t)
    d = hero_state(t)
    sitting = T_SIT0 <= t < T_UP + 0.2
    if not sitting: draw_char(c, d, t)
    scooter(c, t, dust=1 - seg(t, T_WIPE0, T_WIPE1), lit=0.5 if T_UP <= t < T_COVER0 else 0)
    if sitting:
        d2 = dict(d); d2["legs"] = "hidden"; draw_char(c, d2, t); seat_legs(c, d)
    cover(c, t)
    puff(c, t)
    c.restore()
    memory(c, t)
    g = cairo.RadialGradient(W / 2, H * 0.55, 250, W / 2, H * 0.55, 900)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.6)
    c.set_source(g); c.paint()
    c.set_source_rgba(0.3, 0.5, 1, 0.05 * (0 if T_MEM0 <= t < T_MEM1 else 1)); c.paint()
    rain(c, t, "far"); rain(c, t, "near")
    c.save(); c.scale(2, 2); c.set_source_surface(GRAIN[int(t * 12) % len(GRAIN)], 0, 0); c.paint(); c.restore()
    if t < 0.6:
        c.set_source_rgba(0, 0, 0, 1 - ease(seg(t, 0, 0.6))); c.paint()
    bottom_caption(c, t)
    end_overlay(c, t)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s_scooter_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
