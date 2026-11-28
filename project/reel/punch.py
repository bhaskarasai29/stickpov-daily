"""Punch-up helper: draw extra overlays on top of an existing reel's frames and mix extra SFX
onto its existing soundtrack, without touching the original render/audio scripts.
Usage from a reel file:
    import punch
    punch.main(base_frame, overlay_fn, dur, base_wav, sfx_fn, out_mp4, wm_xy, tag)
overlay_fn(c, t) draws on a cairo context; sfx_fn(add, tone, noise, env, tt, note, SR) adds sounds."""
import cairo, math, sys, subprocess, wave, os, random
import numpy as np
from render import W, H, FPS, seg, ease, back_out, hexc, draw_emoji, rrect, fill_stroke, text, text_width

def overlay_frame(base_frame, overlay_fn, t):
    surf = base_frame(t)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    overlay_fn(c, t)
    return surf

def mix(base_wav, sfx_fn, out_wav, seed=1):
    np.random.seed(seed)
    with wave.open(base_wav) as f:
        sr = f.getframerate(); ch = f.getnchannels()
        a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float64) / 32768
    a = a.reshape(-1, ch).mean(axis=1)
    N = len(a); SR = sr
    extra = np.zeros(N)
    def add(sig, t0, gain=1.0):
        i = int(t0 * SR); j = min(N, i + len(sig))
        if 0 <= i < N: extra[i:j] += sig[: j - i] * gain
    def tt(d): return np.arange(int(SR * d)) / SR
    def env(d, at=0.005, r=None):
        t = tt(d); e = np.ones_like(t); na = max(1, int(at * SR)); e[:na] = np.linspace(0, 1, na)
        if r: e *= np.exp(-t / r)
        return e
    def note(n): return 440 * 2 ** ((n - 69) / 12)
    def tone(f, d, kind="sine", at=0.005, r=None):
        t = tt(d)
        if kind == "sine": s = np.sin(2 * np.pi * f * t)
        elif kind == "square": s = np.tanh(4 * np.sin(2 * np.pi * f * t)) * 0.6
        else: s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t)
        return s * env(d, at, r)
    def noise(d, r): return np.random.randn(int(SR * d)) * env(d, 0.001, r)
    sfx_fn(add, tone, noise, env, tt, note, SR)
    out = a + extra * 0.35
    peak = np.max(np.abs(out))
    if peak > 0.97: out *= 0.97 / peak
    pcm = (out * 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.stack([pcm, pcm], 1).tobytes())

def render(base_frame, overlay_fn, dur, out):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(round(dur * FPS))):
        p.stdin.write(bytes(overlay_frame(base_frame, overlay_fn, i / FPS).get_data()))
    p.stdin.close(); assert p.wait() == 0

def main(base_frame, overlay_fn, dur, base_wav, sfx_fn, out_mp4, wm_xy, tag):
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for t in map(float, sys.argv[2:]):
            overlay_frame(base_frame, overlay_fn, t).write_to_png(f"{tag}_{t:05.2f}.png")
        return
    tmp_v, tmp_a = f"{tag}_tmp.mp4", f"{tag}_tmp.wav"
    mix(base_wav, sfx_fn, tmp_a)
    render(base_frame, overlay_fn, dur, tmp_v)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", tmp_v, "-i", tmp_a, "-i", "watermark.png", "-filter_complex",
                    f"[0:v][2:v]overlay={wm_xy[0]}:{wm_xy[1]}", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4], check=True)
    os.remove(tmp_v); os.remove(tmp_a)
    print("wrote", out_mp4)

# ---- shared overlay bits ----
def pop_sfx(add, tone, noise, env, tt, note, SR, t0, g=0.8):
    t = tt(0.12); add(np.sin(2 * np.pi * np.cumsum(400 + 900 * t / 0.12) / SR) * env(0.12, 0.002, 0.05), t0, g)

def sparkle(c, x, y, r, t, a=1.0):
    c.set_source_rgba(1, 0.92, 0.35, a)
    c.move_to(x, y - r); c.line_to(x + r * 0.25, y - r * 0.25); c.line_to(x + r, y); c.line_to(x + r * 0.25, y + r * 0.25)
    c.line_to(x, y + r); c.line_to(x - r * 0.25, y + r * 0.25); c.line_to(x - r, y); c.line_to(x - r * 0.25, y - r * 0.25); c.close_path(); c.fill()
