"""Board and roundel masks for the 18 Swamis corridor. Telugu shaped with PIL + RAQM (never in Blender or AI).
Writes white-on-black masks: board-<n>.png (2048x660) and num-<n>.png (512x512)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = sys.argv[1] if len(sys.argv) > 1 else "assets/fonts/NotoSansTelugu_900Black.ttf"
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/swamis18"
NAMES = {1: "కన్నె స్వామి", 2: "కత్తి స్వామి", 3: "గంట స్వామి", 4: "గద స్వామి", 5: "విల్లు స్వామి"}

def fit(text, w, h, start):
    s = start
    while True:
        f = ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
        b = f.getbbox(text, language="te")
        if b[2] - b[0] <= w and b[3] - b[1] <= h or s < 40:
            return f, b
        s -= 6

for n, name in NAMES.items():
    W, H = 2048, 660
    im = Image.new("L", (W, H), 0)
    f, b = fit(name, W * 0.84, H * 0.62, 420)
    d = ImageDraw.Draw(im)
    x = (W - (b[2] - b[0])) / 2 - b[0]
    y = (H - (b[3] - b[1])) / 2 - b[1]
    d.text((x, y), name, font=f, fill=255, language="te")
    im.save(os.path.join(OUT, f"board-{n}.png"))
    R = 512
    im = Image.new("L", (R, R), 0)
    f = ImageFont.truetype(FONT, 330, layout_engine=ImageFont.Layout.RAQM)
    b = f.getbbox(str(n))
    ImageDraw.Draw(im).text(((R - (b[2] - b[0])) / 2 - b[0], (R - (b[3] - b[1])) / 2 - b[1]), str(n), font=f, fill=255)
    im.save(os.path.join(OUT, f"num-{n}.png"))
print("ok")
