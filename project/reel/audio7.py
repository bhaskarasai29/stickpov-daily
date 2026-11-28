import os; os.environ["SYNTH_DUR"] = "22.0"
import numpy as np
np.random.seed(7)
from synth import *

sfx += lowpass(np.random.randn(N), 300) * 0.15
# city murmur outside the cinema
sfx += lowpass(np.random.randn(N), 40) * 0.25

# 0-9.3 waiting: bright pop groove that gets tense
pop_groove(0.0, 5.3, gain=0.9)
for t0 in (1.0, 7.95, 10.8): buzz(t0)
# meanwhile (bed): music drops, snores
for i in range(3):
    t0 = 5.5 + i * 0.75
    sn = lowpass(np.random.randn(int(SR * 0.5)), 60) * np.sin(np.linspace(0, np.pi, int(SR * 0.5))) * 3
    add(sfx, sn, t0, 0.35)
add(sfx, tone(note(84), 0.4, "pluck", 0.002, 0.15), 5.3, 0.15); add(sfx, tone(note(79), 0.5, "pluck", 0.002, 0.2), 5.42, 0.15)
# 7.85-9.3 tension: ticking + low pulse
for i in range(int(1.45 / 0.25)): add(sfx, tone(2000 if i % 2 else 1500, 0.03, "sine", 0.001, 0.01), 7.85 + i * 0.25, 0.12)
for b in range(6): add(music, tone(note(40), 0.22, "square", 0.005, 0.08), 7.9 + b * 0.24, 0.25)
# 9.3 show started: alarm + hit
for i in range(3):
    add(sfx, tone(880, 0.18, "square", 0.002, 0.08), T := 9.3 + i * 0.3, 0.12)
    add(sfx, tone(660, 0.12, "square", 0.002, 0.05), T + 0.15, 0.1)
add(sfx, tone(90, 0.2, r=0.05) + noise(0.2, 0.03) * 0.6, 9.3, 0.7)
add(sfx, noise(0.35, 0.08), 9.4, 0.12)   # steam hiss
for b in range(10): add(music, tone(note(40 + (b % 2) * 3), 0.22, "square", 0.005, 0.08), 9.4 + b * 0.16, 0.22)
# shower inset: water noise
water = np.random.randn(int(SR * 2.1)); water -= lowpass(water, 3)
add(sfx, water * np.minimum(1, np.linspace(0, 6, len(water))) * np.minimum(1, np.linspace(6, 0, len(water))), 11.0, 0.09)
add(sfx, tone(note(84), 0.4, "pluck", 0.002, 0.15), 11.0, 0.15); add(sfx, tone(note(79), 0.5, "pluck", 0.002, 0.2), 11.12, 0.15)
# 13.2 one hour later: whoosh + fast clock, then crickets
whoosh(12.7, 0.5)
for i in range(int(1.4 / 0.07)): add(sfx, tone(2400 if i % 2 else 1800, 0.03, "sine", 0.001, 0.008), 13.2 + i * 0.07, 0.07)
for i in range(10):
    t0 = 14.0 + i * 0.12 + (0.5 if i >= 5 else 0)
    add(sfx, tone(4200, 0.05, "sine", 0.002, 0.015) * (0.5 + 0.5 * np.sin(2 * np.pi * 60 * tt(0.05))), t0, 0.08)
# 14.7 friend runs in, happy groove
steps(14.7, 6, 0.11, 0.3, 95)
pop_groove(15.2, 17.1, gain=0.8)
# 17.1 record scratch at "The movie ended."
t = tt(0.35); f = 600 * np.exp(-t / 0.08) + 80
add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.35, 0.002, 0.15) + noise(0.35, 0.05) * 0.4, 17.05, 0.35)
# end card
whoosh(17.8); boom(18.4)
pop_groove(18.5, 21.6, gain=0.75)

mixdown([("f1", 1.2), ("f2", 3.6), ("f3", 5.45), ("f4", 8.05), ("f5", 9.65), ("f6", 10.95), ("f7", 15.45), ("f8", 17.25), ("f9", 18.7)], "audio7.wav")
