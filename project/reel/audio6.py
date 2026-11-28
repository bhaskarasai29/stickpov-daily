import numpy as np, wave, os

SR = 44100
DUR = 22.0
N = int(SR * DUR)
np.random.seed(6)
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

amb = lowpass(np.random.randn(N), 300); sfx += amb * 0.15

# --- 0.3 doorbell ding-dong, door, footsteps ---
add(sfx, tone(note(76), 0.5, "pluck", 0.002, 0.25), 0.3, 0.35)
add(sfx, tone(note(72), 0.9, "pluck", 0.002, 0.4), 0.62, 0.35)
t = tt(0.35); creak = np.sin(2 * np.pi * np.cumsum(180 + 120 * np.sin(2 * np.pi * 9 * t)) / SR) * env(0.35, 0.02, 0.2)
add(sfx, creak, 0.55, 0.08)
for i in range(6): add(sfx, tone(85, 0.12, r=0.03), 0.95 + i * 0.18, 0.32)
add(sfx, tone(70, 0.3, r=0.08) + lowpass(noise(0.3, 0.06), 30), 1.95, 0.5)          # plops onto the sofa
add(sfx, tone(note(84), 0.15, "pluck", 0.002, 0.06), 1.75, 0.15)                     # dev puts his plate down

# --- groove A (light) ---
groove(0.9, 6.85, gain=0.8, mel=True)
for i in range(5): add(sfx, tone(95, 0.1, r=0.025), 4.6 + i * 0.14, 0.3)              # amma hurries in

# --- 6.85-9.0 serving: pop + clink per plate, fuller groove ---
for t0 in (6.85, 7.25, 7.65, 8.05, 8.45):
    t = tt(0.12); pop = np.sin(2 * np.pi * np.cumsum(400 + 900 * t / 0.12) / SR) * env(0.12, 0.002, 0.05)
    add(sfx, pop, t0, 0.3)
    add(sfx, tone(note(96), 0.3, "sine", 0.001, 0.08) + 0.6 * tone(note(103), 0.3, "sine", 0.001, 0.06), t0 + 0.05, 0.12)
groove(6.85, 11.2, gain=1.0, mel=True, bass=True)

# --- 11.2-13.6 fast-forward: whoosh, fast ticks, chomping, double-time groove ---
w = np.random.randn(int(SR * 0.6)); w -= lowpass(w, 6)
add(sfx, w * np.linspace(0, 1, len(w)) ** 2 * np.linspace(1, 0.3, len(w)), 10.75, 0.25)
for i in range(int(2.4 / 0.08)):
    add(sfx, tone(2400 if i % 2 else 1800, 0.03, "sine", 0.001, 0.008), 11.2 + i * 0.08, 0.08)
for i in range(int(2.3 / 0.2)):
    add(sfx, lowpass(noise(0.09, 0.03), 12) * 2.5, 11.25 + i * 0.2, 0.35)              # chomp
for t0 in (11.55, 11.95, 12.15, 12.35, 12.7):
    add(sfx, tone(note(98), 0.2, "sine", 0.001, 0.05), t0, 0.08)                       # empty plate clink
groove(11.2, 13.05, beat=0.125, gain=0.85, mel=True, bass=True)

# --- 13.05 samosa gone: scrape + sad wah ---
add(sfx, tone(90, 0.2, r=0.05) + noise(0.2, 0.03) * 0.6, 13.05, 0.6)
t = tt(0.7); f = note(62) * 2 ** (-np.linspace(0, 4, len(t)) / 12)
wah = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * env(0.7, 0.03)
wah[-int(0.15 * SR):] *= np.linspace(1, 0, int(0.15 * SR))
add(sfx, wah, 13.1, 0.14)
for b in range(6): add(music, tone(note(50 - (b % 2)), 0.3, "sine", 0.01, 0.2), 13.75 + b * 0.3, 0.18)

# --- 15.5-17.4 light groove back ---
groove(15.5, 17.4, gain=0.7, mel=False)

# --- 17.4 biryani ta-da ---
for i, n in enumerate([62, 66, 69, 74, 78]): add(sfx, tone(note(n), 0.9, "sitar", 0.003, 0.35), 17.4 + i * 0.05, 0.12)
add(sfx, tone(55, 0.4, r=0.12), 17.4, 0.6)
for i in range(5): add(sfx, tone(note(96 + (i % 3) * 3), 0.2, "sine", 0.002, 0.06), 17.55 + i * 0.08, 0.08)
groove(17.45, 18.6, gain=0.9, mel=True, bass=True)

# --- 18.6 end card ---
r = np.random.randn(int(SR * 0.6)); r -= lowpass(r, 6)
add(sfx, r * np.linspace(0, 1, len(r)) ** 2, 18.0, 0.25)
add(sfx, tone(50, 1.2, "sine", 0.002, 0.4), 18.6, 0.9); add(sfx, noise(0.3, 0.06), 18.6, 0.3)
groove(18.7, 21.6, gain=0.75, mel=True, bass=True)

# --- voices ---
def loadwav(p):
    with wave.open(p) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    return a / np.max(np.abs(a))
VOICE = [("g1", 2.15), ("g2", 5.05), ("g3", 9.15), ("g4", 13.8), ("g5", 15.6), ("g6", 17.0), ("g7", 18.95)]
found = 0
for name, t0 in VOICE:
    p = f"../tts/{name}.wav"
    if os.path.exists(p): add(voice, loadwav(p), t0); found += 1

bg = sfx + music
bg /= np.max(np.abs(bg))
duck = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(4410) / 4410, "same")
bg *= 1 - 0.55 * np.clip(duck * 3, 0, 1)
out = bg * 0.55 + voice * 0.75
fe = int(0.5 * SR); out[-fe:] *= np.linspace(1, 0, fe)
out /= np.max(np.abs(out)) * 1.12
pcm = (out * 32767).astype(np.int16)
with wave.open("audio6.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
print(f"ok, voice lines used: {found}/{len(VOICE)}")
