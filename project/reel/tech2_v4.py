"""Tech2 v4: AWS Emulator reel + bill ticker ($847 -> $0) during the terminal part + PLOT TWIST scene
before the end card: manager returns, "Zero bill? Great! Let's cut your salary too!", dev faints."""
import math, random, sys
import numpy as np, cairo
import render2, render5, punch, punch5, splice
from render import (W, H, SIT_Y, STAND_Y, lerp, seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke, text,
                    text_width, draw_char, draw_chair)
from render2 import bubble, banner
from render4 import draw_db, draw_s3

T0, L = 27.15, 5.0                      # twist inserted where the end card used to start
DUR = render5.DUR + L
BILL0, BILL1 = 17.95, 18.75             # ticker runs down when make_bucket succeeds

def bill_ticker(c, t):
    if not (15.0 <= t < 21.3): return
    k = back_out(seg(t, 15.0, 15.3)) * (1 - seg(t, 21.0, 21.3))
    v = 847.0 * (1 - ease(seg(t, BILL0, BILL1)))
    zero = v < 0.005
    c.save(); c.translate(W / 2, 300); c.scale(k, k); c.rotate(-0.02)
    rrect(c, -200, -40, 400, 80, 20); fill_stroke(c, hexc("#FFFFFF"), 5, hexc("#2FB463") if zero else hexc("#E5484D"))
    draw_emoji(c, "money", -186, -24, 48)
    text(c, "AWS BILL:", -120, 12, 26, hexc("#333333"), anchor="l")
    text(c, f"${v:,.2f}", 160, 14, 34, hexc("#2FB463") if zero else hexc("#E5484D"), anchor="r", font="DejaVu Sans Mono")
    c.restore()
    if BILL1 <= t < BILL1 + 1.6:                                         # confetti burst
        rnd = random.Random(12)
        for i in range(50):
            x0 = W / 2 + (rnd.random() - 0.5) * 300; vx = (rnd.random() - 0.5) * 700; vy = -300 - rnd.random() * 400
            tt = t - BILL1; x = x0 + vx * tt; y = 300 + vy * tt + 900 * tt * tt
            c.save(); c.translate(x, y); c.rotate(tt * 8 + i)
            c.set_source_rgba(*hexc(["#FF5A5A", "#FFD23F", "#4ADE80", "#5BC0F8", "#C77DFF"][i % 5], 1 - seg(t, BILL1 + 1.1, BILL1 + 1.6)))
            c.rectangle(-6, -4, 12, 8); c.fill(); c.restore()

def base(tn):
    surf = punch.overlay_frame(render5.frame, punch5.overlay, tn)
    c = cairo.Context(surf); bill_ticker(c, tn)
    return surf

