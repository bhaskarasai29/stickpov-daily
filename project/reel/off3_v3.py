"""Off3 v3 (standup): after "We stood for 45 minutes...", the manager pops back in:
"Quick standup, guys! Just two minutes!" (tomorrow's), the team on the floor gives up -> then the end card."""
import math, sys
import numpy as np, cairo
import render2, render8, punch, punch8, splice
from render import (W, H, STAND_Y, lerp, seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke, text, draw_char)
from render2 import bubble, banner

T0 = render8.T_END          # 16.0: scene inserted before the end card
L = 3.7
DUR = render8.DUR + L
TF = 15.95

def base(t):
    return punch.overlay_frame(render8.frame, punch8.overlay, t)

def scene(t):
    u = t - T0
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    sh = 7 if 3.1 <= u < 3.45 else 0
    c.save(); c.translate(sh * math.sin(t * 97), sh * math.cos(t * 83))
    render2.draw_room(c, t)
    render8.draw_clock_board(c, TF)
    co = dict(render8.col_state(TF)); d = dict(render8.dev_state(TF))
    for s in (co, d):
        s["expr"] = "tired" if u < 0.6 else ("shock" if u < 3.1 else "dizzy"); s["look"] = (-14, -6)
    render8.put(c, co, t); render8.draw_mug(c, render8.COL_X - 150, render8.FLOOR - 4)
    render8.put(c, d, t)
    m = dict(x=-140.0, hy=STAND_Y, legs="walk", phase=0.0, bag=False, phone=False, expr="grin", look=(12, 0), tears=0.0,
             sweat=0.0, twitch=0.0, slump=0.0, body="#4A4F5C", tie="#D93A3A", bald=True, glasses=True, mustache=True, steam=0.0)
    if u < 0.55:
        k = seg(u, 0, 0.55); m["x"] = lerp(-140, render8.MGR_X, k); m["phase"] = u * 12
        m["hy"] = STAND_Y - abs(math.sin(m["phase"])) * 8
        hl = (m["x"] - 60 - 20 * math.sin(m["phase"]), m["hy"] + 235); hr = (m["x"] + 60 + 20 * math.sin(m["phase"]), m["hy"] + 235)
    else:
        m["x"] = render8.MGR_X; m["legs"] = "stand"; x = m["x"]
        m["hy"] = STAND_Y - abs(math.sin(t * 8)) * 10; hy = m["hy"]
        hl = (x - 62, hy + 200); hr = (x + 120 + 16 * math.sin(t * 11), hy + 10 + 10 * math.sin(t * 22))
    m["hl"], m["hr"] = hl, hr
    draw_char(c, m, t)
    c.restore()
    if u >= 0.7:                                              # the stopwatch is back
        k = back_out(seg(u, 0.7, 1.0))
        c.save(); c.translate(604, 492); c.scale(k, k); c.rotate(0.06)
        rrect(c, -104, -36, 212, 72, 18); fill_stroke(c, hexc("#FFFFFF"), 5)
        text(c, "2:00", 22, 14, 34, hexc("#111111"), font="DejaVu Sans Mono"); draw_emoji(c, "stopwatch", -86, -24, 44)
        c.restore()
    banner(c, t, "NEXT DAY, 10 AM", "calendar", hexc("#D93A3A"), T0 + 0.3, T0 + L)
    bubble(c, t, T0 + 0.55, T0 + 3.3, 300, 470, ["Quick standup, guys!", "Just 2 minutes!"], (-150, 110), size=28)
    bubble(c, t, T0 + 3.15, T0 + L, 470, 640, ["NOOO!"], (-30, 100), emo="skull", size=36)
    render8.caption(c)
    return surf

def frame(t):
    if t < T0: return base(t)
    if t < T0 + L: return scene(t)
    return base(t - L)

def extra(m):
    m.add(splice.tone(splice.note(84), 0.3, 0.1), T0 + 0.05, 0.25)                    # "ding" doorway
    for i in range(3): m.add(splice.tone(85, 0.12, 0.03), T0 + 0.05 + i * 0.17, 0.5)
    for i in range(4): m.add(splice.noise(0.05, 0.012), T0 + 0.55 + i * 0.112, 0.35)  # claps
    m.add(m.wav("../tts/s1.wav"), T0 + 0.6)
    for b in range(9):
        m.add(splice.tone(splice.note(60 + (0, 4, 7)[b % 3]), 0.2, 0.08), T0 + 0.6 + b * 0.28, 0.12)
    m.add(splice.tone(60, 0.35, 0.1) + splice.lowpass(splice.noise(0.35, 0.08), 30), T0 + 3.15, 0.7)
    m.add(m.wav("../tts/d4.wav"), T0 + 3.2)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in map(float, sys.argv[2:]): frame(t).write_to_png(f"o3v3_{t:05.2f}.png")
        sys.exit()
    np.random.seed(33)
    splice.build_audio("../videos/Off3_Standup_2_Mins_v2.mp4", T0, L, extra, "off3_v3.wav")
    splice.render(frame, DUR, "off3_v3_tmp.mp4")
    splice.mux("off3_v3_tmp.mp4", "off3_v3.wav", "../videos/Off3_Standup_2_Mins_v3.mp4", (267, 166))
    print("ok", DUR)
