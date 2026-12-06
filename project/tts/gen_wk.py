"""Batch voice generator for the weekly reels (Dec 7-13 batch and later).
Usage: python3 gen_wk.py lines_<reel>_ipa.txt [name ...]
Line format: name|length_scale|voice|emotion|ipa   (same as lines9e_ipa.txt)
Runs the Ryan .onnx directly (like piper_ort.py), then: character FX -> emotion chain -> POST chain.
Prints every WAV's length so the timeline can be fitted to it."""
import sys, os, json, wave, subprocess
import numpy as np, onnxruntime as ort

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "en-us-ryan-high.onnx")

# character FX (README "Style guide": asetrate factor, atempo)
VOICE = {
    "dev": (1.2, 1 / 1.12), "mgr": (0.84, 1.1), "narr": (1.0, 1.0), "uncle": (0.78, 1.15),
    "amma": (1.34, 1 / 1.2), "rahul": (1.08, 1 / 1.02), "gf": (1.4, 1 / 1.22),
    "dad": (0.8, 1.12), "scam": (0.9, 1.04), "clerk": (1.16, 1 / 1.08), "client": (1.1, 1 / 1.05),
    "aunty": (1.3, 1 / 1.16),
}
# emotion: (NOISE_SCALE, NOISE_W, ffmpeg chain)  (README "Emotional voices")
EMO = {
    "plain": (None, None, ""),
    "cute": (0.667, 0.8, "rubberband=pitch=1.03"),
    "cold": (0.5, 0.35, "rubberband=pitch=0.96:tempo=0.95"),
    "nervous": (0.667, 0.8, "vibrato=f=7:d=0.12"),
    "angry": (0.85, 0.9, "rubberband=pitch=1.07:tempo=1.06,asoftclip=type=tanh,volume=1.6"),
    "sad": (0.8, 1.15, "rubberband=pitch=0.95:tempo=0.9,vibrato=f=5.5:d=0.2,tremolo=f=5.5:d=0.18,aecho=0.8:0.6:70:0.25"),
    "sincere": (0.667, 0.9, "rubberband=pitch=0.98:tempo=0.93,aecho=0.8:0.5:55:0.15"),
    "sweet": (0.7, 1.0, "rubberband=pitch=1.05,vibrato=f=6:d=0.08,aecho=0.8:0.5:50:0.15"),
    "panic": (0.75, 1.0, "rubberband=pitch=1.06:tempo=1.1"),
    "happy": (0.75, 1.0, "rubberband=pitch=1.04:tempo=1.03"),
}
POST = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=90,acompressor")

cfg = json.load(open(MODEL + ".json"))
idm = cfg["phoneme_id_map"]; SR0 = cfg["audio"]["sample_rate"]
sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])

def synth(ipa, ls, ns, nw, out):
    ids = idm["^"] + idm["_"]
    for ch in ipa:
        if ch not in idm: sys.exit(f"unknown phoneme {ch!r} (U+{ord(ch):04X}) in: {ipa}")
        ids += idm[ch] + idm["_"]
    ids += idm["$"]
    inf = dict(cfg["inference"])
    if ns is not None: inf["noise_scale"], inf["noise_w"] = ns, nw
    x = np.array([ids], dtype=np.int64)
    a = sess.run(None, {"input": x, "input_lengths": np.array([x.shape[1]], dtype=np.int64),
                        "scales": np.array([inf["noise_scale"], ls, inf["noise_w"]], dtype=np.float32)})[0].squeeze()
    a = a / max(0.01, np.max(np.abs(a)))
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR0)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())

def wav_len(p):
    with wave.open(p) as f: return f.getnframes() / f.getframerate()

def main():
    src = sys.argv[1]; only = set(sys.argv[2:])
    for line in open(os.path.join(HERE, src), encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        name, ls, voice, emo, ipa = line.split("|", 4)
        if only and name not in only: continue
        ns, nw, chain = EMO[emo]
        raw = os.path.join(HERE, f"raw_{name}.wav")
        synth(ipa, float(ls), ns, nw, raw)
        rate, tempo = VOICE[voice]
        fx = f"asetrate={SR0}*{rate},aresample=44100,atempo={tempo:.4f}"
        af = ",".join(p for p in (fx, chain, POST) if p)
        out = os.path.join(HERE, f"{name}.wav")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw, "-af", af, "-ac", "1", "-ar", "44100", out], check=True)
        os.remove(raw)
        print(f"{name} {wav_len(out):.2f}s  [{voice}/{emo}]")

if __name__ == "__main__":
    main()
