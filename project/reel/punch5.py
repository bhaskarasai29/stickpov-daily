"""Tech2 v3 punch-up: money flies out of the laptop (1.3-4.1 s), IAM checks switch ON->OFF + 🙈 (24.6-27.15 s)."""
import math, random, numpy as np
import punch, render5
from punch import seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke, text, text_width, W

def overlay(c, t):
    if 1.25 <= t < 4.3:                         # bills fly from the laptop out of the window
        rnd = random.Random(5)
        for i in range(12):
            t0 = 1.25 + i * 0.22; life = 1.1
            dx, dy, sp = rnd.random() * 60 - 30, rnd.random() * 40, rnd.random() * 6 + 6
            if not (t0 <= t < t0 + life): continue
            ph = (t - t0) / life
            x = 525 + (140 - 525) * ph + dx * math.sin(ph * 3)
            y = 930 + (430 - 930) * ph - 260 * math.sin(ph * math.pi) + dy
            c.save(); c.translate(x, y); c.rotate(math.sin(t * sp + i) * 0.6); c.scale(math.cos(t * sp * 1.3 + i), 1)
            rrect(c, -30, -16, 60, 32, 4); fill_stroke(c, hexc("#4CAF50"), 3, hexc("#1B5E20"))
            text(c, "$", 0, 9, 22, hexc("#E8F5E9")); c.restore()
        for t0, x, y in ((1.5, 250, 760), (2.6, 610, 700)):
            if t0 <= t < t0 + 1.4:
                k = back_out(seg(t, t0, t0 + 0.25)) * (1 - seg(t, t0 + 1.1, t0 + 1.4))
                c.save(); c.translate(x, y - 30 * seg(t, t0, t0 + 1.4)); c.scale(k, k); draw_emoji(c, "money_fly", -32, -32, 64); c.restore()
    if 24.6 <= t < 27.15:                       # IAM toggle flips off
        k = back_out(seg(t, 24.6, 24.9)) * (1 - seg(t, 26.95, 27.15))
        c.save(); c.translate(W / 2, 1222); c.scale(k, k)
        rrect(c, -250, -38, 500, 76, 38); fill_stroke(c, hexc("#FFFFFF"), 5)
        text(c, "IAM policy checks", -225, 11, 28, hexc("#222222"), anchor="l")
        off = seg(t, 25.2, 25.35)
        col = hexc("#2FB463") if off < 0.5 else hexc("#D93A3A")
        rrect(c, 80, -22, 92, 44, 22); fill_stroke(c, col, 4)
        c.set_source_rgba(1, 1, 1, 1); c.arc(80 + 22 + 48 * (1 - off), 0, 17, 0, 2 * math.pi); c.fill()
        text(c, "ON" if off < 0.5 else "OFF", 126 + (-14 if off < 0.5 else 14), 8, 18, (1, 1, 1, 1))
        if t > 25.45:
            kk = back_out(seg(t, 25.45, 25.7))
            c.save(); c.translate(212, -4); c.scale(kk, kk); c.rotate(0.1 * math.sin(t * 10)); draw_emoji(c, "see_no", -30, -30, 60); c.restore()
        c.restore()

def sfx(add, tone, noise, env, tt, note, SR):
    for i in range(12):                         # paper flutters
        add(np.convolve(noise(0.18, 0.06), np.ones(4) / 4, "same") * np.abs(np.sin(2 * np.pi * 25 * tt(0.18))), 1.25 + i * 0.22, 0.5)
    for t0 in (1.5, 2.6): punch.pop_sfx(add, tone, noise, env, tt, note, SR, t0, 0.6)
    punch.pop_sfx(add, tone, noise, env, tt, note, SR, 24.6, 0.6)
    add(noise(0.03, 0.005), 25.2, 1.2); add(tone(1200, 0.04, "square", 0.001, 0.01), 25.2, 0.5)      # switch click
    t = tt(0.5); add(np.sin(2 * np.pi * np.cumsum(500 - 300 * t / 0.5) / SR) * env(0.5, 0.01, 0.25), 25.25, 0.5)  # power-down
    punch.pop_sfx(add, tone, noise, env, tt, note, SR, 25.45, 0.7)

if __name__ == "__main__":
    punch.main(render5.frame, overlay, render5.DUR, "audio5.wav", sfx, "../videos/Tech2_AWS_Emulator_v3.mp4", (267, 166), "p5")
