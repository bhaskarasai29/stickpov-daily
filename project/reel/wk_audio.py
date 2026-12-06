"""Cold-open audio for the weekly reels: final = story[co_src : co_src+CO] + tape-rewind sweep + story.
Usage at the end of an audio script:  wk_audio.cold_open("story.wav", co_src, "final.wav")"""
import wave, numpy as np
from wk import CO
SR = 44100

def _read(p):
    with wave.open(p) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
        if f.getnchannels() == 2: a = a.reshape(-1, 2).mean(axis=1)
    return a

def cold_open(story_wav, co_src, out_wav):
    st = _read(story_wav)
    n = int(CO * SR); i0 = int(co_src * SR)
    head = st[i0:i0 + n].copy()
    if len(head) < n: head = np.concatenate([head, np.zeros(n - len(head))])
    f = int(0.12 * SR); head[-f:] *= np.linspace(1, 0, f)
    out = np.concatenate([head, st])
    # tape rewind: fast descending warble + noise right at the cut
    d = 0.42; t = np.arange(int(SR * d)) / SR
    fr = 1800 * np.exp(-t * 6) + 200
    sweep = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 38 * t))
    sweep += np.random.randn(len(t)) * 0.3
    sweep *= np.linspace(1, 0, len(t)) ** 1.5 * 0.35
    j = int((CO - 0.12) * SR); out[j:j + len(sweep)] += sweep
    out /= max(1.0, np.max(np.abs(out)) / 0.97)
    pcm = (out * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
    print("ok", out_wav, f"{len(out) / SR:.2f}s")
