import numpy as np, wave

SR = 44100
DUR = 17.5
out = np.zeros(int(SR * DUR))

music = np.zeros(int(SR * DUR))
def add(sig, t0, gain=1.0, dst=None):
    dst = out if dst is None else dst
    i = int(t0 * SR)
    j = min(len(dst), i + len(sig))
    dst[i:j] += sig[: j - i] * gain

def tt(d): return np.arange(int(SR * d)) / SR

def env(d, a=0.005, r=None):
    t = tt(d); e = np.ones_like(t)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if r: e *= np.exp(-t / r)
    return e

def tone(f, d, kind="sine", a=0.005, r=None):
    t = tt(d)
    if kind == "sine": s = np.sin(2 * np.pi * f * t)
    elif kind == "square": s = np.tanh(4 * np.sin(2 * np.pi * f * t)) * 0.6
    elif kind == "saw":
        s = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 12)) * 0.5
    elif kind == "pluck":
        s = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t))
    return s * env(d, a, r)

def note(n): return 440 * 2 ** ((n - 69) / 12)

# office ambience hum
amb = np.random.randn(len(out))
amb = np.convolve(amb, np.ones(300) / 300, mode="same")
out += amb * 0.25

# clock ticks
for t0 in (0.5, 1.5, 2.3):
    add(np.random.randn(int(SR * 0.02)) * env(0.02, 0.001, 0.004), t0, 0.5)
    add(tone(2400, 0.04, r=0.008), t0, 0.25)

# ding at flip
add(tone(1568, 1.2, r=0.35) + 0.6 * tone(2093, 1.2, r=0.3), 2.5, 0.35)

# laptop slam
add(np.random.randn(int(SR * 0.12)) * env(0.12, 0.001, 0.02), 3.58, 0.7)
add(tone(110, 0.15, r=0.04), 3.58, 0.6)

# chair scoot
sc = np.random.randn(int(SR * 0.4)); sc = np.convolve(sc, np.ones(40) / 40, "same") * env(0.4, 0.05, 0.15)
add(sc, 4.05, 0.8)

# happy tune 4.8 -> 7.0
mel = [72, 76, 79, 84, 79, 76, 77, 81, 84, 81, 79, 76, 79, 84]
step = 0.155
for i, n in enumerate(mel):
    add(tone(note(n), 0.3, "pluck", r=0.12), 4.8 + i * step, 0.28, music)
    if i % 4 == 0:
        add(tone(note(n - 24), 0.5, "square", r=0.15), 4.8 + i * step, 0.1, music)
for i in range(14):
    add(np.random.randn(int(SR * 0.05)) * env(0.05, 0.001, 0.01), 4.8 + i * step, 0.12 if i % 2 else 0.25, music)
cut = int(7.0 * SR); fade = int(0.01 * SR)
music[cut:] = 0; music[cut - fade:cut] *= np.linspace(1, 0, fade)
out += music
d = 0.3; t = tt(d)
f = 1800 * np.exp(-t * 8) + 200
scr = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + np.random.randn(len(t)) * 0.3
scr *= env(d, 0.005, 0.12)
add(scr, 7.0, 0.8)

# phone ring 7.15 -> 12.3 (trill bursts)
t0 = 7.15
while t0 < 12.25:
    d = min(0.9, 12.3 - t0)
    t = tt(d)
    trill = (np.sign(np.sin(2 * np.pi * 20 * t)) > 0)
    s = np.where(trill, np.sin(2 * np.pi * 1300 * t), np.sin(2 * np.pi * 1050 * t))
    s *= env(d, 0.01)
    s[-200:] *= np.linspace(1, 0, 200)
    add(s, t0, 0.18)
    t0 += 1.4

# dramatic hits on zoom
for i, n in enumerate([43, 43, 42]):
    add(tone(note(n), 0.9, "saw", 0.01, 0.35), 9.0 + i * 0.4, 0.22)
    add(np.random.randn(int(SR * 0.3)) * env(0.3, 0.002, 0.08), 9.0 + i * 0.4, 0.15)

# heavy footsteps walking back
for i in range(4):
    add(tone(80, 0.15, r=0.04) + np.random.randn(int(SR * 0.15)) * 0.2 * env(0.15, 0.001, 0.03), 10.8 + i * 0.35, 0.5)

# phone pickup click
add(np.random.randn(int(SR * 0.03)) * env(0.03, 0.001, 0.008), 12.3, 0.5)

# sad trombone 13.2
notes = [(58, 0.45), (57, 0.45), (56, 0.45), (55, 1.6)]
t0 = 13.3
for n, d in notes:
    t = tt(d)
    f = note(n) * (1 + (0.025 * np.sin(2 * np.pi * 5.5 * t) * (t > 0.3) if d > 1 else 0))
    ph = 2 * np.pi * np.cumsum(f * np.ones_like(t)) / SR
    s = sum(np.sin(k * ph) / k ** 1.3 for k in range(1, 9))
    e = env(d, 0.03); e[-int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR))
    if d > 1: e *= np.linspace(1, 0.3, len(e))
    add(s * e, t0, 0.22)
    t0 += d

# slow sad typing
for i in range(10):
    add(np.random.randn(int(SR * 0.03)) * env(0.03, 0.001, 0.006), 13.3 + i * 0.34 + 0.05 * np.sin(i), 0.18)

# voice lines with ducking
import wave as _w
def loadwav(p):
    with _w.open(p) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    return a / np.max(np.abs(a))
voice = np.zeros(len(out))
for name, t0 in [("l1", 0.5), ("l2", 2.6), ("l3", 5.0), ("l4", 7.75), ("l5", 12.65), ("l6", 15.2)]:
    add(loadwav(f"../tts/{name}.wav"), t0, 1.0, voice)
duck = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(4410) / 4410, "same")
out /= np.max(np.abs(out))
out *= 1 - 0.55 * np.clip(duck * 3, 0, 1)
out = out * 0.55 + voice * 0.75

# fade end
fe = int(0.5 * SR); out[-fe:] *= np.linspace(1, 0, fe)
out /= np.max(np.abs(out)) * 1.12
pcm = (out * 32767).astype(np.int16)
st = np.stack([pcm, pcm], axis=1)
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print("ok")
