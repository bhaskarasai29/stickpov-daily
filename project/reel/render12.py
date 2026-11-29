"""Reel 12 (Mood / emotional, no dialogue): "replaying her last voice note... just to hear her say my name 💔".
Rainy night bus stop: hero alone on the bench, empty seat beside him, flickering tube light, bokeh city.
Phone lights up -> chat "Her" (last seen 2 years ago) -> he plays her 0:07 voice note (waveform plays) ->
holds the phone to his chest, eyes closed, tears, then a small bittersweet smile -> a bus roars past and
blocks the frame -> he is still sitting there, not getting on -> fade to dark."""
import cairo, math, sys, subprocess, random
import numpy as np
from render import (W, H, FPS, FLOOR, SIT_Y, STAND_Y, clamp, lerp, seg, ease, back_out, hexc,
                    draw_emoji, rrect, fill_stroke, text, text_width, limb, draw_char)

DUR = 15.0
T_PHONE0 = 3.0
T_CARD0, T_CARD1 = 3.5, 7.8
T_PLAY = 4.6
VN_LEN = 2.9                       # how long the waveform takes to play on screen
T_CHEST = 7.9
T_SMILE = 9.6
T_BUS0, T_BUS1 = 10.3, 11.7
T_DARK = 12.9
HERO_X = 300
BENCH_Y = 1062

rnd0 = random.Random(12)
BOKEH = [(rnd0.random() * W, 180 + rnd0.random() * 560, 14 + rnd0.random() * 42,
          rnd0.choice(["#FFB347", "#FFD27A", "#7FB2FF", "#FF7A7A", "#FFE9A8", "#9FE0FF"]), rnd0.random() * 6) for _ in range(36)]
