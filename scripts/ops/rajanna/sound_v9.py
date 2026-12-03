"""Sound for rough cut v5 (full story, continuous pacing): dialogue, ambience, effects and in-house music, then the mix and mux.

Ambience and effects are synthesised here (no samples). Music reuses the in-house EP01 instruments
and phrases from scripts/ep01_full/audio.py (our own synthesised work: a tanpura-style drone in D and
two short flute phrases in Mohanam). No third-party audio, nothing bought, nothing AI-generated.
Run after rough_cut_v2.py.
"""
import json, subprocess, pathlib
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
EP = ROOT / "episodes/ep-rajanna-annam"; REC = EP / "recording"; OUT = EP / "rough-cut"
E = json.load(open(OUT / "edl-v8.json")); T = {k: tuple(v) for k, v in E["times"].items()}
SR = 48000; END = E["end"]; N = int((END + 0.5) * SR)
rng = np.random.default_rng(11)

def read(path, ss=None, t=None):
    a = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss}"] if ss is not None else []) + (["-t", f"{t}"] if t is not None else [])
    raw = subprocess.run(a + ["-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def add(buf, start, sig, gain=1.0):
    i = int(start * SR)
    if i >= len(buf) or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig)); buf[i:j] += sig[: j - i] * gain
def _ma(x, w):                                       # moving average in O(n) via cumulative sums
    c = np.cumsum(np.concatenate([np.zeros(w), x, np.zeros(w)])); y = (c[w:] - c[:-w]) / w
    o = w // 2; return y[o: o + len(x)]
def box(x, cutoff):
    w = max(1, int(SR / (cutoff * 2.2))); return _ma(_ma(x, w), w)
def band(n, lo, hi):
    x = rng.standard_normal(n); return box(x, hi) - box(x, lo)
def env(n, a, r):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-3)) * np.minimum(1, (n / SR - t) / max(r, 1e-3))
def region(buf, a, b, sig_fn, gain, fade=1.5):
    n = int((b - a) * SR)
    if n <= 0: return
    s = sig_fn(n) * env(n, fade, fade); add(buf, a, s, gain)

# ------------------------------------------------------------------ dialogue
dia = np.zeros(N)
op = read(EP / "opening-test/opening-test-v4.mp4", 0, 5.96); op[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR)); add(dia, 0, op, 1.0)
for iid, take, a, b, at in E["says"]:
    x = read(REC / f"{take}.mp3", a, b - a)
    if iid == "DREAM":                                  # warm, intelligible, restrained echo
        x = np.concatenate([x, np.zeros(int(1.0 * SR))])
        y = x.copy(); d1, d2 = int(0.16 * SR), int(0.32 * SR)
        y[d1:] += 0.20 * box(x[:-d1], 3500); y[d2:] += 0.09 * box(x[:-d2], 2500)
        x = y * 0.95
    add(dia, at, x)

# ------------------------------------------------------------------ ambience
amb = np.zeros(N)
def wind(n):
    s = band(n, 120, 900); lfo = 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(n) / SR / 7.0 + rng.uniform(0, 6)); return s * lfo
def crickets(n):
    t = np.arange(n) / SR; s = np.sin(2 * np.pi * 4400 * t) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t)))
    return s * (0.5 + 0.5 * (np.sin(2 * np.pi * 0.45 * t) > 0.2)) * 0.25
def room(n): return band(n, 80, 400)
def bird(f0=3200):
    n = int(rng.uniform(0.08, 0.18) * SR); t = np.arange(n) / SR
    f = f0 * (1 + rng.uniform(0.15, 0.4) * np.sin(np.pi * t / t[-1]))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2
def birds(a, b, rate, gain, f=(2600, 4200)):
    t = a
    while t < b:
        t += rng.exponential(1 / rate)
        k = rng.integers(1, 4)
        for q in range(k): add(amb, t + q * 0.13, bird(rng.uniform(*f)), gain * rng.uniform(0.5, 1))
def bellsnd(f=1250, decay=0.6, n_s=1.4):
    n = int(n_s * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for r, a in ((1.0, 1.0), (2.0, 0.45), (2.76, 0.35), (5.4, 0.2)): s += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * r ** 0.5 / decay)
    return s * np.minimum(1, t / 0.003)
