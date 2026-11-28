"""Find 'dead' stretches in a reel: windows where the picture barely changes AND no new text/bubble appears.
Prints per-0.5s motion score and stretches >= 1.5 s with low change."""
import sys, subprocess, numpy as np
p = sys.argv[1]; W, H, FPS = 90, 160, 10
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
# ignore the static caption/watermark band at the top
fr = fr[:, 22:, :]
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))           # change between consecutive frames
big = (np.abs(np.diff(fr, axis=0)) > 25).mean(axis=(1, 2))   # fraction of pixels with a big change (new element)
t = np.arange(1, len(fr)) / FPS
dur = len(fr) / FPS
lo = (d < 0.6) & (big < 0.004)
runs, start = [], None
for i, v in enumerate(lo):
    if v and start is None: start = i
    if (not v or i == len(lo) - 1) and start is not None:
        end = i if not v else i + 1
        if (end - start) / FPS >= 1.5: runs.append((start / FPS, end / FPS))
        start = None
score = 100 * (1 - sum(b - a for a, b in runs) / dur)
print(f"{p.split('/')[-1]}: {dur:.1f}s  liveliness={score:.0f}%  dead stretches: " + (", ".join(f"{a:.1f}-{b:.1f}s" for a, b in runs) or "none"))
