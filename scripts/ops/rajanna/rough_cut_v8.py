"""Rough cut v8 of రాజన్నకు పెట్టిన అన్నం: the full v3 story and narration, paced continuously.

No dead time between scenes: narration starts as the picture changes and runs across cuts; silent holds,
black gaps and long fades removed; brief pauses only for the boy's objection and the dream revelation.
Pauses inside the narration takes are tightened (never into a word or breath); dialogue is untouched.
The title sits over the first story image while "కొన్ని నెలల ముందు…" begins. No new generation.
python3 scripts/ops/rajanna/rough_cut_v5.py && python3 scripts/ops/rajanna/sound_v5.py
"""
import json, shutil, subprocess, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = pathlib.Path(__file__).resolve().parents[3]
EP = ROOT / "episodes/ep-rajanna-annam"
ST, CL, REC = EP / "stills", EP / "clips", EP / "recording"
OUT = EP / "rough-cut"
TMP = OUT / "tmp8"; shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir()
FPS, W, H = 25, 1920, 1080
M = json.load(open(REC / "measure.json"))
FONT = ROOT / "assets/fonts/NotoSansTelugu_700Bold.ttf"
SR = 48000

# ------------------------------------------------------------------ tighten pauses inside narration takes
NARR = ["NA", "NB", "NC", "ND", "NE", "NF", "NG", "NH", "NI", "NJ", "NK", "NL"]
TIGHT = REC / "tight"; TIGHT.mkdir(exist_ok=True)
CUTS = {}                                   # take -> removed (start, end) intervals in original time
def readwav(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
for tk in NARR:
    m = M[tk]; x = readwav(REC / f"{tk}.mp3"); rem = []
    for s, e in m["pauses"]:
        if s <= 0.01 or e >= m["dur"] - 0.1: continue           # leading and trailing silence handled elsewhere
        if e - s > 0.32:                                          # keep 0.14 s after the word and 0.16 s before the next
            rs, re_ = s + 0.14, e - 0.16
            if re_ - rs > 0.02: rem.append((round(rs, 3), round(re_, 3)))
    CUTS[tk] = rem
    out = []; last = 0; xf = int(0.01 * SR)
    for rs, re_ in rem:
        a, b = int(rs * SR), int(re_ * SR)
        seg = x[last:a].copy()
        if out and len(seg) > xf:                                 # 10 ms crossfade at each splice
            fade = np.linspace(0, 1, xf); prev = out[-1]
            prev[-xf:] = prev[-xf:] * (1 - fade) + seg[:xf] * fade; seg = seg[xf:]
        out.append(seg); last = b
    out.append(x[last:])
    y = np.concatenate(out).astype(np.float32)
    p = TIGHT / f"{tk}.f32"; y.tofile(p)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(p), "-b:a", "192k", str(TIGHT / f"{tk}.mp3")], check=True); p.unlink()
def warp(tk, t):
    if tk not in CUTS: return t
    return t - sum(min(max(t - rs, 0), re_ - rs) for rs, re_ in CUTS[tk])
def tail_trim(take):
    m = M[take]; end = m["dur"]
    if m["pauses"] and m["pauses"][-1][1] >= m["dur"] - 0.1: end = m["pauses"][-1][0]
    return end

