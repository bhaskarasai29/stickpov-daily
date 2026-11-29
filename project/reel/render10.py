"""Reel 10 (Mood / emotional, no dialogue): "still ordering two coffees... out of habit 💔".
Cinematic 2D: rainy night cafe window, bokeh city lights, warm pendant lamp, two cups, empty chair,
slow push-in with parallax, vignette + film grain. Hero checks phone ("last seen 2 years ago"),
slides the second cup to the empty chair, leaves. Steam keeps rising from her cup."""
import cairo, math, sys, subprocess, random
import numpy as np
from render import (W, H, FPS, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)

DUR = 15.0
T_PHONE0, T_PHONE1 = 3.2, 5.6
T_SLIDE0, T_SLIDE1 = 6.0, 7.4
T_STAND, T_WALK0, T_WALK1 = 8.6, 9.0, 10.9
T_DARK = 13.2
HERO_X = 250
TABLE_Y = 1000
CUP_HIS = (330, TABLE_Y + 6)
CUP_HER0, CUP_HER1 = (420, TABLE_Y + 8), (520, TABLE_Y + 4)

rnd0 = random.Random(10)
BOKEH = [(rnd0.random() * W, 260 + rnd0.random() * 520, 14 + rnd0.random() * 40,
          rnd0.choice(["#FFB347", "#FFD27A", "#7FB2FF", "#FF7A7A", "#FFE9A8"]), rnd0.random() * 6) for _ in range(34)]
