"""Sabarimala 18 steps: rough cut v1 (frame renderer, PIL/RAQM text, ffmpeg).

Picture follows narration v2 (takes/narration-v2.wav, timing in narration_v2.py): hook answered
at 4.9 s, hard cuts in the natural pauses, no black cards, no waits. Sound: in-house tanpura bed
(boost-safe) ducked under the narration, -14 LUFS. Captions are not burned in this cut.
Usage: python3 scripts/ops/sabarimala/rough_cut_v1.py [--preview]   (preview = 540x960)
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from gudi import audio_mix  # noqa: E402

EP = ROOT / "episodes" / "ep-sabarimala-18-steps"
ST, CL, ED = EP / "stills", EP / "clips", EP / "edit"
OUT = EP / "rough-cut"
assert features.check("raqm")
RAQM = ImageFont.Layout.RAQM
FB = str(ROOT / "assets/fonts/NotoSansTelugu_700Bold.ttf")
FM = str(ROOT / "assets/fonts/NotoSansTelugu_500Medium.ttf")
FPS = 30
W, H = 1080, 1920
TOTAL = 103.0
_fonts = {}


def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size, layout_engine=RAQM)
    return _fonts[k]


# ---------------------------------------------------------------- sources
_img = {}


def still(name):
    if name not in _img:
        _img[name] = Image.open(ST / name).convert("RGB")
    return _img[name]


def box(cx, cy, w, src=(1536, 2752)):
    h = w * 16 / 9
    x0 = max(0, min(src[0] - w, cx - w / 2))
    y0 = max(0, min(src[1] - h, cy - h / 2))
    return (x0, y0, x0 + w, y0 + h)


FULL = (0, 0, 1536, 2752)


def lerp_box(b0, b1, u):
    return tuple(a + (b - a) * u for a, b in zip(b0, b1))


def zoom_box(b, z, fx=0.5, fy=0.5):
    """Shrink box b by factor z about the focus point (fx, fy) given as fractions of b."""
    x0, y0, x1, y1 = b
    w, h = (x1 - x0) / z, (y1 - y0) / z
    cx, cy = x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy
    nx0 = min(max(x0, cx - w * fx), x1 - w)
    ny0 = min(max(y0, cy - h * fy), y1 - h)
    return (nx0, ny0, nx0 + w, ny0 + h)


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))


class Clip:
    """Frames of a generated clip, decoded once at 30 fps and scaled to fill 1080x1920."""

    _loaded = []      # decoded lazily; at most two clips held at once (each is about 1 GB at full size)

    def __init__(self, path):
        self.path, self.frames = path, None

    def _load(self):
        if self.frames is None:
            while len(Clip._loaded) >= 2:
                Clip._loaded.pop(0).frames = None
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.path), "-vf",
                                  f"fps={FPS},scale={W}:-2:flags=lanczos,crop={W}:{H}",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
            self.frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
            Clip._loaded.append(self)
        return self.frames

    def at(self, t):
        frames = self._load()
        i = min(len(frames) - 1, max(0, int(round(t * FPS))))
        return Image.fromarray(frames[i])


# ---------------------------------------------------------------- text helpers
def text_c(d, y, t, f, fill, stroke=5):
    w = d.textlength(t, font=f)
    d.text(((W - w) / 2, y), t, font=f, fill=fill, stroke_width=stroke, stroke_fill=(22, 12, 4))


def tag(im, t):
    d = ImageDraw.Draw(im, "RGBA")
    f = font(FM, 32)
    w = d.textlength(t, font=f)
    d.rounded_rectangle([36, H - 98, 36 + w + 34, H - 44], 18, fill=(0, 0, 0, 120))
    d.text((53, H - 95), t, font=f, fill=(255, 238, 205))


# ---------------------------------------------------------------- the 18-step graphic (S06)
# Tread edges of S06 in source px, step 1 (bottom) to step 18 (top), and the step's
# horizontal extent at that height (interpolated between the bottom and top steps).
NOSE = [2191, 1993, 1812, 1651, 1507, 1380, 1265, 1165, 1072, 985, 908, 840, 780, 730, 675, 628, 585, 550]
TOP_EDGE = 500  # back edge of step 18's visible tread


def step_x(y):
    u = (2191 - y) / (2191 - 550)
    return 239 + (580 - 239) * u, 1297 + (959 - 1297) * u


FLOOR = 2420  # foot of step 1


def step_poly(k):
    """Polygon (source px) for step k (1-based): its tread edge and the riser face below it,
    down to the previous step's edge (or the floor for step 1)."""
    y_top = NOSE[k - 1] - 8
    y_bot = (NOSE[k - 2] - 8) if k > 1 else FLOOR
    l0, r0 = step_x(y_top)
    l1, r1 = step_x(y_bot)
    return [(l0, y_top), (r0, y_top), (r1, y_bot), (l1, y_bot)]


