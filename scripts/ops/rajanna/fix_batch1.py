"""Batch 1 fixes, no paid retry: the offering pot leaked into scenes before it exists.
V1: clone cracked soil over the pot. V3, H1, H2, K1: 16:9 crops that exclude it."""
import pathlib
from PIL import Image, ImageDraw, ImageFilter
ST = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam/stills"

def crop(name, x0, x1, y0):
    im = Image.open(ST / f"{name}.png").convert("RGB")
    w = x1 - x0; h = round(w * 9 / 16)
    im.crop((x0, y0, x1, y0 + h)).resize((2752, 1536), Image.LANCZOS).save(ST / f"{name}-fix.png")

im = Image.open(ST / "V1.png").convert("RGB")
box = (1590, 1125, 1862, 1412)                       # pot and its shadow; the foot starts at about 1870
dx = -450                                              # clean cracked soil to the left, same height
patch = im.crop((box[0] + dx, box[1], box[2] + dx, box[3]))
mask = Image.new("L", (box[2] - box[0], box[3] - box[1]), 0)
ImageDraw.Draw(mask).ellipse((8, 8, mask.width - 8, mask.height - 4), fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(10))
im.paste(patch, box[:2], mask); im.save(ST / "V1-fix.png")

crop("V3", 0, 1460, 300)     # medium shot of the vow; pot (x 1473+) and family out of frame
crop("H1", 280, 1830, 120)   # pot (x 1857+) out of frame
crop("H2", 560, 2000, 620)   # wife and boy with the pot (x 2034+) out of frame
crop("K1", 0, 2250, 135)     # covered pot on the shelf (x 2310+) out of frame
print("done")
