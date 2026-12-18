"""Kanne Swami Yatra episode renderer, V2 template.

    python3 render_episode_v2.py ep01_v2.json OUT_DIR

Everything that changes per day lives in the JSON: day, live follower count, goal, names, milestones,
shot list (clip crops / wide camera keys / stills), captions, counter and demo timings, sound cues.
Progress figures (milestone reached, next destination, remaining deepams, lamps lit) are all derived
from the follower count. The mountain beyond today's progress stays dark (full lighting is saved for
the finale).
"""
import json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CFG_PATH, OUT_DIR = sys.argv[1], sys.argv[2]
C = json.load(open(CFG_PATH)); os.makedirs(OUT_DIR, exist_ok=True)
ROOT = "/home/claude/temple-stories"; LD = f"{ROOT}/laksha-deepalu"
WORK = os.environ.get("LAMPWORK", "/home/claude/work/c")
W, H, FPS = 1080, 1920, int(C.get("fps", 30))
DUR = float(C["duration"]); N, GOAL, DAY = int(C["followers"]), int(C["goal"]), int(C["day"])
ONLY = os.environ.get("ONLY"); STILLS = os.environ.get("STILLS")
TE_K = f"{ROOT}/assets/fonts/NotoSansTelugu_900Black.ttf"
TE_B = f"{ROOT}/assets/fonts/NotoSansTelugu_700Bold.ttf"
LAT_K, LAT_B = "/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
GOLD, WHITE, NAVY, MIST = (255, 196, 76), (255, 252, 244), (10, 16, 34), (214, 228, 246)


def tf(p, s): return ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def window(t, a, b, f=0.25): return float(np.clip(min((t - a) / f, (b - t) / f), 0, 1))


def ind(n):
    s = str(int(n))
    if len(s) <= 3: return s
    head, tail, parts = s[:-3], s[-3:], []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ",".join(parts + [tail])


def interp(keys, t):
    keys = [list(k) for k in keys]
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
            return [a[i] + (b[i] - a[i]) * u for i in range(1, len(a))]
    return keys[-1][1:]


def over(fr, arr, x, y, a=1.0):
    if not isinstance(arr, np.ndarray): arr = np.asarray(arr).astype(np.float32)
    h, w = arr.shape[:2]; x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return
    sub = arr[y0 - y:y1 - y, x0 - x:x1 - x]; al = sub[..., 3:4] / 255 * a
    roi = fr[y0:y1, x0:x1]; roi[:] = roi * (1 - al) + sub[..., 2::-1] * al


# ------------------------------------------------ progress, all derived from the follower count
MS = sorted(C["milestones"], key=lambda m: m["at"])
HERE_MS = max((m for m in MS if m["at"] <= N), key=lambda m: m["at"])
NEXT_MS = next((m for m in MS if m["at"] > N), None)
REMAIN = (NEXT_MS["at"] - N) if NEXT_MS else 0

