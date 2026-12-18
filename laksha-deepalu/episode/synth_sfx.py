"""Placeholder sound design, synthesised in code (the repo has no wind/footstep/ignition/bell recordings).
    python3 synth_sfx.py ep01.json out.wav"""
import json, sys
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

C = json.load(open(sys.argv[1])); OUT = sys.argv[2]
SR = 48000; DUR = float(C["duration"]); n = int(SR * DUR)
rng = np.random.default_rng(11)
L = np.zeros(n); R = np.zeros(n)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def place(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); j = min(n, i + len(sig))
    if j <= i: return
    L[i:j] += sig[:j - i] * gain * (1 - max(0, pan)); R[i:j] += sig[:j - i] * gain * (1 + min(0, pan))


S = C["sfx"]
tt = np.arange(n) / SR
if S.get("wind"):
    for ch, seed in ((L, 1), (R, 2)):
        w = np.cumsum(np.random.default_rng(seed).normal(0, 1, n)); w -= lp(w, 0.5, 1)   # brown noise, no DC drift
        w = bp(w, 180, 1400)
        lfo = 0.55 + 0.25 * np.sin(2 * np.pi * 0.11 * tt + seed) + 0.2 * np.sin(2 * np.pi * 0.29 * tt + 2 * seed)
        swell = 1 + 0.6 * np.clip((tt - 6) / 1.5, 0, 1) * np.clip((13 - tt) / 1.5, 0, 1)    # opens up on the hill
        ch += w / np.abs(w).max() * lfo * swell * 0.06
for t in S.get("footsteps", []):      # bare foot on wet stone: soft low pat + tiny wet slap
    k = int(0.12 * SR); e = np.exp(-np.arange(k) / (0.018 * SR))
    pat = lp(rng.normal(0, 1, k), 260) * e * 2.2 + bp(rng.normal(0, 1, k), 1800, 5000) * np.exp(-np.arange(k) / (0.006 * SR)) * 0.35
    place(pat / np.abs(pat).max() * 0.22, t - 0.01, pan=0.15)
for t in S.get("ignite", []):         # match-like catch: short airy fwoop + a few crackles
    k = int(0.6 * SR); x = np.arange(k) / SR
    env = np.clip(x / 0.05, 0, 1) * np.exp(-x / 0.16)
    f = bp(rng.normal(0, 1, k), 300, 2600) * env
    cr = np.zeros(k)
    for c in rng.uniform(0.03, 0.35, 6):
        ci = int(c * SR); cr[ci:ci + 120] += rng.normal(0, 1, 120) * np.exp(-np.arange(120) / 25)
    sig = f / np.abs(f).max() * 0.28 + bp(cr, 2000, 8000) * 0.5
    place(sig, t - 0.03, pan=-0.2)
for t in S.get("reveal_shimmer", []):   # many lamps catching far away: soft layered airy swell
    k = int(2.6 * SR); x = np.arange(k) / SR
    env = np.sin(np.pi * np.clip(x / 2.6, 0, 1)) ** 2
    sig = bp(rng.normal(0, 1, k), 1500, 6000) * env
    place(sig / np.abs(sig).max() * 0.05, t)
for t in S.get("bell", []):           # small temple bell: inharmonic partials, long soft decay
    k = int(4.0 * SR); x = np.arange(k) / SR
    f0 = 690.0; sig = np.zeros(k)
    for r, a, d in ((1.0, 1.0, 1.6), (2.02, 0.45, 1.1), (2.76, 0.35, 0.8), (3.98, 0.18, 0.5), (5.43, 0.1, 0.35)):
        sig += a * np.sin(2 * np.pi * f0 * r * x + rng.uniform(0, 6)) * np.exp(-x / d) * (1 + 0.04 * np.sin(2 * np.pi * 2.3 * x))
    sig *= np.clip(x / 0.004, 0, 1)
    place(sig / np.abs(sig).max() * 0.16, t)
for t in S.get("tap", []):            # soft wooden tok for the follow tap
    k = int(0.09 * SR); x = np.arange(k) / SR
    sig = np.sin(2 * np.pi * 820 * x) * np.exp(-x / 0.012) + bp(rng.normal(0, 1, k), 1500, 4000) * np.exp(-x / 0.004) * 0.3
    place(sig / np.abs(sig).max() * 0.14, t)
for t in S.get("ember", []):          # the spark's short airy glide
    k = int(0.8 * SR); x = np.arange(k) / SR
    env = np.sin(np.pi * np.clip(x / 0.8, 0, 1)) ** 2
    sig = bp(rng.normal(0, 1, k), 2500, 7000) * env
    place(sig / np.abs(sig).max() * 0.06, t, pan=-0.3)
mix = np.stack([L, R], 1)
mix = np.tanh(mix * 1.1) / 1.1
mix *= 0.7 / max(1e-6, np.abs(mix).max())
fade = np.clip((DUR - tt) / 0.6, 0, 1)[:, None]
wavfile.write(OUT, SR, (mix * fade * 32767).astype(np.int16))
print("wrote", OUT)
