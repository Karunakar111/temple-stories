"""Opening and ending composites on the exact 18-step staircase (S06), no generation.

Pilgrim cut from S16v2 (colour key, smoothed edge, redrawn ink outline):
  edit/pilgrim-cut.png       walking pose (right foot lifting) -> opening, feet on step 2
  edit/pilgrim-standing.png  both feet planted (left lower leg mirrored) -> ending on the landing
S06 tread edges (orig px, measured): 2191 (step 1) 1993 1812 1651 1507 1380 ... 550 (step 18).
Step 18 spans x 580-959 (379 px); step 2 about 935 px wide -> perspective scale 0.92 * 379/935 = 0.37.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

EP = Path(__file__).resolve().parents[3] / "episodes" / "ep-sabarimala-18-steps"
base = Image.open(EP / "stills" / "S06.png").convert("RGBA")
FEET_IN_CUT = 1205  # sole line of the planted foot in the cut-outs


def shadow(size, strength):
    sh = Image.new("RGBA", size, (55, 30, 8, 0))
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, size[0] - 1, size[1] - 1], fill=strength)
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(max(2, size[1] // 4))))
    return sh


def figure(path, scale, light=1.0, warm=0.0):
    cut = Image.open(path).convert("RGBA")
    p = cut.resize((int(cut.width * scale), int(cut.height * scale)), Image.LANCZOS)
    if light != 1.0 or warm:
        a = p.getchannel("A")
        rgb = ImageEnhance.Brightness(p.convert("RGB")).enhance(light)
        if warm:
            rgb = Image.blend(rgb, Image.new("RGB", rgb.size, (255, 190, 90)), warm)
        rgb.putalpha(a)
        p = rgb
    return p


def opening():
    out = base.copy()
    p = figure(EP / "edit" / "pilgrim-cut.png", 0.92)
    cx, feet = 760, 1990
    out.alpha_composite(shadow((int(150 * 0.92), 26), 120), (int(cx - 95), feet - 14))
    out.alpha_composite(p, (int(cx - p.width / 2), int(feet - FEET_IN_CUT * 0.92)))
    out.convert("RGB").save(EP / "stills" / "S17-open-composite.png")
    w = 820
    box = (770 - w // 2, 770, 770 + w // 2, 770 + int(w * 16 / 9))
    out.crop(box).convert("RGB").resize((1080, 1920), Image.LANCZOS).save(EP / "stills" / "S17-open-crop.png")


def ending():
    out = base.copy()
    d = ImageDraw.Draw(out)
    # a short gold landing receding from the edge of step 18 into the light
    near_y, far_y = 551, 500
    for i, y in enumerate(range(near_y, far_y, -1)):
        t = i / (near_y - far_y)
        x0 = 584 + 22 * t
        x1 = 955 - 22 * t
        col = (int(214 + 30 * t), int(170 + 40 * t), int(78 + 70 * t), 255)
        d.line([(x0, y), (x1, y)], fill=col)
    d.line([(584, near_y), (955, near_y)], fill=(70, 45, 15, 255), width=3)  # the edge he stands behind
    scale = 0.37
    p = figure(EP / "edit" / "pilgrim-standing.png", scale, light=0.78, warm=0.06)
    cx, feet = 772, 538
    out.alpha_composite(shadow((110, 18), 95), (int(cx - 55), feet - 9))
    out.alpha_composite(p, (int(cx - p.width / 2), int(feet - FEET_IN_CUT * scale)))
    # soft light spilling over his outline from the glow behind
    glow = Image.new("RGBA", out.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([cx - 300, feet - 700, cx + 300, feet - 60], fill=(255, 225, 150, 18))
    out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    out.convert("RGB").save(EP / "stills" / "S18-end-composite.png")


if __name__ == "__main__":
    opening()
    ending()
    print("ok")