def twist(tn):
    u = tn - T0
    told = 22.3
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    render5.RT = tn
    sh = 8 if 3.0 <= u < 3.35 else 0
    c.save(); c.translate(sh * math.sin(tn * 97), sh * math.cos(tn * 83))
    render2.draw_room(c, tn)
    draw_chair(c)
    d = render5.dev_state(told)
    d["sweat"] = 0; d["look"] = (-14, 0)
    if u < 0.6: d["expr"] = "innocent"
    elif u < 3.0: d["expr"] = "joy" if u < 1.6 else "shock"
    else:                                                           # faints
        k = ease(seg(u, 3.0, 3.4)); d["expr"] = "dizzy"; d["slump"] = 1; d["hy"] = SIT_Y + 30 * k
        d["hl"] = (400 - 90, SIT_Y + 230); d["hr"] = (400 + 90, SIT_Y + 230)
    draw_char(c, d, tn)
    render2.draw_desk(c, tn, d)
    db = render5.db_state(told); db["x"] = 62; db["expr"] = "shock" if u > 1.6 else "worried"; db["sweat"] = 1 if u > 1.6 else 0
    draw_db(c, tn, db)
    s3 = render5.s3_state(told); s3["expr"] = "shock" if u > 1.6 else "joy"; s3["wave"] = 0
    draw_s3(c, tn, s3)
    m = dict(x=-120.0, hy=STAND_Y, legs="walk", phase=0.0, bag=False, phone=False, expr="grin", look=(12, 0), tears=0.0,
             sweat=0.0, twitch=0.0, slump=0.0, body="#4A4F5C", tie="#D93A3A", bald=True, glasses=True, mustache=True, steam=0.0)
    if u < 0.7:
        k = seg(u, 0, 0.7); m["x"] = lerp(-120, 236, k); m["phase"] = u * 12; m["hy"] = STAND_Y - abs(math.sin(m["phase"])) * 8
        hl = (m["x"] - 60 - 20 * math.sin(m["phase"]), m["hy"] + 235); hr = (m["x"] + 60 + 20 * math.sin(m["phase"]), m["hy"] + 235)
    else:
        m["x"] = 236; m["legs"] = "stand"; x, hy = 236, STAND_Y
        hl = (x - 62, hy + 200)
        if u < 1.7: hr = (x + 120, hy + 20 + 10 * math.sin(tn * 10)); m["expr"] = "joy"     # thumbs up / clapping
        else: hr = (x + 130, hy + 90); m["expr"] = "angry_smirk"                        # points at the dev
    m["hl"], m["hr"] = hl, hr
    draw_char(c, m, tn)
    c.restore()
    if 3.0 <= u < 3.6:
        c.set_source_rgba(1, 0, 0, 0.22 * (1 - seg(u, 3.0, 3.6))); c.paint()
    banner(c, tn, "PLOT TWIST", "skull", hexc("#D93A3A"), T0 + 0.75, T0 + L)
    bubble(c, tn, T0 + 0.75, T0 + 3.85, 330, 470, ["Zero bill? Great!", "Let's cut your", "salary too!"], (-110, 130), emo="money", size=28,
           color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"))
    bubble(c, tn, T0 + 3.4, T0 + L, 470, 640, ["No... no, no..."], (-40, 100), emo="crying", size=30)
    render5.caption(c)
    return surf

def frame(tn):
    if tn < T0: return base(tn)
    if tn < T0 + L: return twist(tn)
    return base(tn - L)

def extra(m):
    # bill ticker: countdown ticks, cha-ching, confetti pops
    for i in range(8): m.add(splice.tone(1800 + i * 90, 0.03, 0.01), BILL0 + i * 0.1, 0.25)
    m.add(splice.tone(splice.note(88), 0.3, 0.08), BILL1, 0.35); m.add(splice.tone(splice.note(93), 0.5, 0.15), BILL1 + 0.09, 0.35)
    for i in range(6): m.add(splice.noise(0.03, 0.006), BILL1 + 0.05 + i * 0.07, 0.3)
    # twist scene: footsteps, comic sting, music bed, voices, faint
    for i in range(4): m.add(splice.tone(85, 0.12, 0.03), T0 + 0.05 + i * 0.17, 0.5)
    for i, n in enumerate((60, 64, 67)): m.add(splice.tone(splice.note(n), 0.35, 0.15), T0 + 0.7 + i * 0.12, 0.2)
    for b in range(9):
        m.add(splice.tone(splice.note(45 if b % 2 == 0 else 48), 0.3, 0.1), T0 + 0.9 + b * 0.27, 0.18)
    m.add(m.wav("../tts/tw_m1.wav"), T0 + 0.75)
    t = splice.tt(0.35); f = 700 * np.exp(-t / 0.08) + 90                                     # record scratch
    m.add(np.sin(2 * np.pi * np.cumsum(f) / splice.SR) * np.exp(-t / 0.15) + splice.noise(0.35, 0.05) * 0.4, T0 + 2.95, 0.45)
    m.add(splice.tone(60, 0.35, 0.1) + splice.lowpass(splice.noise(0.35, 0.08), 30), T0 + 3.25, 0.7)   # thud
    m.add(m.wav("../tts/tw_d2.wav"), T0 + 3.4)
    t = splice.tt(1.1); fr = splice.note(62) * 2 ** (-np.linspace(0, 6, len(t)) / 12)        # sad trombone
    wah = (np.sin(2 * np.pi * np.cumsum(fr) / splice.SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(fr) / splice.SR)) * np.minimum(1, t / 0.03)
    wah[-int(0.2 * splice.SR):] *= np.linspace(1, 0, int(0.2 * splice.SR)); m.add(wah, T0 + 3.55, 0.1)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in map(float, sys.argv[2:]): frame(t).write_to_png(f"t2v4_{t:05.2f}.png")
        sys.exit()
    np.random.seed(24)
    out_a = "tech2_v4.wav"; splice.build_audio("../videos/Tech2_AWS_Emulator_v3.mp4", T0, L, extra, out_a)
    splice.render(frame, DUR, "tech2_v4_tmp.mp4")
    splice.mux("tech2_v4_tmp.mp4", out_a, "../videos/Tech2_AWS_Emulator_v4.mp4", (267, 166))
    print("ok", DUR)
