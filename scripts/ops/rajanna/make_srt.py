"""Telugu subtitles for Rajanna v9 from the locked script, timed to the takes as placed in the film (edl-v8; v9 shares it).
Each take's text is split into short cues; times are shared out by characters over the speech, then snapped to the
take's own pauses. Bracketed voice directions are dropped."""
import json, re, subprocess, pathlib, numpy as np
EP = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam"; REC = EP / "recording"
E = json.load(open(EP / "rough-cut/edl-v8.json"))
L = json.load(open(REC / "lines.json")); L = {x["id"]: x["text"] for x in (L if isinstance(L, list) else L["lines"])}
TEXT = dict(L)
TEXT["S00-opening-reuse"] = "బాపూ… అది వేములాడ రాజన్నకు గదా!"
TEXT["O04-dream-reuse"] = "రామయ్యా… అన్నం పెట్టినవ్. నీళ్లు తాగించినవ్. పక్కన కూసోని తినిపించినవ్. ఇంకా మొక్కు తీరలేదంటవేంది?"
def take_text(take): return re.sub(r"\[[^\]]*\]\s*", "", TEXT[take.split("/")[-1]]).strip()
MAXL = 40
def chunks(text):
    parts = [p.strip() for p in re.split(r"(?<=[.?!])\s+", text) if p.strip()]
    out = []
    for p in parts:
        while len(p) > 2 * MAXL:                                  # split long sentences at a comma, ellipsis or word
            cut = max(p.rfind(", ", 0, 2 * MAXL), p.rfind("… ", 0, 2 * MAXL))
            if cut < MAXL // 2: cut = p.rfind(" ", 0, int(1.3 * MAXL))
            out.append(p[:cut + 1].strip()); p = p[cut + 1:].strip()
        out.append(p)
    return out
def two_lines(s):
    if len(s) <= MAXL: return s
    mid = len(s) // 2; i = min((k for k in range(len(s)) if s[k] == " "), key=lambda k: abs(k - mid), default=None)
    return s if i is None else s[:i] + "\n" + s[i + 1:]
def pauses(path):
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    w = 160; e = np.array([np.sqrt((a[i:i + w] ** 2).mean()) for i in range(0, len(a) - w, w)]) + 1e-9
    db = 20 * np.log10(e); on = db > db.max() - 35
    idx = np.flatnonzero(on); s0, s1 = idx[0] * 0.01, (idx[-1] + 1) * 0.01
    ps, k = [], idx[0]
    while k < idx[-1]:
        if not on[k]:
            j = k
            while j < len(on) and not on[j]: j += 1
            if (j - k) * 0.01 >= 0.12: ps.append((k * 0.01, j * 0.01))
            k = j
        else: k += 1
    return s0, s1, ps
def timed(take):
    cs = chunks(take_text(take))
    if take.startswith("S00"): cs = ["బాపూ…", "అది వేములాడ రాజన్నకు గదా!"]   # the tree scene repeats only the second half
    s0, s1, ps = pauses(REC / f"{take}.mp3")
    speech = (s1 - s0) - sum(b - a for a, b in ps)
    def at_speech(x):                                             # speech-time offset -> take time, skipping pauses
        t = s0
        for a, b in ps:
            if t + x <= a: break
            x -= (a - t); t = b
        return t + x
    n = sum(len(c) for c in cs); acc = 0; bounds = [s0]
    for c in cs[:-1]:
        acc += len(c); t = at_speech(speech * acc / n)
        near = [((a + b) / 2, abs((a + b) / 2 - t)) for a, b in ps if abs((a + b) / 2 - t) < 0.6]
        bounds.append(min(near, key=lambda z: z[1])[0] if near else t)
    bounds.append(s1)
    return [(cs[i], bounds[i], bounds[i + 1]) for i in range(len(cs))]
cues = []
segs = {}
for sid, take, a, b, start in E["says"]: segs.setdefault(take, []).append((a, b, start))
segs.setdefault("S00-opening-reuse", []).append((0.0, 3.4, 0.25 - 0.0))   # the opening (son's take at 0.25 s)
for take, sl in segs.items():
    for text, ta, tb in timed(take):
        for a, b, start in sl:
            mid = (ta + tb) / 2
            if a - 0.05 <= mid <= b + 0.05:
                fa = start + max(ta, a) - a; fb = start + min(tb, b) - a
                cues.append([round(fa, 2), round(fb, 2), text])
cues.sort()
for i, c in enumerate(cues):                                      # readable minimum, never overlapping the next
    nxt = cues[i + 1][0] - 0.05 if i + 1 < len(cues) else c[1] + 1.0
    c[1] = min(max(c[1] + 0.25, c[0] + 1.0), nxt)
def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")
srt = "\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{two_lines(t)}\n" for i, (a, b, t) in enumerate(cues))
(EP / "release/rajanna-annam-telugu.srt").write_text(srt, encoding="utf-8")
print(len(cues), "cues"); print(srt[:1200])
