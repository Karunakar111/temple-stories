"""Sabarimala stills contact sheet: every shot as it will appear (9:16 crop), numbered,
with its narration line beneath and any flag in red. Telugu shaped with RAQM.
Usage: python3 scripts/ops/sabarimala/contact_sheet.py
"""
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parents[3]
EP = ROOT / "episodes" / "ep-sabarimala-18-steps"
assert features.check("raqm")
TE = str(ROOT / "assets/fonts/NotoSansTelugu_500Medium.ttf")
LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LATB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1536, 2752


def box(cx, cy, w):
    h = int(w * 16 / 9)
    x0 = max(0, min(W - w, int(cx - w / 2)))
    y0 = max(0, min(H - h, int(cy - h / 2)))
    return (x0, y0, x0 + w, y0 + h)


FULL = (0, 0, W, H)
# line -> (still, crop box, clip, flag)
SHOTS = {
    "L01": ("S16", FULL, "C1", "Opening changed from the mock-up: pilgrim seen from behind, climbing (S01 faces camera and reads as coming down). Needs your OK"),
    "L02": ("S01", box(800, 1300, 560), None, None),
    "L03": ("S02", FULL, None, None),
    "L04": ("S03", FULL, None, None),
    "L05": ("S04", FULL, None, None),
    "L06": ("S05", box(720, 760, 780), None, "Crop hides the feet: in the full still the pilgrims face camera and read as walking down"),
    "L07": ("S06", FULL, None, None),
    "L08": ("S07", FULL, None, None),
    "L09": ("S08", FULL, None, None),
    "L10": ("S08", box(900, 1600, 700), None, None),
    "L11": ("S09", FULL, None, None),
    "L12": ("S10", FULL, None, None),
    "L13": ("S11", FULL, None, None),
    "L14": ("S10", box(1050, 1250, 700), None, None),
    "L15": ("S12", FULL, None, "STATIC: shows the aim; the slaying is not shown (Mahishi leaping in silhouette)"),
    "L16": ("S13", FULL, "C2", None),
    "L17": ("S14", FULL, None, None),
    "L18": ("S15", FULL, "C3", "FAULT: the arrowhead points back at the archer, so the arrow reads as coming toward him"),
    "L19": ("S14", box(880, 1000, 760), None, None),
    "L20": ("S06", FULL, None, None),
    "L21": ("S06", FULL, None, "Edit lights steps 1-5 (count of 18 to be confirmed in the edit)"),
    "L22": ("S06", FULL, None, "Edit lights steps 6-13"),
    "L23": ("S06", FULL, None, "Edit lights steps 14-16"),
    "L24": ("S06", FULL, None, "Edit lights steps 17-18"),
    "L25": ("S16", FULL, "C1", None),
    "L26": ("S16", box(768, 700, 820), None, "STATIC unless C1's last frame reaches the top: he is near the top, not on the last step"),
    "L27": ("S16", box(768, 500, 700), None, None),
}


def lines():
    t = (EP / "script-v1.md").read_text(encoding="utf-8")
    return dict(re.findall(r"^\| (L\d+) \| (.+?) \|", t, re.M))


def wrap(d, text, font, width):
    out, row = [], ""
    for w in text.split():
        if d.textlength((row + " " + w).strip(), font=font) > width and row:
            out.append(row)
            row = w
        else:
            row = (row + " " + w).strip()
    if row:
        out.append(row)
    return out


def main():
    text = lines()
    tw, ih, th, cols, gap = 300, 533, 200, 7, 12
    rows = (len(SHOTS) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + gap) + gap, rows * (ih + th + gap) + gap + 60), (245, 242, 236))
    d = ImageDraw.Draw(sheet)
    d.text((gap, 14), "Sabarimala 18 steps: stills contact sheet v1 (3 Dec 2026). Red = flag. C = clip planned from this frame.",
           font=ImageFont.truetype(LATB, 24), fill=(20, 20, 20))
    te = ImageFont.truetype(TE, 17, layout_engine=ImageFont.Layout.RAQM)
    lab = ImageFont.truetype(LATB, 18)
    fl = ImageFont.truetype(LAT, 14)
    cache = {}
    for i, (ln, (still, b, clip, flag)) in enumerate(SHOTS.items()):
        x = gap + (i % cols) * (tw + gap)
        y = 60 + gap + (i // cols) * (ih + th + gap)
        if still not in cache:
            cache[still] = Image.open(EP / "stills" / f"{still}.png").convert("RGB")
        im = cache[still].crop(b).resize((tw, ih))
        sheet.paste(im, (x, y))
        if flag:
            d.rectangle([x - 3, y - 3, x + tw + 2, y + ih + 2], outline=(200, 30, 30), width=4)
        tag = f"{ln}  {still}" + ("" if b == FULL else " crop") + (f"  [{clip}]" if clip else "")
        d.rectangle([x, y, x + tw, y + 28], fill=(0, 0, 0))
        d.text((x + 8, y + 4), tag, font=lab, fill=(255, 255, 255))
        ty = y + ih + 6
        for row in wrap(d, text.get(ln, ""), te, tw - 6)[:4]:
            d.text((x + 2, ty), row, font=te, fill=(25, 25, 25))
            ty += 26
        if flag:
            for row in wrap(d, flag, fl, tw - 6)[:4]:
                d.text((x + 2, ty), row, font=fl, fill=(190, 20, 20))
                ty += 17
    out = EP / "review" / "sabarimala-stills-contact-v1.jpg"
    out.parent.mkdir(exist_ok=True)
    sheet.save(out, quality=88)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
