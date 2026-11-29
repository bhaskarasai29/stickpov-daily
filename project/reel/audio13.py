import os; os.environ["SYNTH_DUR"] = "17.6"
import numpy as np
np.random.seed(13)
from synth import *
from render13 import PAGE_B, PAGE_C, T_END

def hit(t0, g=0.8):
    add(sfx, tone(80, 0.3, r=0.07), t0, g); add(sfx, noise(0.15, 0.03), t0, g * 0.5)
def dhan(t0, g=1.0):      # serial "dhan": low drum + cymbal crash + string stab
    add(sfx, tone(55, 0.6, r=0.18), t0, 0.9 * g); add(sfx, noise(0.8, 0.25), t0, 0.22 * g)
    for n in (50, 57, 62): add(sfx, tone(note(n), 0.5, "saw", 0.005, 0.2), t0, 0.06 * g)
def crowd(t0, d, g):
    x = lowpass(np.random.randn(int(SR * d)), 18) * 3 * np.minimum(1, tt(d) / 0.3)
    add(sfx, x, t0, g)
def scratch(t0):
    t = tt(0.35); f = 700 * np.exp(-t / 0.08) + 90
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.35, 0.002, 0.15) + noise(0.35, 0.05) * 0.4, t0, 0.4)

sfx += lowpass(np.random.randn(N), 300) * 0.08
# page A: cricket crowd + fast tabla groove, scratch when Amma appears
crowd(0.0, 3.0, 0.25)
groove(0.0, 2.85, beat=0.2, gain=1.1, bass=True)
whoosh(0.0, 0.3, 0.2); hit(0.05, 0.5)
scratch(2.85); hit(3.0, 0.7)
t = tt(0.22); add(sfx, np.sin(2 * np.pi * np.cumsum(420 * np.exp(-t / 0.08) + 120) / SR) * env(0.22, 0.005, 0.08), 3.1, 0.35)   # gulp
for b in range(9): add(music, tone(note(40 + (b % 2)), 0.25, "square", 0.005, 0.1), 2.95 + b * 0.27, 0.4)
for b in range(9): dha(2.95 + b * 0.27, 0.9 if b % 2 == 0 else 0.5)
for t0 in (1.45, 1.85, 2.25, 2.6): hit(t0, 0.45 + 0.1 * ((t0 > 2)))
add(sfx, tone(note(76), 0.4, "pluck", 0.002, 0.15), 3.4, 0.2)
# page B: flip, chappal whooshes, snatch
whoosh(PAGE_B - 0.1, 0.4, 0.3)
for k in range(4): whoosh(5.8 + k * 0.3, 0.22, 0.22)
for b in range(6): add(music, tone(note(38), 0.3, "square", 0.005, 0.12), 5.5 + b * 0.25, 0.3)
hit(7.0, 0.9); add(sfx, noise(0.25, 0.05), 7.0, 0.3)
whoosh(7.75, 0.3, 0.2)
# serial: dramatic zooms
add(music, tone(note(45), 2.4, "saw", 0.3, 1.2), 7.95, 0.05)
for t0 in (7.95, 8.35, 8.75, 9.15): dhan(t0, 0.7 if t0 < 8.3 else 1.0)
for i, n in enumerate([69, 72, 76, 74, 72, 69]): add(music, tone(note(n), 0.35, "sitar", 0.003, 0.2), 9.5 + i * 0.18, 0.12)
# page C: phone ding, crowd cheer far away, sob violin
whoosh(PAGE_C - 0.1, 0.4, 0.3)
add(sfx, tone(note(88), 0.3, "pluck", 0.002, 0.08), 11.0, 0.3); add(sfx, tone(note(93), 0.5, "pluck", 0.002, 0.15), 11.09, 0.3)
crowd(11.0, 1.6, 0.18)
t = tt(1.1); f = note(62) * 2 ** (-np.linspace(0, 6, len(t)) / 12)
add(sfx, (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(1.1, 0.04) * np.minimum(1, (1.1 - t) / 0.2), 11.6, 0.14)
# ad jingle, remote handed back, YES, CLICK, THUD
for i, n in enumerate([72, 76, 79, 76, 79, 84]): add(music, tone(note(n), 0.25, "pluck", 0.003, 0.1), 12.9 + i * 0.17, 0.14)
whoosh(13.0, 0.35, 0.2)
pop_groove(13.3, 14.05, gain=1.0, bpm_beat=0.19)
add(sfx, tone(2400, 0.04, "sine", 0.001, 0.01) + noise(0.04, 0.005) * 0.6, 14.05, 0.5)   # click
add(sfx, tone(note(50), 0.6, "saw", 0.005, 0.3), 14.1, 0.1); add(sfx, tone(note(49), 0.6, "saw", 0.005, 0.3), 14.3, 0.1)
hit(14.6, 1.0); boom(14.62)
t = tt(0.6); bo = np.sin(2 * np.pi * np.cumsum(300 + 200 * np.sin(2 * np.pi * 12 * t) * np.exp(-t * 5)) / SR) * env(0.6, 0.005, 0.25)
add(sfx, bo, 14.7, 0.25)
for i in range(5): add(sfx, tone(3000 + 500 * (i % 3), 0.07, "sine", 0.002, 0.03), 14.9 + i * 0.12, 0.08)
# end card
boom(T_END); groove(T_END + 0.05, 17.6, beat=0.2, gain=1.1, bass=True)
mixdown([], "audio13.wav")
