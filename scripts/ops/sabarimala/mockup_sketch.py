"""Zero-credit layout sketch of the Sabarimala opening (Gate A mock-up).

Draws frame 1 for each hook at 1080x1920: gold steps, a pilgrim silhouette carrying the
irumudi mid-stride, the hook question big and the place small, Telugu shaped with RAQM.
Not final art: shapes only, labelled as a sketch. Review notes sit in a band below the frame.
Usage: python3 scripts/ops/sabarimala/mockup_sketch.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "episodes" / "ep-sabarimala-18-steps" / "opening-mockup"
BOLD = str(ROOT / "assets/fonts/NotoSansTelugu_700Bold.ttf")
MED = str(ROOT / "assets/fonts/NotoSansTelugu_500Medium.ttf")
LAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
assert features.check("raqm"), "RAQM needed for Telugu shaping (lesson 29)"
RAQM = ImageFont.Layout.RAQM

W, H, NOTE = 1080, 1920, 300
GOLD = (214, 168, 74)
HOOKS = {
    "A": ("ఇరుముడి ఉన్నవాళ్లే", "ఆ 18 మెట్లు ఎందుకు ఎక్కుతారు?",
          "Frame 1 (0.0 s): bare feet land on step 1, irumudi on the head; camera rises with the climb.",
          "Spoken within 2 s: the same question. Answer by about 20 s: the 41-day vow and the ghee coconut."),
    "B": ("శబరిమలలో సరిగ్గా", "18 మెట్లే ఎందుకు?",
          "Frame 1 (0.0 s): camera tilts up the gold steps from the bottom; pilgrims climbing.",
          "Spoken within 2 s: the question. Answer: one belief (5 senses, 8 emotions, 3 gunas, 2)."),
    "C": ("అయ్యప్ప తన తండ్రిని", "18 మెట్లతో గుడి కట్టమని ఎందుకు అడిగాడు?",
          "Frame 1 (0.0 s): an arrow streaks across a forest hill at dusk (no deity shown).",
          "Spoken within 2 s: the question. Goes straight into the legend; answer comes late."),
}


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=RAQM)


def centred(d, y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


def frame(hook):
    l1, l2, n1, n2 = HOOKS[hook]
    im = Image.new("RGB", (W, H + NOTE), (12, 10, 14))
    d = ImageDraw.Draw(im)
    for y in range(H):  # warm lamp glow from the top
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(48 - 30 * t), int(30 - 18 * t), int(18 - 8 * t)))
    return _draw(im, d, hook, l1, l2, n1, n2)


def _draw(im, d, hook, l1, l2, n1, n2):
    if hook == "C":
        arrow_frame(d)
    else:
        steps_and_pilgrim(d)
    _text(d, hook, l1, l2, n1, n2)
    return im


def arrow_frame(d):
    """Hook C: forest hills at dusk, an arrow streaking toward the highest hill. No deity."""
    for i, (h, c) in enumerate(((1250, (34, 46, 34)), (1380, (24, 34, 26)), (1520, (16, 24, 18)))):
        d.polygon([(0, H), (0, h + 120), (300, h - 60 + i * 40), (620, h - 200 + i * 60), (W, h + 40), (W, H)], fill=c)
    d.line([(140, 1180), (700, 980)], fill=(240, 220, 170), width=6)          # arrow shaft
    d.polygon([(700, 980), (660, 975), (676, 1010)], fill=(240, 220, 170))    # head
    for k in range(1, 6):                                                    # motion streak
        d.line([(140 - k * 60, 1180 + k * 21), (140 - k * 60 + 40, 1180 + k * 21 - 14)], fill=(200, 170, 110), width=3)


def steps_and_pilgrim(d):
    # 18 steps in perspective, nearest at the bottom
    top, bottom = 900, 1880
    for i in range(18):
        a = i / 18
        b = (i + 1) / 18
        y0 = bottom - (bottom - top) * (b ** 0.8)
        y1 = bottom - (bottom - top) * (a ** 0.8)
        half0 = 470 - 300 * b
        half1 = 470 - 300 * a
        shade = 1 - 0.45 * a
        col = tuple(int(c * shade) for c in GOLD)
        d.polygon([(W / 2 - half1, y1), (W / 2 + half1, y1), (W / 2 + half0, y0 + 8), (W / 2 - half0, y0 + 8)],
                  fill=col, outline=(90, 66, 24))
    # pilgrim silhouette, mid-stride on step 1, bundle on the head
    s = (20, 16, 18)
    cx, base = 430, 1800
    d.ellipse([cx - 34, base - 470, cx + 34, base - 402], fill=s)            # head
    d.rounded_rectangle([cx - 70, base - 540, cx + 70, base - 478], 26, fill=(70, 22, 22))  # irumudi
    d.line([(cx - 44, base - 500), (cx - 30, base - 400)], fill=s, width=22)   # raised arm
    d.line([(cx + 44, base - 500), (cx + 30, base - 400)], fill=s, width=22)
    d.polygon([(cx - 60, base - 400), (cx + 60, base - 400), (cx + 75, base - 180), (cx - 75, base - 180)], fill=s)
    d.line([(cx - 30, base - 190), (cx - 80, base)], fill=s, width=34)         # back leg
    d.line([(cx + 30, base - 190), (cx + 70, base - 90)], fill=s, width=34)    # front leg lifting
    d.line([(cx + 70, base - 90), (cx + 100, base - 60)], fill=s, width=30)


def _text(d, hook, l1, l2, n1, n2):
    # text: place small, question big (one title element)
    centred(d, 300, "శబరిమల", font(MED, 52), GOLD)
    size = 92
    while max(d.textlength(t, font=font(BOLD, size)) for t in (l1, l2)) > W - 100:
        size -= 4
    centred(d, 420, l1, font(BOLD, size), (255, 255, 255))
    centred(d, 420 + int(size * 1.35), l2, font(BOLD, size), (255, 255, 255))
    d.text((40, 40), "LAYOUT SKETCH · NOT FINAL ART", font=ImageFont.truetype(LAT, 26), fill=(160, 150, 140))
    # review band (not part of the video)
    d.rectangle([0, H, W, H + NOTE], fill=(236, 232, 224))
    lf = ImageFont.truetype(LAT, 28)
    d.text((40, H + 30), f"Hook {hook}  ·  review note, not on screen", font=ImageFont.truetype(LAT, 30), fill=(20, 20, 20))
    y = H + 90
    for line in (n1, n2):
        words, row = line.split(), ""
        for w in words:
            if d.textlength(row + " " + w, font=lf) > W - 80:
                d.text((40, y), row.strip(), font=lf, fill=(40, 40, 40))
                y, row = y + 40, ""
            row += " " + w
        d.text((40, y), row.strip(), font=lf, fill=(40, 40, 40))
        y += 56


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for h in HOOKS:
        p = OUT / f"hook-{h}-frame1.png"
        frame(h).save(p)
        print(p)
