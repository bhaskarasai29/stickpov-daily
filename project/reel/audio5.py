import numpy as np, wave, os

SR = 44100
WARP = [(0, 0), (5.2, 5.2), (7.45, 8.0), (9.75, 10.3), (9.9, 12.9), (10.1, 13.1), (11.3, 14.7),
        (16.9, 20.3), (17.65, 21.95), (17.75, 22.05), (19.5, 24.15), (19.6, 24.25), (25.5, 30.5)]   # same as render5
def M(to):
    for (o0, n0), (o1, n1) in zip(WARP, WARP[1:]):
        if to <= o1: return n0 + (to - o0) * (n1 - n0) / (o1 - o0)
    return WARP[-1][1] + to - WARP[-1][0]
DUR = WARP[-1][1]
N = int(SR * DUR)
np.random.seed(5)
sfx = np.zeros(N); music = np.zeros(N); voice = np.zeros(N)

def add(dst, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N: dst[i:j] += sig[: j - i] * gain

def adds(dst, sig, t0, gain=1.0): add(dst, sig, M(t0), gain)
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
    else: s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return s * env(d, a, r)
def noise(d, r): return np.random.randn(int(SR * d)) * env(d, 0.001, r)
amb = np.convolve(np.random.randn(N), np.ones(300) / 300, mode="same")
sfx += amb * 0.2

def key(t0, g=0.22): adds(sfx, noise(0.025, 0.005), t0, g)
for i in range(6): key(0.05 + i * 0.1)
for i in range(30): key(12.1 + i * 0.1 + 0.03 * np.sin(i * 5))

# --- 0.0-4.2: worried minor groove (bill shock) ---
sec1 = np.zeros(N)
chords = [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 56, 59)]
for b in range(8):
    t0 = b * 0.5
    ch = chords[(b // 2) % 4]
    for n in ch: add(sec1, tone(note(n), 0.5, "pluck", 0.01, 0.25), t0, 0.07)
    add(sec1, tone(note(ch[0] - 24), 0.45, "sine", 0.01, 0.3), t0, 0.22)
    add(sec1, noise(0.04, 0.01), t0 + 0.25, 0.06)
# cash register "cha-ching" then sad trombone-ish slide when $847 lands
adds(sfx, tone(note(88), 0.3, "pluck", 0.002, 0.08), 1.0, 0.3); adds(sfx, tone(note(93), 0.5, "pluck", 0.002, 0.15), 1.09, 0.3)
adds(sfx, tone(90, 0.2, r=0.05) + noise(0.2, 0.03) * 0.6, 1.0, 0.7)
t = tt(1.4); f = note(62) * 2 ** (-np.linspace(0, 5, len(t)) / 12)
wah = np.sin(2 * np.pi * np.cumsum(f) / SR); wah = (wah + 0.5 * np.sin(2 * 2 * np.pi * np.cumsum(f) / SR)) * env(1.4, 0.05)
wah[-int(0.2 * SR):] *= np.linspace(1, 0, int(0.2 * SR))
adds(sfx, wah, 2.2, 0.16)
adds(sfx, tone(note(76), 0.4, "sine", 0.002, 0.12), 0.4, 0.25)
adds(sfx, tone(note(81), 0.4, "sine", 0.002, 0.12), 0.52, 0.25)
s1 = int(4.2 * SR); fd = int(0.25 * SR); sec1[s1 - fd:s1] *= np.linspace(1, 0, fd); sec1[s1:] = 0
music += sec1

# --- 4.2-8.0: manager tension (low pulse) ---
for i in range(5): adds(sfx, tone(85, 0.12, r=0.03), 4.25 + i * 0.2, 0.35)   # footsteps
for b in range(int((M(8.0) - 5.1) / 0.24)):
    t0 = 5.1 + b * 0.24
    add(music, tone(note(40), 0.22, "square", 0.005, 0.08), t0, 0.3)
    add(music, tone(note([52, 52, 55, 51][(b // 3) % 4]), 0.24, "pluck", 0.005, 0.1), t0, 0.1)
    if b % 2 == 0: add(music, noise(0.05, 0.01), t0, 0.14)
adds(sfx, noise(0.35, 0.08), 5.2, 0.12)   # steam hiss

# --- 8.0-15.9: happy major groove (good news + terminal) ---
riser = np.random.randn(int(SR * 0.6)); riser -= np.convolve(riser, np.ones(6) / 6, "same")
adds(sfx, riser * np.linspace(0, 1, len(riser)) ** 2, 7.45, 0.3)
adds(sfx, tone(50, 1.0, "sine", 0.002, 0.35), 8.05, 0.8)
for i, n in enumerate([72, 76, 79, 84]): adds(sfx, tone(note(n), 0.6, "pluck", 0.005, 0.2), 8.1 + i * 0.07, 0.2)
for i in range(3): adds(sfx, tone(note(84 + i * 4), 0.15, "sine", 0.002, 0.05), 8.7 + i * 0.35, 0.18)  # chip pops
sec2 = np.zeros(N)
chords = [(60, 64, 67, 71), (57, 60, 64, 67), (62, 65, 69, 72), (55, 59, 62, 65)]
S2_0, S2_1 = M(8.0), M(16.0)
for b in range(int(round((S2_1 - S2_0) / 1.35))):
    t0 = S2_0 + b * 1.35
    for n in chords[b % 4]: add(sec2, tone(note(n), 1.4, "pluck", 0.02, 0.6), t0, 0.08)
    add(sec2, tone(note(chords[b % 4][0] - 24), 1.3, "sine", 0.02, 0.5), t0, 0.22)
    for h in range(4): add(sec2, noise(0.05, 0.01), t0 + h * 0.3375, 0.07)
    add(sec2, tone(55, 0.25, r=0.06), t0, 0.3)
e = int(S2_1 * SR); fd = int(0.3 * SR); sec2[e - fd:e] *= np.linspace(1, 0, fd); sec2[e:] = 0
music += sec2
for i in range(5): adds(sfx, tone(85, 0.12, r=0.03), 11.55 + i * 0.2, 0.3)   # manager leaves
for i, n in enumerate([72, 76, 79, 84]): adds(sfx, tone(note(n), 0.7, "pluck", 0.005, 0.25), 14.7 + i * 0.07, 0.22)  # make_bucket ding

# --- 15.9-19.6: party (S3 pops, DynamoDB returns) ---
t = tt(0.45); f = 300 + 700 * (t / 0.45)
adds(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.45, 0.01, 0.3), 15.75, 0.2)
adds(sfx, tone(110, 0.25, r=0.06), 16.2, 1.0); adds(sfx, noise(0.12, 0.02), 16.2, 0.5)
t = tt(0.5); boing = np.sin(2 * np.pi * np.cumsum(300 + 200 * np.sin(2 * np.pi * 12 * t) * np.exp(-t * 5)) / SR) * env(0.5, 0.005, 0.25)
adds(sfx, boing, 16.22, 0.3)
for i in range(6): adds(sfx, tone(85, 0.12, r=0.03), 15.95 + i * 0.17, 0.3)
for b in range(int((M(19.6) - M(16.3)) / 0.8)):
    t0 = M(16.3) + b * 0.8
    add(music, tone(note(36), 0.4, "square", 0.005, 0.12), t0, 0.28)
    for k in range(4): add(music, noise(0.04, 0.008), t0 + k * 0.2, 0.12 if k % 2 else 0.2)
    for k, n in enumerate([72, 76, 79, 76]): add(music, tone(note(n), 0.18, "pluck", 0.005, 0.06), t0 + k * 0.2, 0.14)
for i in range(5): adds(sfx, tone(note(96 + (i % 3) * 3), 0.2, "sine", 0.002, 0.06), 17.75 + i * 0.08, 0.08)

# --- 19.6-22.5: warning ---
for i in range(3):
    adds(sfx, tone(880, 0.18, "square", 0.002, 0.08), 19.6 + i * 0.3, 0.12)
    adds(sfx, tone(660, 0.12, "square", 0.002, 0.05), 19.75 + i * 0.3, 0.1)
adds(sfx, tone(90, 0.2, r=0.05) + noise(0.2, 0.03) * 0.6, 19.6, 0.7)
for b in range(6):
    t0 = M(20.4) + b * 0.35
    add(music, tone(note(45 - (b % 2)), 0.3, "sine", 0.01, 0.2), t0, 0.25)

# --- 22.5-end: end card ---
riser = np.random.randn(int(SR * 0.6)); riser -= np.convolve(riser, np.ones(6) / 6, "same")
adds(sfx, riser * np.linspace(0, 1, len(riser)) ** 2, 21.9, 0.3)
adds(sfx, tone(50, 1.2, "sine", 0.002, 0.4), 22.5, 0.9); adds(sfx, noise(0.3, 0.06), 22.5, 0.36)
for b in range(4):
    t0 = M(22.6) + b * 0.7
    ch = chords[b % 4]
    for n in ch: add(music, tone(note(n), 0.7, "pluck", 0.01, 0.3), t0, 0.07)
    add(music, tone(note(ch[0] - 24), 0.6, "sine", 0.01, 0.3), t0, 0.2)
    for k in range(4): add(music, noise(0.04, 0.008), t0 + k * 0.175, 0.06 if k % 2 else 0.1)

# --- voices (optional: only used when the Piper WAVs exist) ---
def loadwav(p):
    with wave.open(p) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    return a / np.max(np.abs(a))
VOICE = [("a1", 1.45), ("a2", 5.45), ("a3", 8.7), ("a4", 12.95), ("a5", 19.9), ("a6", 22.1), ("a7", 24.8), ("a8", 27.35)]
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
with wave.open("audio5.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
print(f"ok, voice lines used: {found}/{len(VOICE)}")