# ------------------------------------------------ wide hill lamp engine (accurate progress, dark beyond it)
lit = cv2.imread(f"{LD}/look/concept-C-magical-devotional.png").astype(np.float32)
base = cv2.imread(f"{WORK}/base_unlit.png").astype(np.float32)
idx = np.load(f"{WORK}/lamp_index.npy"); XY = np.array(json.load(open(f"{WORK}/lamps.json"))["xy"], np.float32)
NL = len(XY); SH, SW = lit.shape[:2]
order = np.argsort(-XY[:, 1], kind="stable")
n_lit = int(round(NL * min(N, GOAL) / GOAL))
WC = C["wide"]; r0, r1 = WC["reveal"]
ton = np.full(NL, 1e9, np.float32)
for k in range(n_lit): ton[order[k]] = r0 + (r1 - r0) * (k / max(n_lit - 1, 1))
# the demo deepam: the unlit lamp that visibly continues the lit chain (closest to a lit lamp, further up the path)
_lit_ids = order[:n_lit]; _unlit = order[n_lit:]
_d = np.linalg.norm(XY[_unlit][:, None, :] - XY[_lit_ids][None, :, :], axis=2)
_near = _d.argmin(1); _dmin = _d.min(1)
_up = XY[_unlit, 1] < XY[_lit_ids[_near], 1]
_score = _dmin + np.where(_up, 0, 1e6)
extra = int(_unlit[int(np.argmin(_score))]) if n_lit < NL else int(order[-1])
ton[extra] = WC["extra_lamp_at"]; FX, FY = XY[extra]
_b, _r = base[..., 0], base[..., 2]
_warm = np.clip((_r - _b - 12) / 55.0, 0, 1); _yy = np.arange(SH, dtype=np.float32)[:, None]
_front_y = float(XY[order[max(n_lit - 1, 0)], 1])
_fade = np.clip((_front_y + 40 - _yy) / 160.0, 0, 1)
_tm = np.zeros((SH, SW), np.float32); _tm[600:900, 560:1000] = 1; _tm = cv2.GaussianBlur(_tm, (0, 0), 25)
_dm = _warm * _fade * (1 - _tm)
base = base * (1 - 0.72 * _dm[..., None]) + base.mean(2, keepdims=True) * np.array([1.05, 0.92, 0.8], np.float32) * 0.18 * _dm[..., None]
diff = lit - base
rng = np.random.default_rng(7)
phase = rng.uniform(0, 2 * np.pi, NL).astype(np.float32); speed = rng.uniform(5, 9, NL).astype(np.float32)
valid = idx >= 0; idc = np.clip(idx, 0, None)


def resolve(v):
    return {"frontier_x": float(FX), "frontier_y_view": float(FY) + 60.0}.get(v, v) if isinstance(v, str) else float(v)


def wide_frame(t, sh):
    keys = [[float(k[0]), resolve(k[1]), resolve(k[2]), float(k[3])] for k in sh["keys"]]
    a_l = np.clip((t - ton) / 0.28, 0, 1)
    a_l[extra] *= 1 + 1.1 * math.exp(-((t - ton[extra] - 0.3) / 0.25) ** 2)
    a = np.where(valid, (a_l * (1 + 0.07 * np.sin(phase + speed * t)))[idc], 0.0).astype(np.float32)
    img = base + diff * a[..., None]
    cx, cy, z = interp(keys, t)
    s = (W / SW) * z
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    fr = cv2.warpAffine(np.clip(img, 0, 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return fr.astype(np.float32), M


# ------------------------------------------------ clips (crop/zoom reframing) and stills
_clips = {}


def clip_frame(sh, t):
    src = C["sources"][sh["src"]]
    path = src if src.startswith("/") else f"{LD}/{src}"
    if path not in _clips:
        cap = cv2.VideoCapture(path); fr = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fr.append(f)
        _clips[path] = (fr, cap.get(cv2.CAP_PROP_FPS))
    frames, fps = _clips[path]
    f = frames[min(len(frames) - 1, int(round((sh["in"] + t - sh["t0"]) * fps)))]
    sw, shh = f.shape[1], f.shape[0]
    cx, cy, z = interp(sh["crop"], t)
    s = (W / sw) * z
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    out = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    if sh.get("warm_in"):                      # light arriving on his face
        k = 0.10 * ease((t - sh["t0"]) / sh["warm_in"])
        out = out * (1 + k * np.array([-0.2, 0.25, 0.6], np.float32))
    return out


_stills = {}


def still_frame(sh, u):
    if sh["src"] not in _stills:
        im = cv2.imread(f"{LD}/{sh['src']}"); x0, y0, cw = sh["crop"]; ch = int(round(cw * H / W))
        y0 = min(y0, im.shape[0] - ch); im = im[y0:y0 + ch, x0:x0 + cw]
        if sh.get("flip"): im = im[:, ::-1]
        _stills[sh["src"]] = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    z = sh["push"][0] + (sh["push"][1] - sh["push"][0]) * ease(u)
    M = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H * 0.62 - z * H * 0.62]])
    return cv2.warpAffine(_stills[sh["src"]], M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) * (1 - sh.get("darken", 0))


