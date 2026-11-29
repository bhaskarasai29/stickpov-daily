import os; os.environ["SYNTH_DUR"] = "15.0"
import numpy as np
np.random.seed(10)
from synth import *

def piano(n, d, g, t0):
    f = note(n); t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.6) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.3))
    s *= env(d, 0.004, 1.1)
    add(music, s, t0, g)

# rain on the window: steady hiss + random drips, thunder far away
rain = np.random.randn(N); rain -= lowpass(rain, 3); rain = lowpass(rain, 2)
sfx += rain * 0.10
drips = (np.random.rand(N) > 0.9993).astype(float)
sfx += np.convolve(drips, np.exp(-np.arange(400) / 60) * np.sin(np.arange(400) * 0.6), "same") * 0.25
add(sfx, lowpass(np.random.randn(int(SR * 2.5)), 500) * env(2.5, 0.4, 1.0) * 6, 0.8, 0.18)
# distant cafe murmur
sfx += lowpass(np.random.randn(N), 120) * 0.35

# sad piano: Am - F - C - G (slow), melody on top
prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
for bar in range(5):
    t0 = 0.4 + bar * 2.6
    ch = prog[bar % 4]
    piano(ch[0] - 12, 2.6, 0.22, t0)
    for i, n in enumerate(ch): piano(n, 2.2, 0.1, t0 + 0.35 + i * 0.32)
mel = [(76, 0.9), (74, 2.2), (72, 3.6), (71, 5.0), (69, 6.0), (72, 7.4), (71, 8.8), (69, 10.2), (67, 11.4), (69, 12.6)]
for n, t0 in mel: piano(n, 1.8, 0.13, t0)
# simple reverb tail on the music
ir = np.random.randn(int(SR * 1.6)) * np.exp(-np.arange(int(SR * 1.6)) / (SR * 0.5)) * 0.015
music[:] = music + np.convolve(music, ir)[:N]

# foley
for k in range(2): add(sfx, tone(150, 0.12, "square", 0.005, 0.08) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * tt(0.12))), 3.25 + k * 0.18, 0.12)   # phone buzz
add(sfx, lowpass(noise(0.5, 0.3), 8) * 1.5, 6.3, 0.25)                                      # cup slides on wood
add(sfx, tone(note(96), 0.25, "sine", 0.001, 0.08), 7.4, 0.06)                              # saucer clink
add(sfx, lowpass(np.random.randn(int(SR * 0.4)), 6) * np.linspace(1, 0, int(SR * 0.4)) * 2, 8.65, 0.25)   # chair scrape
for i in range(7): add(sfx, tone(80, 0.12, r=0.03) + lowpass(noise(0.12, 0.03), 10), 9.05 + i * 0.27, 0.3)  # footsteps
for i, n in enumerate([88, 84]): add(sfx, tone(note(n), 1.2, "sine", 0.002, 0.5), 10.9 + i * 0.12, 0.08)   # door bell
mixdown([], "audio10.wav")   # no voices in this reel
