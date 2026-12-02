"""Rough cut v4 (tighter comparison cut) of రాజన్నకు పెట్టిన అన్నం.

Narration that repeats the picture is dropped; actions run under the words; no default gaps between
scenes; direct cuts, with dissolves only for time passing and the dream; three deliberate pauses
(the boy's objection, choosing the offering, recognition after the dream). No new generation.
python3 scripts/ops/rajanna/rough_cut_v4.py && python3 scripts/ops/rajanna/sound_v4.py
"""
import json, shutil, subprocess, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = pathlib.Path(__file__).resolve().parents[3]
EP = ROOT / "episodes/ep-rajanna-annam"
ST, CL, REC = EP / "stills", EP / "clips", EP / "recording"
OUT = EP / "rough-cut"
TMP = OUT / "tmp4"; shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir()
FPS, W, H = 25, 1920, 1080
M = json.load(open(REC / "measure.json"))
FONT = ROOT / "assets/fonts/NotoSansTelugu_700Bold.ttf"
def tail_trim(take):
    m = M[take]; end = m["dur"]
    if m["pauses"] and m["pauses"][-1][1] >= m["dur"] - 0.1: end = m["pauses"][-1][0]
    return end

# ("fixed", id, s) | ("hold", id, s) | ("say", id, take, in, out|None, gap)   gap < 0 = starts over the previous item
SEQ = [
 ("fixed", "open", 7.16),
 ("say", "NA", "NA", 0, None, -0.25),            # over the end of the title
 ("say", "R01", "R01", 0, None, 0.45),           # NB dropped: the picture shows him praying at dusk
 ("hold", "rain", 4.60),                         # NC sc4 dropped: rain, work, harvest are seen
 ("say", "NC2", "NC", 8.78, 15.59, -0.20),       # first sentence dropped (cooking is seen); the reserved pot is told
 ("say", "NC3", "NC", 16.00, None, 0.25),
 ("hold", "leave", 0.60),
 ("hold", "arrive", 2.20),                       # ND dropped: the stop under the tree and the old man are seen
 ("say", "O01", "O01", 0, None, 0.00),
 ("hold", "care", 11.00),                        # NE handing over, trembling, feeding, water: seen, not told
 ("say", "NE1", "NE", 14.25, 17.95, -0.35),      # still hungry
 ("say", "NE2", "NE", 20.50, 22.30, 0.20),       # only the offering is left
 ("hold", "choose", 1.70),                       # PAUSE 2: he chooses the offering
 ("hold", "potset", 1.30),
 ("say", "S00", "S00-opening-reuse", 0.95, None, 0.00),   # shortened repeat: from అది
 ("hold", "objection", 2.00),                    # PAUSE 1: the boy's objection lands
 ("say", "R02", "R02", 0, None, 0.15),
 ("hold", "serve", 4.30),
 ("hold", "boy", 1.00),
 ("say", "O02", "O02", 0, None, 0.25),           # NF dropped: he is seen eating
 ("say", "R03", "R03", 0, None, 0.30),
 ("hold", "smile", 0.45),
 ("say", "O03", "O03", 0, None, 0.00),
 ("hold", "bless", 0.90),
 ("say", "NG1", "NG", 0, 3.60, 0.10),            # arrival at Vemulawada (the place is not otherwise named)
 ("hold", "enter", 2.40),                        # looking at the empty pot, walking in: seen
 ("say", "R04", "R04", 0, None, 0.10),
 ("hold", "sanctum", 0.40),
 ("say", "NH2", "NH", 4.60, None, 0.30),         # only "a voice in the dream"; sleeping is seen
 ("hold", "lamp", 0.60),
 ("say", "DREAM", "O04-dream-reuse", 0, None, 0.10),
 ("hold", "dreamend", 0.70),
 ("hold", "wake", 2.25),                         # NI dropped: the waking is seen
 ("hold", "recog", 1.90),                        # PAUSE 3: recognition
 ("say", "R05", "R05", 0, None, 0.00),
 ("say", "R06", "R06", 0, None, 0.70),           # NJ dropped: dawn, the empty pot, waking the boy are seen
 ("hold", "feed2", 3.60),                        # NK dropped: the feeding of the two is seen, held clear
 ("say", "S01", "S01", 0, None, 0.35),           # "on the way home the boy asked" dropped: seen
 ("say", "R07", "R07", 0, None, 0.45),           # NL dropped: the smile is seen
 ("hold", "home", 2.20),
 ("hold", "title", 2.00),
]
T = {}; t = 0.0; SAYS = []
for it in SEQ:
    if it[0] in ("fixed", "hold"): T[it[1]] = (t, t + it[2]); t += it[2]
    else:
        _, iid, take, a, b, gap = it; t += gap
        b = tail_trim(take) if b is None else b
        T[iid] = (t - a, t + (b - a)); SAYS.append((iid, take, a, b, t)); t += b - a