DROPS = [(rnd0.random() * W, rnd0.random() * 720 + 190, 3 + rnd0.random() * 6, 20 + rnd0.random() * 60, rnd0.random() * 10) for _ in range(60)]
GRAIN = []
for i in range(6):
    g = (np.random.RandomState(i).randint(0, 255, (H // 2, W // 2)) ).astype(np.uint8)
    a = np.zeros((H // 2, W // 2, 4), np.uint8); gg = (g.astype(np.uint16) * 14 // 255).astype(np.uint8); a[..., 0] = a[..., 1] = a[..., 2] = gg; a[..., 3] = 14
    surf = cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, W // 2, H // 2, (W // 2) * 4)
    GRAIN.append(surf)

def her_cup_pos(t):
    k = ease(seg(t, T_SLIDE0 + 0.3, T_SLIDE1))
    return (lerp(CUP_HER0[0], CUP_HER1[0], k), lerp(CUP_HER0[1], CUP_HER1[1], k))

# ---------------- layers ----------------
def outside(c, t):
    g = cairo.LinearGradient(0, 180, 0, 900)
    g.add_color_stop_rgba(0, *hexc("#16223A")); g.add_color_stop_rgba(1, *hexc("#2C3B57"))
    c.set_source(g); c.rectangle(0, 180, W, 720); c.fill()
    for x, h, col in ((0, 330, "#24314A"), (150, 260, "#1E2A41"), (300, 380, "#26344F"), (470, 300, "#1F2B43"), (600, 350, "#25324C")):
        c.set_source_rgba(*hexc(col, 0.9)); c.rectangle(x, 900 - h, 160, h); c.fill()
        for wy in range(900 - h + 30, 880, 46):
            for wx in range(x + 18, x + 150, 38):
                if (wx * 7 + wy) % 5 < 2:
                    c.set_source_rgba(*hexc("#FFD27A", 0.35)); c.rectangle(wx, wy, 16, 20); c.fill()
    for x, y, r, col, ph in BOKEH:
        a = 0.35 + 0.15 * math.sin(t * 0.8 + ph)
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *hexc(col, a)); g.add_color_stop_rgba(0.7, *hexc(col, a * 0.6)); g.add_color_stop_rgba(1, *hexc(col, 0))
        c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def glass_rain(c, t):
    c.set_line_width(1.5)
    rnd = random.Random(3)
    for i in range(70):                                     # falling streaks behind the glass
        x = rnd.random() * W; sp = 700 + rnd.random() * 500; y = (rnd.random() * 900 + t * sp) % 760 + 170
        c.set_source_rgba(0.8, 0.88, 1, 0.22); c.move_to(x, y); c.line_to(x - 3, y + 26); c.stroke()
    for x, y0, r, sp, ph in DROPS:                          # drops sliding down the glass
        y = 190 + (y0 - 190 + t * sp) % 710
        c.set_source_rgba(0.85, 0.92, 1, 0.18); c.set_line_width(r * 0.6)
        c.move_to(x, y - sp * 0.6); c.line_to(x, y); c.stroke()
        c.set_source_rgba(0.9, 0.95, 1, 0.5); c.arc(x, y, r * 0.6, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.7); c.arc(x - r * 0.2, y - r * 0.2, r * 0.18, 0, 2 * math.pi); c.fill()

def interior(c, t):
    c.set_source_rgba(*hexc("#4A2E1F")); c.rectangle(0, 0, W, 180); c.fill()             # wall above window
    c.set_source_rgba(*hexc("#5A3826")); c.rectangle(0, 900, W, H - 900); c.fill()       # wainscot
    c.set_source_rgba(*hexc("#4A2E1F")); c.set_line_width(4)
    for x in range(0, W + 1, 90): c.move_to(x, 920); c.line_to(x, FLOOR); c.stroke()
    c.set_source_rgba(*hexc("#3A2418")); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    # window frame + mullions
    c.set_source_rgba(*hexc("#2A1A12")); c.set_line_width(26); c.rectangle(-10, 180, W + 20, 720); c.stroke()
    c.set_line_width(14); c.move_to(W / 2, 180); c.line_to(W / 2, 900); c.stroke()
    c.set_source_rgba(*hexc("#6B4431")); c.rectangle(0, 890, W, 22); c.fill()             # sill
    # "COFFEE" frame on the right wall strip
    rrect(c, 600, 40, 96, 120, 6); fill_stroke(c, hexc("#2A1A12"), 4)
    text(c, "COFFEE", 648, 110, 16, hexc("#E8C99A"))
    # pendant lamp with glow
    limb(c, [(520, 0), (520, 150)], 3)
    c.move_to(470, 200); c.curve_to(470, 150, 570, 150, 570, 200); c.close_path(); fill_stroke(c, hexc("#1E1E1E"), 4)
    fl = 1 - 0.25 * (1 if (T_DARK - 1.6 < t < T_DARK - 1.45 or T_DARK - 1.2 < t < T_DARK - 1.1) else 0)
    g = cairo.RadialGradient(520, 210, 10, 520, 260, 520)
    g.add_color_stop_rgba(0, 1, 0.82, 0.5, 0.55 * fl); g.add_color_stop_rgba(1, 1, 0.7, 0.4, 0)
    c.set_source(g); c.paint()
    c.set_source_rgba(1, 0.92, 0.7, fl); c.arc(520, 204, 14, 0, 2 * math.pi); c.fill()

def chair(c, x, back_side):
    c.set_source_rgba(*hexc("#7A4A2C")); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
    bx = x + back_side * 40
    c.move_to(bx, 1060); c.curve_to(bx, 880, bx + back_side * 6, 850, bx - back_side * 10, 830); c.stroke()
    c.arc(bx - back_side * 30, 900, 34, math.pi, 2 * math.pi); c.stroke()
    c.save(); c.translate(x, 1064); c.scale(70, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*hexc("#8A5636")); c.fill()
    for dx in (-50, 50): limb(c, [(x + dx, 1068), (x + dx * 1.15, FLOOR + 30)], 7)

def table(c):
    c.set_source_rgba(*hexc("#2E1C13")); c.rectangle(392, TABLE_Y + 20, 26, FLOOR - TABLE_Y); c.fill()
    c.save(); c.translate(405, FLOOR + 30); c.scale(90, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(405, TABLE_Y + 10); c.scale(250, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*hexc("#8B5A36")); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); c.stroke()
    c.save(); c.translate(405, TABLE_Y + 4); c.scale(236, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*hexc("#A36C43")); c.fill()

def cup(c, x, y, t, steam=1.0, ph=0.0):
    c.save(); c.translate(x, y); c.scale(30, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); fill_stroke(c, hexc("#F4F1EA"), 3)
    c.move_to(x - 20, y - 34); c.line_to(x - 16, y - 2); c.line_to(x + 16, y - 2); c.line_to(x + 20, y - 34); c.close_path(); fill_stroke(c, hexc("#FFFFFF"), 3)
    c.save(); c.translate(x, y - 34); c.scale(20, 5); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_source_rgba(*hexc("#5C3A21")); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(3); c.arc(x + 22, y - 20, 8, -math.pi / 2, math.pi / 2); c.stroke()
    if steam > 0:
        for i in range(3):
            p = (t * 0.35 + i / 3 + ph) % 1
            c.set_source_rgba(1, 1, 1, 0.35 * steam * math.sin(p * math.pi))
            c.set_line_width(5 - 2 * p)
            sx = x - 8 + i * 8
            c.move_to(sx, y - 40 - 90 * p)
            c.curve_to(sx + 10 * math.sin(t * 1.3 + i), y - 60 - 90 * p, sx - 10, y - 80 - 90 * p, sx + 6 * math.sin(t + i), y - 100 - 90 * p); c.stroke()

def phone_on_table(c, t, d):
    if T_PHONE0 - 0.2 <= t < T_PHONE1:
        return                                              # in his hand (drawn by hero hand)
    x, y = (280, TABLE_Y + 14)
    c.save(); c.translate(x, y); c.scale(1, 0.4); rrect(c, -18, -30, 36, 60, 6); c.restore(); fill_stroke(c, hexc("#1A1A1A"), 3)

def hero_state(t):
    s = dict(x=HERO_X, hy=SIT_Y, legs="hidden", phase=0.0, bag=False, phone=False,
             expr="sad", look=(-8, -10), tears=0.0, sweat=0.0, twitch=0.0, slump=0.5)
    x, hy = HERO_X, SIT_Y
    hl, hr = (x + 20, TABLE_Y - 30), (CUP_HIS[0] - 22, CUP_HIS[1] - 20)     # hands around his cup
    if t < T_PHONE0:
        s["look"] = (-10, -12) if t < 1.8 else (12, 6)                     # out the window, then at her cup
    elif t < T_PHONE1:                                                    # checks the phone
        s["phone"] = True; s["look"] = (6, 10); s["expr"] = "innocent" if t < T_PHONE0 + 0.6 else "sad"
        k = ease(seg(t, T_PHONE0 - 0.2, T_PHONE0 + 0.2)) * (1 - ease(seg(t, T_PHONE1 - 0.3, T_PHONE1)))
        hr = (lerp(CUP_HIS[0] - 22, x + 70, k), lerp(CUP_HIS[1] - 20, hy + 120, k))
        s["tears"] = seg(t, T_PHONE0 + 1.2, T_PHONE0 + 1.8) * 0.6
    elif t < T_STAND:                                                     # slides her cup to her chair
        s["look"] = (14, 8); s["tears"] = 0.6 * (1 - seg(t, T_SLIDE1, T_STAND))
        k = ease(seg(t, T_SLIDE0, T_SLIDE0 + 0.3)) * (1 - ease(seg(t, T_SLIDE1, T_SLIDE1 + 0.4)))
        cx, cy = her_cup_pos(t)
        hr = (lerp(CUP_HIS[0] - 22, cx - 24, k), lerp(CUP_HIS[1] - 20, cy - 22, k))
        if t > T_SLIDE1 + 0.3: s["expr"] = "smirk"; s["look"] = (14, 4)   # small sad smile
    else:                                                                 # stands and leaves
        k = ease(seg(t, T_STAND, T_WALK0))
        s["hy"] = lerp(SIT_Y, STAND_Y, k); s["legs"] = "stand" if k > 0.5 else "hidden"
        s["expr"] = "sad"; s["look"] = (14, 0); s["slump"] = 0.3
        if t >= T_WALK0:
            kk = seg(t, T_WALK0, T_WALK1)
            s["x"] = lerp(x, 840, kk); s["legs"] = "walk"; s["phase"] = (t - T_WALK0) * 7
            s["hy"] = STAND_Y - abs(math.sin(s["phase"])) * 5
        x2, hy2 = s["x"], s["hy"]
        hl = (x2 - 58 - 12 * math.sin(s["phase"]), hy2 + 230); hr = (x2 + 58 + 12 * math.sin(s["phase"]), hy2 + 230)
    s["hl"], s["hr"] = hl, hr
    return s

def phone_card(c, t):
    if not (T_PHONE0 + 0.3 <= t < T_PHONE1 - 0.2): return
    k = ease(seg(t, T_PHONE0 + 0.3, T_PHONE0 + 0.7)) * (1 - ease(seg(t, T_PHONE1 - 0.6, T_PHONE1 - 0.2)))
    c.save(); c.translate(W / 2, 520); c.scale(0.92 + 0.08 * k, 0.92 + 0.08 * k)
    c.push_group()
    rrect(c, -170, -230, 340, 460, 36); fill_stroke(c, hexc("#101114"), 6, hexc("#2A2A2A"))
    rrect(c, -152, -205, 304, 410, 20); c.set_source_rgba(*hexc("#1C1F26")); c.fill()
    c.arc(-100, -150, 30, 0, 2 * math.pi); c.set_source_rgba(*hexc("#3A3F4B")); c.fill()
    draw_emoji(c, "heart", -116, -166, 32)
    text(c, "❤️", -40, -146, 1, (0, 0, 0, 0))
    text(c, "Her", -55, -158, 28, (1, 1, 1, 1), anchor="l")
    text(c, "last seen 2 years ago", -55, -126, 17, hexc("#8E95A5"), anchor="l")
    rrect(c, -130, -70, 220, 56, 16); c.set_source_rgba(*hexc("#2C313C")); c.fill()
    text(c, "save me a seat", -112, -34, 19, hexc("#E6E6E6"), anchor="l")
    draw_emoji(c, "tea", 40, -56, 26)
    rrect(c, -30, 6, 160, 50, 16); c.set_source_rgba(*hexc("#2F6FDB")); c.fill()
    text(c, "always.", -10, 39, 20, (1, 1, 1, 1), anchor="l")
    text(c, "Seen", 120, 74, 14, hexc("#8E95A5"), anchor="r")
    c.pop_group_to_source(); c.paint_with_alpha(k)
    c.restore()

def bottom_caption(c, t):
    a = ease(seg(t, 0.3, 1.0)) * (1 - 0.65 * ease(seg(t, T_DARK, T_DARK + 0.8)))
    if a <= 0: return
    for i, line in enumerate(("still ordering two coffees...", "out of habit.")):
        y = 1110 + i * 44
        for dx, dy in ((2, 3), (-1, 2), (0, 4)):
            text(c, line, W / 2 + dx, y + dy, 32, (0, 0, 0, 0.55 * a))
        w = text(c, line, W / 2, y, 32, (1, 1, 1, a)) if False else None
        text(c, line, W / 2, y, 32, (1, 1, 1, a))
    tw = text_width(c, "out of habit.", 32)
    draw_emoji(c, "broken_heart", W / 2 + tw / 2 + 8, 1124, 34) if a > 0.05 else None

def end_overlay(c, t):
    a = ease(seg(t, T_DARK, T_DARK + 0.8))
    if a <= 0: return
    c.set_source_rgba(0.02, 0.02, 0.04, 0.72 * a); c.paint()
    k = ease(seg(t, T_DARK + 0.5, T_DARK + 1.1))
    if k > 0:
        text(c, "@stickpov.daily", W / 2, 640, 34, (1, 1, 1, k))
        text(c, "some stories don't need words", W / 2, 690, 22, (0.8, 0.82, 0.9, k))
    k2 = ease(seg(t, T_DARK + 1.2, T_DARK + 1.8))
    if k2 > 0:
        pulse = 1 + 0.03 * math.sin(t * 5)
        c.save(); c.translate(W / 2, 770); c.scale(pulse, pulse)
        rrect(c, -110, -30, 220, 60, 30); c.set_source_rgba(1, 1, 1, 0.12 * k2); c.fill()
        text(c, "Follow ♥", 0, 10, 26, (1, 1, 1, k2))
        c.restore()

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_antialias(cairo.ANTIALIAS_BEST)
    z = 1.42 + 0.16 * ease(seg(t, 0, DUR))                  # close framing + slow push-in
    fx, fy = 418, 1010
    def cam(par):
        zz = 1 + (z - 1) * par
        c.translate(fx - fx * zz, fy - fy * zz); c.scale(zz, zz)
    c.save(); cam(0.5); outside(c, t); glass_rain(c, t); c.restore()
    c.save(); cam(1.0)
    interior(c, t)
    chair(c, 560, 1)                                        # her (empty) chair
    chair(c, 150, -1)                                       # his chair
    d = hero_state(t)
    draw_char(c, d, t)
    table(c)
    cup(c, *CUP_HIS, t, steam=1.0)
    cup(c, *her_cup_pos(t), t, steam=1.0, ph=0.5)
    phone_on_table(c, t, d)
    c.restore()
    # vignette + warm grade + grain
    g = cairo.RadialGradient(W / 2, H * 0.58, 250, W / 2, H * 0.58, 900)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.62)
    c.set_source(g); c.paint()
    c.set_source_rgba(1, 0.6, 0.3, 0.06); c.paint()
    c.save(); c.scale(2, 2); c.set_source_surface(GRAIN[int(t * 12) % len(GRAIN)], 0, 0); c.paint(); c.restore()
    if t < 0.6:
        c.set_source_rgba(0, 0, 0, 1 - ease(seg(t, 0, 0.6))); c.paint()
    phone_card(c, t)
    bottom_caption(c, t)
    end_overlay(c, t)
    return surf

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"s10_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
