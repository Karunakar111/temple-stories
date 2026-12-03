"""Opening and ending composites on the exact 18-step staircase (S06), no generation.

The pilgrim is cut from S16v2 (colour key, edit/pilgrim-cut.png) and placed:
  open: feet on step 2, right foot lifting toward step 3 (C1 start frame);
  end:  feet on step 18, at the top landing in the light (L26 "చివరి మెట్టు").
Tread edges of S06 (orig px, measured): 2191 (step 1) 1993 1812 1651 1507 1380 ... 550 (step 18).
"""
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

EP = Path(__file__).resolve().parents[3] / "episodes" / "ep-sabarimala-18-steps"
base = Image.open(EP / "stills" / "S06.png").convert("RGBA")
cut = Image.open(EP / "edit" / "pilgrim-cut.png").convert("RGBA")
FEET_IN_CUT = 1195  # y of his planted heel in the cut-out


def place(img, scale, cx, feet_y, shade=1.0):
    p = cut.resize((int(cut.width * scale), int(cut.height * scale)), Image.LANCZOS)
    if shade != 1.0:
        rgb = ImageEnhance.Brightness(p.convert("RGB")).enhance(shade)
        rgb.putalpha(p.getchannel("A"))
        p = rgb
    # soft contact shadow on the tread
    sh = Image.new("RGBA", (int(260 * scale), int(40 * scale)), (60, 35, 10, 0))
    m = Image.new("L", sh.size, 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=110)
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(8 * scale)))
    out = img.copy()
    out.alpha_composite(sh, (int(cx - sh.width / 2), int(feet_y - sh.height / 2)))
    out.alpha_composite(p, (int(cx - p.width / 2 + 10 * scale), int(feet_y - FEET_IN_CUT * scale)))
    return out


def main():
    opening = place(base, 0.92, 760, 1985)
    opening.convert("RGB").save(EP / "stills" / "S17-open-composite.png")
    ending = place(base, 0.40, 768, 552, shade=0.92)
    ending.convert("RGB").save(EP / "stills" / "S18-end-composite.png")
    print("ok")


if __name__ == "__main__":
    main()
