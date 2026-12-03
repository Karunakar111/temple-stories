"""Rough cut v2 of రాజన్నకు పెట్టిన అన్నం: dream memories, reactions, performance-led pauses,
ambience, effects and in-house music. No new generation; every picture is an existing asset.

python3 scripts/ops/rajanna/rough_cut_v2.py            -> rough-cut/rajanna-rough-cut-v2.mp4
"""
import json, shutil, subprocess, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = pathlib.Path(__file__).resolve().parents[3]
EP = ROOT / "episodes/ep-rajanna-annam"
ST, CL, REC = EP / "stills", EP / "clips", EP / "recording"
OUT = EP / "rough-cut"; OUT.mkdir(exist_ok=True)  # writes edl-v2.json; sound_v2.py muxes
TMP = OUT / "tmp2"; shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir()
FPS, W, H = 25, 1920, 1080
M = json.load(open(REC / "measure.json"))
FONT = ROOT / "assets/fonts/NotoSansTelugu_700Bold.ttf"

def tail_trim(take):
    m = M[take]; end = m["dur"]
    if m["pauses"] and m["pauses"][-1][1] >= m["dur"] - 0.1: end = m["pauses"][-1][0]
    return end

# ------------------------------------------------------------------ timeline (gaps chosen per beat)
# ("fixed", id, seconds) | ("say", id, take, src_in, src_out|None, gap_before) | ("hold", id, seconds)
SEQ = [
 ("fixed", "open", 7.16),
 ("say", "NA", "NA", 0, None, 0.70),
 ("hold", "drought", 1.10),
 ("say", "NB", "NB", 0, None, 0.30),
 ("say", "R01", "R01", 0, None, 0.65),          # he gathers himself before the vow
 ("hold", "dusk", 1.50),
 ("say", "NC1", "NC", 0, 5.74, 0.90),
 ("hold", "harvest", 0.90),                    # a breath of warmth after the harvest
 ("say", "NC2", "NC", 5.74, 15.82, 0.30),
 ("hold", "night", 0.70),
 ("say", "NC3", "NC", 15.82, None, 0.40),
 ("hold", "leave", 1.80),                      # the cart rolls out
 ("say", "ND", "ND", 0, None, 1.00),
 ("say", "O01", "O01", 0, None, 0.80),         # a weak voice after a beat
 ("say", "NE", "NE", 0, None, 0.70),
 ("hold", "pot", 0.50),
 ("say", "S00", "S00-opening-reuse", 0, None, 0.00),
 ("hold", "pause", 1.00),                      # Ramayya stops; his look
 ("hold", "oldman", 1.10),                     # what he sees: the hungry old man
 ("say", "R02", "R02", 0, None, 0.25),
 ("hold", "serve", 5.04),                      # C1: cover off, rice served
 ("hold", "boy", 1.40),                        # the boy watching
 ("say", "NF", "NF", 0, None, 0.30),
 ("say", "O02", "O02", 0, None, 0.70),
 ("say", "R03", "R03", 0, None, 0.35),
 ("hold", "smile", 1.10),
 ("say", "O03", "O03", 0, None, 0.00),
 ("hold", "bless", 2.20),
 ("say", "NG", "NG", 0, None, 1.00),
 ("say", "R04", "R04", 0, None, 0.70),
 ("hold", "sanctum", 1.80),
 ("say", "NH", "NH", 0, None, 1.00),
 ("hold", "lamp", 1.10),
 ("say", "DREAM", "O04-dream-reuse", 0, None, 0.20),
 ("hold", "dreamend", 1.40),                   # echo dies; back to the sleeping man
 ("say", "NI", "NI", 0, None, 0.90),
 ("hold", "recog", 1.90),                      # recognition: he understands who it was
 ("say", "R05", "R05", 0, None, 0.00),
 ("hold", "tears", 1.00),
 ("say", "NJ", "NJ", 0, None, 0.50),
 ("say", "R06", "R06", 0, None, 0.45),
 ("say", "NK1", "NK", 0, 1.86, 0.60),
 ("hold", "feed2", 3.20),                      # the two hungry people eat: he has changed
 ("say", "NK2", "NK", 1.86, None, 1.00),
 ("say", "S01", "S01", 0, None, 0.55),
 ("say", "NL", "NL", 0, None, 0.70),
 ("say", "R07", "R07", 0, None, 0.35),
 ("hold", "home", 5.00),
 ("hold", "title", 3.50),
]
T = {}; t = 0.0; SAYS = []
for it in SEQ:
    if it[0] == "fixed": T[it[1]] = (t, t + it[2]); t += it[2]
    elif it[0] == "hold": T[it[1]] = (t, t + it[2]); t += it[2]
    else:
        _, iid, take, a, b, gap = it; t += gap
        b = tail_trim(take) if b is None else b
        T[iid] = (t - a, t + (b - a))          # T[id][0] = film time of take time 0
        SAYS.append((iid, take, a, b, t)); t += b - a
