import os; os.environ["SYNTH_DUR"] = "19.6"
import numpy as np
np.random.seed(8)
from synth import *

sfx += lowpass(np.random.randn(N), 300) * 0.18
for i in range(4): add(sfx, lowpass(noise(0.025, 0.005), 3), 0.05 + i * 0.11, 0.15)        # keyboard
steps(0.25, 5, 0.2)                                                                          # manager walks in
for i in range(4): add(sfx, noise(0.05, 0.012), 1.25 + i * 0.112, 0.35)                     # claps
# 1.3-5.6 light office groove
pop_groove(1.3, 5.7, gain=0.85)
add(sfx, tone(note(84), 0.3, "pluck", 0.002, 0.1), 5.45, 0.18); add(sfx, tone(note(91), 0.4, "pluck", 0.002, 0.15), 5.55, 0.18)  # "fixed the bug" ding
# 5.9 chart slides in: swoosh + dun dun DUN
whoosh(5.35, 0.5, 0.2)
for i, n in enumerate([45, 44, 40]): add(music, tone(note(n), 0.5 if i < 2 else 1.0, "square", 0.005, 0.25), 6.0 + i * 0.4, 0.3)
# 8.6-11.4 fast-forward: clock ticks, blah-blah mumble, droning
for i in range(int(2.8 / 0.08)): add(sfx, tone(2400 if i % 2 else 1800, 0.03, "sine", 0.001, 0.008), T_ := 8.6 + i * 0.08, 0.07)
for i in range(int(2.6 / 0.14)):
    f0 = 140 + 40 * np.sin(i * 1.7)
    add(sfx, tone(f0, 0.11, "square", 0.01, 0.05) * np.sin(np.pi * tt(0.11) / 0.11), 8.8 + i * 0.14, 0.12)
for b in range(12): add(music, tone(note(38), 0.24, "sine", 0.01, 0.2), 8.6 + b * 0.24, 0.2)
add(sfx, tone(70, 0.3, r=0.08) + lowpass(noise(0.3, 0.06), 30), 9.95, 0.5)                  # colleague slumps
add(sfx, tone(note(98), 0.15, "sine", 0.001, 0.04), 10.05, 0.1)                              # mug clink
# snores from the floor
for i in range(6):
    sn = lowpass(np.random.randn(int(SR * 0.45)), 60) * np.sin(np.linspace(0, np.pi, int(SR * 0.45))) * 3
    add(sfx, sn, 10.4 + i * 0.9, 0.18)
# 11.6 "take it offline" + manager leaves
add(music, tone(note(72), 0.25, "pluck", 0.005, 0.1), 11.5, 0.12); add(music, tone(note(76), 0.4, "pluck", 0.005, 0.15), 11.62, 0.12)
steps(13.85, 5, 0.2)
# 14.2 dev collapses: thud + sad wah
add(sfx, tone(60, 0.35, r=0.1) + lowpass(noise(0.35, 0.08), 30), 14.3, 0.8)
t = tt(0.9); f = note(62) * 2 ** (-np.linspace(0, 5, len(t)) / 12)
wah = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(0.9, 0.03)
wah[-int(0.2 * SR):] *= np.linspace(1, 0, int(0.2 * SR))
add(sfx, wah, 14.4, 0.08)
# end card
whoosh(15.4); boom(16.0)
pop_groove(16.1, 19.4, gain=0.75)

mixdown([("s1", 1.4), ("s2", 4.15), ("s3", 5.75), ("s4", 8.8), ("s5", 11.7), ("s6", 14.15), ("s7", 16.3)], "audio8.wav")