S06_SCALE = W / 1536  # S06 shown full width, top-aligned (1080 x 1935 -> crop 1920)


_base = {}


def fitted(name, scale):
    if name not in _base:
        _base[name] = still(name).resize((W, round(2752 * scale)), Image.LANCZOS).crop((0, 0, W, H)).convert("RGBA")
    return _base[name].copy()


def s06_frame(lit, t_lit):
    base = fitted("S06.png", S06_SCALE)
    if lit:
        glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(glow)
        a = int(150 * min(1.0, t_lit / 0.25))  # full strength within 0.25 s of the word
        for k in lit:
            pts = [(x * S06_SCALE, y * S06_SCALE) for x, y in step_poly(k)]
            d.polygon(pts, fill=(255, 250, 215, a))
            d.line(pts + [pts[0]], fill=(255, 255, 240, min(255, a + 60)), width=4)
        base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(3)))
    return base.convert("RGB")


# ---------------------------------------------------------------- arrow flight on S15v2
ARROW = Image.open(ED / "arrow-sprite.png").convert("RGBA").crop((20, 10, 225, 330))
ARROW_HEAD_ANGLE = None


def arrow_axis():
    a = np.asarray(ARROW.getchannel("A")).astype(float)
    ys, xs = np.nonzero(a > 128)
    cov = np.cov(np.vstack([xs, ys]))
    vx, vy = np.linalg.eigh(cov)[1][:, -1]
    ang = math.degrees(math.atan2(vy, vx))
    # the head points down-left in the sprite: choose the axis direction toward the bottom-left
    if vx > 0:
        ang += 180
    return ang


S15_SCALE = W / 1536
P0 = (600 * S15_SCALE, 1470 * S15_SCALE)    # at the bow
P1 = (930 * S15_SCALE, 420 * S15_SCALE)     # arc control
P2 = (1312 * S15_SCALE, 812 * S15_SCALE)    # the summit


def bez(u):
    x = (1 - u) ** 2 * P0[0] + 2 * (1 - u) * u * P1[0] + u * u * P2[0]
    y = (1 - u) ** 2 * P0[1] + 2 * (1 - u) * u * P1[1] + u * u * P2[1]
    return x, y