def creak():
    n = int(rng.uniform(0.25, 0.45) * SR); t = np.arange(n) / SR
    f = rng.uniform(240, 380) * (1 + 0.25 * t / t[-1])
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + band(n, 300, 1500)
    return box(s, 1800) * np.sin(np.pi * t / t[-1])
def cart(a, b, gain=1.0):
    region(amb, a, b, lambda n: band(n, 60, 260) * 1.2, 0.07 * gain, 0.8)      # wheels on the track
    t = a + 0.3
    while t < b - 0.3:
        add(amb, t, creak(), 0.045 * gain); t += rng.uniform(0.8, 1.2)
    t = a + 0.2
    while t < b - 0.2:
        add(amb, t, bellsnd(rng.uniform(1150, 1400)), 0.035 * gain); t += rng.uniform(0.45, 0.75)
def rustle(a, dur, gain=0.06):
    n = int(dur * SR); s = band(n, 1500, 6000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * np.arange(n) / SR * rng.uniform(5, 9))))
    add(amb, a, s * env(n, 0.05, 0.1), gain)
def pour(a, dur=1.4, gain=0.07):
    n = int(dur * SR); t = np.arange(n) / SR
    s = band(n, 400, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * (9 + 6 * t) * t))
    add(amb, a, s * env(n, 0.15, 0.35), gain)
def crackle(a, b, gain=0.05):
    t = a
    while t < b:
        n = int(0.01 * SR); add(amb, t, band(n, 1500, 6000) * np.hanning(n), gain * rng.uniform(0.3, 1)); t += rng.exponential(0.12)
def rain(a, b, gain=0.06):
    region(amb, a, b, lambda n: band(n, 1500, 8000), gain, 0.5)

v1 = T["open"][1]
S = {i: at for i, tk, a_, b_, at in E["says"]}
C = {c[3]: c[0] for c in E["cuts"] if isinstance(c[3], str)}        # first start of each picture source
def cue(src, k=0): return [c[0] for c in E["cuts"] if c[3] == src][k]
# drought and vow: wind, sparse birds; dusk crickets under the vow
region(amb, v1 - 0.3, T["rain"][0], wind, 0.10, 1.5)
birds(v1 + 1.0, S["R01"] - 1.0, 0.25, 0.010)
region(amb, cue("V3-fix"), T["rain"][0] + 0.3, crickets, 0.004, 0.8)
# rain, then birds over work and harvest
rain(T["rain"][0], T["rain"][0] + 1.9, 0.05)
birds(T["rain"][0] + 1.4, cue("K1-fix"), 0.6, 0.012)
# night kitchen
crackle(cue("K1-fix"), cue("K2"), 0.05)
region(amb, cue("K2"), cue("D1"), crickets, 0.004, 0.6)
# dawn departure and the road to midday
birds(cue("D1"), T["arrive"][0] + 1.0, 0.8, 0.010)
cart(cue("D1") + 0.3, T["arrive"][0] + 0.9, 0.9)
# the tree at midday
t7a, t7b = T["arrive"][0], T["bless"][1]
region(amb, t7a, t7b, wind, 0.045, 1.5)
birds(t7a, T["care"][1], 0.25, 0.008)
for x in (t7a + 0.6, T["care"][0] + 3.0, T["smile"][0]): add(amb, x, bellsnd(1300), 0.025)
rustle(0.55, 0.7, 0.03)                                                       # opening: fingers on the knot
c1 = cue("C1.mp4"); rustle(c1 + 0.3, 0.9, 0.05); rustle(c1 + 1.35, 0.5, 0.04)  # string out, cloth lifted (clip from 1.2 s)
pour(cue("T9b") + 0.05, 1.2)
# temple evening
t8a, t8b = cue("E1-fix"), T["sanctum"][1]
region(amb, t8a, t8b, room, 0.05, 1.0)
region(amb, t8a, t8b, crickets, 0.003, 1.0)
for x in (t8a + 0.4, T["enter"][0] + 2.0): add(amb, x, bellsnd(720, 1.6, 3.5), 0.03)
# night and the dream
d0 = S["DREAM"]
region(amb, cue("N1"), d0 + 0.6, crickets, 0.006, 1.0)
region(amb, cue("N1"), T["wake"][0], lambda n: wind(n) * 0.6, 0.04, 1.5)
region(amb, d0 + 9.0, T["wake"][0] + 1.5, crickets, 0.004, 0.8)
# dawn
birds(T["wake"][0], T["feed2"][1], 0.5, 0.009)
add(amb, T["recog"][0] + 0.2, bellsnd(700, 1.6, 3.5), 0.02)
region(amb, T["wake"][0], T["feed2"][1], room, 0.025, 1.0)
# the way home
cart(cue("R1") + 0.2, T["title"][0] + 1.0, 0.7)
birds(cue("R1"), T["title"][0], 0.35, 0.008, (2200, 3600))