# ("fixed", id, s) | ("hold", id, s) | ("say", id, take, in, out|None, gap)   (times in ORIGINAL take time)
SEQ = [
 ("fixed", "open", 5.96),                        # opening without its black title card
 ("say", "NA", "NA", 0, None, 0.10),             # title over the first story image as this begins
 ("say", "NB", "NB", 0, None, 0.25),
 ("say", "R01", "R01", 0, None, 0.30),
 ("hold", "dusk", 0.30),
 ("hold", "rain", 0.0),
 ("say", "NC1", "NC", 0, 5.74, 0.05),
 ("say", "NC2", "NC", 5.74, 15.82, 0.15),
 ("say", "NC3", "NC", 15.82, None, 0.15),
 ("hold", "leave", 0.50),
 ("hold", "arrive", 0.0),
 ("say", "ND", "ND", 0, None, 0.10),
 ("say", "O01", "O01", 0, None, 0.30),
 ("hold", "care", 0.0),
 ("say", "NE", "NE", 0, None, 0.25),
 ("hold", "choose", 0.0),
 ("hold", "potset", 0.30),
 ("say", "S00", "S00-opening-reuse", 0.95, None, 0.00),   # the repeat starts at అది
 ("hold", "objection", 1.60),                    # brief pause 1: the objection lands
 ("say", "R02", "R02", 0, None, 0.10),
 ("hold", "serve", 3.30),                        # C1: string out, cover off, rice served (action)
 ("hold", "boy", 0.60),
 ("say", "NF", "NF", 0, None, 0.00),
 ("say", "O02", "O02", 0, None, 0.35),
 ("say", "R03", "R03", 0, None, 0.30),
 ("hold", "smile", 0.30),
 ("say", "O03", "O03", 0, None, 0.00),
 ("hold", "bless", 0.90),
 ("say", "NG", "NG", 0, None, 0.10),
 ("hold", "enter", 0.0),
 ("say", "R04", "R04", 0, None, 0.30),
 ("hold", "sanctum", 0.30),
 ("say", "NH", "NH", 0, None, 0.10),
 ("hold", "lamp", 0.40),
 ("say", "DREAM", "O04-dream-reuse", 0, None, 0.10),
 ("hold", "dreamend", 0.50),
 ("hold", "wake", 0.0),
 ("say", "NI", "NI", 0, None, 0.00),
 ("hold", "recog", 1.40),                        # brief pause 2: the revelation
 ("say", "R05", "R05-joyful-trim", 0, 3.06, 0.00),
 ("hold", "tears", 0.20),
 ("say", "NJ", "NJ", 0, None, 0.20),
 ("say", "R06", "R06", 0, None, 0.30),
 ("say", "NK1", "NK", 0, 4.96, 0.25),           # the whole feeding sentence stays on the feeding
 ("hold", "feed2", 0.60),                        # the food has reached both
 ("say", "NK2", "NK", 4.96, None, 0.05),         # "on the way back the son asked"
 ("say", "S01", "S01", 0, None, 0.30),
 ("say", "NL", "NL", 0, None, 0.30),
 ("say", "R07", "R07", 0, None, 0.25),
 ("hold", "home", 2.00),
 ("hold", "title", 2.00),
]
T = {}; TAKE = {}; t = 0.0; SAYS = []
for it in SEQ:
    if it[0] in ("fixed", "hold"): T[it[1]] = (t, t + it[2]); t += it[2]
    else:
        _, iid, take, a, b, gap = it; t += gap
        b = tail_trim(take) if b is None else b
        wa, wb = warp(take, a), warp(take, b)
        tk = f"tight/{take}" if take in CUTS else take
        T[iid] = (t - wa, t + (wb - wa)); TAKE[iid] = take
        SAYS.append((iid, tk, round(wa, 3), round(wb, 3), t)); t += wb - wa
END = round(t, 2)
def at(i, x=0.0): return T[i][0] + warp(TAKE.get(i, ""), x)     # x = ORIGINAL take time (word marks)
def st(i): return T[i][0]
def sa(i): return [s[4] for s in SAYS if s[0] == i][0]