def arrow_frame(tl, fly0, fly1, land):
    base = fitted("S15v2.png", S15_SCALE)
    global ARROW_HEAD_ANGLE
    if ARROW_HEAD_ANGLE is None:
        ARROW_HEAD_ANGLE = arrow_axis()
    if tl >= fly0:
        u = min(1.0, (tl - fly0) / (fly1 - fly0))
        ue = 1 - (1 - u) ** 1.6  # fast off the string, easing into the hill
        # trail
        trail = Image.new("RGBA", base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(trail)
        n = 40
        pts = [bez(ue * i / n) for i in range(n + 1)]
        for i in range(n):
            fade = i / n
            d.line([pts[i], pts[i + 1]], fill=(255, 205, 100, int(255 * fade)), width=max(3, int(18 * fade)))
        base.alpha_composite(trail.filter(ImageFilter.GaussianBlur(4)))
        if u < 1.0:
            x, y = bez(ue)
            x2, y2 = bez(min(1.0, ue + 0.01))
            heading = math.degrees(math.atan2(y2 - y, x2 - x))
            s = 0.75 - 0.45 * ue
            spr = ARROW.resize((max(1, int(ARROW.width * s)), max(1, int(ARROW.height * s))), Image.LANCZOS)
            spr = spr.rotate(ARROW_HEAD_ANGLE - heading, expand=True, resample=Image.BICUBIC)
            base.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
    if tl >= land:
        k = max(0.0, 1 - (tl - land) / 0.9)
        fl = Image.new("RGBA", base.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(fl)
        r = 60 + 140 * (1 - k)
        d.ellipse([P2[0] - r, P2[1] - r, P2[0] + r, P2[1] + r], fill=(255, 225, 140, int(200 * k)))
        base.alpha_composite(fl.filter(ImageFilter.GaussianBlur(25)))
        glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([P2[0] - 40, P2[1] - 40, P2[0] + 40, P2[1] + 40], fill=(255, 230, 160, 110))
        base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    return base.convert("RGB")


# ---------------------------------------------------------------- ending: upper body in the light
def ending_upper():
    """Upper-body crop toward the light: the planted-feet problem is out of frame.
    Built at full cut-out resolution on an enlarged crop of S06's lit landing."""
    cut = Image.open(ED / "pilgrim-standing.png").convert("RGBA")
    s = 2.1
    fig = cut.resize((int(cut.width * s), int(cut.height * s)), Image.LANCZOS)
    # background: S06 around the top of the flight, enlarged to the same perspective scale
    mag = s / 0.37
    bw, bh = W / mag, H / mag
    cx, cy = 772, 350  # above the top edge: glow only, no step stripes behind him
    bg = still("S18-end-composite.png").crop((int(cx - bw / 2), int(cy - bh / 2), int(cx + bw / 2), int(cy + bh / 2)))
    bg = bg.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.5))
    # paint the old small figure out with the surrounding glow before placing the large one
    base = bg.convert("RGBA")
    clean = still("S06.png").crop((int(cx - bw / 2), int(cy - bh / 2), int(cx + bw / 2), int(cy + bh / 2)))
    base = clean.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.5)).convert("RGBA")
    rgb = fig.convert("RGB")
    from PIL import ImageEnhance
    rgb = Image.blend(ImageEnhance.Brightness(rgb).enhance(0.8), Image.new("RGB", rgb.size, (255, 195, 100)), 0.06)
    rgb.putalpha(fig.getchannel("A"))
    x = int(W / 2 - rgb.width / 2 + 14)
    y = int(H * 0.30)
    base.alpha_composite(rgb, (x, y))
    halo = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([W * 0.1, y - 260, W * 0.9, y + 520], fill=(255, 228, 160, 40))
    base.alpha_composite(halo.filter(ImageFilter.GaussianBlur(90)))
    return base.convert("RGB")


# ---------------------------------------------------------------- the timeline
LEGEND = "అయ్యప్ప కథ · భావచిత్రం"
ILLUS = "భావచిత్రం"
EXPL = "వివరణ చిత్రం"

# (start, end, kind, args, label)
TL = [
    (0.00, 4.71, "clip", dict(c="C1", ss=0.0, se=4.0), ILLUS),                     # L01 hook
    (4.71, 8.18, "still", dict(s="S05.png", b0=box(720, 760, 780), z=1.06, fy=0.35), ILLUS),   # L06 answer
    (8.18, 10.50, "still", dict(s="S01.png", b0=box(800, 1300, 600), z=1.08, fy=0.25), ILLUS),  # L02 bundle
    (10.50, 14.33, "still", dict(s="S02.png", b0=FULL, z=1.07, fx=0.45, fy=0.35), ILLUS),     # L03 ghee
    (14.33, 18.58, "still", dict(s="S03.png", b0=FULL, z=1.06, fx=0.5, fy=0.7), ILLUS),        # L04 into the bundle
    (18.58, 22.64, "still", dict(s="S04.png", b0=FULL, z=1.06, fx=0.45, fy=0.3), ILLUS),       # L05 mala, 41 days
    (22.64, 25.76, "tilt", dict(), EXPL),                                                      # L07 why 18
    (25.76, 28.97, "still", dict(s="S07.png", b0=FULL, z=1.06, fx=0.7, fy=0.65), LEGEND),     # L08 king
    (28.97, 33.84, "still", dict(s="S08.png", b0=FULL, z=1.07, fx=0.55, fy=0.55), LEGEND),    # L09 riverbank
    (33.84, 36.94, "still", dict(s="S08.png", b0=box(900, 1600, 700), z=1.08, fx=0.55, fy=0.6), LEGEND),  # L10 bell
    (36.94, 42.57, "still", dict(s="S09.png", b0=FULL, z=1.07, fx=0.45, fy=0.4), LEGEND),     # L11 prince
    (42.57, 47.13, "still", dict(s="S10.png", b0=FULL, z=1.06, fx=0.6, fy=0.45), LEGEND),     # L12 plot
    (47.13, 51.10, "still", dict(s="S11.png", b0=FULL, z=1.06, fx=0.35, fy=0.45), LEGEND),    # L13 physician
    (51.10, 54.79, "still", dict(s="S10.png", b0=box(1050, 1250, 700), z=1.07, fx=0.5, fy=0.4), LEGEND),  # L14 minister
    (54.79, 59.99, "clip", dict(c="C3", ss=0.95, se=5.04), LEGEND),                          # L15 Mahishi
    (59.99, 62.82, "clip", dict(c="C2", ss=0.0, se=2.83), LEGEND),                           # L16 tigress
    (62.82, 66.15, "still", dict(s="S14.png", b0=FULL, z=1.06, fx=0.45, fy=0.45), LEGEND),    # L17 king bows
    (66.15, 71.80, "arrow", dict(fly0=68.55, fly1=70.95, land=70.95), LEGEND),               # L18 arrow
    (71.80, 76.30, "still", dict(s="S14.png", b0=box(880, 1000, 760), z=1.06, fx=0.5, fy=0.4), LEGEND),   # L19 18 steps asked
    (76.30, 90.76, "count", dict(), EXPL),                                                     # L20-L24
    (90.76, 94.28, "clip", dict(c="C1", ss=0.3, se=3.82, zoom=1.12), ILLUS),                 # L25 step by step
    (94.28, TOTAL, "end", dict(), ILLUS),                                                     # L26 + chant
]

