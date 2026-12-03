"""Contact sheet: python3 contact.py out.jpg NAME... (stills/NAME.png), labelled, 3 per row."""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFont
ST = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam/stills"
out, names = sys.argv[1], sys.argv[2:]
W, H, C = 800, 450, 3
rows = (len(names) + C - 1) // C
sheet = Image.new("RGB", (W * C, (H + 40) * rows), "white")
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
for i, n in enumerate(names):
    im = Image.open(ST / f"{n}.png").convert("RGB").resize((W, H))
    x, y = (i % C) * W, (i // C) * (H + 40)
    sheet.paste(im, (x, y + 40)); ImageDraw.Draw(sheet).text((x + 10, y + 6), n, fill="black", font=f)
sheet.save(out, quality=85)
