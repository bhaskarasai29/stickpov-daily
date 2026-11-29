import os; os.environ["SYNTH_DUR"] = "18.0"
import numpy as np
np.random.seed(11)
from synth import *
from render11 import GRABS, REACH, T_NOTIF, T_RAIN0, T_RAIN1, T_DREAM0, T_LAST, T_PICK, T_MGR_IN0, T_DROP, T_MGR_OUT0, T_NEXT, T_FAINT, T_END

def violin(f, d, g, t0):
    t = tt(d); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.3)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 9)) * 0.5
    e = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.35)
    add(music, lowpass(s * e, 6), t0, g)

def ching(t0, g=0.3):
    add(sfx, tone(note(88), 0.3, "pluck", 0.002, 0.08), t0, g); add(sfx, tone(note(93), 0.6, "pluck", 0.002, 0.18), t0 + 0.09, g)
    add(sfx, noise(0.15, 0.03), t0, g * 0.6)

def clink(t0, g=0.12):
    s = sum(np.sin(2 * np.pi * f0 * tt(0.25)) for f0 in (2400, 3300, 4700)) * env(0.25, 0.001, 0.05)
    add(sfx, s, t0, g)

sfx += lowpass(np.random.randn(N), 300) * 0.1      # office room tone

# 0: phone buzz + bank ding
buzz(0.0, 0.3); ching(T_NOTIF + 0.35, 0.35)

# 0.7-3.5: happy, coins raining (fast pop groove + clinks)
pop_groove(T_RAIN0, 3.55, gain=1.1, bpm_beat=0.28)
for i in range(40): clink(T_RAIN0 + 0.25 + i * 0.04 + 0.02 * np.sin(i * 3), 0.08 + 0.04 * (i % 3))
for i, n in enumerate([72, 76, 79, 84, 88]): add(sfx, tone(note(n), 0.5, "sine", 0.002, 0.15), T_DREAM0 + i * 0.09, 0.12)   # dream sparkle
add(sfx, tone(note(96), 0.8, "sine", 0.002, 0.3), T_DREAM0 + 0.2, 0.08)

# 3.6-10: grabs -> tension groove that gets faster, whoosh + thud + coin rattle per grab
for b in range(int((T_LAST - 3.5) / 0.25)):
    t0 = 3.5 + b * 0.25
    accel = 1 + 0.5 * (t0 - 3.5) / (T_LAST - 3.5)
    add(music, tone(note(40 + (b // 8) % 3), 0.22, "square", 0.005, 0.08), t0, 0.36)
    if b % 2 == 0: add(music, noise(0.05, 0.01), t0, 0.12 * accel)
    else: add(music, tone(note(64 + (b // 4) % 2), 0.12, "pluck", 0.003, 0.05), t0, 0.05)
for g0, label, side, col, amt in GRABS:
    big = amt >= 1000
    whoosh(g0 - 0.05, 0.3, 0.3 if big else 0.18)
    add(sfx, tone(95, 0.2, r=0.05) + noise(0.2, 0.03) * 0.6, g0 + REACH, 0.7 if big else 0.35)
    for k in range(6 if big else 3): clink(g0 + REACH + 0.02 + k * 0.035, 0.1)
    t = tt(0.25); f = 900 * np.exp(-t / 0.06) + 200     # cartoon "zip" when the arm pulls back
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.25, 0.002, 0.1), g0 + REACH + 0.12, 0.12 if big else 0.07)
add(sfx, noise(0.35, 0.08), GRABS[2][0] + 0.3, 0.12)   # angry steam hiss
# sad violin from SWIGGY onward
for n, t0, d in [(69, 7.7, 0.9), (67, 8.6, 0.6), (65, 9.2, 0.6), (64, 9.8, 1.0)]:
    violin(note(n), d, 0.09, t0)

# 10-11.6: last coin: sparkle + sweet chime
add(sfx, tone(note(100), 0.5, "sine", 0.002, 0.2), T_LAST + 0.05, 0.1)
for i, n in enumerate([72, 76, 79, 84, 79, 84]): add(music, tone(note(n), 0.45, "pluck", 0.005, 0.25), T_PICK + i * 0.18, 0.12)
for b in range(3): add(music, tone(note(48 + (0, 5, 7)[b]), 0.6, "sine", 0.01, 0.3), T_LAST + b * 0.5, 0.2)

# 11.6-14.3: manager with the box: sneaky pizzicato walk
steps(T_MGR_IN0, 5, 0.16, 0.3)
for i, n in enumerate([60, 63, 67, 63, 60, 63, 67, 70, 67, 63]):
    add(music, tone(note(n), 0.16, "pluck", 0.003, 0.05), T_MGR_IN0 + i * 0.18, 0.22)
add(music, tone(note(36), 1.6, "sine", 0.01, 0.6), T_MGR_IN0, 0.2)
add(sfx, tone(note(91), 0.4, "pluck", 0.002, 0.12), T_DROP + 0.25, 0.3); clink(T_DROP + 0.25, 0.2)   # coin into the box
t = tt(1.0); f = note(62) * 2 ** (-np.linspace(0, 6, len(t)) / 12)          # sad trombone slide
w = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)
add(sfx, w * env(1.0, 0.04) * np.minimum(1, (1 - t) / 0.2), T_DROP + 0.5, 0.12)
steps(T_MGR_OUT0, 5, 0.16, 0.25)

# 14.3: calendar buzz + suspense, 15.2 faint thud + birds
buzz(T_NEXT, 0.3)
for i in range(4): add(sfx, tone(880 if i % 2 == 0 else 660, 0.14, "square", 0.002, 0.06), T_NEXT + 0.4 + i * 0.12, 0.08)
add(music, tone(note(38), 0.9, "sine", 0.01, 0.5), T_NEXT + 0.1, 0.25)
add(sfx, tone(60, 0.5, r=0.12), T_FAINT, 0.9); add(sfx, noise(0.3, 0.05), T_FAINT, 0.45)
t = tt(0.6); boing = np.sin(2 * np.pi * np.cumsum(300 + 200 * np.sin(2 * np.pi * 12 * t) * np.exp(-t * 5)) / SR) * env(0.6, 0.005, 0.25)
add(sfx, boing, T_FAINT + 0.05, 0.25)
for i in range(6): add(sfx, tone(3000 + 500 * (i % 3), 0.07, "sine", 0.002, 0.03), T_FAINT + 0.3 + i * 0.12, 0.08)

# end card: punchy outro
boom(T_END)
pop_groove(T_END + 0.05, 18.0, gain=1.0, bpm_beat=0.28)

mixdown([], "audio11.wav")
