"""Score for render_love_elderly: warm cinematic piano + strings + cello with a long hall reverb.
Am-F-C-G (lost) -> Am-Em (she doesn't know him) -> F-G-C (hope) -> music box flashback -> full swell -> C."""
import os; os.environ["SYNTH_DUR"] = "25.0"
import numpy as np
np.random.seed(61)
from synth import *
from render_love_elderly import SH, T_CONFUSED, T_HIS_FACE, T_SHY, T_DARK

def piano(n, d, g, t0, bright=1.0):
    f0 = note(n); t = tt(d); B = 0.0004
    s = np.zeros_like(t)
    for k in range(1, 9):
        fk = k * f0 * np.sqrt(1 + B * k * k)
        if fk > 9000: break
        tau = 2.6 / (k ** 0.75) * (220 / max(f0, 110)) ** 0.3
        for det in (-0.0005, 0.0005):
            s += np.sin(2 * np.pi * fk * (1 + det) * t) * np.exp(-t / tau) * (bright / k ** 1.25)
    s += lowpass(np.random.randn(len(t)), 3) * np.exp(-t / 0.012) * 0.15      # hammer
    s *= np.minimum(1, t / 0.003) * np.minimum(1, (d - t) / 0.25)
    add(music, s * 0.5, t0, g)

def bowed(n, d, g, t0, voices=3, cut=4):
    t = tt(d); out = np.zeros_like(t)
    for v in range(voices):
        det = 1 + (v - (voices - 1) / 2) * 0.003
        vib = 1 + 0.005 * np.sin(2 * np.pi * (5.2 + 0.3 * v) * t + v) * np.minimum(1, t / 0.8)
        ph = 2 * np.pi * np.cumsum(note(n) * det * vib) / SR
        out += sum(np.sin(k * ph) / k for k in range(1, 8))
    out = lowpass(out / voices, cut)
    e = np.minimum(1, t / 0.9) * np.minimum(1, (d - t) / 0.9)
    add(music, out * e * 0.4, t0, g)

def musicbox(n, d, g, t0):
    f = note(n); t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t / 0.08)) * np.exp(-t / 0.9)
    add(music, s * np.minimum(1, t / 0.002), t0, g)

def arp(ch, t0, dur, g, step=0.32):
    seq = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1]]
    k = 0; t = t0
    while t < t0 + dur - 0.05:
        piano(seq[k % len(seq)], 1.8, g, t); k += 1; t += step

Am, F, C, G, Em = (45, 52, 57, 60, 64), (41, 48, 53, 57, 60), (36, 43, 48, 52, 55), (43, 50, 55, 59, 62), (40, 47, 52, 55, 59)
def chord(ch, t0, dur, g_arp=0.08, g_bass=0.16, g_pad=0.0):
    piano(ch[0], dur + 0.8, g_bass, t0)
    arp(ch[1:4], t0 + 0.02, dur, g_arp)
    if g_pad:
        for n in ch[2:]: bowed(n + 12, dur + 0.6, g_pad, t0 - 0.1)

# 0-7.6: lost in thought + he arrives (Am F C G)
for k, ch in enumerate((Am, F, C, G)):
    chord(ch, 0.3 + k * 1.85, 1.85, g_arp=0.07, g_bass=0.14, g_pad=0.025 if k >= 2 else 0)
for n, t0, d in [(76, 0.9, 1.5), (74, 2.2, 0.9), (72, 3.0, 1.6), (72, 4.4, 0.6), (74, 5.0, 0.6), (76, 5.6, 1.6)]:
    piano(n, d + 1.2, 0.17, t0)
# 7.6-11.6: she doesn't know him (Am Em), music thins, cello enters on his face
chord(Am, SH[2], 2.0, g_arp=0.06, g_bass=0.15)
chord(Em, SH[2] + 2.0, 2.0, g_arp=0.05, g_bass=0.15)
piano(72, 2.5, 0.12, T_CONFUSED + 0.1); piano(71, 2.5, 0.12, T_CONFUSED + 1.2)
bowed(45, 2.4, 0.16, T_HIS_FACE - 0.1, voices=2, cut=6); bowed(43, 1.6, 0.14, T_HIS_FACE + 1.9, voices=2, cut=6)
for n, t0 in [(64, T_HIS_FACE + 0.3), (67, T_HIS_FACE + 1.0), (71, T_HIS_FACE + 1.6)]: piano(n, 2.0, 0.12, t0)
# 11.6-15: hope (F G C), melody climbs, her shy smile lands on C
chord(F, SH[3], 1.0, g_arp=0.08, g_bass=0.15, g_pad=0.03)
chord(G, SH[3] + 1.0, 0.8, g_arp=0.08, g_bass=0.15, g_pad=0.03)
chord(C, T_SHY - 0.1, 1.7, g_arp=0.09, g_bass=0.16, g_pad=0.04)
for n, t0, d in [(72, SH[3] + 0.2, 0.9), (74, SH[3] + 1.0, 0.8), (76, SH[3] + 1.6, 0.6), (79, T_SHY - 0.1, 1.6)]:
    piano(n, d + 1.4, 0.18, t0)