# ------------------------------------------------ typography (bold, high contrast, few words)
def stroke_text(img, xy, text, font, fill, stroke=6, shadow=10):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 6), text, font=font, fill=(0, 0, 0, 235), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 235))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(8, 10, 20, 255))


STY = {"narrator": (TE_K, 96, WHITE, 6), "thought": (TE_B, 84, MIST, 5), "sub": (TE_B, 50, WHITE, 4)}


def parse_spans(line):
    out, emph, cur, ew = [], False, "", False
    for ch in line:
        if ch == "{": emph = True; continue
        if ch == "}": emph = False; continue
        if ch == " ":
            if cur: out.append((cur, ew)); cur = ""
            continue
        if not cur: ew = emph
        cur += ch
    if cur: out.append((cur, ew))
    return out


def build_caption(cap):
    fp, size, col, stroke = STY[cap.get("style", "narrator")]
    font = tf(fp, size); d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = [parse_spans(l) for l in cap["text"].split("\n")]
    widest = max(d.textlength(" ".join(w for w, _ in ln), font=font) for ln in lines)
    if widest > 960: font = tf(fp, int(size * 960 / widest))
    lh = int(font.size * 1.32); sp = d.textlength(" ", font=font); words = []
    for li, line in enumerate(lines):
        ws = [d.textlength(w, font=font) for w, _ in line]
        x = (W - (sum(ws) + sp * (len(line) - 1))) / 2
        for (w, e), wd in zip(line, ws):
            pad = 36
            im = Image.new("RGBA", (int(wd) + 2 * pad, lh + 2 * pad), (0, 0, 0, 0))
            stroke_text(im, (pad, pad), w, font, (GOLD if e else col) + (255,), stroke)
            words.append((np.asarray(im).astype(np.float32), x - pad, cap["y"] + li * lh - pad))
            x += wd + sp
    return dict(words=words, **cap)


CAPS = [build_caption(c) for c in C["captions"]]


def draw_caption(fr, cp, t):
    if t < cp["t0"] - 0.01 or t > cp["t1"] + 0.01: return
    out_a = window(t, cp["t0"] - 10, cp["t1"], 0.22)
    step = 0.14 if cp.get("style") == "thought" else 0.09
    for i, (im, x, y) in enumerate(cp["words"]):
        u = (t - cp["t0"] - i * step) / 0.28
        a = ease(u) * out_a
        if a > 0: over(fr, im, x, y + 26 * (1 - ease(u)), a)


