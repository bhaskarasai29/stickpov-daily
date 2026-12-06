import os; os.environ["SYNTH_DUR"] = "25.6"
import numpy as np
np.random.seed(71)
from synth import *
from wk_sfx import *
import wk_audio

sfx += lowpass(np.random.randn(N), 300) * 0.12                     # office room tone
# 0-2.3 project done: party
pop_groove(0.0, 2.3, gain=1.0, bpm_beat=0.36)
sparkle_sfx(0.15); pop(0.2)
# ring 1 + answer
ring(2.3, 0.6); pop(2.9, 0.2)
pop_groove(3.0, 6.4, gain=0.7, bpm_beat=0.45)
ding(5.1)
# 6.4-11.2 the list: tension groove, a pop per item
groove(6.4, 11.2, beat=0.2, gain=0.8, bass=True)
whoosh(6.1, 0.4, 0.2)
for t0 in (6.7, 7.9, 8.6, 9.6): pop(t0, 0.4)
pop(10.6, 0.5); dun_dun(10.6, 0.22)
# 11.25 BOOM
scratch(11.15, 0.5); boom(11.25)
for i in range(6): add(sfx, noise(0.3, 0.1) * 0.5, 11.3 + i * 0.18, 0.15)       # steam hiss
# 12.7-15.4 all night: fast groove + ticking clock + frantic typing
whoosh(12.4, 0.4, 0.25)
groove(12.7, 15.4, beat=0.13, gain=0.9, bass=True)
tick_fast(12.7, 15.4); typing(12.8, 15.3, 0.05, 0.16)
# 15.5 done, crying
sob(15.35, 0.22); pad(15.4, 17.6, (57, 60, 64), 0.05); violin(15.5, 2.0, 69, 0.05)
ding(15.6, 0.12)
# 17.6 ring again
ring(17.6, 0.5); pop(18.1, 0.2)
pad(18.2, 20.4, (60, 64, 67), 0.04)
# 20.4 panic + faint
dun_dun(20.3, 0.3); scratch(20.4, 0.35)
slide_down(21.2, 0.45, 0.2); thud(21.55); boing(21.75, 0.25)
for i in range(3): sparkle_sfx(21.9 + i * 0.25, 0.06)
# end card
whoosh(22.1); boom(22.6)
pop_groove(22.7, 25.5, gain=0.8)

mixdown([("cl1", 0.1), ("cl2", 3.0), ("cl3", 5.05), ("cl4", 6.5), ("cl5", 9.1), ("cl6", 11.3), ("cl7", 15.5),
         ("cl8", 18.2), ("cl9", 20.45)], "story_client_change.wav")
wk_audio.cold_open("story_client_change.wav", 11.2, "audio_client_change.wav")