COUNT = [  # (word start in film s, steps lit, text)
    (81.33, range(1, 6), "5 ఇంద్రియాలు"),
    (82.68, range(6, 14), "8 రాగాలు"),
    (86.01, range(14, 17), "3 గుణాలు"),
    (89.28, range(17, 19), "విద్య, అవిద్య"),
]
CHANT_AT = 99.30
# overridable by later cuts (v3): hook title style, ending fade
TITLE = dict(path=FM, size=56, y=46, fill=(245, 205, 110), stroke=5, shade=0)
END_FADE = None   # (start, end): picture and chant text fade to dark
CHANT_TEXT = "స్వామియే శరణం అయ్యప్ప"
CHANT_SECOND_AT = None  # when set, the first word shows alone until this time, then the rest joins in place


def render_still(a, u):
    b1 = zoom_box(a["b0"], a["z"], a.get("fx", 0.5), a.get("fy", 0.5))
    b = lerp_box(a["b0"], b1, ease(u))
    return still(a["s"]).crop(tuple(int(round(v)) for v in b)).resize((W, H), Image.LANCZOS)


def frame(t, clips, end_img):
    for s0, s1, kind, a, label in TL:
        if s0 <= t < s1 or (kind == "end" and t >= s0):
            break
    u = (t - s0) / (s1 - s0)
    if kind == "still":
        im = render_still(a, u)
    elif kind == "clip":
        ct = a["ss"] + (a["se"] - a["ss"]) * u
        im = clips[a["c"]].at(ct)
        if a.get("box"):     # crop (x0, y0, x1, y1) in film pixels, 9:16, scaled back to the frame
            im = im.crop(a["box"]).resize((W, H), Image.LANCZOS)
        if a.get("zoom"):
            z = a["zoom"]
            w, h = W / z, H / z
            im = im.crop((int((W - w) / 2), 0, int((W + w) / 2), int(h))).resize((W, H), Image.LANCZOS)  # top-anchored: head and bundle stay in
    elif kind == "tilt":
        full = still("S06.png")
        b0 = (0, 1300, 1536, 2752)          # the lower steps
        b1 = (0, 300, 1536, 1752)           # up to the light
        bb = lerp_box(b0, b1, ease(u))
        hh = bb[3] - bb[1]
        ww = hh * 9 / 16
        cx = 768
        im = full.crop((int(cx - ww / 2), int(bb[1]), int(cx + ww / 2), int(bb[3]))).resize((W, H), Image.LANCZOS)
    elif kind == "count":
        lit, t_lit, txt = [], 0, None
        for w0, steps, label_txt in COUNT:
            if t >= w0:
                lit, t_lit, txt = list(steps), t - w0, label_txt
        im = s06_frame(lit, t_lit)
        if txt:
            text_c(ImageDraw.Draw(im), 150, txt, font(FB, 86), (255, 255, 255), stroke=6)
    elif kind == "arrow":
        im = arrow_frame(t, a["fly0"], a["fly1"], a["land"])
    elif kind == "end":
        z = 1.0 + 0.10 * ease((t - s0) / (TOTAL - s0))
        w, h = W / z, H / z
        im = end_img.crop((int((W - w) / 2), int(H * 0.30 - h * 0.30), int((W + w) / 2), int(H * 0.30 + h * 0.70))).resize((W, H), Image.LANCZOS)
        if t >= CHANT_AT:
            k = min(1.0, (t - CHANT_AT) / 0.35)
            veil = Image.new("RGB", (W, H), (255, 236, 190))
            im = Image.blend(im, veil, 0.25 * k)
            d = ImageDraw.Draw(im)
            f = font(FB, 92)
            if CHANT_SECOND_AT and t < CHANT_SECOND_AT:
                first = CHANT_TEXT.split(" ")[0]
                x = (W - d.textlength(CHANT_TEXT, font=f)) / 2
                d.text((x, 1320), first, font=f, fill=(255, 255, 255), stroke_width=7, stroke_fill=(22, 12, 4))
            else:
                text_c(d, 1320, CHANT_TEXT, f, (255, 255, 255), stroke=7)
    if t < 4.71:  # the hook: place small above the bundle, question low, clear of head and hands
        d = ImageDraw.Draw(im)
        if TITLE["shade"]:
            sh = Image.new("L", (1, 260))
            sh.putdata([int(TITLE["shade"] * (1 - y / 259) ** 1.5) for y in range(260)])
            im.paste(Image.new("RGB", (W, 260), (10, 6, 2)), (0, 0), sh.resize((W, 260)))
            d = ImageDraw.Draw(im)
        text_c(d, TITLE["y"], "శబరిమల", font(TITLE["path"], TITLE["size"]), TITLE["fill"], stroke=TITLE["stroke"])
        text_c(d, 1190, "ఇరుముడి లేకుండా", font(FB, 92), (255, 255, 255), stroke=7)
        q2 = "ఆ 18 మెట్లు ఎందుకు ఎక్కనివ్వరు?"
        size = 76
        while d.textlength(q2, font=font(FB, size)) > W - 90:
            size -= 2
        text_c(d, 1318, q2, font(FB, size), (255, 255, 255), stroke=7)
    if label and not (kind == "end" and t >= CHANT_AT):
        tag(im, label)
    if END_FADE and t > END_FADE[0]:
        k = min(1.0, (t - END_FADE[0]) / (END_FADE[1] - END_FADE[0]))
        im = Image.blend(im, Image.new("RGB", (W, H), (8, 5, 2)), k * k)
    return im


