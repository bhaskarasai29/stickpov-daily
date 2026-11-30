import os; os.environ["SYNTH_DUR"] = "15.5"
import numpy as np
np.random.seed(31)
from synth import *
from render_mood_scooter import (T_PULL0, T_PULL1, T_WIPE0, T_WIPE1, T_MEM0, T_MEM1, T_SIT0, T_SMILE, T_UP,
                                 T_COVER0, T_COVER1, T_WALK0, T_DARK)

def piano(n, d, g, t0, dst=None):
    f = note(n); t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.6) + 0.2 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.3))
    s *= env(d, 0.004, 1.1)
    add(music if dst is None else dst, s, t0, g)

# rain outside the parking + drips + far thunder
rain = np.random.randn(N); rain -= lowpass(rain, 3); rain = lowpass(rain, 2)
sfx += rain * 0.11
drips = (np.random.rand(N) > 0.9988).astype(float)
sfx += np.convolve(drips, np.exp(-np.arange(500) / 70) * np.sin(np.arange(500) * 0.5), "same") * 0.28
add(sfx, lowpass(np.random.randn(int(SR * 3.0)), 500) * env(3.0, 0.5, 1.2) * 6, 0.5, 0.18)
sfx += np.sin(2 * np.pi * 100 * np.arange(N) / SR) * 0.007          # tube buzz
for t0 in (1.2, 1.36, 12.1): add(sfx, noise(0.03, 0.006), t0, 0.12)

# present: slow sad piano in A minor (drops out under the memory)
prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
for bar, t0 in enumerate((0.4, 2.8)):
    ch = prog[bar]; piano(ch[0] - 12, 2.6, 0.22, t0)
    for i, n in enumerate(ch): piano(n, 2.2, 0.1, t0 + 0.35 + i * 0.32)
for n, t0 in [(76, 0.9), (74, 2.1), (72, 3.3), (71, 4.4)]: piano(n, 1.8, 0.13, t0)

# memory: warm major lullaby, music-box + soft strings, scooter putt-putt, kid laugh chimes
mem = np.zeros(N)
for bar in range(3):
    t0 = T_MEM0 + bar * 1.2
    for i, n in enumerate((60, 64, 67, 72)): piano(n + (0, 5, 7)[bar], 0.9, 0.08, t0 + i * 0.15, mem)
for i, n in enumerate([79, 81, 84, 81, 79, 76, 79, 84]): piano(n, 0.6, 0.09, T_MEM0 + 0.2 + i * 0.42, mem)
music += mem
for k in range(int((T_MEM1 - T_MEM0) / 0.11)):          # two-stroke engine putt
    add(sfx, lowpass(noise(0.05, 0.015), 6) * 2, T_MEM0 + 0.2 + k * 0.11, 0.06 * min(1, k / 6))
for i, n in enumerate([88, 91, 93, 91, 96]): add(sfx, tone(note(n), 0.2, "sine", 0.002, 0.07), T_MEM0 + 1.0 + i * 0.12, 0.05)
for i, n in enumerate([86, 89, 93]): add(sfx, tone(note(n), 0.2, "sine", 0.002, 0.07), T_MEM0 + 2.6 + i * 0.12, 0.05)
add(sfx, tone(note(96), 1.2, "sine", 0.002, 0.5), T_MEM0, 0.06); add(sfx, tone(note(91), 1.2, "sine", 0.002, 0.5), T_MEM1 - 0.25, 0.05)

# back to the present: strings + piano, small chime on the smile
for n, t0, d in [(57, T_SIT0, 2.2), (53, T_SIT0 + 2.0, 2.2), (55, T_UP + 0.2, 2.6)]:
    t = tt(d); ph = 2 * np.pi * np.cumsum(note(n) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t))) / SR
    s = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5)
    add(music, s, t0, 0.08)
for n, t0 in [(72, T_SIT0 + 0.3), (71, T_SIT0 + 1.3), (69, T_SIT0 + 2.2), (72, T_SMILE), (76, T_SMILE + 0.9), (74, T_UP + 0.6), (72, T_COVER1), (69, 14.2)]:
    piano(n, 1.8, 0.12, t0)
add(sfx, tone(note(88), 1.4, "sine", 0.002, 0.6), T_SMILE, 0.05)
ir = np.random.randn(int(SR * 1.6)) * np.exp(-np.arange(int(SR * 1.6)) / (SR * 0.5)) * 0.015
music[:] = music + np.convolve(music, ir)[:N]

# foley
for i in range(5): add(sfx, tone(80, 0.12, r=0.03) + lowpass(noise(0.12, 0.03), 10), 0.45 + i * 0.36, 0.25)          # footsteps in
cloth = lowpass(np.random.randn(int(SR * (T_PULL1 - T_PULL0))), 3) * np.sin(np.linspace(0, np.pi, int(SR * (T_PULL1 - T_PULL0))))
add(sfx, cloth, T_PULL0, 0.4)                                                                                       # tarp pulled off
for k in range(6): add(sfx, lowpass(noise(0.12, 0.05), 5), T_WIPE0 + k * 0.2, 0.18)                                 # wiping dust
add(sfx, tone(90, 0.25, r=0.06), T_SIT0 + 0.5, 0.35)                                                                 # sits, springs creak
add(sfx, tone(note(83), 0.3, "sine", 0.002, 0.1) * 0.5, T_SIT0 + 0.55, 0.05)
for k in range(3): add(sfx, tone(220, 0.08, r=0.02), T_UP + 0.5 + k * 0.18, 0.12)                                    # pats the headlight
cloth2 = lowpass(np.random.randn(int(SR * (T_COVER1 - T_COVER0))), 3) * np.sin(np.linspace(0, np.pi, int(SR * (T_COVER1 - T_COVER0))))
add(sfx, cloth2, T_COVER0, 0.35)
for i in range(5): add(sfx, tone(80, 0.12, r=0.03) + lowpass(noise(0.12, 0.03), 10), T_WALK0 + 0.1 + i * 0.3, 0.22)  # footsteps out

fade = np.ones(N); i0 = int(T_DARK * SR); fade[i0:] = np.linspace(1, 0.35, N - i0)
sfx *= fade
mixdown([], "audio_mood_scooter.wav")
