import os; os.environ["SYNTH_DUR"] = "22.3"
import numpy as np
np.random.seed(72)
from synth import *
from wk_sfx import *
import wk_audio

# 0-2.3 sneaky tiptoe: pizzicato steps
for i in range(9):
    add(music, tone(note([55, 58, 62, 58][i % 4]), 0.12, "pluck", 0.002, 0.05), 0.1 + i * 0.24, 0.16)
    add(sfx, tone(220, 0.05, r=0.01), 0.1 + i * 0.24, 0.08)
pop(2.45); slide_down(2.5, 0.25, 0.1, 900, 400)
# 3.0 innocent whistle
for i, n in enumerate([79, 84, 81, 86]): add(music, tone(note(n), 0.22, "sine", 0.02), 3.0 + i * 0.2, 0.08)
pop_groove(3.0, 4.5, gain=0.6, bpm_beat=0.4)
steps(3.4, 5, 0.2)
# 4.55 CRUNCH
add(sfx, lowpass(noise(0.25, 0.08), 3), 4.55, 0.6); boing(4.6, 0.2)
dun_dun(5.0, 0.18)
# 6.3 card + anger
whoosh(6.0, 0.35, 0.2); scratch(6.55, 0.35); boom(6.6)
for i in range(5): add(sfx, noise(0.3, 0.1) * 0.5, 6.8 + i * 0.2, 0.14)
groove(6.6, 9.2, beat=0.17, gain=0.8, bass=True)
# 9.3 sorry: sad violin
sob(9.15, 0.2); violin(9.3, 1.1, 64, 0.06); violin(10.2, 0.8, 62, 0.05)
# 10.4 amma enters (plot twist sting)
steps(10.4, 4, 0.2); sparkle_sfx(11.2, 0.12)
pop_groove(11.2, 12.4, gain=0.6, bpm_beat=0.4)
# 12.4 old card -> 12/100
whoosh(12.1, 0.35, 0.2); boom(12.9); scratch(12.85, 0.3)
crowd_laugh(13.1, 1.6, 0.35)
pop_groove(13.3, 15.0, gain=0.9, bpm_beat=0.32)
# 15.1 ice cream! happy run
ding(15.1); groove(15.6, 19.2, beat=0.16, gain=0.9, bass=True)
steps(16.3, 8, 0.15, 0.25, 100)
sparkle_sfx(17.7, 0.12)
# end
whoosh(18.8); boom(19.3)
pop_groove(19.4, 22.2, gain=0.8)

mixdown([("rc1", 0.2), ("rc2", 4.95), ("rc3", 6.6), ("rc4", 9.3), ("rc5", 11.2), ("rc6", 13.4), ("rc7", 15.1), ("rc8", 17.75)],
        "story_report_card.wav")
wk_audio.cold_open("story_report_card.wav", 12.7, "audio_report_card.wav")