# 15-18.6: flashback: music box melody over soft pad, tape wobble feel
for n in (60, 64, 67): bowed(n, 3.8, 0.045, SH[4] - 0.2)
for n, t0 in [(76, 0.0), (79, 0.4), (84, 0.8), (83, 1.3), (79, 1.7), (81, 2.1), (79, 2.5), (76, 2.9), (79, 3.2)]:
    musicbox(n + 12, 1.4, 0.17, SH[4] + 0.1 + t0); musicbox(n, 1.4, 0.06, SH[4] + 0.1 + t0)
for k in range(int(3.6 / 0.045)): add(sfx, noise(0.01, 0.002), SH[4] + k * 0.045 + 0.01 * np.sin(k), 0.02)   # projector
# 18.6-22.8: full swell (F G Am C) with strings + cello, melody in octaves
for k, ch in enumerate((F, G, Am, C)):
    t0 = SH[5] + k * 1.05
    chord(ch, t0, 1.05, g_arp=0.09, g_bass=0.17, g_pad=0.05)
    bowed(ch[0], 1.3, 0.12, t0 - 0.05, voices=2, cut=6)
for n, t0, d in [(76, 0.1, 0.5), (77, 0.6, 0.5), (79, 1.1, 1.0), (79, 2.1, 0.5), (81, 2.6, 0.5), (84, 3.1, 1.4)]:
    piano(n, d + 1.5, 0.19, SH[5] + t0); piano(n - 12, d + 1.5, 0.1, SH[5] + t0)
    bowed(n, d + 0.6, 0.035, SH[5] + t0, voices=3, cut=5)
# end: C, held and fading
piano(36, 4.0, 0.16, T_DARK + 0.2); piano(48, 4.0, 0.1, T_DARK + 0.25)
for i, n in enumerate((60, 64, 67, 72, 76)): piano(n, 3.0, 0.08, T_DARK + 0.3 + i * 0.18)
for n in (60, 64, 67): bowed(n, 2.4, 0.03, T_DARK)

# hall reverb (pre-delay + 2.8 s tail)
L = int(SR * 2.8); ir = np.random.randn(L) * np.exp(-np.arange(L) / (SR * 0.75)); ir = lowpass(ir, 3)
ir = np.concatenate([np.zeros(int(SR * 0.025)), ir]); ir /= np.sqrt(np.sum(ir ** 2))
wet = np.convolve(music, ir)[:N]
music[:] = music * 0.8 + wet * 0.55

# room + foley
sfx += lowpass(np.random.randn(N), 220) * 0.05
for k in range(9): add(sfx, tone(3200, 0.012, "sine", 0.001, 0.004), 0.4 + k * 0.85, 0.03)            # wall clock
t = tt(0.9); add(sfx, np.sin(2 * np.pi * np.cumsum(170 + 50 * np.sin(2 * np.pi * 2.3 * t)) / SR) * env(0.9, 0.05, 0.4) * 0.4, SH[1] + 0.05, 0.06)  # door
for k in range(3): add(sfx, lowpass(noise(0.12, 0.04), 8), SH[1] + 0.3 + k * 0.35, 0.08)                  # soft steps
add(sfx, lowpass(noise(0.4, 0.15), 3), SH[3] + 0.5, 0.06)                                                  # paper / jasmine rustle
for i in range(5): add(sfx, tone(3000 + 300 * (i % 3), 0.06, "sine", 0.002, 0.03) * np.sin(np.linspace(0, np.pi, int(SR * 0.06))), SH[5] + 1.5 + i * 0.6, 0.03)  # evening birds
fade = np.ones(N); i0 = int(T_DARK * SR); fade[i0:] = np.linspace(1, 0.3, N - i0); sfx *= fade
mixdown([], "audio_love_elderly.wav")
