import os; os.environ["SYNTH_DUR"] = "30.0"
import numpy as np
np.random.seed(11)
from synth import *
CRASHES = [1.9, 5.3, 6.65, 7.05, 7.45]; RESTARTS = [2.9, 6.2, 6.85, 7.25, 7.65]
T_LOOP0, T_HERO0, T_HERO1, T_DEV_IN0, T_TERM0, T_FIX, T_RUN, T_SPIKE, T_END = 7.9, 12.1, 14.3, 14.2, 16.2, 19.6, 20.2, 22.0, 25.9

def violin(f, d, g, t0):
    t = tt(d); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.3)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 9)) * 0.5
    add(music, lowpass(s * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.3), 6), t0, g)

# server room hum + fans
sfx += lowpass(np.random.randn(N), 60) * 0.35
sfx += np.sin(2 * np.pi * 120 * np.arange(N) / SR) * 0.02
# hook: alarm beeps + tense pulse
for i in range(3): add(sfx, tone(1320, 0.1, "square", 0.002, 0.04), 0.05 + i * 0.22, 0.1)
for b in range(7): add(music, tone(note(40 + (b % 2)), 0.25, "square", 0.005, 0.08), b * 0.27, 0.25)
# crashes: thud + power-down; restarts: zap + power-up
for c0 in CRASHES:
    add(sfx, tone(65, 0.3, r=0.08) + lowpass(noise(0.3, 0.06), 20), c0, 0.7)
    t = tt(0.4); add(sfx, np.sin(2 * np.pi * np.cumsum(600 - 450 * t / 0.4) / SR) * env(0.4, 0.005, 0.2), c0 + 0.05, 0.18)
for r0 in RESTARTS:
    z = np.random.randn(int(SR * 0.3)) * (np.sin(2 * np.pi * 70 * tt(0.3)) > 0) ; add(sfx, z * env(0.3, 0.002, 0.1), r0 - 0.2, 0.3)
    t = tt(0.3); add(sfx, np.sin(2 * np.pi * np.cumsum(200 + 900 * t / 0.3) / SR) * env(0.3, 0.005, 0.15), r0, 0.2)
# loop: sad violin + ticking clock
for f0, d, t0 in ((note(69), 1.0, 7.9), (note(67), 0.9, 8.9), (note(65), 1.1, 9.8)):
    violin(f0, d, 0.13, t0)
for i in range(12): add(sfx, tone(2000 if i % 2 else 1500, 0.03, "sine", 0.001, 0.01), 8.0 + i * 0.25, 0.1)
for t0 in (8.6, 9.0, 9.4, 9.7, 10.0):
    t = tt(0.1); add(sfx, np.sin(2 * np.pi * np.cumsum(500 + 700 * t / 0.1) / SR) * env(0.1, 0.002, 0.04), t0, 0.25)
# "YOU NEVER LET ME DIE!" hit
boom(11.0)
# heroic: brass-ish fanfare + drums
for i, (n, d) in enumerate(((67, 0.3), (72, 0.3), (76, 0.3), (79, 0.9))):
    add(music, tone(note(n), d, "square", 0.01, 0.4) * 0.6 + tone(note(n - 12), d, "sine", 0.01, 0.4), T_HERO0 + 0.1 + i * 0.3, 0.16)
for b in range(8):
    add(music, tone(55, 0.25, r=0.06), T_HERO0 + b * 0.27, 0.35 if b % 2 == 0 else 0.15)
    add(music, noise(0.05, 0.01), T_HERO0 + b * 0.27 + 0.135, 0.1)
# dev walks in, curious groove
steps(T_DEV_IN0, 5, 0.17, 0.3)
pop_groove(15.0, 17.9, gain=0.6, bpm_beat=0.4)
for i in range(28): add(sfx, lowpass(noise(0.02, 0.004), 3), T_TERM0 + 0.3 + i * 0.025, 0.25)   # typing
for i in range(2): add(sfx, tone(150, 0.2, "square", 0.002, 0.08), T_TERM0 + 1.2 + i * 0.25, 0.35)  # error buzz
# "forgot the password": awkward silence + angry steam
add(sfx, noise(0.4, 0.1), 18.5, 0.12)
for i in range(5): add(sfx, tone(4300, 0.06, "sine", 0.002, 0.02) * (np.sin(2 * np.pi * 50 * tt(0.06)) > 0), 18.9 + i * 0.16, 0.06)  # crickets
# fix + RUNNING: success chime + happy groove
for i in range(10): add(sfx, lowpass(noise(0.02, 0.004), 3), T_FIX + i * 0.04, 0.25)
for i, n in enumerate([72, 76, 79, 84]): add(sfx, tone(note(n), 0.6, "pluck", 0.005, 0.2), T_RUN + i * 0.07, 0.25)
pop_groove(T_RUN, T_SPIKE, gain=0.95, bpm_beat=0.3)
# traffic spike: alarm + rapid pops for each clone
for i in range(3):
    add(sfx, tone(880, 0.16, "square", 0.002, 0.07), T_SPIKE + i * 0.28, 0.12); add(sfx, tone(660, 0.12, "square", 0.002, 0.05), T_SPIKE + 0.14 + i * 0.28, 0.1)
for i in range(9):
    t = tt(0.1); add(sfx, np.sin(2 * np.pi * np.cumsum(500 + 900 * t / 0.1 + i * 40) / SR) * env(0.1, 0.002, 0.04), T_SPIKE + 0.3 + i * 0.11, 0.3)
pop_groove(T_SPIKE + 1.4, T_END, gain=0.8, bpm_beat=0.3)
whoosh(T_END - 0.6); boom(T_END)
pop_groove(T_END + 0.1, 29.8, gain=0.7)

mixdown([("kp1", 0.3), ("kk1", 2.3), ("kp2", 3.5), ("kk2", 5.5), ("kk3", 8.2), ("kp3", 11.0), ("kk4", 12.15), ("kd1", 15.05),
         ("kd2", 18.0), ("kp4", 20.4), ("kp5", 23.4), ("kk6", 24.7), ("kn1", 26.2)], "audio_k8s.wav")
