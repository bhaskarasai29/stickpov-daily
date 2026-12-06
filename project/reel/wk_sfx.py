"""Extra synthesized SFX for the weekly reels, on top of synth.py (import AFTER setting SYNTH_DUR and `from synth import *`)."""
import numpy as np
from synth import add, tt, env, tone, noise, note, lowpass, sfx, music, SR, N

def pop(t0, g=0.35):
    t = tt(0.12); add(sfx, np.sin(2 * np.pi * np.cumsum(400 + 900 * t / 0.12) / SR) * env(0.12, 0.002, 0.05), t0, g)

def ring(t0, d=0.6, g=0.22):        # phone ringtone: bright two-note trill
    k = 0; t = t0
    while t < t0 + d - 0.05:
        add(sfx, tone(note(88 if k % 2 else 84), 0.07, "pluck", 0.002, 0.05), t, g); k += 1; t += 0.075

def scratch(t0, g=0.4):             # record scratch
    d = 0.35; t = tt(d); f = 900 * (1 + 0.8 * np.sin(2 * np.pi * 7 * t))
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + np.random.randn(len(t)) * 0.5
    add(sfx, lowpass(s, 4) * env(d, 0.002, 0.12), t0, g)

def slide_down(t0, d=0.5, g=0.18, f0=1400, f1=250):
    t = tt(d); f = f0 * (f1 / f0) ** (t / d)
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.01), t0, g)

def slide_up(t0, d=0.4, g=0.16, f0=300, f1=1500): slide_down(t0, d, g, f0, f1)

def thud(t0, g=0.8):
    add(sfx, tone(60, 0.35, r=0.1) + lowpass(noise(0.35, 0.08), 30), t0, g)

def boing(t0, g=0.25):
    t = tt(0.6); f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.2)
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.6, 0.002, 0.2), t0, g)

def dun_dun(t0, g=0.3):
    for i, n in enumerate([45, 44, 40]): add(music, tone(note(n), 0.45 if i < 2 else 1.0, "square", 0.005, 0.25), t0 + i * 0.32, g)

def ding(t0, g=0.2):
    add(sfx, tone(note(84), 0.3, "pluck", 0.002, 0.1), t0, g); add(sfx, tone(note(91), 0.4, "pluck", 0.002, 0.15), t0 + 0.1, g)

def tick_fast(t0, t1, g=0.07):
    i = 0
    while t0 + i * 0.08 < t1: add(sfx, tone(2400 if i % 2 else 1800, 0.03, "sine", 0.001, 0.008), t0 + i * 0.08, g); i += 1

def typing(t0, t1, gap=0.06, g=0.12):
    i = 0
    while t0 + i * gap < t1: add(sfx, lowpass(noise(0.025, 0.005), 3), t0 + i * gap + 0.01 * np.random.rand(), g); i += 1

def sob(t0, g=0.25):
    for i in range(3):
        add(sfx, tone(330 - 30 * i, 0.18, "pluck", 0.01, 0.08) * np.sin(np.pi * tt(0.18) / 0.18), t0 + i * 0.22, g)

def pad(t0, t1, notes=(57, 60, 64), g=0.06):   # soft sad pad / strings
    d = t1 - t0; t = tt(d)
    s = sum(np.sin(2 * np.pi * note(n) * t * (1 + 0.003 * np.sin(2 * np.pi * 5 * t))) for n in notes)
    e = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    add(music, s * e, t0, g)

def wah(t0, g=0.08):
    t = tt(0.9); f = note(62) * 2 ** (-np.linspace(0, 5, len(t)) / 12)
    w = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(0.9, 0.03)
    w[-int(0.2 * SR):] *= np.linspace(1, 0, int(0.2 * SR)); add(sfx, w, t0, g)

def sparkle_sfx(t0, g=0.12):
    for i, n in enumerate([84, 88, 91, 96]): add(sfx, tone(note(n), 0.25, "sine", 0.002, 0.08), t0 + i * 0.06, g)

def crowd_laugh(t0, d=1.2, g=0.2):
    for i in range(14):
        f = 180 + 120 * np.random.rand(); s = 0.08 + 0.05 * np.random.rand()
        for j in range(4):
            add(sfx, tone(f * (1 + 0.1 * j), s, "pluck", 0.005, 0.04), t0 + np.random.rand() * d + j * 0.12, g * 0.4)

def cash(t0, g=0.25):
    add(sfx, tone(note(96), 0.25, "pluck", 0.001, 0.08) + tone(note(100), 0.3, "pluck", 0.001, 0.1), t0, g)
    add(sfx, noise(0.15, 0.03), t0 + 0.05, g * 0.5)

def knock(t0, n=3, g=0.5):
    for i in range(n): add(sfx, tone(110, 0.1, r=0.02) + lowpass(noise(0.08, 0.01), 8), t0 + i * 0.16, g)

def doorbell(t0, g=0.3):
    add(sfx, tone(note(76), 0.6, "pluck", 0.003, 0.3), t0, g); add(sfx, tone(note(72), 0.9, "pluck", 0.003, 0.4), t0 + 0.35, g)

def rain(t0, t1, g=0.12):
    n = noise(t1 - t0, 999); add(sfx, lowpass(n, 6) * np.minimum(1, tt(t1 - t0) / 0.3), t0, g)

def violin(t0, d, n, g=0.08):
    t = tt(d); f = note(n) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 7)) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.2)
    add(music, s, t0, g)
