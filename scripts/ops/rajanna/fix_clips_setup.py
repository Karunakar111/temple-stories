"""Fixes before the clips (2 Dec review), no new generation.
E1-fix  : travellers and the lit entrance only; the tower and its carved figures cropped off.
E1-push : tighter on the lit entrance with the two heading in (direction toward the sanctum).
E3      : held out (see below).
W2-fix  : Ramayya praying at dawn; the tower cropped off.
N1-dawn : N1's sleeping pose regraded from moonlight toward first dawn, start frame for C4."""
import pathlib
import numpy as np
from PIL import Image, ImageFilter
ST = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam/stills"
def crop(im, x0, x1, y0, out):
    w = x1 - x0; h = round(w * 9 / 16)
    im.crop((x0, y0, x1, y0 + h)).resize((2752, 1536), Image.LANCZOS).save(ST / out)

e1 = Image.open(ST / "E1.png").convert("RGB")
crop(e1, 1100, 2480, 760, "E1-fix.png")
crop(e1, 1250, 2350, 800, "E1-push.png")

w2 = Image.open(ST / "W2.png").convert("RGB")
crop(w2, 1310, 2752, 200, "W2-fix.png")

# E3: no edit. Dimming the doorway left a murky smear and a clean crop is impossible (his head overlaps
# the door frame), so E3 is held out of the cut until a decision (see LOG, 2 Dec).

n1 = np.asarray(Image.open(ST / "N1.png").convert("RGB")).astype(np.float32)
H, W = n1.shape[:2]
lum = n1.mean(axis=2, keepdims=True)
warm = lum * np.array([1.15, 1.0, 0.95], np.float32) * 0.55 + n1 * 0.55   # moonlight blue turned toward grey-warm
warm = warm * 1.12 + 10
yy = np.arange(H)[:, None, None] / H; xx = np.arange(W)[None, :, None] / W
glow = np.clip(1 - np.hypot(xx - 0.85, yy - 0.35) / 0.6, 0, 1) * 0.35           # soft first light from the open side
out = warm * (1 - glow) + np.array([245, 200, 180], np.float32) * glow
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(ST / "N1-dawn.png")
print("done")
