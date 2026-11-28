"""Fam1 v2 punch-up: hearts float off uncle + food sparkles while he says "okay okay... just one" (9.0-11.2 s)."""
import math, random, numpy as np
import punch, render6
from punch import seg, ease, back_out, hexc, draw_emoji, W

def overlay(c, t):
    if 8.9 <= t < 11.3:
        rnd = random.Random(2)
        for i in range(7):                     # hearts rising from uncle
            t0 = 9.0 + i * 0.3; life = 1.3
            if not (t0 <= t < t0 + life): continue
            ph = (t - t0) / life
            x = 110 + (rnd.random() - 0.5) * 90 + 20 * math.sin(ph * 6 + i)
            y = 740 - 200 * ph
            s = 38 + 16 * math.sin(ph * math.pi)
            c.save(); c.translate(x, y); c.push_group(); draw_emoji(c, "heart", -s / 2, -s / 2, s); c.pop_group_to_source()
            c.paint_with_alpha(1 - ph ** 2); c.restore()
        for i, (x, y) in enumerate([(205, 950), (285, 975), (365, 955), (445, 965), (325, 925), (520, 985)]):
            a = 0.5 + 0.5 * math.sin(t * 9 + i * 1.7)
            punch.sparkle(c, x + 18, y - 22, 6 + 8 * a, t, a * (1 - seg(t, 11.0, 11.3)))
        k = back_out(seg(t, 9.05, 9.3)) * (1 - seg(t, 11.0, 11.3))   # drool-eyes emoji next to uncle
        if k > 0.02:
            c.save(); c.translate(300, 790 + 6 * math.sin(t * 8)); c.scale(k, k); draw_emoji(c, "heart_eyes", -34, -34, 68); c.restore()

def sfx(add, tone, noise, env, tt, note, SR):
    for i in range(7): add(tone(note(84 + (i % 3) * 4), 0.25, "sine", 0.002, 0.08), 9.0 + i * 0.3, 0.35)   # heart blips
    for i in range(10): add(tone(note(96 + (i * 5) % 12), 0.12, "sine", 0.001, 0.04), 9.1 + i * 0.2, 0.18)  # sparkle twinkles
    punch.pop_sfx(add, tone, noise, env, tt, note, SR, 9.05, 0.6)

if __name__ == "__main__":
    punch.main(render6.frame, overlay, render6.DUR, "audio6.wav", sfx, "../videos/Fam1_Guest_Already_Ate_v2.mp4", (267, 166), "p6")
