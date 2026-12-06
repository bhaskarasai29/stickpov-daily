import os; os.environ["SYNTH_DUR"] = "29.4"
import numpy as np
np.random.seed(73)
from synth import *
from wk_sfx import *
import wk_audio

sizzle = lowpass(np.random.randn(N), 3) * 0.05                       # dosa sizzle, always on
sfx += sizzle
ring(0.3, 0.8)
pop_groove(0.0, 6.6, gain=0.7, bpm_beat=0.42)
boing(1.05, 0.12)
dun_dun(3.9, 0.18)
# OTP greed: sneaky villain groove
groove(6.6, 8.7, beat=0.18, gain=0.8, bass=True); cash(7.1)
ding(8.9, 0.15)
# hold: elevator music (soft sine melody)
mel = [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84]
for i, n in enumerate(mel): add(music, tone(note(n), 0.33, "sine", 0.02, 0.25), 11.8 + i * 0.18, 0.09)
tick_fast(11.8, 14.0, 0.05)
boing(12.3, 0.1); boing(13.2, 0.1)
# madam?!
scratch(13.95, 0.3)
# digits: suspense ticks + pop per digit
pop_groove(15.1, 18.9, gain=0.6, bpm_beat=0.38)
for t0 in (16.2, 16.85, 17.55, 18.25): pop(t0, 0.45)
# 1930 realization: boom + siren
boom(19.0); scratch(18.95, 0.4)
t = tt(7.0); f = 700 + 250 * np.sign(np.sin(2 * np.pi * 1.6 * t))
add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.2), 19.4, 0.09)
slide_down(21.0, 0.35, 0.18); thud(21.35, 0.5)
# reported + happy ending
sparkle_sfx(21.1, 0.14); ding(22.9)
groove(22.1, 26.3, beat=0.16, gain=0.85, bass=True)
whoosh(25.9); boom(26.4)
pop_groove(26.5, 29.3, gain=0.8)

mixdown([("ot1", 0.9), ("ot2", 5.2), ("ot3", 6.6), ("ot4", 8.7), ("ot5", 14.0), ("ot6", 15.1), ("ot7", 19.0), ("ot8", 22.1)],
        "story_otp_amma.wav")
wk_audio.cold_open("story_otp_amma.wav", 19.5, "audio_otp_amma.wav")
