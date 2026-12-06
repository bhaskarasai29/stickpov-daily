import os; os.environ["SYNTH_DUR"] = "24.6"
import numpy as np
np.random.seed(74)
from synth import *
from wk_sfx import *
import wk_audio

# group chat hype
for t0 in (0.2, 0.6, 0.9, 1.3): pop(t0, 0.35)
pop_groove(0.0, 5.0, gain=0.9, bpm_beat=0.3)
sparkle_sfx(1.9, 0.14)
for t0 in (3.7, 3.95, 4.2, 4.45): pop(t0, 0.25); whoosh(t0 - 0.2, 0.25, 0.08)
# 1 day before: every cancel = record drop + sad note
scratch(5.0, 0.3)
for i, t0 in enumerate((5.5, 6.2, 6.9, 7.6)):
    pop(t0, 0.3); add(music, tone(note(60 - 2 * i), 0.5, "square", 0.01, 0.2), t0 + 0.05, 0.12)
wah(7.9, 0.1); sob(8.2, 0.2)
# FINE!
boom(9.2); scratch(9.15, 0.3)
groove(9.3, 10.7, beat=0.16, gain=0.8, bass=True)
# station: train ambience, announcement ding
add(sfx, lowpass(np.random.randn(int(SR * 4.8)), 40) * 0.6, 10.7, 0.12)
ding(10.75, 0.15)
pop_groove(10.8, 11.7, gain=0.6, bpm_beat=0.4)
ring(11.7, 0.6)
dun_dun(12.6, 0.2)
# train leaves: horn + chugs; sad violin
add(sfx, tone(311, 0.9, "square", 0.05, 0.6) + tone(370, 0.9, "square", 0.05, 0.6), 13.0, 0.08)
for i in range(10): add(sfx, lowpass(noise(0.12, 0.04), 6), 13.0 + i * 0.22, 0.2 * (1 - i / 12))
violin(13.0, 1.1, 64, 0.06); violin(13.9, 0.4, 62, 0.05)
# solo trip! beach party
sparkle_sfx(14.1, 0.15); steps(14.8, 5, 0.14, 0.2, 100)
whoosh(15.2, 0.4, 0.2)
add(sfx, lowpass(np.random.randn(int(SR * 6)), 25) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt(6))), 15.5, 0.12)   # waves
groove(15.5, 21.5, beat=0.2, gain=0.85, bass=True)
for t0 in (18.8, 19.4, 19.9): pop(t0, 0.35)
ding(20.6, 0.2); crowd_laugh(20.8, 0.9, 0.3)
whoosh(21.1); boom(21.6)
pop_groove(21.7, 24.5, gain=0.8)

mixdown([("gp1", 1.95), ("gp2", 8.3), ("gp3", 9.25), ("gp4", 12.3), ("gp5", 14.15), ("gp6", 20.6)], "story_goa_plan.wav")
wk_audio.cold_open("story_goa_plan.wav", 12.4, "audio_goa_plan.wav")