END = round(t, 2)
def at(iid, x=0.0): return T[iid][0] + x

# ------------------------------------------------------------------ picture cues
def crop_src(name, cx, cy, w): return {"crop": (cx, cy, w)}
CUES = [
 (0.0, "open", None, {}),
 (T["open"][1], "black", None, {}),
 (at("NA", 1.49), "still", "V1-fix", {}),
 (at("NA", 4.95), "still", "V2", {}),
 (at("NB"), "still", "V3-fix", {"zoom": 1.10}),
 (at("NC1"), "still", "H1-fix", {}),
 (at("NC1", 1.15), "still", "H2-fix", {}),
 (at("NC1", 3.60), "still", "H3", {}),
 (at("NC2", 5.74), "still", "K1-fix", {}),
 (at("NC2", 8.60), "still", "K2", {"zoom": 1.10}),
 (at("NC3", 15.82), "still", "D1", {}),
 (at("ND") - 0.6, "still", "T4", {}),
 (at("ND", 4.80), "still", "T5", {}),
 (at("O01") - 0.3, "still", "T6", {}),
 (at("NE", 0.00), "still", "T7", {}),
 (at("NE", 3.12), "clip", "C2.mp4", {"in": 0.0, "out": 5.0}),
 (at("NE", 9.20), "clip", "C3.mp4", {"in": 0.0, "out": 3.52}),
 (at("NE", 12.72), "still", "T9b", {}),
 (at("NE", 14.29), "still", "T5", {"zoom": 1.12}),
 (at("NE", 18.40), "still", "T10p-from-T4", {"zoom": 1.08}),
 (at("NE", 22.76), "still", "T10", {}),
 (at("NE", 24.28), "still", "T5", {"crop": (680, 560, 1000), "zoom": 1.05}),   # on దాన్ని: the face he is deciding for
 (at("NE", 25.64), "still", "O1-v2", {}),
 (T["pot"][0], "still", "O3-v2", {"zoom": 1.10}),
 (at("S00", 1.18), "still", "O2-v2", {}),
 (T["pause"][0], "still", "O4-v2", {"zoom": 1.05}),
 (T["oldman"][0], "still", "O1-v2", {"crop": (860, 880, 1350), "zoom": 1.04}),
 (at("R02"), "clip", "ACT-B-reply.mp4", {"in": 0.0, "out": 2.8}),          # acting shot B2 (locked), lip-synced
 (at("R02", 2.8), "still", "T10d", {"crop": (2200, 600, 720), "zoom": 1.03}),  # cutaway: the boy listening (covers B2's camera-facing moment)
 (at("R02", 3.8), "clip", "ACT-B-reply.mp4", {"in": 3.8, "out": 6.0}),      # back to B2 in sync
 (T["serve"][0], "clip", "C1.mp4", {"in": 0.0, "out": 5.04}),
 (T["boy"][0], "still", "T10d", {"crop": (2190, 700, 950), "zoom": 1.04}),
 (at("NF") - 0.3, "still", "T11", {}),
 (T["smile"][0], "still", "T12", {"zoom": 1.0001}),                          # held still so the cut into C is seamless
 (at("O03"), "clip", "ACT-C-blessing.mp4", {"in": 0.0, "out": 3.0}),       # acting shot C, lip-synced
 (at("NG"), "still", "E1-fix", {}),
 (at("NG", 3.85), "still", "E2-fix", {}),
 (at("NG", 8.10), "still", "E1-push", {"zoom": 1.15}),
 (at("NG", 8.75), "still", "E3b", {}),
 (at("NH"), "still", "N1", {}),
 (T["lamp"][0], "still", "N2", {"zoom": 1.10}),
 (at("DREAM") - 0.1, "dream", "N1", {}),
 (at("NI") - 0.05, "clip", "C4.mp4", {"in": 2.75, "out": 5.0}),
 (at("NI") + 2.20, "recog", "W1", {}),
 (at("R05") - 0.2, "still", "W2-fix", {}),
 (at("NJ"), "still", "W3", {}),
 (at("NK1"), "still", "W4", {"zoom": 1.10}),
 (at("NK2", 1.86) - 0.4, "still", "R1", {}),
 (at("NL"), "still", "R2-fix", {}),
 (T["home"][0], "clip", "C5.mp4", {"in": 0.0, "out": 3.5, "speed": 0.7}),
 (T["title"][0], "card", "రాజన్నకు పెట్టిన అన్నం", {}),
]
CUES.sort(key=lambda c: c[0])

