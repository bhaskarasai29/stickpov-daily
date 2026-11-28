import numpy as np, wave
np.random.seed(44)

SR = 44100
DUR = 26.0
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
    elif kind == "saw": s = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 12)) * 0.5
    else: s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
    return s * env(d, a, r)
def noise(d, r): return np.random.randn(int(SR * d)) * env(d, 0.001, r)



amb = np.convolve(np.random.randn(N), np.ones(300) / 300, mode="same")
sfx += amb * 0.2

def key(t0, g=0.22): add(sfx, noise(0.025, 0.005), t0, g)
for i in range(20): key(0.1 + i * 0.1 + 0.03 * np.sin(i * 7))
for i in range(24): key(12.0 + i * 0.1 + 0.03 * np.sin(i * 5))

chords = [(60, 64, 67, 71), (57, 60, 64, 67), (62, 65, 69, 72), (55, 59, 62, 65)]
for b in range(12):
    t0 = b * 1.35
    if t0 > 16.0: break
    for n in chords[b % 4]:
        add(music, tone(note(n), 1.4, "pluck", 0.02, 0.6), t0, 0.08)
    add(music, tone(note(chords[b % 4][0] - 24), 1.3, "sine", 0.02, 0.5), t0, 0.22)
    for h in range(4):
        add(music, noise(0.05, 0.01), t0 + h * 0.3375, 0.07)
    add(music, tone(55, 0.25, r=0.06), t0, 0.3)
e = int(16.4 * SR); f = int(0.3 * SR); music[e - f:e] *= np.linspace(1, 0, f); music[e:] = 0

for i, n in enumerate([76, 83]):
    add(sfx, tone(note(n), 0.5, "sine", 0.002, 0.15), 5.0 + i * 0.12, 0.3)
add(sfx, tone(90, 0.2, r=0.05) + noise(0.2, 0.03) * 0.6, 5.72, 0.8)

d = 0.4; w = np.convolve(np.random.randn(int(SR * d)), np.ones(20) / 20, "same") * np.linspace(0.1, 1, int(SR * d)) ** 2
add(sfx, w, 8.7, 0.9)
add(sfx, tone(110, 0.25, r=0.06), 9.1, 1.0); add(sfx, noise(0.12, 0.02), 9.1, 0.5)
t = tt(0.5); boing = np.sin(2 * np.pi * np.cumsum(300 + 200 * np.sin(2 * np.pi * 12 * t) * np.exp(-t * 5)) / SR) * env(0.5, 0.005, 0.25)
add(sfx, boing, 9.12, 0.3)

d = 0.35; sc = np.random.randn(int(SR * d)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * tt(d))))
add(sfx, sc * env(d, 0.01, 0.2), 12.9, 0.3)
for i, n in enumerate([72, 76, 79, 84]):
    add(sfx, tone(note(n), 0.7, "pluck", 0.005, 0.25), 14.4 + i * 0.07, 0.22)
for i in range(6):
    add(sfx, tone(note(96 + (i % 3) * 3), 0.2, "sine", 0.002, 0.06), 14.5 + i * 0.08, 0.06)

def clank(t0, g):
    s = sum(np.sin(2 * np.pi * f0 * tt(0.4)) for f0 in (1900, 2650, 3400)) * env(0.4, 0.001, 0.07)
    add(sfx, s, t0, g)
clank(16.6, 0.15); clank(17.05, 0.25)

sad = [(69, 0.8), (67, 0.8), (65, 0.8), (64, 1.6), (62, 0.8), (64, 1.2)]
t0 = 16.5
for n, d in sad:
    tt_ = tt(d); ph = 2 * np.pi * np.cumsum(note(n) * (1 + 0.006 * np.sin(2 * np.pi * 5 * tt_))) / SR
    s = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * env(d, 0.08)
    s[-int(0.1 * SR):] *= np.linspace(1, 0, int(0.1 * SR))
    add(music, s, t0, 0.14)
    add(music, tone(note(n - 24), d, "sine", 0.05, 0.8), t0, 0.15)
    t0 += d
for i in range(7):
    add(sfx, tone(85, 0.12, r=0.03), 18.9 + i * 0.32, 0.35)

d = 0.9; t = tt(d)
riser = np.random.randn(len(t)); riser = riser - np.convolve(riser, np.ones(6) / 6, "same")
add(sfx, riser * np.linspace(0, 1, len(t)) ** 2, 21.0, 0.35)
add(sfx, tone(50, 1.2, "sine", 0.002, 0.4), 21.9, 0.9); add(sfx, noise(0.3, 0.06), 21.9, 0.36)
add(sfx, tone(note(88), 0.4, "pluck", 0.002, 0.12), 22.4, 0.25)
for b in range(4):
    t0 = 22.3 + b * 0.8
    add(music, tone(note(36), 0.4, "square", 0.005, 0.12), t0, 0.12)
    for k in range(4):
        add(music, noise(0.04, 0.008), t0 + k * 0.2, 0.06 if k % 2 else 0.11)
    for k, n in enumerate([72, 76, 79, 76]):
        add(music, tone(note(n), 0.18, "pluck", 0.005, 0.06), t0 + k * 0.2, 0.05)


# ---------------- v2 punch-up SFX ----------------
# 6.0 / 6.5 thunder crack + rumble, dun-dun-DUNNN
for t0 in (6.0, 6.5):
    add(sfx, noise(0.12, 0.02), t0, 0.5)
    add(sfx, np.convolve(np.random.randn(int(SR * 1.0)), np.ones(400) / 400, "same") * env(1.0, 0.01, 0.4) * 8, t0 + 0.05, 0.35)
for i, n in enumerate([43, 42, 38]):
    add(sfx, tone(note(n), 0.35 if i < 2 else 1.1, "square", 0.005, 0.25 if i < 2 else 0.5), 6.0 + i * 0.32, 0.22)
# scream emoji pops
for t0 in (6.05, 6.35, 6.65):
    t = tt(0.12); add(sfx, np.sin(2 * np.pi * np.cumsum(900 - 500 * t / 0.12) / SR) * env(0.12, 0.002, 0.05), t0, 0.22)
# 14.5 ONE LINE. DONE: party horn + confetti pops + win chord
t = tt(0.45); horn = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(520 + 260 * t / 0.45) / SR)) * env(0.45, 0.01, 0.3)
add(sfx, horn, 14.45, 0.12)
for i in range(6): add(sfx, noise(0.03, 0.006), 14.5 + i * 0.07, 0.25)
for i, n in enumerate([72, 76, 79, 84]): add(sfx, tone(note(n), 0.7, "pluck", 0.005, 0.25), 14.55 + i * 0.06, 0.18)

def loadwav(p):
    with wave.open(p) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    return a / np.max(np.abs(a))
for name, t0 in [("t1", 0.35), ("t2", 2.35), ("t3", 5.85), ("t4", 9.4), ("t5", 12.0), ("t6", 16.7), ("t7", 19.1), ("t8", 21.85)]:
    add(voice, loadwav(f"../tts/{name}.wav"), t0)

bg = sfx + music
bg /= np.max(np.abs(bg))
duck = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(4410) / 4410, "same")
bg *= 1 - 0.55 * np.clip(duck * 3, 0, 1)
out = bg * 0.55 + voice * 0.75
fe = int(0.5 * SR); out[-fe:] *= np.linspace(1, 0, fe)
out /= np.max(np.abs(out)) * 1.12
pcm = (out * 32767).astype(np.int16)
with wave.open("audio4b.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
print("ok")
