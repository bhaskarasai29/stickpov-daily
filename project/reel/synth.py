"""Shared synth helpers (from audio6). Set SYNTH_DUR env before import."""
import numpy as np, wave, os

SR = 44100
DUR = float(__import__('os').environ.get('SYNTH_DUR', '22.0'))
N = int(SR * DUR)
sfx = np.zeros(N); music = np.zeros(N); voice = np.zeros(N)

def add(dst, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N: dst[i:j] += sig[: j - i] * gain
def tt(d): return np.arange(int(SR * d)) / SR
def env(d, a=0.005, r=None):
    t = tt(d); e = np.ones_like(t)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if r: e *= np.exp(-t / r)
    return e
def note(n): return 440 * 2 ** ((n - 69) / 12)
def tone(f, d, kind="sine", a=0.005, r=None):
    t = tt(d)
    if kind == "sine": s = np.sin(2 * np.pi * f * t)
    elif kind == "square": s = np.tanh(4 * np.sin(2 * np.pi * f * t)) * 0.6
    elif kind == "sitar":   # bright pluck with a little upward bend into the note
        fb = f * (1 - 0.03 * np.exp(-t / 0.03))
        ph = 2 * np.pi * np.cumsum(fb) / SR
        s = np.sin(ph) + 0.6 * np.sin(2 * ph + 0.3) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph)
    else: s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return s * env(d, a, r)
def noise(d, r): return np.random.randn(int(SR * d)) * env(d, 0.001, r)
def lowpass(x, k): return np.convolve(x, np.ones(k) / k, "same")

# tabla-ish strokes
def dha(t0, g=1.0, dst=None):   # low bayan (pitch drops) + dayan ring
    dst = music if dst is None else dst
    t = tt(0.4); f = 70 + 60 * np.exp(-t / 0.05)
    add(dst, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.4, 0.002, 0.16), t0, 0.5 * g)
    add(dst, tone(330, 0.25, "sine", 0.001, 0.07) + noise(0.25, 0.01) * 0.3, t0, 0.18 * g)
def na(t0, g=1.0, dst=None):
    dst = music if dst is None else dst
    add(dst, tone(440, 0.2, "sine", 0.001, 0.05) + 0.5 * tone(880, 0.2, "sine", 0.001, 0.03), t0, 0.16 * g)
    add(dst, noise(0.05, 0.008), t0, 0.08 * g)
def tin(t0, g=1.0, dst=None):
    dst = music if dst is None else dst
    add(dst, noise(0.04, 0.006), t0, 0.07 * g)

SCALE = [62, 64, 66, 69, 71, 74, 76, 78, 81]          # D major pentatonic
MEL = [4, 5, 4, 3, 2, 3, 4, None, 5, 6, 5, 4, 3, 2, 3, None]
def groove(t0, t1, beat=0.25, gain=1.0, mel=True, bass=False):
    k = 0; t = t0
    while t < t1 - 0.05:
        pos = k % 8
        if pos in (0, 3, 6): dha(t, gain)
        elif pos in (2, 5, 7): na(t, gain)
        else: tin(t, gain)
        if mel and k % 2 == 0:
            m = MEL[(k // 2) % len(MEL)]
            if m is not None: add(music, tone(note(SCALE[m]), beat * 2.2, "sitar", 0.003, 0.18), t, 0.07 * gain)
        if bass and pos in (0, 4): add(music, tone(note(38 + (2 if (k // 8) % 2 else 0)), beat * 1.8, "sine", 0.01, 0.2), t, 0.22 * gain)
        k += 1; t += beat


def buzz(t0, g=0.25):        # phone vibration: two short buzzes
    for k in range(2):
        add(sfx, tone(150, 0.12, "square", 0.005, 0.08) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * tt(0.12))), t0 + k * 0.18, g)

def whoosh(t0, d=0.6, g=0.25):
    w = np.random.randn(int(SR * d)); w -= lowpass(w, 6)
    add(sfx, w * np.linspace(0, 1, len(w)) ** 2, t0, g)

def boom(t0):
    add(sfx, tone(50, 1.2, "sine", 0.002, 0.4), t0, 0.9); add(sfx, noise(0.3, 0.06), t0, 0.3)

def steps(t0, n, gap, g=0.3, f=85):
    for i in range(n): add(sfx, tone(f, 0.12, r=0.03), t0 + i * gap, g)

def pop_groove(t0, t1, gain=1.0, bpm_beat=0.5, chords=((60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74))):
    b = 0; t = t0
    while t < t1 - 0.05:
        ch = chords[(b // 4) % len(chords)]
        if b % 2 == 0:
            for n in ch: add(music, tone(note(n), bpm_beat * 1.8, "pluck", 0.01, 0.3), t, 0.06 * gain)
        add(music, tone(note(ch[0] - 24), bpm_beat * 0.9, "sine", 0.01, 0.25), t, 0.2 * gain)
        add(music, noise(0.04, 0.008), t + bpm_beat / 2, 0.07 * gain)
        if b % 2 == 1: add(music, noise(0.12, 0.03), t, 0.1 * gain)
        else: add(music, tone(55, 0.25, r=0.06), t, 0.28 * gain)
        b += 1; t += bpm_beat

def mixdown(voices, out_name, tts_dir="../tts"):
    import wave, os
    def loadwav(p):
        with wave.open(p) as f:
            a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
        return a / np.max(np.abs(a))
    found = 0
    for name, t0 in voices:
        p = f"{tts_dir}/{name}.wav"
        if os.path.exists(p): add(voice, loadwav(p), t0); found += 1
    bg = sfx + music
    bg /= np.max(np.abs(bg))
    duck = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(4410) / 4410, "same")
    bg *= 1 - 0.55 * np.clip(duck * 3, 0, 1)
    out = bg * 0.55 + voice * 0.75
    fe = int(0.5 * SR); out[-fe:] *= np.linspace(1, 0, fe)
    out /= np.max(np.abs(out)) * 1.12
    pcm = (out * 32767).astype(np.int16)
    with wave.open(out_name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
    print(f"ok, voice lines used: {found}/{len(voices)}")
