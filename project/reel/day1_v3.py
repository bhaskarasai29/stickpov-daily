"""Day1 v3 (Friday 6:59 PM): after the crying at 11:59 PM, the manager texts "Sorry, false alarm. Enjoy your
weekend 🙂" -> dev: "ARE YOU SERIOUS?!" (rage) -> instantly falls asleep (WEEKEND MODE: SLEEP) -> end card with CTA."""
import math, sys
import numpy as np, cairo
import render, punch, punch1, splice
from render import (W, H, lerp, seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke, text, text_width,
                    draw_char, draw_chair, draw_room, draw_desk, camera, state, night, draw_banner, draw_caption, clamp)
from render2 import bubble

T0 = 16.2                          # scene replaces the last static 1.3 s of the original ending
L = 6.6
DUR = T0 + L
TF = render.DUR - 0.05             # frozen story time (11:59 PM, on the phone)
T_END = T0 + 3.9

def base(t):
    return punch.overlay_frame(render.frame, punch1.overlay, t)

def notif(c, t):
    if not (T0 + 0.15 <= t < T0 + 2.9): return
    k = ease(seg(t, T0 + 0.15, T0 + 0.45)) * (1 - ease(seg(t, T0 + 2.6, T0 + 2.9)))
    c.save(); c.translate(W / 2, lerp(300, 430, k))
    c.push_group()
    rrect(c, -320, -64, 640, 128, 22); fill_stroke(c, hexc("#FFFFFF"), 4, hexc("#C9C9C9"))
    c.arc(-262, -4, 34, 0, 2 * math.pi); fill_stroke(c, hexc("#4A4F5C"), 4)
    for side in (-1, 1):
        c.set_source_rgba(0, 0, 0, 1); c.set_line_width(3); rrect(c, -262 + 12 * side - 9, -14, 18, 14, 4); c.stroke()
    text(c, "Manager", -210, -22, 22, hexc("#555555"), anchor="l")
    text(c, "11:59 PM", 296, -22, 18, hexc("#999999"), anchor="r")
    text(c, "Sorry, false alarm. Enjoy your", -210, 12, 25, hexc("#111111"), anchor="l")
    text(c, "weekend", -210, 44, 25, hexc("#111111"), anchor="l")
    draw_emoji(c, "slight_smile", -90, 20, 30)
    c.pop_group_to_source(); c.paint_with_alpha(k)
    c.restore()

def zzz(c, t, x, y):
    for i in range(3):
        ph = (t * 0.9 + i / 3) % 1
        text(c, "Z", x + 60 * ph + 8 * i, y - 90 * ph, 28 + 16 * ph, (0.25, 0.35, 0.8, 1 - ph))

def end_card(c, t):
    if t < T_END: return
    a = ease(seg(t, T_END, T_END + 0.35))
    c.set_source_rgba(0.04, 0.06, 0.12, 0.85 * a); c.paint()
    k = back_out(seg(t, T_END + 0.1, T_END + 0.45))
    if k > 0.02:
        c.save(); c.translate(W / 2, 450); c.scale(k, k)
        text(c, "Every Friday", 0, -10, 60, (1, 1, 1, 1))
        text(c, "at 6:59 PM", 0, 64, 60, hexc("#FF7A7A"))
        c.restore()
    k1 = back_out(seg(t, T_END + 0.4, T_END + 0.75))
    if k1 > 0.02:
        c.save(); c.translate(W / 2, 640 + 8 * math.sin(t * 4)); c.scale(k1, k1); draw_emoji(c, "skull", -45, -50, 96); c.restore()
    k3 = back_out(seg(t, T_END + 0.8, T_END + 1.15))
    if k3 > 0.02:
        c.save(); c.translate(W / 2, 800); c.scale(k3, k3); c.rotate(-0.03)
        label = "Tag that colleague"
        w = text_width(c, label, 32) + 90
        rrect(c, -w / 2, -38, w, 76, 16); fill_stroke(c, hexc("#FFD23F"), 5)
        text(c, label, -22, 12, 32, (0, 0, 0, 1)); draw_emoji(c, "point", w / 2 - 62, -26, 48)
        c.restore()
    k4 = seg(t, T_END + 1.3, T_END + 1.6)
    if k4 > 0:
        pulse = 1 + 0.04 * math.sin(t * 8)
        c.save(); c.translate(W / 2, 935); c.scale(pulse, pulse)
        text(c, "Follow @stickpov.daily", 0, 0, 30, (1, 1, 1, k4))
        text(c, "new reel every day", 0, 40, 20, (0.8, 0.82, 0.9, k4))
        c.restore()

