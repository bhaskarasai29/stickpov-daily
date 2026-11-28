import os; os.environ["SYNTH_DUR"] = "22.6"
import numpy as np
np.random.seed(9)
from synth import *

sfx += lowpass(np.random.randn(N), 300) * 0.12
# birds in the park
for i in range(6):
    t0 = 0.2 + i * 0.33
    add(sfx, tone(3200 + 400 * (i % 2), 0.08, "sine", 0.002, 0.03) * np.sin(np.linspace(0, np.pi, int(SR * 0.08))), t0, 0.08)
# 0-2.2 cute romantic music (sparkly major)
for i, n in enumerate([72, 76, 79, 84, 79, 76, 77, 81]):
    add(music, tone(note(n), 0.5, "pluck", 0.005, 0.25), 0.05 + i * 0.27, 0.1)
for b in range(4): add(music, tone(note(48 + (0, 5, 7, 5)[b]), 0.55, "sine", 0.01, 0.3), b * 0.55, 0.22)
add(sfx, tone(note(96), 0.6, "sine", 0.002, 0.2), 0.0, 0.15); add(sfx, tone(note(100), 0.6, "sine", 0.002, 0.2), 0.08, 0.12)   # sparkle hook
# 2.2 "I'm fine": record scratch + alarm + meter swing
t = tt(0.35); f = 700 * np.exp(-t / 0.08) + 90
add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.35, 0.002, 0.15) + noise(0.35, 0.05) * 0.4, 2.2, 0.4)
for i in range(4): add(sfx, tone(880 if i % 2 == 0 else 660, 0.14, "square", 0.002, 0.06), 2.75 + i * 0.16, 0.1)
for b in range(8): add(music, tone(note(40 + (b % 2)), 0.3, "sine", 0.01, 0.2), 2.5 + b * 0.38, 0.22)   # tense pulse
# 5.5 "Nothing": icy wind + freeze crackle
wind = lowpass(np.random.randn(int(SR * 1.9)), 25) * np.sin(np.linspace(0, np.pi, int(SR * 1.9))) * 4
add(sfx, wind, 5.5, 0.35)
for i in range(6): add(sfx, tone(4200 + 300 * i, 0.05, "sine", 0.001, 0.015), 5.55 + i * 0.05, 0.1)
# 7.4 checklist: thinking ticks + buzzer x2 + ding
for i in range(5): add(sfx, tone(2000, 0.03, "sine", 0.001, 0.01), 7.4 + i * 0.22, 0.12)
for t0 in (7.6, 8.0): add(sfx, tone(150, 0.2, "square", 0.002, 0.08), t0, 0.35)
for i, n in enumerate([84, 88, 91]): add(sfx, tone(note(n), 0.3, "sine", 0.001, 0.1), 8.5 + i * 0.05, 0.2)
# 9.3 gulp
t = tt(0.25); add(sfx, np.sin(2 * np.pi * np.cumsum(300 - 200 * t / 0.25) / SR) * env(0.25, 0.01, 0.1), 9.25, 0.3)
# 11.0 fire: whoosh, crackle, heavy hits
whoosh(10.6, 0.4, 0.3); boom(11.0)
fire_noise = np.random.randn(int(SR * 2.3)) * (np.random.rand(int(SR * 2.3)) > 0.995) * 3 + lowpass(np.random.randn(int(SR * 2.3)), 15)
add(sfx, fire_noise * np.minimum(1, np.linspace(0, 8, int(SR * 2.3))) * np.minimum(1, np.linspace(8, 0, int(SR * 2.3))), 11.05, 0.3)
for i, n in enumerate([43, 42, 38]): add(music, tone(note(n), 0.35 if i < 2 else 0.9, "square", 0.005, 0.25), 11.0 + i * 0.32, 0.25)
# 13.4 panic offer: fast comedic plucks + pops for each item
for i in range(10): add(music, tone(note([72, 74, 76, 77, 79][i % 5]), 0.12, "pluck", 0.003, 0.05), 13.4 + i * 0.18, 0.12)
for t0 in (13.55, 14.1):
    t = tt(0.12); add(sfx, np.sin(2 * np.pi * np.cumsum(400 + 900 * t / 0.12) / SR) * env(0.12, 0.002, 0.05), t0, 0.35)
# 15.4 "...Both": ta-da + happy groove + hearts
for i, n in enumerate([60, 64, 67, 72, 76]): add(sfx, tone(note(n), 0.9, "pluck", 0.003, 0.35), 15.4 + i * 0.05, 0.14)
pop_groove(15.5, 17.6, gain=0.9, bpm_beat=0.35)
for i in range(6): add(sfx, tone(note(88 + (i % 3) * 3), 0.15, "sine", 0.002, 0.05), 15.6 + i * 0.25, 0.1)
# 17.6 twist: thunder crack + sad trombone + faint thud
add(sfx, noise(0.12, 0.02), 17.6, 0.5)
add(sfx, lowpass(np.random.randn(int(SR * 1.0)), 400) * env(1.0, 0.01, 0.4) * 8, 17.65, 0.35)
t = tt(1.1); f = note(62) * 2 ** (-np.linspace(0, 6, len(t)) / 12)
wah = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(1.1, 0.03)
wah[-int(0.2 * SR):] *= np.linspace(1, 0, int(0.2 * SR)); add(sfx, wah, 18.0, 0.12)
add(sfx, tone(60, 0.35, r=0.1) + lowpass(noise(0.35, 0.08), 30), 18.4, 0.6)
# end card
whoosh(19.1); boom(T := 19.7)
pop_groove(19.8, 22.4, gain=0.75)

mixdown([("v1", 0.6), ("v2", 2.25), ("v3", 3.9), ("v4", 5.6), ("v5", 9.4), ("v6", 11.1), ("v7", 13.5), ("v8", 15.5), ("v9", 17.75), ("v10", 19.95)], "audio9.wav")