END = round(t, 2)
def at(i, x=0.0): return T[i][0] + x
def st(i): return T[i][0]
def sa(i):                                   # film start of a say item
    return [s[4] for s in SAYS if s[0] == i][0]

# (start, kind, source, opts)   opts: zoom, crop, in/out/speed for clips, dis = dissolve seconds into this shot
CUES = [
 (0.0, "open", None, {}),
 (T["open"][1] - 0.05, "still", "V1-fix", {"dis": 0.8}),                    # months earlier: time passes
 (at("NA", 4.95), "still", "V2", {}),
 (sa("R01") - 0.45, "still", "V3-fix", {"zoom": 1.10, "dis": 0.6}),        # dusk
 (st("rain"), "still", "H1-fix", {"dis": 0.5}),                              # rain
 (st("rain") + 1.45, "still", "H2-fix", {"dis": 0.5}),                       # weeks of work
 (st("rain") + 3.00, "still", "H3", {"dis": 0.5}),                           # harvest
 (sa("NC2") + 0.25, "still", "K1-fix", {"dis": 0.5}),                        # that night
 (sa("NC2") + 1.30, "still", "K2", {"zoom": 1.10}),
 (sa("NC3") - 0.15, "still", "D1", {"dis": 0.6}),                            # next dawn
 (st("arrive"), "still", "T4", {"dis": 0.7}),                                # by midday
 (st("arrive") + 1.20, "still", "T5", {}),
 (sa("O01") - 0.20, "still", "T6", {}),
 (st("care"), "still", "T7", {}),                                            # the bundle handed over
 (st("care") + 1.70, "clip", "C2.mp4", {"in": 0.0, "out": 4.4}),             # tries to eat, hands tremble
 (st("care") + 5.70, "clip", "C3.mp4", {"in": 0.2, "out": 3.6}),             # one mouthful
 (st("care") + 9.10, "still", "T9b", {}),                                    # water
 (sa("NE1") - 0.15, "still", "T5", {"zoom": 1.12}),
 (sa("NE2") - 0.30, "still", "T10p-from-T4", {"zoom": 1.08}),
 (st("choose"), "still", "T10", {}),
 (st("choose") + 0.90, "still", "T5", {"crop": (680, 560, 1000), "zoom": 1.05}),
 (st("potset"), "still", "O1-v2", {}),
 (st("potset") + 0.75, "still", "O3-v2", {"zoom": 1.06}),
 (sa("S00"), "still", "O2-v2", {}),
 (st("objection"), "still", "O4-v2", {"zoom": 1.05}),
 (st("objection") + 1.00, "still", "O1-v2", {"crop": (860, 880, 1350), "zoom": 1.04}),
 (sa("R02"), "clip", "ACT-B-reply.mp4", {"in": 0.0, "out": 2.8}),
 (sa("R02") + 2.80, "still", "T10d", {"crop": (2200, 600, 720), "zoom": 1.03}),
 (sa("R02") + 3.80, "clip", "ACT-B-reply.mp4", {"in": 3.8, "out": 5.0}),
 (sa("R02") + 5.00, "clip", "C1.mp4", {"in": 0.6, "out": 5.04}),             # the cover comes off under his last word
 (st("boy"), "still", "T10d", {"crop": (2190, 700, 950), "zoom": 1.04}),
 (sa("O02") - 0.25, "still", "T11", {}),
 (st("smile"), "still", "T12", {"zoom": 1.0001}),
 (sa("O03"), "clip", "ACT-C-blessing.mp4", {"in": 0.0, "out": 3.0}),
 (sa("NG1") - 0.10, "still", "E1-fix", {"dis": 0.7}),                        # evening
 (st("enter"), "still", "E2-fix", {}),
 (st("enter") + 1.30, "still", "E1-push", {"zoom": 1.15}),
 (st("enter") + 2.00, "still", "E3b", {}),
 (sa("NH2") - 0.60, "still", "N1", {"dis": 0.7}),                            # night
 (st("lamp") - 0.20, "still", "N2", {"zoom": 1.10}),
 (sa("DREAM") - 0.10, "dream", "N1", {"dis": 0.5}),
 (st("wake"), "clip", "C4.mp4", {"in": 2.75, "out": 5.0}),
 (st("recog"), "recog", "W1", {}),
 (sa("R05") - 0.20, "still", "W2-fix", {}),
 (sa("R06") - 0.70, "still", "W3", {}),
 (st("feed2"), "still", "W4", {"zoom": 1.10}),
 (sa("S01") - 0.35, "still", "R1", {"dis": 0.6}),                            # the way home
 (sa("R07") - 0.30, "still", "R2-fix", {}),
 (st("home") - 0.60, "clip", "C5.mp4", {"in": 0.0, "out": 2.8, "speed": 1.0}),   # the cart rolls under his last words
 (st("title"), "card", "రాజన్నకు పెట్టిన అన్నం", {"dis": 0.6}),
]
CUES.sort(key=lambda c: c[0])
d0 = sa("DREAM")
MEM = [(d0 + 1.10, d0 + 2.62, "clip", "C1.mp4", 2.55, 4.85), (d0 + 2.62, d0 + 4.14, "still", "T9b", None, None),
       (d0 + 4.14, d0 + 6.58, "clip", "C3.mp4", 0.55, 3.0), (d0 + 6.58, d0 + 9.10, "still", "T12", None, None)]