CUES = [
 (0.0, "open", None, {}),
 (T["open"][1], "still", "TITLE-candidate-EP03-S06", {"title": True, "zoom": 1.04}),   # title over the EP03 temple tank (approved)
 (T["open"][1] + 2.80, "still", "V1-fix", {}),                                          # title gone: the story continues on V1
 (at("NA", 4.95), "still", "V2", {}),
 (sa("NB") - 0.10, "still", "V3-fix", {"zoom": 1.10, "dis": 0.3}),
 (at("NC1", 0.0) - 0.05, "still", "H1-fix", {"dis": 0.3}),
 (at("NC1", 1.15), "still", "H2-fix", {}),
 (at("NC1", 3.60), "still", "H3", {}),
 (at("NC2", 5.74), "still", "K1-fix", {}),
 (at("NC2", 8.60), "still", "K2", {"zoom": 1.10}),
 (at("NC3", 15.82), "still", "D1", {"dis": 0.3}),
 (sa("ND") - 0.10, "still", "T4", {"dis": 0.3}),
 (at("ND", 4.80), "still", "T5", {}),
 (sa("O01") - 0.20, "still", "T6", {}),
 (sa("O01"), "clip", "ACT-O01-oldman.mp4", {"in": 0.0, "out": 4.0}),          # lip sync, clip time = take time
 (at("NE", 0.00), "still", "T7", {}),
 (at("NE", 3.12), "clip", "C2.mp4", {"in": 0.0, "out": 5.0}),
 (at("NE", 9.20), "clip", "C3.mp4", {"in": 0.0, "out": 3.52}),
 (at("NE", 12.72), "still", "T9b", {}),
 (at("NE", 14.29), "still", "T5", {"zoom": 1.12}),
 (at("NE", 18.40), "still", "T10p-from-T4", {"zoom": 1.08}),
 (at("NE", 22.76), "still", "T10", {}),
 (at("NE", 24.28), "still", "T5", {"crop": (680, 560, 1000), "zoom": 1.05}),
 (at("NE", 25.64), "still", "O1-v2", {}),
 (st("potset"), "still", "O3-v2", {"zoom": 1.06}),
 (sa("S00"), "clip", "ACT-A-boy.mp4", {"in": 0.95, "out": 2.85}),       # same lip-sync clip as the opening, from అది
 (sa("S00") + 1.90, "still", "O4-v2", {"zoom": 1.05}),                     # cut before his hand drops; గదా over Ramayya
 (st("objection") + 0.80, "still", "O1-v2", {"crop": (860, 880, 1350), "zoom": 1.04}),
 (sa("R02"), "clip", "ACT-B-reply.mp4", {"in": 0.0, "out": 2.8}),
 (sa("R02") + 2.80, "still", "T10d", {"crop": (2200, 600, 720), "zoom": 1.03}),
 (sa("R02") + 3.80, "clip", "ACT-B-reply.mp4", {"in": 3.8, "out": 4.9}),
 (sa("R02") + 4.90, "clip", "C1.mp4", {"in": 1.2, "out": 5.04}),           # starts under his last word
 (st("boy"), "still", "T10d", {"crop": (2190, 700, 950), "zoom": 1.04}),
 (sa("NF") - 0.05, "still", "T11", {}),                                     # he eats (rice in his hand)
 (sa("O02") - 1.10, "still", "T11-empty", {"zoom": 1.04}),                  # finished: empty leaf before ఏడికి పోతున్నరు
 (sa("O02"), "clip", "ACT-O02-oldman.mp4", {"in": 0.0, "out": 2.0}),         # his question, lip sync (crop of T11-empty)
 (sa("R03"), "clip", "ACT-O02-oldman.mp4", {"in": 1.92, "out": 2.0}),        # R03 audio runs on: the old man listening (held last frame, smiling)
 (sa("R03") + 2.10, "still", "T11-empty-leaf", {"zoom": 1.05}),             # then the empty leaf and empty pot
 (st("smile"), "still", "T12", {"zoom": 1.0001}),
 (sa("O03"), "clip", "ACT-C-blessing.mp4", {"in": 0.0, "out": 3.0}),
 (sa("NG") - 0.05, "still", "E1-fix", {"dis": 0.3}),
 (at("NG", 3.85), "still", "E2-fix", {}),
 (at("NG", 8.10), "still", "E1-push", {"zoom": 1.15}),
 (at("NG", 8.60), "still", "E3b", {}),                                       # facing the lit sanctum (established first)
 (at("NG", 9.50), "still", "E3-palms-detail", {"zoom": 1.04}),               # tight: palms joined (from E3, doorway and door frame excluded)
(sa("R04") + 1.20, "still", "E3b", {"zoom": 1.08}),                        # back to the wide for the rest of the prayer
 (sa("NH") - 0.05, "still", "N1", {"dis": 0.3}),
 (at("NH", 6.54), "still", "N2", {"zoom": 1.10}),
 (sa("DREAM") - 0.10, "dream", "N1", {"dis": 0.3}),
 (sa("NI") - 0.05, "clip", "C4.mp4", {"in": 2.75, "out": 5.0}),
 (st("recog"), "recog", "W1", {}),
 (sa("R05") - 0.20, "still", "W2-fix", {}),
 (sa("NJ") - 0.05, "still", "W3", {}),
 (sa("NK1") - 0.05, "still", "W4", {"zoom": 1.10}),
 (at("NK2", 4.96) - 0.05, "still", "R1", {"dis": 0.3}),
 (sa("S01"), "clip", "ACT-S01-boy.mp4", {"in": 0.0, "out": 5.0}),             # boy's question, lip sync (R1 crop)
 (sa("NL") - 0.05, "still", "R07-ramayya-R1crop", {"zoom": 1.0}),          # same light; holds into his reply
 (sa("R07"), "clip", "ACT-R07-ramayya.mp4", {"in": 0.0, "out": 7.0}),         # his reply, lip sync (R1 crop)
 (st("home") - 0.60, "clip", "C5.mp4", {"in": 0.0, "out": 2.6}),
 (st("title"), "endtitle", "C5.mp4", {}),                                   # title over the cart at sunset, no black
]
CUES.sort(key=lambda c: c[0])
d0 = sa("DREAM")
MEM = [(d0 + 1.10, d0 + 2.62, "clip", "C1.mp4", 2.55, 4.85), (d0 + 2.62, d0 + 4.14, "still", "T9b", None, None),
       (d0 + 4.14, d0 + 6.58, "clip", "C3.mp4", 0.55, 3.0), (d0 + 6.58, d0 + 9.10, "still", "T12", None, None)]