def main():
    preview = "--preview" in sys.argv
    OUT.mkdir(exist_ok=True)
    clips = {"C1": Clip(CL / "C1-climb.mp4"), "C2": Clip(CL / "C2-tigress.mp4"), "C3": Clip(CL / "C3-mahishi.mp4")}
    end_img = ending_upper()
    end_img.save(ST / "S19-end-upper.png")
    size = (540, 960) if preview else (W, H)
    picture = OUT / ("picture-preview.mp4" if preview else "picture.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", str(picture)], stdin=subprocess.PIPE)
    n = int(round(TOTAL * FPS))
    for i in range(n):
        im = frame(i / FPS, clips, end_img)
        if preview:
            im = im.resize(size, Image.BILINEAR)
        ff.stdin.write(im.tobytes())
        if i % 300 == 0:
            print(f"  frame {i}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    bed = audio_mix.make_bed(OUT / "bed.wav", TOTAL, seed=18)
    mixf = audio_mix.mix(EP / "takes" / "narration-v2.wav", bed, OUT / "mix.wav", TOTAL, 0.0)
    checks, problems = audio_mix.verify_mix(mixf, EP / "takes" / "narration-v2.wav", TOTAL, 0.0)
    print("mix", "ok" if not problems else problems, checks)
    final = OUT / ("sabarimala-rough-v1-preview.mp4" if preview else "sabarimala-rough-v1.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(picture), "-i", str(mixf), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    print(final)


if __name__ == "__main__":
    main()
