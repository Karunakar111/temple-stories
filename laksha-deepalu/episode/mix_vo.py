"""Cut the voice takes into lines, place them on the episode timeline, duck the bed, mix.
    python3 mix_vo.py CONFIG CHILD_TAKE CHILD_SEGS_JSON NARR_TAKE NARR_SEGS_JSON BED_WAV OUT_WAV"""
import json, subprocess, sys
import numpy as np
from scipy.io import wavfile
cfg, child, cseg, narr, nseg, bed, out = sys.argv[1:8]
C = json.load(open(cfg)); V = C["vo"]; SR = 48000; N = int(C["duration"] * SR)
cseg, nseg = json.loads(cseg), json.loads(nseg)


def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def cut(x, a, b, pre=0.04, post=0.14):
    i, j = max(0, int((a - pre) * SR)), min(len(x), int((b + post) * SR))
    s = x[i:j].copy(); f = int(0.02 * SR)
    g = min(int(0.06 * SR), len(s) // 4)
    s[:f] *= np.linspace(0, 1, f); s[-g:] *= np.linspace(1, 0, g)
    return s


def level(s, target_db):
    rms = np.sqrt(np.mean(s[np.abs(s) > 0.01] ** 2) + 1e-12)
    return s * (10 ** (target_db / 20) / rms)


vo = np.zeros(N, np.float32)
def place(s, t):
    i = int(t * SR); j = min(N, i + len(s)); vo[i:j] += s[:j - i]

cx, nx = load(child), load(narr)
pp = V.get("child_pad", [0.04, 0.14])
c1, c2a, c2b, c3 = [level(cut(cx, a, b, pp[0], pp[1]), -20) for a, b in cseg]
t = V["child_c1"]; place(c1, t)
t += len(c1) / SR + V["child_gap1"]; place(c2a, t)
t += len(c2a) / SR + V["child_gap2"]; place(c2b, t)
end_c2 = t + len(c2b) / SR
place(c3, V["child_c3"])
for (a, b), tt in zip(nseg, V["narrator"]):
    place(level(cut(nx, a, b), -19), tt)
sr, b = wavfile.read(bed); b = b.astype(np.float32) / 32768
b = b[:N] if len(b) >= N else np.pad(b, ((0, N - len(b)), (0, 0)))
env = np.convolve((np.abs(vo) > 0.02).astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
duck = 1 - 0.5 * np.clip(env * 3, 0, 1)
mix = b * 0.8 * duck[:, None] + vo[:, None] * np.array([1.0, 1.0])
mix = np.tanh(mix * 1.05) / 1.05
wavfile.write(out, SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
print("child line 2 ends", round(end_c2, 2), "s")