RECOG = (st("recog") + 0.25, st("recog") + 1.20, "T12")
TITLE_FONT = ImageFont.truetype(str(FONT), 96, layout_engine=ImageFont.Layout.RAQM)
def title_over(im, i, y=0.80, out=2.8):
    # the title over a story image: in 0.3 s, held, out 0.4 s by `out`; soft shadow, no box
    tt = i / FPS; a = max(0.0, min(1.0, tt / 0.3, (out - tt) / 0.4))
    if a <= 0: return im
    txt = "రాజన్నకు పెట్టిన అన్నం"
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2 + 3, H * y + 4), txt, font=TITLE_FONT, fill=(0, 0, 0, int(200 * a)), anchor="mm")
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).text((W / 2, H * y), txt, font=TITLE_FONT, fill=(255, 236, 200, int(255 * a)), anchor="mm")
    base = im.convert("RGBA"); base.alpha_composite(sh); base.alpha_composite(lay); return base.convert("RGB")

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
open_frames = vframes(EP / "opening-test/opening-test-v4.mp4", 0, 6.0)
def frame(j, i, n):
    t0, kind, src, o = CUES[j]; tt = t0 + i / FPS; u = min(1.0, i / max(n - 1, 1))
    if kind == "open": return vframe_at(open_frames, i)
    if kind == "still":
        im = kb(load(src, o.get("crop")), u, o.get("zoom", 1.06))
        return title_over(im, i) if o.get("title") else im
    if kind == "clip": return vframe_at(vframes(CL / src, o["in"], o["out"], o.get("speed", 1.0)), i)
    if kind == "card": return card(src, min(i, n - 1), n + 10)
    if kind == "endtitle":
        f = title_over(vframe_at(vframes(CL / "C5.mp4", 2.6, 5.0), i), i, y=0.20, out=99)   # in the sky; the cart keeps moving
        k = min(1.0, max(0.0, (n - 1 - i) / (0.4 * FPS)))                                     # picture fades out over the last 0.4 s
        return Image.eval(f, lambda v: int(v * k)) if k < 1 else f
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
          open(OUT / "edl-v8.json", "w"), ensure_ascii=False, indent=1)
print("pictures", k / FPS, "s", len(cuts), "shots; end", END)
