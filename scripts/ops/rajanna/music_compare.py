"""Three versions of the v8 prayer-dream-recognition section, one per shortlisted Audio Library track.
Picture and dialogue are identical in all three (same stems, one fixed master gain, no per-version loudnorm).
Music: level-riding so each track sits at the same bed level, dipped under speech, rising gently only after
the first whispered "రాజన్నా"."""
import subprocess, json, numpy as np, pathlib
RC = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam/rough-cut"
SR = 48000; A, D = 114.6, 35.0                       # section start and length in the film
E = json.load(open(RC / "edl-v8.json")); S = {s[0]: s for s in E["says"]}
def rd(p, ss=0.0, t=None, sr=SR):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def ma(x, n):
    c = np.cumsum(np.r_[0, x]); n = max(1, int(n)); y = (c[n:] - c[:-n]) / n
    return np.r_[np.full(n // 2, y[0]), y, np.full(len(x) - len(y) - n // 2, y[-1])]
N = int(D * SR); t = np.arange(N) / SR + A
dia = rd(RC / "stem8-dialogue.wav", A, D)[:N]; amb = rd(RC / "stem8-ambience.wav", A, D)[:N]
v8 = rd(RC / "rajanna-rough-cut-v8.mp4", A, D)[:N]
# speech gate, as in the film mix
lev = np.sqrt(ma(dia ** 2, 0.02 * SR)); g = (lev > 10 ** (-48 / 20)).astype(float)
g = (ma(g, 0.25 * SR) > 0).astype(float); g = ma(ma(g, 0.12 * SR), 0.12 * SR)
duck = 1 - 0.85 * g
soft = np.clip((np.arange(N) / SR + A - (S['R05'][-1] + 0.95)) / 1.5, 0, 1)   # after the first word the dip relaxes from -16 to -11 dB
duck = 1 - (0.85 - 0.13 * soft) * g
# one fixed master gain for every version: matches the film's speech level in this section
sp = g > 0.9; G = np.sqrt((v8[sp] ** 2).mean() / (dia[sp] ** 2).mean())
G = min(G, 10 ** (-2.0 / 20) / np.abs(dia + amb).max()) * 10 ** (3.0 / 20)   # film loudness (about -16.7 LUFS)
# the shared voice+ambience bed is limited once (identical in every version); music is added after
base = (dia + amb) * G; pb = RC / "music-compare/base.f32"; base.astype(np.float32).tofile(pb)
base = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(pb),
        "-af", "alimiter=limit=0.79:attack=2:release=60:level=disabled", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
        capture_output=True, check=True).stdout, np.float32).astype(np.float64)[:N]; pb.unlink()
# bed level (dB re speech RMS) and the lift after the first "రాజన్నా"
r5a = S["R05"][-1]; first_end = r5a + 0.95          # first word ends about 0.93 s into the whispered take
spk = np.sqrt((dia[sp] ** 2).mean())
def bed_db(tt):
    if tt < A + 1.0: return -60 + 38 * (tt - A) / 1.0  # fade in over 1 s to -22
    if tt < first_end - 3.0: return -22.0
    if tt < first_end: return -22.0 - 3.0 * (tt - (first_end - 3.0)) / 3.0   # eases back under his reaction
    if tt < first_end + 2.5: return -25.0 + 9.0 * (tt - first_end) / 2.5      # the lift, after the first రాజన్నా
    if tt < A + D - 1.5: return -16.0
    return -16.0 - 40 * (tt - (A + D - 1.5)) / 1.5
bed = 10 ** (np.array([bed_db(x) for x in t[::480]]) / 20); bed = np.repeat(bed, 480)[:N] * spk
TRACKS = [("lotus-pond", "Lotus Pond (Aakash Gandhi)", 0.0), ("in-eternity", "In Eternity We'll Meet (Aakash Gandhi)", 2.0),
          ("river-ganga", "Dreams Of River Ganga (Hanu Dixit)", 0.0)]
out = {}
for key, name, off in TRACKS:
    m = rd(RC / f"music-compare/{key}.mp3", off, D + 1)[:N]
    if len(m) < N: m = np.r_[m, np.zeros(N - len(m))]
    ride = np.sqrt(ma(m ** 2, 2.0 * SR)) + 1e-6          # slow level riding: same bed level whatever the track does
    mus = m / ride * bed * duck
    mix = base + mus * G
    pk = np.abs(mix).max()
    p = RC / f"music-compare/{key}.f32"; mix.astype(np.float32).tofile(p)
    o = RC / f"music-compare/section-{key}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(A), "-t", str(D), "-i", str(RC / "rajanna-rough-cut-v8.mp4"),
                    "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(p), "-map", "0:v", "-map", "1:a",
                    "-vf", f"fade=t=out:st={D - 0.5}:d=0.5", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-c:a", "aac", "-b:a", "192k", "-ac", "2", str(o)], check=True); p.unlink()
    out[key] = (o.name, round(20 * np.log10(pk), 1))
    w = SR // 2; mm = mus * G
    print(key, ' '.join(f'{A + i*0.5:.1f}:{20*np.log10(np.sqrt((mm[i*w:(i+1)*w]**2).mean())+1e-9):.0f}' for i in range(48, 65)))
print("master gain", round(G, 3), out)