# ------------------------------------------------------------------ in-house music (EP01 instruments)
mus = np.zeros(N); SA = 146.83
def tanpura(f, dur=2.6):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for h in range(1, 16):
        amp = (1.0 / h) * (1.25 if h % 2 else 0.8)
        s += amp * np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * np.exp(-t * (0.9 + 0.22 * h))
    return s * np.minimum(1, t / 0.01) * 0.18
def flute(notes, start, gain=0.05):
    for off, f, d in notes:
        n = int(d * SR); t = np.arange(n) / SR
        vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.4)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        s = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.05 * rng.standard_normal(n)
        add(mus, start + off, s * np.clip(np.minimum(1, t / 0.12) * np.minimum(1, (d - t) / 0.25), 0, 1), gain)
S_, R_, G_, P_, D_ = SA * 2, SA * 2 * 9 / 8, SA * 2 * 5 / 4, SA * 3, SA * 3 * 10 / 9
THEME = [(0, G_, 0.5), (0.5, P_, 0.5), (1.0, D_, 0.9), (1.9, P_, 1.2)]          # EP01 opening phrase
RESOLVE = [(0, P_, 0.5), (0.5, G_, 0.5), (1.0, R_, 0.5), (1.5, S_, 1.6)]        # EP01 closing phrase
cyc = [SA * 1.5, SA * 2, SA * 2, SA]
def drone(a, b, step, gain):
    t, k = a, 0
    while t < b: add(mus, t, tanpura(cyc[k % 4]), gain); t += step; k += 1
gmus = np.zeros(N)
def level(a, b, g0, g1):
    i, j = int(a * SR), int(b * SR); gmus[i:j] = np.linspace(g0, g1, max(1, j - i))
