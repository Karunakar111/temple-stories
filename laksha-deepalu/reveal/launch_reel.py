"""Laksha Deepalu launch reel (about 31 s, 1080x1920, 30 fps), built from concept C with no paid generation.
Beats: hook, lamps light from the temple to today's count, three named deepams, the name wall,
today's count, the goal, the ask, the chant.
Usage: python3 launch_reel.py WORKDIR NAMES.csv OUT.mp4 [COUNT] [DAYS_LEFT]"""
import csv, json, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WORK, NAMES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
COUNT = int(sys.argv[4]) if len(sys.argv) > 4 else 10800
DAYS = int(sys.argv[5]) if len(sys.argv) > 5 else 25
GOAL = 100000
ROOT = "/home/claude/temple-stories"
LOOK = f"{ROOT}/laksha-deepalu/look"
TE_B = f"{ROOT}/assets/fonts/NotoSansTelugu_700Bold.ttf"
TE_M = f"{ROOT}/assets/fonts/NotoSansTelugu_500Medium.ttf"
LAT = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FPS, W, H = 30, 1080, 1920
DUR = 31.0

lit = cv2.imread(f"{LOOK}/concept-C-magical-devotional.png").astype(np.float32)
base = cv2.imread(f"{WORK}/base_unlit.png").astype(np.float32)
full = cv2.imread(f"{LOOK}/concept-C-fully-lit.png").astype(np.float32)
idx = np.load(f"{WORK}/lamp_index.npy")
meta = json.load(open(f"{WORK}/lamps.json"))
XY = np.array(meta["xy"], np.float32)
NL = len(XY)
SH, SW = lit.shape[:2]
diff = lit - base
names = [r["handle"] for r in csv.DictReader(open(NAMES, encoding="utf-8"))]

rng = np.random.default_rng(7)
phase = rng.uniform(0, 2 * np.pi, NL).astype(np.float32)
speed = rng.uniform(5, 9, NL).astype(np.float32)


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


T0, T1, FADE = 0.4, 7.4, 0.25
ton = T0 + (T1 - T0) * (np.arange(NL) / max(NL - 1, 1)) ** 1.15


def shown_count(t):
    if t < T0 + FADE:
        return 1
    return max(1, min(COUNT, round(COUNT * int(np.sum(ton + FADE <= t)) / NL)))


# three named deepams: one near the shrine, one mid-path, one near the viewer
HERO = [38, 577, 1120]
FULLV = (768, 1376, 1.0)


def hero_view(k, z=1.9):
    x, y = XY[k]
    return (float(x), float(y) + 120, z)   # lamp sits a little below centre, card above it


KEYS = [(0.0, 790, 880, 2.0), (2.2, 790, 960, 1.85), (7.4, *FULLV),
        (8.2, *hero_view(HERO[0])), (9.6, *hero_view(HERO[0], 1.95)),
        (10.4, *hero_view(HERO[1])), (11.6, *hero_view(HERO[1], 1.95)),
        (12.4, *hero_view(HERO[2], 1.7)), (13.4, *hero_view(HERO[2], 1.75)),
        (14.2, *FULLV), (22.0, 768, 1376, 1.06), (26.4, 768, 1300, 1.12),
        (28.6, 790, 900, 1.7), (31.0, 790, 880, 1.78)]


def camera(t):
    for (ta, xa, ya, za), (tb, xb, yb, zb) in zip(KEYS, KEYS[1:]):
        if t <= tb:
            u = ease((t - ta) / (tb - ta))
            return xa + (xb - xa) * u, ya + (yb - ya) * u, za + (zb - za) * u
    return KEYS[-1][1:]


def tfont(path, sz):
    return ImageFont.truetype(path, sz, layout_engine=ImageFont.Layout.RAQM)


F_STRIP, F_NUM, F_SMALL, F_CAP = tfont(TE_B, 40), tfont(TE_B, 54), tfont(TE_M, 30), tfont(TE_B, 66)
F_CARD_T, F_CARD_N, F_PILL = tfont(TE_B, 34), ImageFont.truetype(LAT, 40), ImageFont.truetype(LAT, 34)
F_END = tfont(TE_B, 92)
GOLD, WHITE, NAVY = (242, 181, 68), (250, 246, 236), (10, 16, 34)


