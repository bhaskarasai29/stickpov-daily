"""Minimal Piper runner (no piper/espeak needed): phoneme string -> WAV via onnxruntime.
Usage: python3 piper_ort.py <model.onnx> <length_scale> <out.wav> "<ipa phonemes>"
Optional env NOISE_SCALE / NOISE_W override expressiveness (higher = livelier prosody).
Phonemes are written espeak-ng style (en-us), the same symbols Piper's phonemizer emits."""
import sys, json, wave
import numpy as np, onnxruntime as ort

model, ls, out, ph = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
cfg = json.load(open(model + ".json"))
idm = cfg["phoneme_id_map"]
ids = idm["^"] + idm["_"]
for ch in ph:
    if ch not in idm:
        sys.exit(f"unknown phoneme {ch!r} (U+{ord(ch):04X})")
    ids += idm[ch] + idm["_"]
ids += idm["$"]
inf = dict(cfg["inference"])
import os
if os.environ.get("NOISE_SCALE"): inf["noise_scale"] = float(os.environ["NOISE_SCALE"])
if os.environ.get("NOISE_W"): inf["noise_w"] = float(os.environ["NOISE_W"])
sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
x = np.array([ids], dtype=np.int64)
audio = sess.run(None, {"input": x, "input_lengths": np.array([x.shape[1]], dtype=np.int64),
                        "scales": np.array([inf["noise_scale"], ls, inf["noise_w"]], dtype=np.float32)})[0].squeeze()
audio = audio / max(0.01, np.max(np.abs(audio)))
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(cfg["audio"]["sample_rate"])
    w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
print(out, f"{len(audio) / cfg['audio']['sample_rate']:.2f}s")
