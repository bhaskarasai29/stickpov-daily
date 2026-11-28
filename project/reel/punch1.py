"""Day1 v2 punch-up: "WEEKEND LOADING..." bar fills, gets stuck at 99%, then hits 100% at 7:00 (0.15-3.1 s)."""
import math, numpy as np
import punch, render
from punch import seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke, text, W

def overlay(c, t):
    if not (0.15 <= t < 3.1): return
    k = back_out(seg(t, 0.15, 0.4)) * (1 - seg(t, 2.85, 3.1))
    pct = 99 * ease(seg(t, 0.35, 1.6))
    done = t >= render.T_FLIP
    if done: pct = 100
    stuck = 1.6 <= t < render.T_FLIP
    jit = 3 * math.sin(t * 40) if stuck else 0
    c.save(); c.translate(W / 2 + jit, 515); c.scale(k, k)
    rrect(c, -250, -56, 500, 112, 20); fill_stroke(c, hexc("#FFFFFF"), 5)
    label = "WEEKEND UNLOCKED!" if done else "WEEKEND LOADING..."
    text(c, label, -20, -14, 28, hexc("#2FB463") if done else hexc("#222222"))
    draw_emoji(c, "tada" if done else "hourglass", 175, -42, 40)
    rrect(c, -220, 8, 440, 30, 15); fill_stroke(c, hexc("#E6E6E6"), 3)
    if pct > 1:
        rrect(c, -218, 10, 436 * pct / 100, 26, 13); c.set_source_rgba(*(hexc("#2FB463") if done else hexc("#5BC0F8"))); c.fill()
    pc = f"{int(pct)}%"
    text(c, pc, 0, 31, 20, hexc("#111111") if not stuck or int(t * 6) % 2 else hexc("#D93A3A"))
    c.restore()

def sfx(add, tone, noise, env, tt, note, SR):
    punch.pop_sfx(add, tone, noise, env, tt, note, SR, 0.15, 0.6)
    for i in range(12): add(tone(1800 + i * 60, 0.03, "sine", 0.001, 0.01), 0.4 + i * 0.1, 0.3)   # loading ticks
    add(tone(140, 0.25, "square", 0.002, 0.1), 1.65, 0.5); add(tone(110, 0.3, "square", 0.002, 0.12), 1.9, 0.5)  # stuck "bonk bonk"
    for i, n in enumerate([72, 76, 79, 84]): add(tone(note(n), 0.5, "pluck", 0.005, 0.2), render.T_FLIP + i * 0.06, 0.4)

if __name__ == "__main__":
    punch.main(render.frame, overlay, render.DUR, "audio.wav", sfx, "../videos/Day1_Friday_659PM_v2.mp4", (18, 640), "p1")
