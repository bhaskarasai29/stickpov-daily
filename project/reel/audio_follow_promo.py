import os; os.environ["SYNTH_DUR"] = "24.0"
import numpy as np
np.random.seed(78)
from synth import *
from wk_sfx import *
import wk_audio

# laughing at reels: phone giggles + light groove
pop_groove(0.0, 3.1, gain=0.8, bpm_beat=0.36)
crowd_laugh(0.2, 2.6, 0.25)
pop(3.1, 0.35); ding(3.2, 0.1)
whoosh(4.4, 0.4, 0.2)                                  # swipes it away
wah(4.6, 0.08)
# Amma barges in
steps(5.0, 3, 0.12, 0.3, 110); boom(5.4); scratch(5.35, 0.3)
groove(5.4, 14.0, beat=0.17, gain=0.75, bass=True)
# manager rises from behind the sofa
slide_up(7.1, 0.35, 0.16); dun_dun(7.4, 0.14)
# Rahul runs in
steps(9.1, 5, 0.09, 0.25, 120); boing(9.6, 0.15)
crowd_laugh(10.6, 0.8, 0.2)
# Dad
steps(11.8, 4, 0.11, 0.3, 90); boom(12.25)
for i in range(4): add(sfx, noise(0.3, 0.1) * 0.5, 12.3 + i * 0.2, 0.12)
# ALL: FOLLOW!!
scratch(13.95, 0.4); boom(14.0); dun_dun(14.05, 0.2)
# tap -> confetti party
pop(15.0, 0.5); sparkle_sfx(15.0, 0.2); boom(15.05)
crowd_laugh(15.1, 1.8, 0.3)
pop_groove(15.1, 17.4, gain=1.0, bpm_beat=0.28)
for i in range(6): add(sfx, tone(note(84 + 2 * i), 0.12, "pluck", 0.002, 0.05), 15.2 + i * 0.12, 0.12)
# share with 5 friends -> faint
pop_groove(17.4, 19.8, gain=0.6, bpm_beat=0.4)
scratch(19.75, 0.4); dun_dun(19.85, 0.22)
slide_down(20.3, 0.4, 0.16); boing(20.7, 0.2)
whoosh(20.5); boom(21.0)
pop_groove(21.1, 23.9, gain=0.85)

mixdown([("fw1", 0.1), ("fw2", 3.3), ("fw3", 5.45), ("fw4", 7.45), ("fw5", 9.6), ("fw6", 12.25), ("fw7", 14.3), ("fw8", 17.4), ("fw9", 19.8)],
        "story_follow_promo.wav")
wk_audio.cold_open("story_follow_promo.wav", 14.0, "audio_follow_promo.wav")
