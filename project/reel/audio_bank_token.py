import os; os.environ["SYNTH_DUR"] = "21.6"
import numpy as np
np.random.seed(75)
from synth import *
from wk_sfx import *
import wk_audio

sfx += lowpass(np.random.randn(N), 200) * 0.1                    # crowded bank murmur
steps(0.05, 5, 0.2); pop(0.9, 0.3)                               # walks in, takes token
pop_groove(0.0, 3.4, gain=0.8, bpm_beat=0.36)
for i in range(4): add(sfx, tone(note(84), 0.05, "sine", 0.001, 0.02), 2.6 + i * 0.2, 0.06)   # foot tap
# server down / lunch
scratch(3.35, 0.35); dun_dun(3.45, 0.15)
ding(4.5, 0.12); add(sfx, tone(400, 0.2, "pluck", 0.002, 0.08), 4.55, 0.1)
for i in range(6): add(sfx, lowpass(noise(0.05, 0.01), 4), 4.8 + i * 0.12, 0.12)          # munching
boom(5.5); 
for i in range(5): add(sfx, noise(0.3, 0.1) * 0.5, 5.6 + i * 0.2, 0.14)
# 4 hours later: clock ticks, display racing, snores
whoosh(6.5, 0.4, 0.2)
tick_fast(6.8, 9.9, 0.06)
for i in range(int(3.1 / 0.1)): add(sfx, tone(1500 + 20 * (i % 7), 0.02, "sine", 0.001, 0.006), 6.8 + i * 0.1, 0.05)
for i in range(3):
    sn = lowpass(np.random.randn(int(SR * 0.45)), 60) * np.sin(np.linspace(0, np.pi, int(SR * 0.45))) * 3
    add(sfx, sn, 7.6 + i * 0.8, 0.16)
pad(6.8, 9.9, (55, 59, 62), 0.035)
# token 147!
ding(10.0, 0.25); ding(10.3, 0.2); sparkle_sfx(10.6, 0.12)
slide_up(11.2, 0.35, 0.14)
pop_groove(11.2, 13.4, gain=0.85, bpm_beat=0.3)
# xerox?! run
scratch(13.35, 0.35); boing(13.6, 0.15)
steps(14.4, 10, 0.11, 0.3, 110); whoosh(14.4, 0.5, 0.2); whoosh(15.0, 0.5, 0.2)
groove(14.4, 15.7, beat=0.12, gain=0.8, bass=True)
# wrong branch
pop_groove(15.7, 16.5, gain=0.5, bpm_beat=0.4)
scratch(16.55, 0.45); boom(16.6); dun_dun(16.7, 0.25)
wah(17.6, 0.1); crowd_laugh(17.7, 1.0, 0.3)
whoosh(18.1); boom(18.6)
pop_groove(18.7, 21.5, gain=0.8)

mixdown([("bk1", 0.3), ("bk2", T := 3.5), ("bk3", 4.6), ("bk4", 5.5), ("bk5", 10.0), ("bk6", 11.7), ("bk7", 13.4),
         ("bk8", 15.7), ("bk9", 17.6)], "story_bank_token.wav")
wk_audio.cold_open("story_bank_token.wav", 16.6, "audio_bank_token.wav")
