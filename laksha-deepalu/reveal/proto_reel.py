"""Laksha Deepalu prototype: lamps light from the temple down to today's count, camera follows, counter strip.
Usage: python3 proto_reel.py WORKDIR OUT.mp4 [COUNT] [DAYS_LEFT]"""
import sys, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

WORK, OUT = sys.argv[1], sys.argv[2]
COUNT = int(sys.argv[3]) if len(sys.argv) > 3 else 10800
DAYS = int(sys.argv[4]) if len(sys.argv) > 4 else 25
GOAL = 100000
ROOT = "/home/claude/temple-stories"
LOOK = f"{ROOT}/laksha-deepalu/look"
FONT = f"{ROOT}/assets/fonts/NotoSansTelugu_700Bold.ttf"
FONT_M = f"{ROOT}/assets/fonts/NotoSansTelugu_500Medium.ttf"
FPS, DUR, W, H = 30, 10.0, 1080, 1920

lit = cv2.imread(f"{LOOK}/concept-C-magical-devotional.png").astype(np.float32)
base = cv2.imread(f"{WORK}/base_unlit.png").astype(np.float32)
full = cv2.imread(f"{LOOK}/concept-C-fully-lit.png").astype(np.float32)
idx = np.load(f"{WORK}/lamp_index.npy")
NL = int(idx.max()) + 1
SH, SW = lit.shape[:2]
diff = lit - base
rng = np.random.default_rng(7)
phase = rng.uniform(0, 2 * np.pi, NL).astype(np.float32)
speed = rng.uniform(5, 9, NL).astype(np.float32)

def ease(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

T0, T1 = 1.0, 6.5                     # lamps light between these times
ton = T0 + (T1 - T0) * (np.arange(NL) / max(NL - 1, 1)) ** 1.15   # rank order = temple first
FADE = 0.25

def lamps_lit(t):
    return int(np.sum(ton + FADE <= t))

def shown_count(t):
    if t < T0: return 1
    return max(1, min(COUNT, round(COUNT * lamps_lit(t) / NL)))

# camera: (centre x, centre y, zoom) keyframes in source pixels
def camera(t):
    keys = [(0.0, 790, 900, 2.05), (1.0, 790, 930, 1.95), (6.5, 768, 1376, 1.0), (8.0, 768, 1376, 1.04), (10.0, 768, 1376, 1.10)]
    for (ta, xa, ya, za), (tb, xb, yb, zb) in zip(keys, keys[1:]):
        if t <= tb:
            u = ease((t - ta) / (tb - ta)); return xa + (xb - xa) * u, ya + (yb - ya) * u, za + (zb - za) * u
    return keys[-1][1:]

def font(path, sz):
    return ImageFont.truetype(path, sz, layout_engine=ImageFont.Layout.RAQM)

F_STRIP, F_NUM, F_SMALL, F_CAP = font(FONT, 40), font(FONT, 54), font(FONT_M, 30), font(FONT, 66)
GOLD, WHITE, NAVY = (242, 181, 68), (250, 246, 236), (10, 16, 34)

def ind(n):  # Indian digit grouping
    s = str(n)
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ",".join(parts + [tail])

CAPS = [(0.0, 1.6, [("ఒక్క దీపంతో ", WHITE), ("మొదలైంది", GOLD)]),
        (1.6, 4.0, [("మీలో ఒక్కొక్కరు, ", WHITE), ("ఒక్కో దీపం", GOLD)]),
        (4.0, 6.5, [("దీపాలు ", WHITE), ("వెలుగుతున్నాయి", GOLD)]),
        (6.5, 8.0, [("ఈ రోజు ", WHITE), (f"{ind(COUNT)} దీపాలు", GOLD)]),
        (8.0, 10.0, [("మకరజ్యోతి నాటికి ", WHITE), ("లక్ష దీపాలు", GOLD)])]

def caption_layer(parts):
    img = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    widths = [d.textlength(t, font=F_CAP) for t, _ in parts]
    if sum(widths) > W - 120:   # two lines
        lines = [[parts[0]], parts[1:]]
    else:
        lines = [parts]
    y = 40 if len(lines) == 2 else 90
    for line in lines:
        tw = sum(d.textlength(t, font=F_CAP) for t, _ in line); x = (W - tw) / 2
        for t, col in line:
            sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x, y + 3), t, font=F_CAP, fill=(0, 0, 0, 200))
            img.alpha_composite(sh.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(6)))
            d.text((x, y), t, font=F_CAP, fill=col)
            x += d.textlength(t, font=F_CAP)
        y += 96
    return img

CAP_IMGS = [caption_layer(p) for _, _, p in CAPS]

def strip_layer(n):
    img = Image.new("RGBA", (W, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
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

def over(frame, layer, x, y, a=1.0):
    arr = np.asarray(layer).astype(np.float32); al = arr[..., 3:4] / 255 * a
    h, w = arr.shape[:2]; roi = frame[y:y + h, x:x + w]
    roi[:] = roi * (1 - al) + arr[..., :3][..., ::-1] * al

ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT],
                      stdin=subprocess.PIPE)
valid = idx >= 0; idc = np.clip(idx, 0, None)
ton_map = ton[idc]; ph_map = phase[idc]; sp_map = speed[idc]
for f in range(int(DUR * FPS)):
    t = f / FPS
    a = np.clip((t - ton_map) / FADE, 0, 1)
    a = np.where(valid, a, ease((t - T0) / (T1 - T0)))           # glow between lamps follows overall progress
    flick = 1 + 0.07 * np.sin(ph_map + sp_map * t) * valid
    img = base + diff * (a * flick)[..., None]
    if t > 8.0:                                                   # glimpse of the goal: the whole hill lit
        g = ease((t - 8.0) / 1.2) * 0.85
        img = img * (1 - g) + full * g
    cx, cy, z = camera(t)
    s = (W / SW) * z
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    fr = cv2.warpAffine(np.clip(img, 0, 255).astype(np.uint8), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    n = GOAL if t > 9.2 and False else shown_count(t)
    over(fr, strip_layer(n), 0, 40)
    for (ta, tb, _), cimg in zip(CAPS, CAP_IMGS):
        if ta <= t < tb:
            fa = min(1, (t - ta) / 0.2, (tb - t) / 0.2)
            over(fr, cimg, 0, 250, fa)
    ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
print("wrote", OUT)
