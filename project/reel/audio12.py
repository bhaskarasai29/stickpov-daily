import os; os.environ["SYNTH_DUR"] = "15.0"
import numpy as np
np.random.seed(12)
from synth import *
from render12 import T_PHONE0, T_PLAY, VN_LEN, T_CHEST, T_SMILE, T_BUS0, T_BUS1, T_DARK

def piano(n, d, g, t0, dst=None):
    f = note(n); t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.6) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.3))
    s *= env(d, 0.004, 1.1)
    add(music if dst is None else dst, s, t0, g)

# heavy rain: hiss + drips on the shelter roof + far thunder
rain = np.random.randn(N); rain -= lowpass(rain, 3); rain = lowpass(rain, 2)
sfx += rain * 0.12
drips = (np.random.rand(N) > 0.9985).astype(float)
sfx += np.convolve(drips, np.exp(-np.arange(500) / 70) * np.sin(np.arange(500) * 0.45), "same") * 0.3
add(sfx, lowpass(np.random.randn(int(SR * 3.0)), 500) * env(3.0, 0.5, 1.2) * 6, 0.6, 0.2)
add(sfx, lowpass(np.random.randn(int(SR * 2.5)), 500) * env(2.5, 0.4, 1.0) * 6, 8.3, 0.14)
# tube-light buzz + flicker clicks
sfx += np.sin(2 * np.pi * 100 * np.arange(N) / SR) * 0.008
for t0 in (1.4, 1.55, 8.5, 12.2): add(sfx, noise(0.03, 0.006), t0, 0.12)

# sad piano: Am - F - C - G, sparse melody; drops out while her voice note plays
prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
for bar in range(5):
    t0 = 0.4 + bar * 2.6
    if T_PLAY - 0.2 < t0 < T_PLAY + VN_LEN: continue
    ch = prog[bar % 4]
    piano(ch[0] - 12, 2.6, 0.22, t0)
    for i, n in enumerate(ch): piano(n, 2.2, 0.1, t0 + 0.35 + i * 0.32)
for n, t0 in [(76, 0.9), (74, 2.2), (72, 3.4), (71, 8.0), (69, 9.0), (72, 9.8), (71, 10.8), (69, 12.0), (67, 13.0), (69, 13.9)]:
    piano(n, 1.8, 0.13, t0)

# her voice note: soft, warm, muffled music-box line (no words) through a tiny phone speaker
vn = np.zeros(N)
for i, (n, d) in enumerate([(79, 0.35), (81, 0.35), (83, 0.5), (81, 0.3), (79, 0.6), (76, 0.4), (79, 0.8)]):
    t0 = T_PLAY + 0.1 + sum(x[1] for x in [(79, 0.35), (81, 0.35), (83, 0.5), (81, 0.3), (79, 0.6), (76, 0.4), (79, 0.8)][:i])
    piano(n, d + 0.6, 0.2, t0, vn)
vn = lowpass(vn - lowpass(vn, 40), 4)                 # band-limit like a phone speaker
add(music, vn, 0, 1.4)
add(music, lowpass(np.random.randn(int(SR * VN_LEN)), 30) * env(VN_LEN, 0.2) * 0.6, T_PLAY, 0.08)   # recording hiss

# pads under the emotional beat
for k, (n, t0, d) in enumerate([(57, T_CHEST, 1.8), (53, T_CHEST + 1.7, 1.8)]):
    t = tt(d); ph = 2 * np.pi * np.cumsum(note(n) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t))) / SR
    s = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5)
    add(music, s, t0, 0.07)
add(sfx, tone(note(88), 1.4, "sine", 0.002, 0.6), T_SMILE, 0.05)   # tiny chime on the smile

# foley
for k in range(2): add(sfx, tone(150, 0.12, "square", 0.005, 0.08) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * tt(0.12))), T_PHONE0 + k * 0.18, 0.12)
add(sfx, tone(2000, 0.03, "sine", 0.001, 0.01), T_PLAY - 0.02, 0.15)                 # tap play
add(sfx, lowpass(noise(0.3, 0.1), 10), T_CHEST + 0.1, 0.15)                          # phone against shirt

# the last bus: rumble builds, horn, roar past, splash, fades away
d = T_BUS1 - T_BUS0 + 1.6
t = tt(d); x = (t - 0.8) / 0.6
eng = lowpass(np.random.randn(len(t)), 40) * 3 + np.sin(2 * np.pi * np.cumsum(55 + 12 * np.tanh(-x)) / SR) * 0.6
eng *= np.exp(-x ** 2 / 2.2)
add(sfx, eng, T_BUS0 - 0.8, 0.35)
for f0 in (311, 370): add(sfx, tone(f0, 0.5, "square", 0.01, 0.4), T_BUS0 - 0.25, 0.05)
w = np.random.randn(int(SR * 1.2)); w -= lowpass(w, 4)
add(sfx, w * np.sin(np.linspace(0, np.pi, len(w))) ** 2, T_BUS0, 0.2)                # tyre spray

# fade the world under the end card
fade = np.ones(N); i0 = int(T_DARK * SR); fade[i0:] = np.linspace(1, 0.35, N - i0)
sfx *= fade
mixdown([], "audio12.wav")