# dream memory windows (film times from the dream take's Scribe word times)
d0 = at("DREAM")
MEM = [  # start, end, kind, source, src_in, src_out
 (d0 + 1.10, d0 + 2.62, "clip", "C1.mp4", 2.55, 4.85),     # అన్నం పెట్టినవ్: cover off, rice served
 (d0 + 2.62, d0 + 4.14, "still", "T9b", None, None),        # నీళ్లు తాగించినవ్
 (d0 + 4.14, d0 + 6.58, "clip", "C3.mp4", 0.55, 3.0),       # పక్కన కూసోని తినిపించినవ్ (mouthful near తినిపించినవ్)
 (d0 + 6.58, d0 + 9.30, "still", "T12", None, None),        # ఇంకా మొక్కు తీరలేదంటవేంది?
]
RECOG = (at("NI") + 2.55, at("NI") + 3.65, "T12")            # a flash of the old man's face as he understands

# ------------------------------------------------------------------ rendering helpers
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

# ------------------------------------------------------------------ render pictures
seq = TMP / "seq"; seq.mkdir(); k = 0; cuts = []
open_frames = vframes(EP / "opening-test/opening-test-v3.mp4", 0, 7.2)
for j, (t0, kind, src, o) in enumerate(CUES):
    t1 = CUES[j + 1][0] if j + 1 < len(CUES) else END
    f0, f1 = round(t0 * FPS), round(t1 * FPS); n = f1 - f0
    assert n > 0, (kind, src, t0, t1)
    cuts.append((round(t0, 2), round(t1 - t0, 2), kind, src))
    frames = None
    if kind == "clip": frames = vframes(CL / src, o["in"], o["out"], o.get("speed", 1.0))
    for i in range(n):
        tt = (f0 + i) / FPS; u = i / max(n - 1, 1)
        if kind == "open": im = vframe_at(open_frames, f0 + i)
        elif kind == "black": im = Image.new("RGB", (W, H))
        elif kind == "still": im = kb(load(src, o.get("crop")), u, o.get("zoom", 1.06))
        elif kind == "clip": im = vframe_at(frames, i)
        elif kind == "card": im = card(src, i, n)
        elif kind in ("dream", "recog"):
            im = kb(load(src), u, 1.04)
            specs = MEM if kind == "dream" else [(RECOG[0], RECOG[1], "still", RECOG[2], None, None)]
            for sp in specs:
                s, e = sp[0], sp[1]
                if s - 0.30 <= tt <= e + 0.30:
                    a = min(1, (tt - (s - 0.30)) / 0.45, ((e + 0.30) - tt) / 0.45)
                    if sp is specs[0]: a = min(a, 1)                    # first window fades in
                    nxt = [q for q in specs if q[0] > s]
                    im = composite(im, mem_frame(sp, min(max(tt, s), e)), max(0, min(1, a)), kind)
        im.save(seq / f"{k:06d}.jpg", quality=88); k += 1
json.dump({"end": END, "times": {k2: [round(v[0], 2), round(v[1], 2)] for k2, v in T.items()}, "cuts": cuts,
           "says": [(i, tk, a, b, round(tt, 2)) for i, tk, a, b, tt in SAYS], "memories": MEM, "recog": RECOG},
          open(OUT / "edl-v2.json", "w"), ensure_ascii=False, indent=1)
print("pictures", k / FPS, "s", len(cuts), "shots; end", END)