def ind(n):
    s = str(n)
    if len(s) <= 3:
        return s
    head, tail, parts = s[:-3], s[-3:], []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts + [tail])


def shadow_text(img, xy, text, font, fill, blur=6, off=3):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + off), text, font=font, fill=(0, 0, 0, 210))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill)


def caption_layer(parts, font=F_CAP):
    img = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    total = sum(d.textlength(t, font=font) for t, _ in parts)
    lines = [[parts[0]], parts[1:]] if (total > W - 120 and len(parts) > 1) else [parts]
    y = 40 if len(lines) == 2 else 90
    for line in lines:
        x = (W - sum(d.textlength(t, font=font) for t, _ in line)) / 2
        for t, col in line:
            shadow_text(img, (x, y), t, font, col)
            x += d.textlength(t, font=font)
        y += 100
    return img


CAPS = [(0.0, 2.2, [("మీ పేరుతో అయ్యప్పకు ", WHITE), ("ఒక దీపం", GOLD)]),
        (2.2, 4.4, [("ఒక్క దీపంతో ", WHITE), ("మొదలైంది", GOLD)]),
        (4.4, 6.2, [("మీలో ఒక్కొక్కరు, ", WHITE), ("ఒక్కో దీపం", GOLD)]),
        (6.2, 7.8, [("దీపాలు ", WHITE), ("వెలుగుతున్నాయి", GOLD)]),
        (13.8, 16.6, [("ఈ దీపాలు ", WHITE), ("మీవే", GOLD)]),
        (16.6, 19.4, [("ఈ రోజు ", WHITE), (f"{ind(COUNT)} దీపాలు", GOLD)]),
        (19.4, 22.2, [("మకరజ్యోతి నాటికి ", WHITE), ("లక్ష దీపాలు", GOLD)]),
        (22.2, 24.4, [("దేవుడు ", WHITE), ("ఎక్కడైనా ఉంటాడు", GOLD)]),
        (24.4, 26.6, [("గుడి కథలు ఫాలో చేయండి, ", WHITE), ("మీ పేరుతో ఒక దీపం", GOLD)]),
        (26.6, 28.6, [("కామెంట్‌లో ", WHITE), ("మీ పేరు రాయండి", GOLD)])]
CAP_IMGS = [caption_layer(p) for _, _, p in CAPS]


