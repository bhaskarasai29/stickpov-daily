import os; os.environ["SYNTH_DUR"] = "27.4"
import numpy as np
np.random.seed(9)
from synth import *
T_FINE, T_COLD, T_LIST0, T_FIRE, T_SAD, T_BREAK, T_SORRY, T_MAKEUP, T_OFFER, T_BOTH, T_TWIST, T_END = 2.0, 5.0, 6.7, 10.3, 12.4, 15.0, 15.7, 18.3, 19.7, 21.4, 22.6, 24.6

def violin(f, d, g, t0):
    t = tt(d); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.3)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 9)) * 0.5
    e = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.35)
    add(music, lowpass(s * e, 6), t0, g)

sfx += lowpass(np.random.randn(N), 300) * 0.12
for i in range(6):   # birds
    add(sfx, tone(3200 + 400 * (i % 2), 0.08, "sine", 0.002, 0.03) * np.sin(np.linspace(0, np.pi, int(SR * 0.08))), 0.2 + i * 0.3, 0.08)
# 0-2: cute
for i, n in enumerate([72, 76, 79, 84, 79, 76, 77]): add(music, tone(note(n), 0.5, "pluck", 0.005, 0.25), 0.05 + i * 0.27, 0.1)
for b in range(4): add(music, tone(note(48 + (0, 5, 7, 5)[b]), 0.55, "sine", 0.01, 0.3), b * 0.5, 0.22)
add(sfx, tone(note(96), 0.6, "sine", 0.002, 0.2), 0.0, 0.15); add(sfx, tone(note(100), 0.6, "sine", 0.002, 0.2), 0.08, 0.12)
# 2.0 "I'm fine": record scratch + alarm + tense pulse
t = tt(0.35); f = 700 * np.exp(-t / 0.08) + 90
add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.35, 0.002, 0.15) + noise(0.35, 0.05) * 0.4, 2.0, 0.4)
for i in range(4): add(sfx, tone(880 if i % 2 == 0 else 660, 0.14, "square", 0.002, 0.06), 2.55 + i * 0.16, 0.1)
for b in range(7): add(music, tone(note(40 + (b % 2)), 0.3, "sine", 0.01, 0.2), 2.3 + b * 0.38, 0.22)
# 5.0 "Nothing": icy wind + crackle
add(sfx, lowpass(np.random.randn(int(SR * 1.8)), 25) * np.sin(np.linspace(0, np.pi, int(SR * 1.8))) * 4, 5.0, 0.35)
for i in range(6): add(sfx, tone(4200 + 300 * i, 0.05, "sine", 0.001, 0.015), 5.05 + i * 0.05, 0.1)
# 6.7 checklist
for i in range(5): add(sfx, tone(2000, 0.03, "sine", 0.001, 0.01), 6.7 + i * 0.22, 0.12)
for t0 in (6.9, 7.3): add(sfx, tone(150, 0.2, "square", 0.002, 0.08), t0, 0.35)
for i, n in enumerate([84, 88, 91]): add(sfx, tone(note(n), 0.3, "sine", 0.001, 0.1), 7.8 + i * 0.05, 0.2)
t = tt(0.25); add(sfx, np.sin(2 * np.pi * np.cumsum(300 - 200 * t / 0.25) / SR) * env(0.25, 0.01, 0.1), 8.5, 0.3)   # gulp
# 10.3 fire
whoosh(9.9, 0.4, 0.3); boom(10.3)
fn = np.random.randn(int(SR * 2.1)) * (np.random.rand(int(SR * 2.1)) > 0.995) * 3 + lowpass(np.random.randn(int(SR * 2.1)), 15)
add(sfx, fn * np.minimum(1, np.linspace(0, 8, len(fn))) * np.minimum(1, np.linspace(8, 0, len(fn))), 10.35, 0.3)
for i, n in enumerate([43, 42, 38]): add(music, tone(note(n), 0.35 if i < 2 else 0.9, "square", 0.005, 0.25), 10.3 + i * 0.32, 0.25)
# 12.4 SAD: thunder, rain bed, sobs, slow violin
add(sfx, noise(0.1, 0.02), 12.3, 0.35); add(sfx, lowpass(np.random.randn(int(SR * 1.4)), 400) * env(1.4, 0.01, 0.5) * 8, 12.35, 0.3)
rain = np.random.randn(int(SR * 6.4)); rain -= lowpass(rain, 4)
renv = np.minimum(1, np.linspace(0, 5, len(rain))) * np.minimum(1, np.linspace(4, 0, len(rain))) * np.linspace(1, 0.5, len(rain))
add(sfx, rain * renv, 12.4, 0.12)
for t0 in (12.55, 12.75, 15.1):   # sobs / shaky breaths
    sob = lowpass(np.random.randn(int(SR * 0.22)), 18) * np.abs(np.sin(2 * np.pi * 9 * tt(0.22))) * 5
    add(sfx, sob, t0, 0.25)
