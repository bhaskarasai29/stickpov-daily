"""Off3 v2 punch-up: a "2:00" stopwatch that counts down from the start of the standup and runs deep
into the negative during the 45-minute fast-forward (1.4-13.8 s)."""
import math, numpy as np
import cairo
import punch, render8
from punch import seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke, text, W

def remaining(t):
    r = 120 - (t - 1.4)
    r -= 2700 * ease(seg(t, render8.T_FF0, render8.T_FF1))
    return r

def overlay(c, t):
    if not (1.4 <= t < 13.8): return
    k = back_out(seg(t, 1.4, 1.7)) * (1 - seg(t, 13.5, 13.8))
    r = remaining(t)
    neg = r < 0
    shake = 4 * math.sin(t * 45) if neg else 0
    c.save(); c.translate(604 + shake, 492); c.scale(k, k); c.rotate(0.06 if not neg else 0.06 + 0.05 * math.sin(t * 20))
    rrect(c, -104, -36, 212, 72, 18); fill_stroke(c, hexc("#FFFFFF") if not neg else hexc("#FFE9E6"), 5, hexc("#111111") if not neg else hexc("#D93A3A"))
    a = abs(r); mm, ss = int(a // 60), a % 60
    s = f"{'-' if neg else ''}{mm}:{ss:04.1f}" if not neg else f"-{mm}:{int(ss):02d}"
    col = hexc("#111111") if not neg else (hexc("#D93A3A") if int(t * 6) % 2 else hexc("#FF7A7A"))
    text(c, s, 22, 14, 34, col, font="DejaVu Sans Mono")
    draw_emoji(c, "stopwatch", -86, -24, 44)
    c.restore()

def base(t):
    """slow push-in on the manager while he promises '2 minutes' (1.7-4.0 s)"""
    surf = render8.frame(t)
    k = ease(seg(t, 1.7, 3.9)) * (1 - ease(seg(t, 3.9, 4.2)))
    if k <= 0: return surf
    z = 1 + 0.12 * k; fx, fy = 260, 760
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, punch.W, punch.H); c = cairo.Context(out)
    c.translate(fx - fx * z, fy - fy * z); c.scale(z, z); c.set_source_surface(surf, 0, 0); c.paint()
    return out

def sfx(add, tone, noise, env, tt, note, SR):
    punch.pop_sfx(add, tone, noise, env, tt, note, SR, 1.4, 0.6)
    for i in range(7): add(tone(2600, 0.02, "sine", 0.001, 0.006), 2.0 + i * 1.0, 0.35)          # tick per second
    t0 = 8.75                                                                                 # hits zero: buzzer
    for i in range(3): add(tone(440, 0.16, "square", 0.002, 0.08), t0 + i * 0.22, 0.4)

if __name__ == "__main__":
    punch.main(render8.frame, overlay, render8.DUR, "audio8.wav", sfx, "../videos/Off3_Standup_2_Mins_v2.mp4", (267, 166), "p8")