# sparse drought and vow
drone(v1, T["rain"][0] + 3.0, 1.24, 1.0); level(v1, v1 + 2.5, 0, 0.55); level(v1 + 2.5, T["rain"][0] + 3.0, 0.55, 0.55)
# warmth after the harvest, through the departure
drone(T["rain"][0] + 3.0, T["arrive"][0] + 0.8, 0.62, 1.0); level(T["rain"][0] + 3.0, T["arrive"][0], 0.7, 0.7); level(T["arrive"][0], T["arrive"][0] + 0.8, 0.7, 0)
# the tree: very low under the care, gone before the objection
drone(T["arrive"][0], T["potset"][0], 1.24, 1.0); level(T["arrive"][0], T["arrive"][0] + 2, 0, 0.35); level(T["arrive"][0] + 2, T["choose"][0], 0.35, 0.35); level(T["choose"][0], T["potset"][0], 0.35, 0)
# the warm theme as the offering is served
drone(c1 - 0.3, T["bless"][1] + 0.5, 0.62, 1.0); level(c1 - 0.3, c1 + 1.5, 0, 0.6); level(c1 + 1.5, T["bless"][0], 0.6, 0.45); level(T["bless"][0], T["bless"][1] + 0.5, 0.45, 0)
flute(THEME, c1 + 0.6, 0.05)
# recalled in the dream
drone(d0 - 0.5, d0 + 10.0, 0.93, 1.0); level(d0 - 0.5, d0 + 1, 0, 0.45); level(d0 + 1, d0 + 9.2, 0.45, 0.45); level(d0 + 9.2, d0 + 10.0, 0.45, 0)
flute(THEME, d0 + 1.1, 0.035)
# recognition: a gentle lift that starts after the first "రాజన్నా" (never over it), the feeding theme recalled softly
r5a, r5b = T["R05"]
drone(T["recog"][0], r5b + 3.5, 0.93, 1.0)
level(T["recog"][0], r5a + 0.95, 0.0, 0.28)        # soft under his reaction
level(r5a + 0.95, r5b + 0.4, 0.28, 0.55)           # lifts between the two calls and after
level(r5b + 0.4, r5b + 4.5, 0.55, 0.0)             # carries under the morning line, then settles
flute(THEME, r5b + 0.15, 0.03)
# gentle under the feeding of the two
drone(T["feed2"][0] - 0.5, T["feed2"][1] + 0.5, 0.93, 1.0); level(T["feed2"][0] - 0.5, T["feed2"][0] + 0.5, 0, 0.4); level(T["feed2"][0] + 0.5, T["feed2"][1], 0.4, 0.4); level(T["feed2"][1], T["feed2"][1] + 0.5, 0.4, 0)
# resolved on the way home
h0 = T["home"][0] - 0.6
drone(cue("R1"), END, 0.62, 1.0); level(cue("R1"), cue("R1") + 2, 0, 0.45); level(cue("R1") + 2, h0, 0.45, 0.6); level(h0, END - 0.2, 0.6, 0.0)
flute(RESOLVE, h0 + 0.3, 0.045)
mus *= gmus
# v9: the in-house placeholder is replaced by "In Eternity We'll Meet" (Aakash Gandhi, YouTube Audio Library licence).
# The same level plan (gmus) is kept. The track only advances while music is playing, so each music passage continues
# the track where the last one left off; it is level-ridden so gmus alone sets how loud it sits.
trk = read(OUT / "music-compare/in-eternity.mp3")
active = gmus > 1e-4
tpos = np.cumsum(active) / SR + 2.0                       # skip the 2 s silent opening
idx = np.minimum((tpos * SR).astype(int), len(trk) - 1)
m = np.where(active, trk[idx], 0.0)
ride = np.sqrt(_ma(m ** 2, int(2.0 * SR))) + 1e-6
spk = np.sqrt((dia[np.abs(dia) > 0.01] ** 2).mean())
mus = m / ride * spk * 10 ** (-15 / 20) / 0.45 * gmus / 0.4   # gmus 0.45 = bed 22 dB under speech (0.4 undone below)
print("track used", round(tpos[active][-1] if active.any() else 0, 1), "s of", round(len(trk) / SR, 1))

# duck music and ambience whenever a voice is speaking (gate with fast attack, slow release)
lev = np.sqrt(box(dia ** 2, 20)); gate = (lev > 10 ** (-48 / 20)).astype(float)
hold = int(0.25 * SR); g2 = _ma(gate, hold) > 0          # bridge short gaps between words
gate = g2.astype(float); g = np.zeros_like(gate); acc = 0.0
att, rel = 1 - np.exp(-1 / (0.05 * SR)), 1 - np.exp(-1 / (0.45 * SR))
idx = np.flatnonzero(np.diff(gate) != 0)                                          # smooth only the edges for speed
g = gate.copy()
g = _ma(_ma(g, int(0.12 * SR)), int(0.12 * SR))
soft = np.clip((np.arange(len(g)) / SR - (T["R05"][0] + 0.95)) / 1.5, 0, 1) * (np.arange(len(g)) / SR < T["R05"][1] + 6.0)
duck_m = 1 - (0.85 - 0.13 * soft) * g; duck_a = 1 - 0.65 * g
mix = dia * 1.0 + amb * duck_a * 0.9 + mus * duck_m * 0.4
mix = mix[: int(END * SR)]
tmp = OUT / "mix-v9.f32"; mix.astype(np.float32).tofile(tmp)
wav = OUT / "mix-v9.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(tmp),
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), str(wav)], check=True); tmp.unlink()
for name, sig in (("stem9-dialogue", dia), ("stem9-ambience", amb * duck_a * 0.9), ("stem9-music", mus * duck_m * 0.4)):
    p = OUT / f"{name}.f32"; sig[: int(END * SR)].astype(np.float32).tofile(p)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(p), str(OUT / f"{name}.wav")], check=True); p.unlink()
out = OUT / "rajanna-rough-cut-v9.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "25", "-i", str(OUT / "tmp8/seq/%06d.jpg"), "-i", str(wav),
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{END}", str(out)], check=True)
print(out)