def text_img(parts, height_pad=40):
    """parts: [(text, font, colour)] laid on one line, stroked."""
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(sum(d.textlength(t, font=f) for t, f, _ in parts)) + 2 * height_pad
    hgt = int(max(f.size for _, f, _ in parts) * 1.45) + 2 * height_pad
    im = Image.new("RGBA", (w, hgt), (0, 0, 0, 0)); x = height_pad
    for t, f, c in parts:
        stroke_text(im, (x, height_pad), t, f, c + (255,), stroke=max(3, f.size // 16))
        x += d.textlength(t, font=f)
    return np.asarray(im).astype(np.float32)


def header():
    im = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pill = f"DAY {DAY:02d}"; f = ImageFont.truetype(LAT_K, 44); pw = d.textlength(pill, font=f) + 48
    d.rounded_rectangle((56, 20, 56 + pw, 92), 36, fill=GOLD + (255,)); d.text((80, 28), pill, font=f, fill=NAVY)
    stroke_text(im, (80 + pw, 18), C["series"], tf(TE_K, 48), WHITE + (255,), stroke=4, shadow=6)
    return np.asarray(im).astype(np.float32)


HEADER = header()
F_BIG = ImageFont.truetype(LAT_K, 190); F_OF = tf(TE_K, 58); F_ROUTE = tf(TE_K, 66); F_REM = tf(TE_K, 56)
F_LAT_ROUTE = ImageFont.truetype(LAT_K, 62)
_num_cache = {}


def big_number(n):
    if n not in _num_cache: _num_cache[n] = text_img([(ind(n), F_BIG, WHITE)], 30)
    return _num_cache[n]


OF_GOAL = text_img([(f"/ {ind(GOAL)} ", ImageFont.truetype(LAT_K, 60), (230, 226, 214)), ("దీపాలు", F_OF, (230, 226, 214))])
ROUTE = text_img([(HERE_MS["label"], F_ROUTE, WHITE), ("  →  ", F_LAT_ROUTE, GOLD)] + ([(NEXT_MS["label"], F_ROUTE, GOLD)] if NEXT_MS else []))
REM = text_img([("ఇంకా ", F_REM, WHITE), (ind(REMAIN), ImageFont.truetype(LAT_K, 58), GOLD), (" దీపాలు", F_REM, WHITE)]) if NEXT_MS else None


def draw_counter_big(fr, t):
    a0, a1 = C["counter_big"]
    if not (a0 <= t <= a1): return
    a = window(t, a0, a1, 0.3)
    # darken the upper half a touch for legibility
    g = np.clip(1 - np.abs(np.linspace(-1, 1, 900)) ** 2, 0, 1)[:, None, None] * 0.45 * a
    fr[280:1180] *= 1 - g
    n = int(round(N * ease((t - a0 - 0.15) / 1.2)))
    num = big_number(n)
    over(fr, num, (W - num.shape[1]) / 2, 400, a)
    over(fr, OF_GOAL, (W - OF_GOAL.shape[1]) / 2, 665, a)
    ra = a * ease((t - a0 - 0.9) / 0.35)
    over(fr, ROUTE, (W - ROUTE.shape[1]) / 2, 790 + 20 * (1 - ra), ra)
    if REM is not None:
        rb = a * ease((t - a0 - 1.25) / 0.35)
        over(fr, REM, (W - REM.shape[1]) / 2, 905 + 20 * (1 - rb), rb)


CHIP = text_img([(ind(N), ImageFont.truetype(LAT_K, 58), WHITE), (f" / {ind(GOAL)}", ImageFont.truetype(LAT_B, 40), (225, 222, 210)), (" దీపాలు", tf(TE_K, 44), (225, 222, 210))], 26)
PLUS1 = text_img([("+1", ImageFont.truetype(LAT_K, 62), GOLD)], 24)


def draw_chip(fr, t):
    a0, a1 = C["chip"]
    if not (a0 <= t <= a1): return
    a = window(t, a0, a1 + 1, 0.3)
    over(fr, CHIP, 40, 318, a)
    tl = WC["extra_lamp_at"]
    if tl + 0.1 <= t <= tl + 3.0:                       # "+1" beside today's count (count itself stays true)
        u = ease((t - tl - 0.1) / 0.3); b = window(t, tl + 0.1, tl + 3.0, 0.3)
        over(fr, PLUS1, 40 + CHIP.shape[1] - 18, 318 - 8 * u, b)


# ------------------------------------------------ the follow demo
def follow_button(done):
    im = Image.new("RGBA", (700, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, 690, 160), 75, fill=(12, 18, 38, 235), outline=GOLD + (255,), width=4)
    # channel badge: a small diya
    d.ellipse((34, 32, 140, 138), fill=(40, 30, 22, 255), outline=GOLD + (255,), width=3)
    d.chord((56, 70, 118, 122), 0, 180, fill=(214, 128, 60, 255))
    d.polygon([(87, 54), (79, 82), (87, 90), (95, 82)], fill=(255, 214, 110, 255))
    d.text((158, 52), C["handle"], font=ImageFont.truetype(LAT_B, 46), fill=WHITE)
    bx0, bx1 = 476, 670
    if done:
        d.rounded_rectangle((bx0, 38, bx1, 132), 46, outline=GOLD + (255,), width=4)
        d.text((bx0 + 72, 44), "✓", font=ImageFont.truetype(LAT_K, 62), fill=GOLD)
    else:
        d.rounded_rectangle((bx0, 38, bx1, 132), 46, fill=GOLD + (255,))
        d.text((bx0 + 44, 46), "ఫాలో", font=tf(TE_K, 50), fill=NAVY)
    return np.asarray(im).astype(np.float32)


BTN, BTN_DONE = follow_button(False), follow_button(True)
BTN_X, BTN_Y = (W - 700) / 2, 1160
TAP_C = (BTN_X + 573, BTN_Y + 85)


def glow_dot(fr, x, y, r, a):
    R = int(r * 4); x0, y0 = int(x) - R, int(y) - R
    yy, xx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32)
    d2 = (xx - R) ** 2 + (yy - R) ** 2
    core = np.exp(-d2 / (2 * (r * 0.55) ** 2)); halo = np.exp(-d2 / (2 * (r * 1.8) ** 2)) * 0.35
    col = np.array([150, 220, 255], np.float32) * core[..., None] + np.array([40, 150, 255], np.float32) * halo[..., None]
    xs0, ys0, xs1, ys1 = max(0, x0), max(0, y0), min(W, x0 + 2 * R), min(H, y0 + 2 * R)
    if xs1 > xs0 and ys1 > ys0:
        fr[ys0:ys1, xs0:xs1] += col[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0] * a


def draw_demo(fr, t, M):
    D = C["demo"]
    if t < D["btn_in"] or t > WC["extra_lamp_at"] + 0.9: return
    ba = ease((t - D["btn_in"]) / 0.3) * (1 - ease((t - D["btn_out"]) / 0.3))
    if ba > 0:
        press = 1 - 0.06 * math.exp(-((t - D["tap"]) / 0.07) ** 2)
        img = BTN_DONE if t >= D["tap"] + 0.06 else BTN
        if abs(press - 1) > 1e-3:
            img = cv2.resize(img, None, fx=press, fy=press, interpolation=cv2.INTER_AREA)
        over(fr, img, W / 2 - img.shape[1] / 2, BTN_Y + 85 - img.shape[0] / 2 + 30 * (1 - ease((t - D["btn_in"]) / 0.3)), ba)
    if D["tap"] <= t <= D["tap"] + 0.45:               # tap ripple
        u = (t - D["tap"]) / 0.45
        ring = np.zeros((H, W), np.uint8)
        cv2.circle(ring, (int(TAP_C[0]), int(TAP_C[1])), int(30 + 110 * u), 255, 6, cv2.LINE_AA)
        fr += (ring.astype(np.float32) / 255 * (1 - u) * 0.9)[..., None] * np.array([120, 200, 255], np.float32)
    e0, e1 = D["ember"]
    if e0 <= t <= e1 and M is not None:              # a spark travels from the button to the next unlit deepam
        lx, ly = M @ np.array([FX, FY, 1.0]); ly -= 18
        p0 = np.array(TAP_C); p2 = np.array([lx, ly]); p1 = np.array([(p0[0] + p2[0]) / 2 + 160, min(p0[1], p2[1]) - 260])
        for k in range(9):
            u = ease((t - e0) / (e1 - e0)) - k * 0.03
            if u < 0: continue
            q = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u ** 2 * p2
            glow_dot(fr, q[0], q[1], 19 - k * 1.6, 1.0 if k == 0 else 0.45 * (1 - k / 9))
    tl = WC["extra_lamp_at"]
    if tl <= t <= tl + 0.8 and M is not None:          # one soft ring as the flame catches
        u = (t - tl) / 0.8; lx, ly = M @ np.array([FX, FY, 1.0])
        ring = np.zeros((H, W), np.uint8)
        cv2.circle(ring, (int(lx), int(ly - 20)), int(20 + 120 * ease(u)), 255, 4, cv2.LINE_AA)
        ring = cv2.GaussianBlur(ring, (0, 0), 3)
        fr += (ring.astype(np.float32) / 255 * (1 - u) * 0.8)[..., None] * np.array([60, 170, 255], np.float32)



# ------------------------------------------------ persistent mechanic indicator, disclosure, teaser
def _pill(parts, pad=22):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(sum(d.textlength(t, font=f) for t, f, _ in parts)) + 2 * pad
    im = Image.new("RGBA", (w, 82), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 2, w - 1, 78), 39, fill=(10, 16, 34, 200), outline=GOLD + (255,), width=3)
    x = pad
    for t, f, col in parts:
        dd.text((x, 12 if f.path.endswith("otf") else 4), t, font=f, fill=col); x += dd.textlength(t, font=f)
    return np.asarray(im).astype(np.float32)