def scene(t):
    u = t - T0
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    s = dict(state(TF))
    z, fx, fy, k, shake = camera(TF, s)
    if 1.4 <= u < 1.9: shake = 8
    c.save()
    sx = shake * math.sin(t * 97); sy = shake * math.cos(t * 83)
    tx = lerp(0, W / 2 - fx * z, k) if k > 0 else 0
    ty = lerp(0, H / 2 + 60 - fy * z, k) if k > 0 else 0
    tx = clamp(tx, W - W * z, 0); ty = clamp(ty, H - H * z, 0)
    c.translate(tx + sx, ty + sy); c.scale(z, z)
    draw_room(c, TF)
    draw_chair(c)
    if u < 0.5:
        pass
    elif u < 1.4:
        s["expr"] = "shock"; s["tears"] = 1 - seg(u, 0.5, 1.2); s["look"] = (10, 4)
    elif u < 2.7:
        s["expr"] = "angry"; s["tears"] = 0; s["steam"] = 1; s["look"] = (10, 0)
    else:
        s["expr"] = "tired"; s["tears"] = 0; s["steam"] = 0; s["slump"] = ease(seg(u, 2.7, 3.2)); s["look"] = (0, 8)
    draw_char(c, s, t)
    draw_desk(c, TF)
    if u >= 3.1: zzz(c, t, s["x"] + 60, s["hy"] - 90)
    c.restore()
    n = night(TF)
    if n > 0:
        c.set_source_rgba(0.05, 0.08, 0.2, 0.28 * n); c.paint()
    if 1.4 <= u < 2.0:
        c.set_source_rgba(1, 0, 0, 0.22 * (1 - seg(u, 1.4, 2.0))); c.paint()
    notif(c, t)
    if 1.4 <= u < 2.9:
        draw_banner(c, t, "IT WAS A FALSE ALARM", "skull", hexc("#D93A3A"), T0 + 1.4, T0 + 2.9)
    elif u >= 2.9:
        draw_banner(c, t, "WEEKEND MODE: SLEEP", "sleepy", hexc("#3B6FD8"), T0 + 2.9, T_END)
    else:
        draw_banner(c, t, "WEEKEND MODE: OFF", "skull", hexc("#D93A3A"), 0, DUR)
    bubble(c, t, T0 + 1.45, T0 + 2.75, 470, 560, ["ARE YOU", "SERIOUS?!"], (-60, 120), emo="angry", size=34,
           color=hexc("#FFE9E6"), tcolor=hexc("#B3261E"))
    end_card(c, t)
    draw_caption(c)
    return surf

def frame(t):
    return base(t) if t < T0 else scene(t)

def extra(m):
    for k in range(2):
        m.add(splice.tone(150, 0.12, 0.08, "square") * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * splice.tt(0.12))), T0 + 0.15 + k * 0.18, 0.25)
    m.add(splice.tone(splice.note(84), 0.3, 0.1), T0 + 0.45, 0.2); m.add(splice.tone(splice.note(79), 0.4, 0.15), T0 + 0.55, 0.2)
    for i, n in enumerate((43, 42, 38)): m.add(splice.tone(splice.note(n), 0.3 if i < 2 else 0.6, 0.2, "square"), T0 + 0.6 + i * 0.25, 0.22)
    m.add(splice.tone(50, 1.0, 0.35), T0 + 1.4, 0.8); m.add(splice.noise(0.3, 0.06), T0 + 1.4, 0.3)
    m.add(m.wav("../tts/tw_d1.wav"), T0 + 1.5)
    h = np.random.randn(int(splice.SR * 0.9)); h -= splice.lowpass(h, 8)
    m.add(h * np.exp(-splice.tt(0.9) / 0.4), T0 + 1.6, 0.25)                         # steam hiss
    for i in range(3):                                                             # snores
        sn = splice.lowpass(np.random.randn(int(splice.SR * 0.45)), 60) * np.sin(np.linspace(0, np.pi, int(splice.SR * 0.45))) * 3
        m.add(sn, T0 + 3.1 + i * 0.8, 0.3)
    d = 0.5; w = np.random.randn(int(splice.SR * d)); w -= splice.lowpass(w, 6)
    m.add(w * np.linspace(0, 1, len(w)) ** 2, T_END - 0.5, 0.25)
    m.add(splice.tone(50, 1.0, 0.4), T_END, 0.8)
    for b in range(8):                                                             # light outro groove
        t0 = T_END + 0.1 + b * 0.32
        m.add(splice.tone(55, 0.25, 0.06), t0, 0.35 if b % 2 == 0 else 0.0)
        m.add(splice.noise(0.04, 0.008), t0 + 0.16, 0.1)
        m.add(splice.tone(splice.note([60, 64, 67, 72][b % 4]), 0.3, 0.12), t0, 0.12)
    m.add(m.wav("../tts/tw_n1.wav"), T_END + 0.2)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in map(float, sys.argv[2:]): frame(t).write_to_png(f"d1v3_{t:05.2f}.png")
        sys.exit()
    np.random.seed(31)
    splice.build_audio("../videos/Day1_Friday_659PM_v2.mp4", T0, L, extra, "day1_v3.wav", drop_tail=True)
    splice.render(frame, DUR, "day1_v3_tmp.mp4")
    splice.mux("day1_v3_tmp.mp4", "day1_v3.wav", "../videos/Day1_Friday_659PM_v3.mp4", (18, 640))
    print("ok", DUR)