RECOG = (st("recog") + 0.35, st("recog") + 1.45, "T12")
def fit(im, crop=None, over=1.15):
    if crop:
        cx, cy, w = crop; h = w * 9 / 16
        x0 = min(max(cx - w / 2, 0), im.width - w); y0 = min(max(cy - h / 2, 0), im.height - h)
        im = im.crop((x0, y0, x0 + w, y0 + h))
    w, h = im.size; tw = round(h * 16 / 9)
    if tw <= w: x = (w - tw) // 2; im = im.crop((x, 0, x + tw, h))
    else: th = round(w * 9 / 16); y = (h - th) // 2; im = im.crop((0, y, w, y + th))
    return im.resize((round(W * over), round(H * over)), Image.LANCZOS)
_cache = {}
def load(name, crop=None):
    k = (name, crop)
    if k not in _cache: _cache[k] = fit(Image.open(ST / f"{name}.png").convert("RGB"), crop)
    return _cache[k]
def kb(base, u, zoom):
    u = u * u * (3 - 2 * u); z = 1 + (zoom - 1) * u
    bw, bh = base.size; cw, ch = W * 1.15 / z, H * 1.15 / z
    x, y = (bw - cw) / 2, (bh - ch) / 2
    return base.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)
def vframes(path, t_in, t_out, speed=1.0):
    d = TMP / f"v_{path.stem}_{t_in}_{speed}"
    if not d.exists():
        d.mkdir(); vf = (f"setpts=PTS/{speed}," if speed != 1 else "") + f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t_in}", "-t", f"{t_out - t_in}", "-i", str(path), "-vf", vf, "-q:v", "3", str(d / "%05d.jpg")], check=True)
    return sorted(d.glob("*.jpg"))
def vframe_at(frames, i): return Image.open(frames[min(i, len(frames) - 1)]).convert("RGB")

