import numpy as np, wave

SR = 44100
DUR = 18.0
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
sfx += amb * 0.25

# chill lofi-ish loop 0 -> 5.5
chords = [(60, 64, 67, 71), (57, 60, 64, 67), (62, 65, 69, 72), (55, 59, 62, 65)]
for b in range(4):
    for n in chords[b % 4]:
        add(music, tone(note(n), 1.4, "pluck", 0.02, 0.6), b * 1.35, 0.09)
    add(music, tone(note(chords[b][0] - 24), 1.3, "sine", 0.02, 0.5), b * 1.35, 0.25)
    for h in range(4):
        add(music, noise(0.05, 0.01), b * 1.35 + h * 0.3375, 0.08)
    add(music, tone(55, 0.25, r=0.06), b * 1.35, 0.35)

# typing
for i in range(22):
    add(sfx, noise(0.025, 0.005), 0.1 + i * 0.1 + 0.03 * np.sin(i * 7), 0.25)
# whoosh + slam
d = 0.5; w = np.convolve(np.random.randn(int(SR * d)), np.ones(30) / 30, "same") * np.linspace(0, 1, int(SR * d)) ** 2
add(sfx, w, 2.5, 0.8)
add(sfx, noise(0.2, 0.04), 3.0, 0.9); add(sfx, tone(70, 0.3, r=0.08), 3.0, 0.9)
# success chime
for i, n in enumerate([72, 76, 79, 84]):
    add(sfx, tone(note(n), 0.6, "pluck", r=0.2), 3.1 + i * 0.08, 0.25)
music[int(5.5 * SR):] = 0
music[int(5.49 * SR):int(5.5 * SR)] *= np.linspace(1, 0, int(0.01 * SR))

# alarm siren 5.5 -> 8.0
d = 2.5; t = tt(d)
f = 750 + 250 * np.sign(np.sin(2 * np.pi * 1.6 * t))
siren = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(d, 0.01)
siren *= np.clip((8.0 - (5.5 + t)) / 0.6, 0, 1)
add(sfx, siren, 5.5, 0.16)
add(sfx, tone(note(40), 0.8, "saw", 0.005, 0.3), 5.5, 0.3)

# manager footsteps
for i in range(5):
    add(sfx, tone(85, 0.12, r=0.03) + np.random.randn(int(SR * 0.12)) * 0.2 * env(0.12, 0.001, 0.02), 6.4 + i * 0.26, 0.6)
# steam hiss
for t0, d in ((7.4, 0.9), (10.2, 1.3)):
    h = np.random.randn(int(SR * d)); h = h - np.convolve(h, np.ones(8) / 8, "same")
    add(sfx, h * env(d, 0.05, d / 2), t0, 0.25)
# zoom: awkward cricket / innocent ding
add(sfx, tone(note(84), 0.5, "sine", r=0.15) + tone(note(91), 0.5, "sine", r=0.12) * 0.5, 8.4, 0.2)
for i in range(6):
    t0 = 8.9 + i * 0.18
    ch = tone(4300, 0.06, "sine", 0.002) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 50 * tt(0.06))))
    add(sfx, ch, t0, 0.08 if i % 3 != 2 else 0)
# dramatic hit on "ship your machine"
add(sfx, tone(note(38), 1.0, "saw", 0.01, 0.35), 10.2, 0.25); add(sfx, noise(0.3, 0.08), 10.2, 0.2)
# grab + footsteps away
add(sfx, noise(0.06, 0.01), T := 12.3, 0.5)
for i in range(6):
    add(sfx, tone(85, 0.12, r=0.03), 12.5 + i * 0.26, 0.45)
# end sting
for i, n in enumerate([67, 72, 76, 79]):
    add(sfx, tone(note(n), 1.6, "pluck", 0.005, 0.5), 14.25 + i * 0.07, 0.18)
add(sfx, tone(note(48), 2.0, "sine", 0.01, 0.8), 14.25, 0.3)

def loadwav(p):
    with wave.open(p) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    return a / np.max(np.abs(a))
for name, t0 in [("d1", 0.35), ("d2", 3.45), ("m1", 7.4), ("d3", 8.8), ("m2", 10.3), ("d4", 12.7), ("n1", 14.6)]:
    add(voice, loadwav(f"../tts/{name}.wav"), t0)

bg = sfx + music
bg /= np.max(np.abs(bg))
duck = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(4410) / 4410, "same")
bg *= 1 - 0.55 * np.clip(duck * 3, 0, 1)
out = bg * 0.55 + voice * 0.75
fe = int(0.6 * SR); out[-fe:] *= np.linspace(1, 0, fe)
out /= np.max(np.abs(out)) * 1.12
pcm = (out * 32767).astype(np.int16)
with wave.open("audio2.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
print("ok")