RAIN_FAR = [(rnd0.random() * W, rnd0.random() * H, 600 + rnd0.random() * 300) for _ in range(90)]
RAIN_NEAR = [(rnd0.random() * W, rnd0.random() * H, 1300 + rnd0.random() * 500) for _ in range(38)]
SPLASH = [(rnd0.random() * W, 1185 + rnd0.random() * 90, rnd0.random()) for _ in range(26)]
WAVE = [0.25 + 0.75 * abs(math.sin(i * 1.7) * math.cos(i * 0.45)) for i in range(26)]
GRAIN = []
for i in range(6):
    g = np.random.RandomState(i + 20).randint(0, 255, (H // 2, W // 2)).astype(np.uint16)
    a = np.zeros((H // 2, W // 2, 4), np.uint8); gg = (g * 14 // 255).astype(np.uint8); a[..., 0] = a[..., 1] = a[..., 2] = gg; a[..., 3] = 14
    GRAIN.append(cairo.ImageSurface.create_for_data(bytearray(a.tobytes()), cairo.FORMAT_ARGB32, W // 2, H // 2, (W // 2) * 4))

def tube(t):
    """flickering tube light inside the shelter, 0..1"""
    f = 1.0
    for a, b in ((1.4, 1.48), (1.55, 1.6), (8.5, 8.56), (12.2, 12.3)):
        if a <= t < b: f = 0.35
    return f

# ---------------- world layers ----------------
def city(c, t):
    g = cairo.LinearGradient(0, 0, 0, 1000)
    g.add_color_stop_rgba(0, *hexc("#0E1628")); g.add_color_stop_rgba(1, *hexc("#283654"))
    c.set_source(g); c.rectangle(-200, -200, W + 400, 1300); c.fill()
    for x, h, col in ((-120, 360, "#1C2740"), (40, 300, "#202C46"), (190, 430, "#1A2540"), (360, 330, "#222F4B"), (520, 400, "#1D2943"), (680, 300, "#212D48")):
        c.set_source_rgba(*hexc(col)); c.rectangle(x, 1000 - h, 160, h); c.fill()
        for wy in range(1000 - h + 30, 980, 44):
            for wx in range(x + 16, x + 150, 36):
                if (wx * 7 + wy * 3) % 7 < 2:
                    c.set_source_rgba(*hexc("#FFD27A", 0.33)); c.rectangle(wx, wy, 14, 18); c.fill()
    for x, y, r, col, ph in BOKEH:
        a = 0.32 + 0.14 * math.sin(t * 0.8 + ph)
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, *hexc(col, a)); g.add_color_stop_rgba(0.7, *hexc(col, a * 0.6)); g.add_color_stop_rgba(1, *hexc(col, 0))
        c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def shelter_back(c, t):
    # glass back panel
    c.set_source_rgba(0.75, 0.85, 1, 0.08); c.rectangle(40, 560, 640, 470); c.fill()
    c.set_source_rgba(0.8, 0.9, 1, 0.18); c.set_line_width(3)
    for x in (40, 360, 680): c.move_to(x, 560); c.line_to(x, 1030); c.stroke()
    c.move_to(40, 1030); c.line_to(680, 1030); c.stroke()
    # route board
    rrect(c, 470, 640, 150, 190, 8); fill_stroke(c, hexc("#1B2A3F", 0.9), 4, hexc("#0B1220"))
    text(c, "BUS", 545, 690, 26, hexc("#FFD23F"))
    for i, r in enumerate(("12 - 7:40", "45 - 8:05", "47 - LAST")):
        text(c, r, 545, 730 + i * 30, 17, hexc("#C9D6EA"), font="DejaVu Sans Mono")
    # ground: dry slab under the roof, wet road in front
    c.set_source_rgba(*hexc("#2B2F3A")); c.rectangle(-200, 1030, W + 400, 160); c.fill()
    c.set_source_rgba(*hexc("#1A1D26")); c.rectangle(-200, 1180, W + 400, 300); c.fill()
    c.set_source_rgba(*hexc("#3A3F4C")); c.rectangle(-200, 1176, W + 400, 10); c.fill()

def bench(c):
    c.set_source_rgba(*hexc("#5A3B26")); rrect(c, 120, BENCH_Y - 8, 480, 26, 8); c.fill()
    c.set_source_rgba(0, 0, 0, 1); c.set_line_width(4); rrect(c, 120, BENCH_Y - 8, 480, 26, 8); c.stroke()
    for x in (160, 560):
        c.set_source_rgba(*hexc("#3A3F4C")); c.rectangle(x - 8, BENCH_Y + 18, 16, 1180 - BENCH_Y - 18); c.fill()

def bench_back(c):
    c.set_source_rgba(*hexc("#4A3020")); rrect(c, 130, 940, 460, 22, 8); c.fill()
    rrect(c, 130, 985, 460, 22, 8); c.fill()

def roof(c, t):
    c.set_source_rgba(*hexc("#141820")); c.rectangle(-60, 500, W + 120, 70); c.fill()
    c.set_source_rgba(*hexc("#252B38")); c.rectangle(-60, 562, W + 120, 10); c.fill()
    # tube light
    f = tube(t)
    rrect(c, 230, 576, 260, 14, 7); c.set_source_rgba(1, 0.95, 0.82, 0.35 + 0.65 * f); c.fill()
    g = cairo.RadialGradient(360, 600, 10, 360, 760, 560)
    g.add_color_stop_rgba(0, 1, 0.86, 0.6, 0.42 * f); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.set_source(g); c.rectangle(-200, 572, W + 400, 700); c.fill()
    # posts
    for x in (40, 680):
        c.set_source_rgba(*hexc("#2C3240")); c.rectangle(x - 10, 560, 20, 620); c.fill()

def puddle_reflections(c, t):
    for x, col in ((150, "#FFD27A"), (360, "#FFE9B0"), (560, "#7FB2FF")):
        for k in range(5):
            w = 30 - k * 4 + 6 * math.sin(t * 3 + k + x)
            c.set_source_rgba(*hexc(col, 0.16 - k * 0.025)); c.rectangle(x - w / 2 + 4 * math.sin(t * 5 + k), 1192 + k * 16, w, 10); c.fill()

def splashes(c, t):
    for x, y, ph in SPLASH:
        p = (t * 2.2 + ph) % 1
        c.set_source_rgba(0.85, 0.9, 1, 0.5 * (1 - p)); c.set_line_width(2)
        c.save(); c.translate(x, y); c.scale(1, 0.3); c.arc(0, 0, 4 + 16 * p, 0, 2 * math.pi); c.restore(); c.stroke()

# ---------------- hero ----------------
def hero_state(t):
    s = dict(x=HERO_X, hy=SIT_Y, legs="sit", phase=0.0, bag=False, phone=False,
             expr="sad", look=(4, 10), tears=0.0, sweat=0.0, twitch=0.0, slump=0.6)
    x, hy = HERO_X, SIT_Y
    lap_l, lap_r = (x - 40, hy + 190), (x + 50, hy + 190)
    hl, hr = lap_l, lap_r
    if t < T_PHONE0:
        s["look"] = (10, 8) if t < 1.8 else (16, 0)          # down, then at the empty seat beside him
    elif t < T_CHEST:
        s["phone"] = True; s["look"] = (6, 10)
        k = ease(seg(t, T_PHONE0, T_PHONE0 + 0.45))
        hr = (lerp(lap_r[0], x + 72, k), lerp(lap_r[1], hy + 118, k))
        s["expr"] = "innocent" if t < T_PLAY else "sad"
        s["tears"] = 0.55 * seg(t, T_PLAY + 1.2, T_PLAY + 2.2)
    else:
        k = ease(seg(t, T_CHEST, T_CHEST + 0.5))
        hr = (lerp(x + 72, x + 6, k), lerp(hy + 118, hy + 140, k)); hl = (lerp(lap_l[0], x - 14, k), lerp(lap_l[1], hy + 150, k))
        s["phone"] = True
        s["expr"] = "cry" if t < T_SMILE else "smirk"
        s["tears"] = 0.55 + 0.45 * seg(t, T_CHEST, T_CHEST + 0.8) if t < T_SMILE else 0.6
        s["look"] = (0, 6)
    s["hl"], s["hr"] = hl, hr
    return s

def sit_legs(c, s):
    x = s["x"]
    for side in (-1, 1):
        top = (x + 24 * side, BENCH_Y + 8); foot = (x + 30 * side, 1170)
        limb(c, [top, ((top[0] + foot[0]) / 2 + 4 * side, (top[1] + foot[1]) / 2), foot], 7)
        c.set_source_rgba(0, 0, 0, 1)
        c.save(); c.translate(foot[0] + 8 * side, foot[1]); c.scale(14, 7); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()

def phone_glow(c, t, s):
    if not s["phone"]: return
    a = 0.45 * ease(seg(t, T_PHONE0, T_PHONE0 + 0.4))
    if t >= T_CHEST: a *= 0.45
    x, y = s["hr"]
    g = cairo.RadialGradient(x, y - 30, 4, x - 30, y - 110, 230)
    g.add_color_stop_rgba(0, 0.6, 0.8, 1, a); g.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
    c.set_source(g); c.arc(x - 30, y - 110, 230, 0, 2 * math.pi); c.fill()

# ---------------- overlays (screen space) ----------------
def rain(c, t, layer):
    if layer == "far":
        c.set_line_width(1.4)
        for x, y0, sp in RAIN_FAR:
            y = (y0 + t * sp) % (H + 60) - 30
            c.set_source_rgba(0.78, 0.86, 1, 0.22); c.move_to(x, y); c.line_to(x - 4, y + 24); c.stroke()
    else:
        c.set_line_width(2.6)
        for x, y0, sp in RAIN_NEAR:
            y = (y0 + t * sp) % (H + 120) - 60
            c.set_source_rgba(0.85, 0.92, 1, 0.3); c.move_to(x, y); c.line_to(x - 9, y + 60); c.stroke()

def phone_card(c, t):
    if not (T_CARD0 <= t < T_CARD1): return
    k = ease(seg(t, T_CARD0, T_CARD0 + 0.45)) * (1 - ease(seg(t, T_CARD1 - 0.5, T_CARD1)))
    c.save(); c.translate(532, 430); c.scale(0.74 + 0.06 * k, 0.74 + 0.06 * k)
    c.push_group()
    rrect(c, -175, -235, 350, 470, 36); fill_stroke(c, hexc("#101114"), 6, hexc("#2A2A2A"))
    rrect(c, -157, -210, 314, 420, 20); c.set_source_rgba(*hexc("#1C1F26")); c.fill()
    c.arc(-105, -152, 30, 0, 2 * math.pi); c.set_source_rgba(*hexc("#3A3F4B")); c.fill()
    draw_emoji(c, "heart", -121, -168, 32)
    text(c, "Her", -60, -160, 28, (1, 1, 1, 1), anchor="l")
    text(c, "last seen 2 years ago", -60, -128, 17, hexc("#8E95A5"), anchor="l")
    text(c, "12 Mar 2024", 0, -86, 15, hexc("#6F7686"))
    rrect(c, -135, -66, 200, 50, 16); c.set_source_rgba(*hexc("#2C313C")); c.fill()
    text(c, "reached home?", -118, -34, 19, hexc("#E6E6E6"), anchor="l")
    # voice note bubble
    rrect(c, -135, -2, 270, 78, 22); c.set_source_rgba(*hexc("#2C313C")); c.fill()
    playing = t >= T_PLAY
    prog = clamp((t - T_PLAY) / VN_LEN) if playing else 0
    bx, by = -100, 37
    c.arc(bx, by, 22, 0, 2 * math.pi); c.set_source_rgba(*hexc("#4ADE80")); c.fill()
    c.set_source_rgba(*hexc("#10131A"))
    if playing and prog < 1:
        c.rectangle(bx - 8, by - 9, 6, 18); c.fill(); c.rectangle(bx + 2, by - 9, 6, 18); c.fill()
    else:
        c.move_to(bx - 6, by - 11); c.line_to(bx + 11, by); c.line_to(bx - 6, by + 11); c.close_path(); c.fill()
    for i, hgt in enumerate(WAVE):
        x = -66 + i * 7.4
        live = 1 + (0.35 * math.sin(t * 22 + i) if playing and prog < 1 and i / len(WAVE) < prog + 0.08 else 0)
        h = 6 + 30 * hgt * live
        done = i / len(WAVE) < prog
        c.set_source_rgba(*hexc("#4ADE80" if done else "#8E95A5"))
        rrect(c, x, by - h / 2, 4.5, h, 2.2); c.fill()
    secs = int(round(7 * prog)) if playing else 7
    text(c, f"0:{secs:02d}", 120, 66, 14, hexc("#8E95A5"), anchor="r")
    if playing and prog < 1:
        text(c, "playing...", 0, 112, 16, hexc("#4ADE80"))
    elif prog >= 1:
        text(c, "played 1,284 times", 0, 112, 16, hexc("#8E95A5"))
    c.pop_group_to_source(); c.paint_with_alpha(k)
    c.restore()

def bus(c, t):
    """headlight glare, then a bus passes right -> left across the whole frame"""
    if T_BUS0 - 0.7 <= t < T_BUS0 + 0.3:
        a = ease(seg(t, T_BUS0 - 0.7, T_BUS0)) * (1 - seg(t, T_BUS0, T_BUS0 + 0.3))
        g = cairo.RadialGradient(W + 40, 900, 10, W + 40, 900, 700)
        g.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.8 * a); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        c.set_source(g); c.paint()
    if not (T_BUS0 <= t < T_BUS1): return
    k = seg(t, T_BUS0, T_BUS1)
    L = 1500
    x0 = lerp(W + 40, -L - 40, k)
    c.save(); c.translate(x0, 0)
    rrect(c, 0, 560, L, 660, 30); c.set_source_rgba(*hexc("#B8322A")); c.fill()
    c.set_source_rgba(*hexc("#8E241E")); c.rectangle(0, 1040, L, 180); c.fill()
    for i in range(9):
        wx = 70 + i * 160
        rrect(c, wx, 620, 130, 200, 12); c.set_source_rgba(*hexc("#FFE3A3", 0.92)); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(wx, 760, 130, 60); c.fill()
    text(c, "47  LAST BUS", 300, 940, 46, hexc("#FFE3A3"))
    for wx in (200, 1200):
        c.set_source_rgba(*hexc("#111111")); c.arc(wx, 1220, 80, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 0.85, 1); c.arc(16, 1100, 22, 0, 2 * math.pi); c.fill()
    c.restore()
    # motion streaks
    c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(3)
    for i in range(10):
        y = 600 + i * 60
        c.move_to(clamp(x0 + L, 0, W), y); c.line_to(clamp(x0 + L + 200, 0, W), y); c.stroke()

def bottom_caption(c, t):
    a = ease(seg(t, 0.3, 1.0)) * (1 - 0.65 * ease(seg(t, T_DARK, T_DARK + 0.8)))
    if T_BUS0 <= t < T_BUS1: a *= 0.35
    if a <= 0: return
    lines = ("replaying her last voice note...", "just to hear her say my name.")
    for i, line in enumerate(lines):
        y = 1125 + i * 44
        for dx, dy in ((2, 3), (-1, 2), (0, 4)):
            text(c, line, W / 2 + dx, y + dy, 30, (0, 0, 0, 0.55 * a))
        text(c, line, W / 2, y, 30, (1, 1, 1, a))
    tw = text_width(c, lines[1], 30)
    if a > 0.05: draw_emoji(c, "broken_heart", W / 2 + tw / 2 + 8, 1141, 32)

def end_overlay(c, t):
    a = ease(seg(t, T_DARK, T_DARK + 0.8))
    if a <= 0: return
    c.set_source_rgba(0.02, 0.02, 0.04, 0.72 * a); c.paint()
    k = ease(seg(t, T_DARK + 0.5, T_DARK + 1.1))
    if k > 0:
        text(c, "@stickpov.daily", W / 2, 640, 34, (1, 1, 1, k))
        text(c, "some voices stay forever", W / 2, 690, 22, (0.8, 0.82, 0.9, k))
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
    z = 1.12 + 0.13 * ease(seg(t, 0, DUR))
    fx, fy = 370, 1000
    def cam(par):
        zz = 1 + (z - 1) * par
        c.translate(fx - fx * zz, fy - 90 - fy * zz); c.scale(zz, zz)
    c.save(); cam(0.45); city(c, t); c.restore()
    c.save(); cam(0.75); rain(c, t, "far"); c.restore()
    c.save(); cam(1.0)
    shelter_back(c, t)
    bench_back(c)
    d = hero_state(t)
    d2 = dict(d); d2["legs"] = "hidden"
    draw_char(c, d2, t)
    bench(c)
    sit_legs(c, d)
    phone_glow(c, t, d)
    roof(c, t)
    puddle_reflections(c, t)
    splashes(c, t)
    c.restore()
    g = cairo.RadialGradient(W / 2, H * 0.55, 250, W / 2, H * 0.55, 900)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.62)
    c.set_source(g); c.paint()
    c.set_source_rgba(0.3, 0.5, 1, 0.05); c.paint()            # cool grade
    rain(c, t, "near")
    bus(c, t)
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
            frame(tt).write_to_png(f"s12_{tt:05.2f}.png")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(bytes(frame(i / FPS).get_data()))
    p.stdin.close(); sys.exit(p.wait())
