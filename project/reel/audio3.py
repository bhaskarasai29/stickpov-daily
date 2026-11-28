import numpy as np, wave

SR = 44100
DUR = 19.0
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

def thump(t0, g=0.5): add(sfx, tone(90, 0.15, r=0.04) + np.random.randn(int(SR * 0.15)) * 0.2 * env(0.15, 0.001, 0.03), t0, g)
for i in range(5): thump(0.1 + i * 0.29, 0.45)
for i in range(3): thump(1.85 + i * 0.16, 0.7)
d = 0.65; t = tt(d)
scr = np.sin(2 * np.pi * (2900 + 120 * np.sin(2 * np.pi * 9 * t)) * t) + 0.5 * np.sin(2 * np.pi * 4350 * t)
add(sfx, scr * env(d, 0.08) * np.linspace(1, 0.2, len(t)), 2.4, 0.18)

# applause + cheer
d = 2.2; ap = np.random.randn(int(SR * d))
claps = np.zeros(int(SR * d))
for _ in range(260):
    i = np.random.randint(0, len(claps) - 2000); claps[i:i + 800] += np.random.randn(800) * np.exp(-np.arange(800) / 120)
ap = claps * np.concatenate([np.linspace(0, 1, int(SR * 0.15)), np.ones(int(SR * 1.2)), np.linspace(1, 0, int(SR * d) - int(SR * 0.15) - int(SR * 1.2))])
add(sfx, ap, 3.3, 0.35)
t = tt(0.5); horn = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(500 + 300 * t / 0.5) / SR)) * env(0.5, 0.01)
add(sfx, horn, 3.3, 0.15)

# upbeat show loop 3.3 -> 16.2
bpm_step = 0.2
prog = [48, 53, 55, 48]
for bar in range(16):
    t0 = 3.3 + bar * 0.8
    if t0 > 15.9: break
    root = prog[bar % 4]
    add(music, tone(note(root - 12), 0.35, "square", 0.005, 0.12), t0, 0.12)
    add(music, tone(note(root - 5), 0.35, "square", 0.005, 0.12), t0 + 0.4, 0.1)
    for k in range(4):
        add(music, noise(0.04, 0.008), t0 + k * 0.2, 0.07 if k % 2 else 0.12)
    for k, n in enumerate([root + 24, root + 28, root + 31, root + 28]):
        add(music, tone(note(n), 0.18, "pluck", 0.005, 0.06), t0 + k * 0.2, 0.06)
e = int(16.2 * SR); music[e:] = 0

def pop(t0): add(sfx, tone(900, 0.08, r=0.02) * np.linspace(1.4, 0.6, int(SR * 0.08)), t0, 0.3)
for t0 in (5.9, 7.65, 10.3, 12.5): pop(t0)

d = 0.5; w = np.convolve(np.random.randn(int(SR * d)), np.ones(25) / 25, "same") * np.linspace(0.1, 1, int(SR * d)) ** 2
add(sfx, w, 8.0, 0.9)
add(sfx, tone(140, 0.25, r=0.06), 8.5, 1.0); add(sfx, noise(0.1, 0.02), 8.5, 0.6)
t = tt(0.6); boing = np.sin(2 * np.pi * np.cumsum(420 - 250 * t / 0.6 + 40 * np.sin(2 * np.pi * 14 * t)) / SR) * env(0.6, 0.005, 0.3)
add(sfx, boing, 8.55, 0.35)
for i in range(8):
    add(sfx, tone(note(88 + (i % 4) * 2), 0.25, "sine", 0.002, 0.08), 8.8 + i * 0.16, 0.08)

# ba-dum-tss
add(sfx, tone(180, 0.15, r=0.05) + noise(0.15, 0.03) * 0.5, 12.05, 0.45)
add(sfx, tone(140, 0.15, r=0.05) + noise(0.15, 0.03) * 0.5, 12.2, 0.45)
h = np.random.randn(int(SR * 0.9)); h = h - np.convolve(h, np.ones(4) / 4, "same")
add(sfx, h * env(0.9, 0.002, 0.25), 12.38, 0.4)

d = 0.3; w = np.convolve(np.random.randn(int(SR * d)), np.ones(15) / 15, "same") * np.sin(np.linspace(0, np.pi, int(SR * d)))
add(sfx, w, 14.25, 1.0)

for i, n in enumerate([60, 64, 67, 72, 76]):
    add(sfx, tone(note(n), 1.4, "pluck", 0.005, 0.45), 16.3 + i * 0.09, 0.18)

def loadwav(p):
    with wave.open(p) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    return a / np.max(np.abs(a))
for name, t0 in [("i1", 1.6), ("i2", 3.4), ("i3", 5.8), ("i4", 7.65), ("i5", 8.55), ("i6", 10.3), ("i7", 12.45), ("i8", 14.65), ("i9", 15.25)]:
    add(voice, loadwav(f"../tts/{name}.wav"), t0)

bg = sfx + music
bg /= np.max(np.abs(bg))
duck = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(4410) / 4410, "same")
bg *= 1 - 0.55 * np.clip(duck * 3, 0, 1)
out = bg * 0.55 + voice * 0.75
fe = int(0.6 * SR); out[-fe:] *= np.linspace(1, 0, fe)
out /= np.max(np.abs(out)) * 1.12
pcm = (out * 32767).astype(np.int16)
with wave.open("audio3.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
print("ok")
