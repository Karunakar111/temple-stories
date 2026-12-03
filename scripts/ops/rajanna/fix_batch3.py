"""Scenes 8 to 11 fixes, no paid retry.
E2: crop out the carved figures on the left wall (no invented sacred figures).
R2: crop to Ramayya's smile; the bulls' heads were drawn behind the riders."""
import pathlib
from PIL import Image
ST = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam/stills"
def crop(name, x0, x1, y0):
    im = Image.open(ST / f"{name}.png").convert("RGB")
    w = x1 - x0; h = round(w * 9 / 16)
    im.crop((x0, y0, x1, y0 + h)).resize((2752, 1536), Image.LANCZOS).save(ST / f"{name}-fix.png")
crop("E2", 1180, 2752, 170)
crop("R2", 400, 1360, 150)
print("done")
