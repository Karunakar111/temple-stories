"""Opening test v2 for the short film (16:9, about 8.4 s, temporary audio).

Beats: O1 wide (boy's line starts at 0.25 s), O2 boy, O3 hands stopped on the knot,
O4 Ramayya's face, title card (no label on screen). Stills are reused in the full film.
"""
import subprocess, pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[3]
EP = ROOT / "episodes/ep-rajanna-annam"
ST = EP / "stills"
OUT = EP / "opening-test"
OUT.mkdir(exist_ok=True)
TMP = OUT / "tmp"
TMP.mkdir(exist_ok=True)
FONT = ROOT / "assets/fonts/NotoSansTelugu_700Bold.ttf"
FONT_M = ROOT / "assets/fonts/NotoSansTelugu_500Medium.ttf"
FPS = 25
W, H = 1920, 1080
SW, SH = 2752, 1536

# (file, seconds, start box, end box) boxes are (cx, cy, width) in source pixels, 16:9
SHOTS = [
    ("O1-v2.png", 1.15, (1376, 768, 2752), (1500, 820, 2500)),  # wide: old man, pot, Ramayya, boy at the yoked bulls
    ("O2-v2.png", 2.45, (1376, 768, 2752), (1750, 760, 2000)),  # boy objecting, push toward him and his pointing hand
    ("O3-v2.png", 1.60, (1376, 768, 2752), (1500, 700, 1900)),  # fingers paused on the loosened string
    ("O4-v2.png", 1.80, (1376, 768, 2752), (1550, 740, 2300)),  # concern and hesitation, pot rim kept in frame
]
TITLE = ("రాజన్నకు పెట్టిన అన్నం", 1.40, 92, FONT)
# The label "కల్పిత భక్తి కథ" is never drawn on video: caption and YouTube description only.
LINE_AT = 0.25


def frames(src, secs, a, b, name):
    im = Image.open(ST / src).convert("RGB")
    n = round(secs * FPS)
    d = TMP / name
    d.mkdir(exist_ok=True)
    for i in range(n):
        t = i / max(n - 1, 1)
        t = t * t * (3 - 2 * t)
        cx, cy, w = (a[k] + (b[k] - a[k]) * t for k in range(3))
        h = w * 9 / 16
        x0 = min(max(cx - w / 2, 0), SW - w)
        y0 = min(max(cy - h / 2, 0), SH - h)
        im.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.LANCZOS).save(d / f"{i:04d}.jpg", quality=92)
    return d


def card(text, secs, size, font, name):
    d = TMP / name
    d.mkdir(exist_ok=True)
    f = ImageFont.truetype(str(font), size, layout_engine=ImageFont.Layout.RAQM)
    n = round(secs * FPS)
    for i in range(n):
        a = min(1, i / 6, (n - 1 - i) / 4)
        im = Image.new("RGB", (W, H), (0, 0, 0))
        dr = ImageDraw.Draw(im)
        c = int(235 * max(a, 0))
        dr.text((W / 2, H / 2), text, font=f, fill=(c, int(c * 0.86), int(c * 0.6)), anchor="mm")
        im.save(d / f"{i:04d}.jpg", quality=92)
    return d


def main():
    parts = []
    for k, (src, secs, a, b) in enumerate(SHOTS):
        parts.append(frames(src, secs, a, b, f"s{k}"))
    parts.append(card(TITLE[0], TITLE[1], TITLE[2], TITLE[3], "title"))
    seq = TMP / "seq"
    seq.mkdir(exist_ok=True)
    for p in seq.glob("*.jpg"):
        p.unlink()
    i = 0
    for d in parts:
        for f in sorted(d.glob("*.jpg")):
            (seq / f"{i:05d}.jpg").symlink_to(f)
            i += 1
    dur = i / FPS
    pic_end = sum(s[1] for s in SHOTS)
    # temporary audio: faint brown-noise breeze under the pictures, boy's take at LINE_AT, silence on the cards
    son = EP / "voice-test/son.mp3"
    out = OUT / "opening-test-v2.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(FPS), "-i", str(seq / "%05d.jpg"),
        "-i", str(son),
        "-f", "lavfi", "-t", f"{pic_end:.2f}", "-i", "anoisesrc=color=brown:amplitude=0.6:sample_rate=48000",
        "-filter_complex",
        f"[1:a]adelay={int(LINE_AT*1000)}|{int(LINE_AT*1000)},apad[v];"
        f"[2:a]lowpass=f=500,volume=0.05,afade=t=out:st={pic_end-0.4:.2f}:d=0.4,apad[n];"
        f"[v][n]amix=inputs=2:normalize=0,atrim=0:{dur:.2f}[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{dur:.2f}", str(out),
    ], check=True)
    print(out, f"{dur:.2f}s", "pictures end", f"{pic_end:.2f}s")


if __name__ == "__main__":
    main()
