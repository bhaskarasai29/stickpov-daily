import os; os.environ["SYNTH_DUR"] = "23.0"
import numpy as np
np.random.seed(77)
from synth import *
from wk_sfx import *
import wk_audio

# cosy home groove (tabla + sitar), light
groove(0.0, 4.3, beat=0.25, gain=0.6)
add(sfx, tone(note(76), 0.2, "sine", 0.002, 0.06), 0.1, 0.08)     # chai cup clink
sparkle_sfx(2.7, 0.14)
# diagram: marker squeaks + a pop per box/arrow
pop_groove(4.3, 7.9, gain=0.75, bpm_beat=0.34)
for t0 in (4.4, 5.2, 6.0): pop(t0, 0.3)
for t0 in (4.9, 5.7, 6.7, 7.1):
    t = tt(0.25); add(sfx, np.sin(2 * np.pi * np.cumsum(2000 + 600 * np.sin(2 * np.pi * 9 * t)) / SR) * env(0.25, 0.01, 0.1), t0, 0.04)
# why not the kitchen? -> nervous -> lock
boing(8.0, 0.12)
groove(9.6, 12.5, beat=0.2, gain=0.6, mel=False)
pop(10.1, 0.3); add(sfx, tone(220, 0.1, r=0.03) + tone(330, 0.1, r=0.03), 10.15, 0.25)   # lock click
# closed? -> 503 buzzer
ding(12.6, 0.12)
t = tt(0.5); add(sfx, np.sign(np.sin(2 * np.pi * 110 * t)) * env(0.5, 0.005, 0.3), 14.2, 0.12)   # error buzzer
pop_groove(13.9, 16.1, gain=0.7, bpm_beat=0.36)
# twist: waiter with a laptop
scratch(16.85, 0.45); boom(16.9); crowd_laugh(17.0, 1.4, 0.35)
wah(17.9, 0.1)
# hug: warm sweet ending
pad(19.1, 20.0, (64, 67, 71), 0.05); sparkle_sfx(19.2, 0.12)
whoosh(19.5); boom(20.0)
pop_groove(20.1, 22.9, gain=0.8)

mixdown([("ap1", 0.2), ("ap2", 2.1), ("ap3", 4.3), ("ap4", 7.9), ("ap5", 9.6), ("ap6", 12.5), ("ap7", 13.9), ("ap8", 16.1), ("ap9", 17.9)],
        "story_api_amma.wav")
wk_audio.cold_open("story_api_amma.wav", 16.9, "audio_api_amma.wav")
