"""Insert a new scene (frames + audio) into an existing reel without touching its original scripts.
new timeline: [0, T0) = base(t) ; [T0, T0+L) = scene(t) ; [T0+L, ...) = base(t - L)
Audio: decoded from the base MP4, gap filled by extra_fn, plus extra sounds anywhere on the new timeline."""
import subprocess, wave, os, sys
import numpy as np, cairo
from render import W, H, FPS
SR = 44100

def decode_audio(mp4):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768

class Mix:
    def __init__(self, n): self.buf = np.zeros(n)
    def add(self, sig, t0, gain=1.0):
        i = int(t0 * SR); j = min(len(self.buf), i + len(sig))
        if 0 <= i < len(self.buf): self.buf[i:j] += sig[: j - i] * gain
    def wav(self, path, gain=0.75):
        with wave.open(path) as f:
            a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
            if f.getnchannels() == 2: a = a.reshape(-1, 2).mean(axis=1)
        return a / max(1e-6, np.max(np.abs(a))) * gain

def build_audio(base_mp4, T0, L, extra_fn, out_wav, drop_tail=False):
    base = decode_audio(base_mp4)
    i0 = int(T0 * SR); gap = int(L * SR)
    out = np.concatenate([base[:i0], np.zeros(gap), base[i0:] if not drop_tail else np.zeros(0)])
    m = Mix(len(out)); m.buf[:] = out
    fade = int(0.08 * SR)
    m.buf[i0 - fade:i0] *= np.linspace(1, 0.35, fade)                    # soften the cut into the scene
    extra_fn(m)
    peak = np.max(np.abs(m.buf))
    if peak > 0.97: m.buf *= 0.97 / peak
    pcm = (m.buf * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())
    return len(out) / SR

def render(frame_fn, dur, out):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(bytes(frame_fn(i / FPS).get_data()))
    p.stdin.close(); assert p.wait() == 0

def mux(video, audio, out, wm_xy):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", video, "-i", audio, "-i", "watermark.png", "-filter_complex",
                    f"[0:v][2:v]overlay={wm_xy[0]}:{wm_xy[1]}", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)

# --- tiny synth bits for gap scenes ---
def tt(d): return np.arange(int(SR * d)) / SR
def tone(f, d, r=0.2, kind="sine"):
    t = tt(d); s = np.sin(2 * np.pi * f * t) if kind == "sine" else np.tanh(4 * np.sin(2 * np.pi * f * t)) * 0.6
    return s * np.exp(-t / r) * np.minimum(1, t / 0.005)
def noise(d, r): t = tt(d); return np.random.randn(len(t)) * np.exp(-t / r)
def lowpass(x, k): return np.convolve(x, np.ones(k) / k, "same")
def note(n): return 440 * 2 ** ((n - 69) / 12)
