"""Kanne Swami Yatra: render one daily episode from a JSON config (no paid generation).

    python3 render_episode.py ep01.json OUT_DIR

Config drives everything that changes day to day: day number, live follower count, goal, names,
milestones, shot list and camera keys, caption text/timing, and sound cues.
Outputs: episode video (no audio) + sfx wav are muxed into OUT_DIR/<slug>.mp4.
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CFG_PATH, OUT_DIR = sys.argv[1], sys.argv[2]
C = json.load(open(CFG_PATH))
os.makedirs(OUT_DIR, exist_ok=True)
ROOT = "/home/claude/temple-stories"
LD = f"{ROOT}/laksha-deepalu"
WORK = os.environ.get("LAMPWORK", "/home/claude/work/c")
W, H, FPS = 1080, 1920, int(C.get("fps", 30))
DUR = float(C["duration"])
N, GOAL, DAY = int(C["followers"]), int(C["goal"]), int(C["day"])
ONLY = os.environ.get("ONLY")
STILLS = os.environ.get("STILLS")              # comma list of times to also save as PNG

TE_B = f"{ROOT}/assets/fonts/NotoSansTelugu_700Bold.ttf"
TE_K = f"{ROOT}/assets/fonts/NotoSansTelugu_900Black.ttf"
TE_M = f"{ROOT}/assets/fonts/NotoSansTelugu_500Medium.ttf"
LAT_B, LAT_K = "/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/opentype/inter/Inter-Black.otf"
GOLD, WHITE, NAVY, MIST = (244, 186, 72), (250, 246, 236), (10, 16, 34), (206, 220, 240)


def tf(p, s):
    return ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ind(n):
    s = str(int(n))
    if len(s) <= 3: return s
    head, tail, parts = s[:-3], s[-3:], []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ",".join(parts + [tail])


def window(t, a, b, f=0.25):
    return float(np.clip(min((t - a) / f, (b - t) / f), 0, 1))


def over(fr, rgba, x, y, a=1.0):
    """Alpha-composite a PIL RGBA (or float RGBA array) onto a float BGR frame."""
    arr = np.asarray(rgba).astype(np.float32) if not isinstance(rgba, np.ndarray) else rgba
    h, w = arr.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return
    sub = arr[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] / 255 * a
    roi = fr[y0:y1, x0:x1]
    roi[:] = roi * (1 - al) + sub[..., 2::-1] * al


# ---------------------------------------------------------------- wide hill lamp engine
lit = cv2.imread(f"{LD}/look/concept-C-magical-devotional.png").astype(np.float32)
base = cv2.imread(f"{WORK}/base_unlit.png").astype(np.float32)
full = cv2.imread(f"{LD}/look/concept-C-fully-lit.png").astype(np.float32)
idx = np.load(f"{WORK}/lamp_index.npy")
XY = np.array(json.load(open(f"{WORK}/lamps.json"))["xy"], np.float32)
NL = len(XY); SH, SW = lit.shape[:2]
# The inpainted "unlit" plate still carries a warm glow along the path. Darken that glow wherever the
# path is still unlit so the remaining climb reads dark; lamps restore their own light as they ignite.
_b, _g, _r = base[..., 0], base[..., 1], base[..., 2]
_warm = np.clip((_r - _b - 12) / 55.0, 0, 1)
_yy = np.arange(SH, dtype=np.float32)[:, None]
DARK_ABOVE = float(os.environ.get("DARK_ABOVE", "0"))     # filled in once the frontier is known
diff = None
order = np.argsort(-XY[:, 1], kind="stable")          # path order: from the viewer up to the shrine
n_lit = int(round(NL * min(N, GOAL) / GOAL))           # accurate progress: lamps lit = followers share of the goal
WC = C["wide"]
r0, r1 = WC["reveal"]
ton = np.full(NL, 1e9, np.float32)
for k in range(n_lit):
    ton[order[k]] = r0 + (r1 - r0) * (k / max(n_lit - 1, 1))
extra = int(order[min(n_lit, NL - 1)])
_front_y = float(XY[order[max(n_lit - 1, 0)], 1])
_fade = np.clip((_front_y + 40 - _yy) / 160.0, 0, 1)              # 0 below the lit frontier, 1 above it
_temple = np.zeros((SH, SW), np.float32); _temple[600:900, 560:1000] = 1
_temple = cv2.GaussianBlur(_temple, (0, 0), 25)
_dm = _warm * _fade * (1 - _temple)
_lumb = base.mean(2, keepdims=True)
base = base * (1 - 0.72 * _dm[..., None]) + (_lumb * np.array([1.05, 0.92, 0.8], np.float32)) * 0.18 * _dm[..., None]
diff = lit - base
ton[extra] = WC["extra_lamp_at"]
FX, FY = XY[extra]
rng = np.random.default_rng(7)
phase = rng.uniform(0, 2 * np.pi, NL).astype(np.float32); speed = rng.uniform(5, 9, NL).astype(np.float32)
valid = idx >= 0; idc = np.clip(idx, 0, None)


def resolve(v):
    return {"frontier_x": float(FX), "frontier_y_view": float(FY) + 70.0}.get(v, v) if isinstance(v, str) else float(v)


def wide_frame(t, keys):
    keys = [[float(k[0]), resolve(k[1]), resolve(k[2]), float(k[3])] for k in keys]
    a_l = np.clip((t - ton) / 0.28, 0, 1)
    a_l[extra] *= 1 + 0.9 * math.exp(-((t - ton[extra] - 0.3) / 0.22) ** 2)   # the new deepam catches with a small flare
    flick = 1 + 0.07 * np.sin(phase + speed * t)
    a = np.where(valid, (a_l * flick)[idc], 0.0).astype(np.float32)
    img = base + diff * a[..., None]
    g = 0.72 * window(t, *WC["goal_glimpse"], 0.5)
    if g > 0: img = img * (1 - g) + full * g
    cx, cy, z = keys[-1][1:]
    for ka, kb in zip(keys, keys[1:]):
        if t <= kb[0]:
            u = ease((t - ka[0]) / max(1e-6, kb[0] - ka[0]))
            cx, cy, z = (ka[i] + (kb[i] - ka[i]) * u for i in (1, 2, 3)); break
    s = (W / SW) * z
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    fr = cv2.warpAffine(np.clip(img, 0, 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return fr.astype(np.float32), M


# ---------------------------------------------------------------- clip and still sources
_clips = {}


def clip_frame(src, t_src):
    if src not in _clips:
        cap = cv2.VideoCapture(f"{LD}/{src}"); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f)
        _clips[src] = (fr, cap.get(cv2.CAP_PROP_FPS))
    fr, fps = _clips[src]
    f = fr[min(len(fr) - 1, int(round(t_src * fps)))]
    s = W / f.shape[1]
    f = cv2.resize(f, (W, int(round(f.shape[0] * s))), interpolation=cv2.INTER_AREA)
    y0 = (f.shape[0] - H) // 2
    return f[y0:y0 + H].astype(np.float32)


_stills = {}


def still_frame(sh, u):
    key = sh["src"]
    if key not in _stills:
        im = cv2.imread(f"{LD}/{sh['src']}")
        x0, y0, cw = sh["crop"]; ch = int(round(cw * H / W))
        y0 = min(y0, im.shape[0] - ch)
        im = im[y0:y0 + ch, x0:x0 + cw]
        if sh.get("flip"): im = im[:, ::-1]
        _stills[key] = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    im = _stills[key]
    z = sh["push"][0] + (sh["push"][1] - sh["push"][0]) * ease(u)
    M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H * 0.62 - z * H * 0.62]])
    fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    return fr * (1 - sh.get("darken", 0))


# ---------------------------------------------------------------- typography
F_NAR, F_THO = tf(TE_K, 72), tf(TE_M, 60)
F_HDR, F_PILL = tf(TE_B, 38), ImageFont.truetype(LAT_K, 34)
F_CT, F_CN, F_CS = tf(TE_B, 36), ImageFont.truetype(LAT_B, 50), tf(TE_M, 27)
F_BUB = tf(TE_B, 36)


def parse_spans(line):
    """'ఈ {మకరజ్యోతి} నాటికి' -> [(word, emphasised)] ; braces may span several words."""
    out, emph, cur = [], False, ""
    for ch in line:
        if ch == "{": emph = True; continue
        if ch == "}": emph = False; continue
        if ch == " ":
            if cur: out.append((cur, emph_word)); cur = ""
            continue
        if not cur: emph_word = emph
        cur += ch
    if cur: out.append((cur, emph_word))
    return out


def build_caption(cap):
    style = cap.get("style", "narrator")
    font = F_THO if style == "thought" else F_NAR
    base_col = MIST if style == "thought" else WHITE
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = [parse_spans(l) for l in cap["text"].split("\n")]
    widest = max(d.textlength(" ".join(w for w, _ in ln), font=font) for ln in lines)
    if widest > 940:
        font = tf(font.path, int(font.size * 940 / widest))
    words, lh = [], int(font.size * 1.42)
    sp = d.textlength(" ", font=font)
    for li, line in enumerate(lines):
        widths = [d.textlength(w, font=font) for w, _ in line]
        x = (W - (sum(widths) + sp * (len(line) - 1))) / 2
        for (w, e), wd in zip(line, widths):
            pad = 30
            im = Image.new("RGBA", (int(wd) + 2 * pad, lh + 2 * pad), (0, 0, 0, 0))
            shd = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(shd).text((pad, pad + 4), w, font=font, fill=(0, 0, 0, 230))
            im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(7)))
            ImageDraw.Draw(im).text((pad, pad), w, font=font, fill=(GOLD if e else base_col) + (255,))
            words.append((np.asarray(im).astype(np.float32), x - pad, cap["y"] + li * lh - pad))
            x += wd + sp
    return dict(words=words, t0=cap["t0"], t1=cap["t1"], style=style, nlines=len(lines), lh=lh)


CAPS = [build_caption(c) for c in C["captions"]]


def draw_caption(fr, cp, t):
    if t < cp["t0"] - 0.01 or t > cp["t1"] + 0.3: return
    out_a = window(t, cp["t0"] - 10, cp["t1"], 0.28)
    # soft dark band for legibility (no hard box)
    y0 = int(cp["words"][0][2]) + 10; y1 = int(y0 + cp["nlines"] * cp["lh"] + 40)
    band = np.zeros((max(1, y1 - y0 + 160), 1), np.float32)
    yy = np.linspace(-1, 1, band.shape[0])
    band[:, 0] = np.clip(1 - np.abs(yy) ** 2.2, 0, 1) * 0.38 * out_a
    by0 = y0 - 80
    sl = slice(max(0, by0), min(H, by0 + band.shape[0]))
    fr[sl] *= (1 - band[sl.start - by0:sl.stop - by0])[..., None]
    step = 0.16 if cp["style"] == "thought" else 0.11
    for i, (im, x, y) in enumerate(cp["words"]):
        u = (t - cp["t0"] - i * step) / 0.32
        a = ease(u) * out_a
        if a <= 0: continue
        over(fr, im, x, y + 22 * (1 - ease(u)), a)


def header_layer():
    img = Image.new("RGBA", (W, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    pill = f"DAY {DAY:02d}"
    pw = d.textlength(pill, font=F_PILL) + 40
    d.rounded_rectangle((60, 22, 60 + pw, 82), 30, fill=GOLD + (255,))
    d.text((80, 30), pill, font=F_PILL, fill=NAVY)
    shd = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shd).text((80 + pw, 24), C["series"], font=F_HDR, fill=(0, 0, 0, 220))
    img.alpha_composite(shd.filter(ImageFilter.GaussianBlur(5)))
    d.text((80 + pw, 22), C["series"], font=F_HDR, fill=WHITE)
    return np.asarray(img).astype(np.float32)


HEADER = header_layer()
MS = C.get("milestones", [])


def counter_layer(n, fill_frac, alpha_bar=1.0):
    img = Image.new("RGBA", (W, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 0, W - 40, 196), 26, fill=NAVY + (172,))
    d.text((74, 18), "లక్ష దీపాలు", font=F_CT, fill=GOLD)
    num = f"{ind(n)} / {ind(GOAL)}"
    d.text((W - 74 - d.textlength(num, font=F_CN), 12), num, font=F_CN, fill=WHITE)
    x0, x1, yb = 74, W - 74, 96
    d.rounded_rectangle((x0, yb, x1, yb + 12), 6, fill=(255, 255, 255, 46))
    d.rounded_rectangle((x0, yb, x0 + max(12, (x1 - x0) * fill_frac), yb + 12), 6, fill=GOLD + (int(255 * alpha_bar),))
    for m in MS:
        mx = x0 + (x1 - x0) * m["at"] / GOAL
        reached = n >= m["at"]
        d.ellipse((mx - 8, yb - 2, mx + 8, yb + 14), fill=(GOLD if reached else (120, 126, 150)) + (255,))
    nxt = next((m for m in MS if m["at"] > n), None)
    here = max((m for m in MS if m["at"] <= n), key=lambda m: m["at"], default=None)
    if here: d.text((74, 124), f"{here['label']} నుంచి", font=F_CS, fill=(222, 216, 202))
    if nxt:
        t2 = f"తదుపరి: {nxt['label']} · {ind(nxt['at'])}"
        d.text((W - 74 - d.textlength(t2, font=F_CS), 124), t2, font=F_CS, fill=(222, 216, 202))
    lab = "భావచిత్రం · వర్చువల్ దీపాలు"
    d.text(((W - d.textlength(lab, font=F_CS)) / 2, 160), lab, font=tf(TE_M, 22), fill=(160, 164, 182))
    return np.asarray(img).astype(np.float32)


_counter_cache = {}


def counter_at(t):
    t0 = C["counter_from"]
    if t < t0: return None, 0
    u = ease((t - t0) / 1.5)
    n = int(round(N * u))
    key = n if u < 1 else N
    if key not in _counter_cache:
        _counter_cache[key] = counter_layer(key, key / GOAL)
    return _counter_cache[key], min(1.0, (t - t0) / 0.35)


def bubble_layer(text_parts):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    tw = sum(d.textlength(t, font=F_BUB) for t, _ in text_parts) + 60
    img = Image.new("RGBA", (int(tw), 120), (0, 0, 0, 0)); dd = ImageDraw.Draw(img)
    dd.rounded_rectangle((0, 0, tw - 1, 74), 37, fill=NAVY + (215,), outline=GOLD + (255,), width=3)
    dd.polygon([(tw / 2 - 14, 73), (tw / 2 + 14, 73), (tw / 2, 98)], fill=GOLD + (255,))
    x = 30
    for t, col in text_parts:
        dd.text((x, 10), t, font=F_BUB, fill=col); x += dd.textlength(t, font=F_BUB)
    return np.asarray(img).astype(np.float32)


names = C.get("names", [])
BUBBLE = bubble_layer([("@" + names[0], WHITE)] if names else [("+1 ఫాలో = ", WHITE), ("+1 దీపం", GOLD)])

# ---------------------------------------------------------------- render
shots = C["shots"]
sel = set(int(v) for v in ONLY.split(",")) if ONLY else None
stills = [float(v) for v in STILLS.split(",")] if STILLS else []
vid = os.path.join(OUT_DIR, "_video.mp4")
ff = None if sel else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                                        "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
prev = None
for f in range(int(round(DUR * FPS))):
    if sel is not None and f not in sel and not any(abs(f / FPS - s) < 0.5 / FPS for s in stills): continue
    t = f / FPS
    sh = next(s for s in shots if s["t0"] <= t < s["t1"] + 1e-9)
    M = None
    if sh["type"] == "clip":
        fr = clip_frame(sh["src"], sh["in"] + (t - sh["t0"]))
    elif sh["type"] == "wide":
        fr, M = wide_frame(t, sh["keys"])
    else:
        fr = still_frame(sh, (t - sh["t0"]) / (sh["t1"] - sh["t0"]))
    # S6: the follow mechanic bubble over the newly lit lamp
    if sh["type"] == "wide" and M is not None:
        ba = window(t, WC["extra_lamp_at"] + 0.25, sh["t1"] - 0.05 if sh["t1"] - WC["extra_lamp_at"] < 3 else WC["extra_lamp_at"] + 1.8, 0.25)
        if ba > 0 and sh["t0"] <= WC["extra_lamp_at"] < sh["t1"]:
            lx, ly = M @ np.array([FX, FY, 1.0])
            over(fr, BUBBLE, lx - BUBBLE.shape[1] / 2, ly - 150 - 12 * (1 - ba), ba)
    # gentle fade through black at the last cut only (no other transitions)
    if 19.9 <= t < 20.0: fr *= 1 - (t - 19.9) / 0.1 * 0.6
    if 20.0 <= t < 20.15: fr *= 0.4 + 0.6 * (t - 20.0) / 0.15
    over(fr, HEADER, 0, 222)
    cl, ca = counter_at(t)
    if cl is not None: over(fr, cl, 0, 330, ca)
    for cp in CAPS: draw_caption(fr, cp, t)
    out = np.clip(fr, 0, 255).astype(np.uint8)
    for s in stills:
        if abs(t - s) < 0.5 / FPS: cv2.imwrite(os.path.join(OUT_DIR, f"still_{s:05.2f}.png"), out)
    if ff: ff.stdin.write(out.tobytes())
if ff:
    ff.stdin.close(); ff.wait()
    print("video", vid, "lamps lit", n_lit, "of", NL, "frontier", FX, FY)