YY, XX = np.mgrid[0:H, 0:W]
def window_mask(cx, cy, rx, ry, feather):
    r = np.sqrt(((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2)
    return np.clip((1 - r) / feather, 0, 1)
WINS = {"dream": (0.61, 0.36), "recog": (0.27, 0.34)}   # window centres: above the sleeper; empty wall left of the waking man
SIZE = {"dream": (0.34, 0.37, 0.30), "recog": (0.30, 0.33, 0.35)}         # rx, ry, feather: dream window enlarged
MASKS = {k: window_mask(W * x, H * y, W * SIZE[k][0], H * SIZE[k][1], SIZE[k][2]) for k, (x, y) in WINS.items()}   # soft ovals, no border
def memory_look(im):
    im = ImageEnhance.Color(im).enhance(0.75); im = ImageEnhance.Brightness(im).enhance(1.06)
    warm = Image.new("RGB", im.size, (255, 214, 160)); return Image.blend(im, warm, 0.12)
def composite(base, mem, alpha, where="dream"):
    if mem is None or alpha <= 0: return base
    rx, ry = (int(W * 0.70), int(H * 0.76)) if where == "dream" else (int(W * 0.62), int(H * 0.68))
    m = memory_look(mem.resize((rx, ry), Image.BILINEAR))
    cx, cy = WINS[where]
    canvas = Image.new("RGB", (W, H)); canvas.paste(m, (int(W * cx - rx / 2), int(H * cy - ry / 2)))
    a = (MASKS[where] * alpha * (0.97 if where == "dream" else 0.92))[..., None]   # dream memories more opaque
    out = np.asarray(base, np.float32) * (1 - a) + np.asarray(canvas, np.float32) * a
    return Image.fromarray(out.astype(np.uint8))

def mem_frame(spec, tt):
    s, e, kind, src, i0, i1 = spec
    if kind == "still":
        return kb(load(src), (tt - s) / (e - s), 1.06)
    frames = vframes(CL / src, i0, i1)
    k = int((tt - s) / (e - s) * (len(frames) - 1))
    return vframe_at(frames, k)

def card(text, i, n):
    f = ImageFont.truetype(str(FONT), 92, layout_engine=ImageFont.Layout.RAQM)
    a = max(0.0, min(1.0, i / 10, (n - 1 - i) / 12)); c = int(235 * a)
    im = Image.new("RGB", (W, H)); ImageDraw.Draw(im).text((W / 2, H / 2), text, font=f, fill=(c, int(c * .86), int(c * .6)), anchor="mm")
    return im


# ------------------------------------------------------------------ render (direct cuts; dissolves only where marked)
open_frames = vframes(EP / "opening-test/opening-test-v3.mp4", 0, 7.2)
def frame(j, i, n):
    t0, kind, src, o = CUES[j]; tt = t0 + i / FPS; u = min(1.0, i / max(n - 1, 1))
    if kind == "open": return vframe_at(open_frames, i)
    if kind == "still": return kb(load(src, o.get("crop")), u, o.get("zoom", 1.06))
    if kind == "clip": return vframe_at(vframes(CL / src, o["in"], o["out"], o.get("speed", 1.0)), i)
    if kind == "card": return card(src, min(i, n - 1), n + 10)
    im = kb(load(src), u, 1.04)
    specs = MEM if kind == "dream" else [(RECOG[0], RECOG[1], "still", RECOG[2], None, None)]
    for sp in specs:
        s, e = sp[0], sp[1]
        if s - 0.30 <= tt <= e + 0.30:
            a = max(0, min(1, (tt - (s - 0.30)) / 0.45, ((e + 0.30) - tt) / 0.45))
            im = composite(im, mem_frame(sp, min(max(tt, s), e)), a, kind)
    return im
seq = TMP / "seq"; seq.mkdir(); k = 0; cuts = []
spans = []
for j, c in enumerate(CUES):
    t1 = CUES[j + 1][0] if j + 1 < len(CUES) else END
    spans.append((round(c[0] * FPS), round(t1 * FPS)))
for j, (t0, kind, src, o) in enumerate(CUES):
    f0, f1 = spans[j]; n = f1 - f0; assert n > 0, (kind, src, t0)
    nd = int(o.get("dis", 0) * FPS) if j else 0
    pf0, pf1 = spans[j - 1] if j else (0, 0)
    cuts.append((round(t0, 2), round(n / FPS, 2), kind, src, o.get("dis", 0)))
    for i in range(n):
        im = frame(j, i, n)
        if i < nd:                                   # dissolve from the outgoing shot
            prev = frame(j - 1, (pf1 - pf0) + i, pf1 - pf0)
            im = Image.blend(prev, im, (i + 1) / (nd + 1))
        im.save(seq / f"{k:06d}.jpg", quality=88); k += 1
json.dump({"end": END, "times": {a: [round(b[0], 2), round(b[1], 2)] for a, b in T.items()}, "cuts": cuts,
           "says": [(i, tk, a, b, round(x, 2)) for i, tk, a, b, x in SAYS], "memories": MEM, "recog": RECOG},
          open(OUT / "edl-v4.json", "w"), ensure_ascii=False, indent=1)
print("pictures", k / FPS, "s", len(cuts), "shots; end", END)