IND = _pill([("1 FOLLOW = 1 ", ImageFont.truetype(LAT_K, 40), WHITE), ("దీపం", tf(TE_K, 44), GOLD)])
DISC = text_img([(C["disclosure"]["text"], tf(TE_B, 46), (236, 232, 220))], 20) if C.get("disclosure") else None
TEASE = _pill([(C["teaser"]["text"], tf(TE_B, 40), WHITE)]) if C.get("teaser") else None


def draw_extras(fr, t):
    if C.get("indicator") and t >= C["indicator"]["t0"]:
        chip_on = C["chip"][0] <= t <= C["chip"][1]
        ix, iy = (40, 416) if chip_on else (W - 40 - IND.shape[1], 318)
        over(fr, IND, ix, iy, ease((t - C["indicator"]["t0"]) / 0.4))
    if DISC is not None and C["disclosure"]["t0"] <= t <= C["disclosure"]["t1"]:
        over(fr, DISC, (W - DISC.shape[1]) / 2, 1010, window(t, C["disclosure"]["t0"], C["disclosure"]["t1"], 0.3))
    if TEASE is not None and t >= C["teaser"]["t0"]:
        over(fr, TEASE, 40, 512, ease((t - C["teaser"]["t0"]) / 0.4))

# ------------------------------------------------ render
sel = set(int(v) for v in ONLY.split(",")) if ONLY else None
stills = [float(v) for v in STILLS.split(",")] if STILLS else []
vid = os.path.join(OUT_DIR, "_video.mp4")
ff = None if sel else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                                        "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
for f in range(int(round(DUR * FPS))):
    t = f / FPS
    want_still = any(abs(t - s) < 0.5 / FPS for s in stills)
    if sel is not None and f not in sel and not want_still: continue
    sh = next(s for s in C["shots"] if s["t0"] <= t < s["t1"] + 1e-9)
    M = None
    if sh["type"] == "clip": fr = clip_frame(sh, t)
    elif sh["type"] == "wide": fr, M = wide_frame(t, sh)
    else: fr = still_frame(sh, (t - sh["t0"]) / (sh["t1"] - sh["t0"]))
    if sh.get("blur"):
        sg = interp(sh["blur"], t)[0]
        if sg > 0.3: fr = cv2.GaussianBlur(fr, (0, 0), sg)
    if sh.get("dim"): fr *= 1 - sh["dim"] * ease((t - sh["t0"]) / 0.5)
    if t > DUR - 0.5: fr *= max(0.0, (DUR - t) / 0.5) * 0.6 + 0.4
    if C.get("fade_in") and t < C["fade_in"]: fr *= ease(t / C["fade_in"])
    if not os.environ.get("NOTEXT"):
        draw_demo(fr, t, M)
        draw_counter_big(fr, t)
        over(fr, HEADER, 0, 200)
        draw_chip(fr, t)
        draw_extras(fr, t)
        for cp in CAPS: draw_caption(fr, cp, t)
    out = np.clip(fr, 0, 255).astype(np.uint8)
    for s in stills:
        if abs(t - s) < 0.5 / FPS: cv2.imwrite(os.path.join(OUT_DIR, f"still_{s:05.2f}.png"), out)
    if ff: ff.stdin.write(out.tobytes())
if ff:
    ff.stdin.close(); ff.wait()
    print("video", vid, "| lamps lit", n_lit, "/", NL, "| here", HERE_MS["label"], "| next", NEXT_MS and NEXT_MS["label"], "| remaining", REMAIN)
