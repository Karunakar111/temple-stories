"""Full-bleed 9:16 Instagram version of Rajanna v9 picture (v8 frames) with in-house music (v8 mix).
Each shot is reframed to a 9:16 window (centre per shot, optional slow pan). Titles are rebuilt for the tall frame:
the opening title over the EP03 S06 illustration (itself vertical), the end title over the cart. Telugu captions
(PIL/RAQM PNGs) sit in the lower third, never under a title."""
import json, subprocess, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
EP = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam"; RC = EP / "rough-cut"; REL = EP / "release"
ROOT = EP.parents[1]
E = json.load(open(RC / "edl-v8.json")); CUTS = E["cuts"]; FPS = 25; NF = 4458; W, H = 1080, 1920
CW = 1080 * 1080 / 1920                                   # crop width in the 1920x1080 frame (607.5)
# centre (fraction of frame width) per shot, or (from, to) for a slow pan
C = {2: .80, 3: .52, 4: .75, 5: .50, 6: .55, 7: (.30, .50), 8: .55, 9: (.25, .55), 10: .60, 11: .55, 12: .25, 13: .45,
     14: .45, 15: (.30, .50), 16: .35, 17: .38, 18: .38, 19: .25, 20: .55, 21: .50, 22: .45, 23: .45, 24: .55, 25: .62,
     26: .65, 27: .20, 28: .40, 29: .33, 30: .50, 31: .45, 32: .50, 33: .25, 34: .32, 35: .35, 36: .35, 37: .38,
     38: .45, 39: .45, 40: .60, 41: .35, 42: .55, 43: .47, 44: .75, 45: .47, 46: (.30, .45), 47: .40, 48: .55,
     49: .45, 50: (.40, .60), 51: .35, 52: (.25, .50), 53: (.30, .55), 54: .55, 55: .20, 56: .68, 57: .68, 58: (.35, .50)}
OPEN = [(0.0, .47), (1.20, .55), (3.08, .55), (4.12, .60), (5.16, .22)]   # the opening's own cuts
def centre(t):
    for i, (t0, d, kind, src, _) in enumerate(CUTS):
        if t0 <= t < t0 + d or i == len(CUTS) - 1:
            if i == 0: return [c for s, c in OPEN if t >= s][-1]
            v = C.get(i, .5)
            if isinstance(v, tuple): u = (t - t0) / d; u = u * u * (3 - 2 * u); return v[0] + (v[1] - v[0]) * u
            return v
def vcrop(im, cx):
    x = min(max(cx * 1920 - CW / 2, 0), 1920 - CW)
    return im.crop((round(x), 0, round(x + CW), 1080)).resize((W, H), Image.LANCZOS)
FONT = ROOT / "assets/fonts/NotoSansTelugu_700Bold.ttf"
TF = ImageFont.truetype(str(FONT), 120, layout_engine=ImageFont.Layout.RAQM)
def title(im, y, a):
    if a <= 0: return im
    base = im.convert("RGBA")
    for k, line in enumerate(("రాజన్నకు", "పెట్టిన అన్నం")):
        yy = y + k * 170
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2 + 4, yy + 5), line, font=TF, fill=(0, 0, 0, int(210 * a)), anchor="mm"); sh = sh.filter(ImageFilter.GaussianBlur(7))
        ly = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ly).text((W / 2, yy), line, font=TF, fill=(255, 236, 200, int(255 * a)), anchor="mm")
        base.alpha_composite(sh); base.alpha_composite(ly)
    return base.convert("RGB")
s06 = Image.open(ROOT / "episodes/ep03-vemulavada/assets/ep03-S06-still.png").convert("RGB")
s06 = s06.resize((W, round(s06.height * W / s06.width)), Image.LANCZOS)
t_open, d_open = CUTS[1][0], CUTS[1][1]
t_end = CUTS[59][0]
c5 = sorted((RC / "tmp8").glob("v_C5_2.6_1.0/*.jpg"))
caps = json.load(open(REL / "igcap/cues.json")); capim = {p: Image.open(EP.parents[1] / "episodes/ep-rajanna-annam" / p.split("ep-rajanna-annam/")[-1]) if False else Image.open(EP / p) for _, _, p in caps}
out = REL / "rajanna-annam-instagram-vertical.mp4"
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-i", str(RC / "mix-v8.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                       "-t", f"{E['end']}", str(out)], stdin=subprocess.PIPE)
for n in range(1, NF + 1):
    t = (n - 1) / FPS
    if t_open <= t < t_open + d_open:                                  # opening title over the vertical S06
        u = (t - t_open) / d_open; z = 1 + 0.04 * u * u * (3 - 2 * u)
        sw, sh_ = W / z, H / z; x0 = (W - sw) / 2; y0 = (s06.height - sh_) / 2
        fr = s06.crop((x0, y0, x0 + sw, y0 + sh_)).resize((W, H), Image.LANCZOS)
        tt = t - t_open; fr = title(fr, 1330, max(0.0, min(1.0, tt / 0.3, (2.8 - tt) / 0.4)))
    elif t >= t_end:                                                  # end title over the moving cart, then fade
        i = n - 1 - round(t_end * FPS)
        src = Image.open(c5[min(i, len(c5) - 1)]).convert("RGB") if c5 else Image.open(RC / f"tmp8/seq/{n:06d}.jpg").convert("RGB")
        fr = title(vcrop(src, .45), 330, min(1.0, (t - t_end) / 0.3))
        k = min(1.0, max(0.0, (E["end"] - t) / 0.4)); fr = Image.eval(fr, lambda v: int(v * k)) if k < 1 else fr
    else:
        fr = vcrop(Image.open(RC / f"tmp8/seq/{n:06d}.jpg").convert("RGB"), centre(t))
        for a, b, p in caps:
            if a <= t < b: fr.paste(capim[p], (0, 1500), capim[p]); break
    ff.stdin.write(fr.tobytes())
ff.stdin.close(); ff.wait(); print(out)