for f0, d, t0 in ((note(69), 1.2, 12.6), (note(67), 0.8, 13.8), (note(65), 1.4, 14.6), (note(64), 1.0, 16.0), (note(65), 0.9, 17.0)):
    violin(f0, d, 0.14, t0)
for f0, t0 in ((note(45), 12.5), (note(41), 14.5), (note(43), 16.4)):  # low cello pad
    violin(f0, 2.0, 0.12, t0)
add(sfx, tone(note(88), 0.8, "sine", 0.002, 0.4) * 0.6 + tone(note(87), 0.8, "sine", 0.002, 0.4) * 0.6, T_BREAK, 0.12)   # crack
add(sfx, noise(0.08, 0.02), T_BREAK, 0.2)
# 18.3 makeup: warm swell
for i, n in enumerate([60, 64, 67, 72]): add(music, tone(note(n), 1.4, "pluck", 0.02, 0.6), T_MAKEUP + i * 0.06, 0.12)
violin(note(76), 1.4, 0.12, T_MAKEUP); violin(note(72), 1.4, 0.1, T_MAKEUP)
for i in range(6): add(sfx, tone(note(88 + (i % 3) * 3), 0.15, "sine", 0.002, 0.05), T_MAKEUP + 0.2 + i * 0.2, 0.1)
# 19.7 panic offer + pops
for i in range(9): add(music, tone(note([72, 74, 76, 77, 79][i % 5]), 0.12, "pluck", 0.003, 0.05), T_OFFER + i * 0.17, 0.12)
for t0 in (T_OFFER + 0.15, T_OFFER + 0.7):
    t = tt(0.12); add(sfx, np.sin(2 * np.pi * np.cumsum(400 + 900 * t / 0.12) / SR) * env(0.12, 0.002, 0.05), t0, 0.35)
# 21.4 both: ta-da + groove
for i, n in enumerate([60, 64, 67, 72, 76]): add(sfx, tone(note(n), 0.9, "pluck", 0.003, 0.35), T_BOTH + i * 0.05, 0.14)
pop_groove(T_BOTH + 0.1, T_TWIST, gain=0.9, bpm_beat=0.3)
# 22.6 twist: thunder + sad trombone + faint
add(sfx, noise(0.12, 0.02), T_TWIST, 0.5); add(sfx, lowpass(np.random.randn(int(SR * 1.0)), 400) * env(1.0, 0.01, 0.4) * 8, T_TWIST + 0.05, 0.35)
t = tt(1.1); f = note(62) * 2 ** (-np.linspace(0, 6, len(t)) / 12)
wah = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(1.1, 0.03)
wah[-int(0.2 * SR):] *= np.linspace(1, 0, int(0.2 * SR)); add(sfx, wah, T_TWIST + 0.4, 0.12)
add(sfx, tone(60, 0.35, r=0.1) + lowpass(noise(0.35, 0.08), 30), T_TWIST + 0.8, 0.6)
whoosh(T_END - 0.6); boom(T_END)
pop_groove(T_END + 0.1, 27.2, gain=0.75)

mixdown([("v1", 0.5), ("v2", 2.05), ("v3", 3.55), ("v4", 5.1), ("v5", 8.6), ("v6", 10.4), ("ls1", 12.9), ("ls2", 15.8),
         ("ls3", 18.5), ("v7", 19.8), ("v8", 21.45), ("v9", 22.75), ("v10", 24.85)], "audio9.wav")