def strip_layer(n):
    img = Image.new("RGBA", (W, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((36, 40, W - 36, 210), 26, fill=NAVY + (178,))
    d.text((70, 58), "లక్ష దీపాలు", font=F_STRIP, fill=GOLD)
    num = f"{ind(n)} / {ind(GOAL)}"
    d.text((W - 70 - d.textlength(num, font=F_NUM), 50), num, font=F_NUM, fill=WHITE)
    x0, x1, yb = 70, W - 70, 140
    d.rounded_rectangle((x0, yb, x1, yb + 12), 6, fill=(255, 255, 255, 50))
    d.rounded_rectangle((x0, yb, x0 + max(12, (x1 - x0) * n / GOAL), yb + 12), 6, fill=GOLD + (255,))
    d.text((70, 160), f"మకరజ్యోతికి {DAYS} రోజులు", font=F_SMALL, fill=(220, 214, 200))
    lab = "భావచిత్రం · వర్చువల్ దీపాలు"
    d.text((W - 70 - d.textlength(lab, font=F_SMALL), 160), lab, font=F_SMALL, fill=(170, 170, 185))
    return img


def card_layer(num, handle):
    """Name card: 'దీపం #N' over the devotee's handle, with a pointer to the lamp below it."""
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    label = f"దీపం #{num}"
    handle = "@" + handle
    w = int(max(tmp.textlength(label, font=F_CARD_T), tmp.textlength(handle, font=F_CARD_N))) + 72
    img = Image.new("RGBA", (w, 210), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, w - 1, 132), 22, fill=NAVY + (205,), outline=GOLD + (255,), width=3)
    d.text((36, 12), label, font=F_CARD_T, fill=GOLD)
    d.text((36, 66), handle, font=F_CARD_N, fill=WHITE)
    d.polygon([(w // 2 - 16, 131), (w // 2 + 16, 131), (w // 2, 158)], fill=GOLD + (255,))
    return img


CARD_IMGS = [card_layer(i + 1, names[i]) for i in range(len(HERO))]
CARD_TIMES = [(8.0, 9.9), (10.2, 11.9), (12.2, 13.6)]


def wall_layer():
    pills = []
    for i, h in enumerate(names):
        txt = f"#{i + 1}  @{h}"
        tw = int(ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=F_PILL)) + 56
        p = Image.new("RGBA", (tw, 74), (0, 0, 0, 0))
        dp = ImageDraw.Draw(p)
        dp.rounded_rectangle((0, 0, tw - 1, 73), 37, fill=(250, 246, 236, 232))
        dp.text((28, 14), txt, font=F_PILL, fill=(40, 30, 20))
        pills.append(p)
    rows, row, x = [], [], 0
    for p in pills:
        if x + p.width > W - 80 and row:
            rows.append(row)
            row, x = [], 0
        row.append(p)
        x += p.width + 20
    rows.append(row)
    img = Image.new("RGBA", (W, 110 * len(rows) + 40), (0, 0, 0, 0))
    y = 20
    for r in rows:
        x = (W - (sum(p.width for p in r) + 20 * (len(r) - 1))) // 2
        for p in r:
            img.alpha_composite(p, (x, y))
            x += p.width + 20
        y += 110
    return img


WALL = wall_layer()
END = caption_layer([("స్వామియే శరణం అయ్యప్ప", GOLD)], F_END)


def over(frame, layer, x, y, a=1.0):
    arr = np.asarray(layer).astype(np.float32)
    h, w = arr.shape[:2]
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(W, int(x) + w), min(H, int(y) + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = arr[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
    al = sub[..., 3:4] / 255 * a
    roi = frame[y0:y1, x0:x1]
    roi[:] = roi * (1 - al) + sub[..., :3][..., ::-1] * al


def window(t, ta, tb, f=0.25):
    return float(np.clip(min((t - ta) / f, (tb - t) / f), 0, 1))


ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
valid = idx >= 0
idc = np.clip(idx, 0, None)
ton_map, ph_map, sp_map = ton[idc], phase[idc], speed[idc]
for f in range(int(DUR * FPS)):
    t = f / FPS
    a = np.clip((t - ton_map) / FADE, 0, 1)
    a = np.where(valid, a, ease((t - T0) / (T1 - T0)))
    flick = 1 + 0.07 * np.sin(ph_map + sp_map * t) * valid
    img = base + diff * (a * flick)[..., None]
    g = 0.85 * window(t, 19.4, 22.4, 1.0)                     # the goal: the whole hill lit
    if g > 0:
        img = img * (1 - g) + full * g
    cx, cy, z = camera(t)
    s = (W / SW) * z
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    fr = cv2.warpAffine(np.clip(img, 0, 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_CUBIC,
                        borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    wa = window(t, 13.8, 16.6, 0.4)                            # name wall over a dimmed hill
    if wa > 0:
        fr *= 1 - 0.45 * wa
        drift = (t - 13.8) * 40
        over(fr, WALL, 0, 760 - drift, wa)
    ea = window(t, 28.6, 31.4, 0.5)                            # chant end card
    if ea > 0:
        fr *= 1 - 0.35 * ea
        over(fr, END, 0, 1200, ea)
    for (ta, tb), k, cimg in zip(CARD_TIMES, HERO, CARD_IMGS):
        ca = window(t, ta, tb)
        if ca > 0:
            lx, ly = M @ np.array([XY[k][0], XY[k][1], 1.0])
            over(fr, cimg, lx - cimg.width / 2, ly - 175, ca)
    over(fr, strip_layer(shown_count(t)), 0, 40)
    for (ta, tb, _), cimg in zip(CAPS, CAP_IMGS):
        ca = window(t, ta, tb, 0.2)
        if ca > 0:
            over(fr, cimg, 0, 250, ca)
    ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close()
ff.wait()
print("wrote", OUT)
