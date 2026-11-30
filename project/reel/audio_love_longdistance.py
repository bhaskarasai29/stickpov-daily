import os; os.environ["SYNTH_DUR"] = "25.0"
import numpy as np
np.random.seed(41)
from synth import *
from render_love_longdistance import S, T_CALL_END, T_BELL, T_OPEN0, T_SHOCK, T_TEARS, T_DARK

def piano(n, d, g, t0):
    f = note(n); t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.6) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.3))
    add(music, s * env(d, 0.004, 1.1), t0, g)
def strings(n, d, g, t0):
    t = tt(d); ph = 2 * np.pi * np.cumsum(note(n) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t))) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 7)) * 0.5
    add(music, lowpass(s * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6), 5), t0, g)

# S1 (0-5.2): warm late-night call: soft piano in C, phone-call chime, then the call-end tone
for bar, ch in enumerate([(48, 55, 64), (45, 52, 60), (41, 48, 57), (43, 50, 59)]):
    t0 = 0.3 + bar * 1.2
    for i, n in enumerate(ch): piano(n, 1.6, 0.11, t0 + i * 0.12)
for n, t0 in [(76, 0.5), (79, 1.1), (77, 1.7), (76, 2.3), (74, 2.9), (72, 3.4)]: piano(n, 1.2, 0.12, t0)
for i, n in enumerate([84, 88]): add(sfx, tone(note(n), 0.35, "sine", 0.002, 0.12), 0.35 + i * 0.1, 0.1)
add(sfx, tone(note(71), 0.25, "sine", 0.002, 0.08), T_CALL_END, 0.2); add(sfx, tone(note(67), 0.4, "sine", 0.002, 0.12), T_CALL_END + 0.18, 0.2)
# S2 (5.2-9.2): lonely: A minor piano + clock tick, marker strokes on the calendar
for bar, ch in enumerate([(45, 52, 60), (41, 48, 57), (43, 50, 59)]):
    t0 = S[1] + bar * 1.35
    for i, n in enumerate(ch): piano(n, 1.8, 0.11, t0 + i * 0.16)
for n, t0 in [(76, S[1] + 0.5), (74, S[1] + 1.5), (72, S[1] + 2.6), (71, S[1] + 3.3)]: piano(n, 1.6, 0.13, t0)
for k in range(8): add(sfx, tone(3000, 0.015, "sine", 0.001, 0.004), S[1] + 0.2 + k * 0.5, 0.06)
for k in range(10): add(sfx, lowpass(noise(0.08, 0.03), 4), S[1] + 0.35 + k * 0.16, 0.12)
strings(57, 3.2, 0.06, S[1] + 0.8)
# S3 (9.2-14.2): night bus in the rain: rumble, rain on glass, hopeful build; typing taps
rain = np.random.randn(N); rain -= lowpass(rain, 3); rain = lowpass(rain, 2)
w = np.zeros(N); i0, i1 = int((S[2] - 0.45) * SR), int(S[3] * SR); w[i0:i1] = 1; w = lowpass(w, 8000)
sfx += rain * 0.1 * w
add(sfx, lowpass(np.random.randn(int(SR * 5.2)), 60) * 2.5 * np.minimum(1, tt(5.2) / 0.5) * np.minimum(1, (5.2 - tt(5.2)) / 0.5), S[2] - 0.3, 0.2)
for bar, ch in enumerate([(41, 48, 57), (43, 50, 59), (45, 52, 60), (48, 55, 64)]):
    t0 = S[2] + bar * 1.25
    for i, n in enumerate(ch): piano(n, 1.6, 0.11 + 0.01 * bar, t0 + i * 0.1)
for n, t0 in [(72, S[2] + 0.4), (74, S[2] + 1.6), (76, S[2] + 2.9), (79, S[2] + 4.0)]: piano(n, 1.4, 0.13, t0)
for k in range(22): add(sfx, tone(2200, 0.02, "sine", 0.001, 0.006), S[2] + 2.0 + k * 0.036, 0.05)
add(sfx, tone(note(83), 0.2, "sine", 0.002, 0.07), S[2] + 2.9, 0.12)
strings(60, 4.4, 0.06, S[2] + 0.4)
# S4 (14.2-19.6): morning birds, footsteps, nervous heartbeat, doorbell, door creak, music pause on the shock
for i in range(7): add(sfx, tone(3200 + 400 * (i % 2), 0.08, "sine", 0.002, 0.03) * np.sin(np.linspace(0, np.pi, int(SR * 0.08))), S[3] + 0.3 + i * 0.45, 0.07)
for k in range(6): add(sfx, tone(55, 0.14, r=0.04), S[3] + 0.2 + k * 0.42, 0.35); add(sfx, tone(55, 0.12, r=0.035), S[3] + 0.34 + k * 0.42, 0.25)
for i, n in enumerate([88, 84]): add(sfx, tone(note(n), 1.0, "sine", 0.002, 0.4), T_BELL + i * 0.35, 0.2)
t = tt(0.6); add(sfx, np.sin(2 * np.pi * np.cumsum(180 + 60 * np.sin(2 * np.pi * 3 * t)) / SR) * env(0.6, 0.02, 0.3) * 0.5, T_OPEN0, 0.1)
add(sfx, tone(note(96), 1.0, "sine", 0.002, 0.4), T_SHOCK, 0.06)
strings(64, 1.6, 0.05, T_SHOCK)
for n, t0 in [(72, T_TEARS), (76, T_TEARS + 0.4), (79, T_TEARS + 0.8), (84, T_TEARS + 1.2)]: piano(n, 1.6, 0.14, t0)
# S5 (19.6-): the hug: full warm swell, strings + piano in C major
for k, (ch, t0) in enumerate([((48, 55, 64, 67), S[4] - 0.2), ((45, 52, 60, 64), S[4] + 1.0), ((41, 48, 57, 60), S[4] + 2.2), ((43, 50, 59, 62), S[4] + 3.4)]):
    for i, n in enumerate(ch): piano(n, 2.2, 0.12, t0 + i * 0.08)
    for n in ch[1:]: strings(n + 12, 1.5, 0.05, t0)
for n, t0 in [(79, S[4]), (81, S[4] + 0.6), (84, S[4] + 1.2), (83, S[4] + 2.0), (79, S[4] + 2.6), (81, S[4] + 3.2), (79, S[4] + 4.0)]:
    piano(n, 1.6, 0.15, t0)
add(sfx, tone(note(96), 2.0, "sine", 0.002, 0.8), S[4], 0.06); add(sfx, tone(note(100), 2.0, "sine", 0.002, 0.8), S[4] + 0.1, 0.05)
piano(60, 3.0, 0.12, T_DARK + 0.3); piano(64, 3.0, 0.1, T_DARK + 0.45); piano(67, 3.0, 0.1, T_DARK + 0.6); piano(72, 3.0, 0.1, T_DARK + 0.75)
ir = np.random.randn(int(SR * 1.8)) * np.exp(-np.arange(int(SR * 1.8)) / (SR * 0.55)) * 0.015
music[:] = music + np.convolve(music, ir)[:N]
sfx += lowpass(np.random.randn(N), 300) * 0.05
mixdown([], "audio_love_longdistance.wav")
