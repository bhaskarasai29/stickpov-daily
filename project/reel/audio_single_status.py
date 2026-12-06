import os; os.environ["SYNTH_DUR"] = "21.9"
import numpy as np
np.random.seed(76)
from synth import *
from wk_sfx import *
import wk_audio

# sad rainy night: rain + violin + thunder
rain(0.0, 4.6, 0.14)
violin(0.2, 1.3, 64, 0.07); violin(1.5, 1.0, 62, 0.06); violin(2.5, 1.2, 60, 0.06)
pad(0.0, 3.7, (52, 55, 59), 0.04)
add(sfx, lowpass(noise(1.2, 0.5), 30), 0.6, 0.35)                 # thunder rumble
pop(3.2, 0.3); ding(3.3, 0.1)
# Amma calls, door BANG, lights on, party music
ring(3.7, 0.8)
boom(4.6); scratch(4.5, 0.3); add(sfx, tone(90, 0.3, r=0.08) + lowpass(noise(0.3, 0.05), 6), 4.55, 0.7)
sparkle_sfx(4.65, 0.15)
pop_groove(4.7, 9.0, gain=0.9, bpm_beat=0.3)
steps(6.2, 4, 0.17)
for t0 in (7.2, 7.8, 8.4): pop(t0, 0.25)
# panic
scratch(9.05, 0.35); dun_dun(9.1, 0.18)
ding(10.7, 0.15)
pop_groove(10.6, 12.2, gain=0.7, bpm_beat=0.36)
# 1 hour later: chaotic dhol + notification pings + folders thudding
whoosh(11.9, 0.4, 0.2)
groove(12.2, 14.6, beat=0.12, gain=0.9, bass=True)
for t0 in (12.4, 12.9, 13.4, 13.9): ding(t0, 0.12)
for i in range(14): add(sfx, lowpass(noise(0.08, 0.02), 5), 12.3 + i * 0.16, 0.18)
# complicated -> WHO IS SHE
pop(15.05, 0.35); ding(15.1, 0.15)
pop_groove(15.2, 16.6, gain=0.6, bpm_beat=0.4)
scratch(16.55, 0.45); boom(16.6); dun_dun(16.7, 0.25)
for i in range(5): add(sfx, noise(0.3, 0.1) * 0.5, 16.8 + i * 0.2, 0.14)
steps(18.0, 7, 0.12, 0.3, 110); slide_up(18.1, 0.4, 0.14)
whoosh(18.4); boom(18.9)
pop_groove(19.0, 21.8, gain=0.8)

mixdown([("sg1", 0.3), ("sg2", 4.7), ("sg3", 6.95), ("sg4", 9.1), ("sg5", 10.65), ("sg6", 15.75), ("sg7", 16.65)], "story_single_status.wav")
wk_audio.cold_open("story_single_status.wav", 16.6, "audio_single_status.wav")
