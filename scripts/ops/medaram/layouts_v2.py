"""Medaram location lock v2: top-down plans for the LEGEND and TODAY spaces (free)."""
from PIL import Image, ImageDraw, ImageFont
LA = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; LB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F = lambda p, s: ImageFont.truetype(p, s)
im = Image.new('RGB', (2000, 1120), (245, 242, 236)); d = ImageDraw.Draw(im)
d.text((30, 20), 'Medaram location lock v2 (top-down plans; arrows give screen direction)', font=F(LB, 34), fill='black')
T = lambda x, y, s, sz=19, c='black', b=False: d.text((x, y), s, font=F(LB if b else LA, sz), fill=c)

# LEGEND
x0, y0 = 30, 90
d.rectangle([x0, y0, x0 + 960, y0 + 1000], outline='black', width=3)
T(x0 + 20, y0 + 15, 'LEGEND: settlement, Sampangi stream, path to the hill', 25, (120, 70, 20), True)
d.line([(x0 + 70, y0 + 990), (x0 + 170, y0 + 760), (x0 + 140, y0 + 520), (x0 + 210, y0 + 260), (x0 + 230, y0 + 70)], fill=(70, 120, 190), width=26)
T(x0 + 250, y0 + 80, 'Sampangi stream (today: Jampanna vagu)', 19, (70, 120, 190), True)
d.line([x0 + 15, y0 + 600, x0 + 120, y0 + 600], fill=(160, 30, 30), width=8)
T(x0 + 12, y0 + 620, 'army fords', 17, (160, 30, 30)); T(x0 + 12, y0 + 640, 'from LEFT (S07)', 17, (160, 30, 30))
T(x0 + 215, y0 + 560, 'battle on the bank (S09)', 18)
T(x0 + 215, y0 + 830, 'Jampanna falls (S11);', 18); T(x0 + 215, y0 + 852, 'water reddens (S12)', 18)
d.ellipse([x0 + 380, y0 + 360, x0 + 660, y0 + 640], outline=(120, 90, 40), width=4); T(x0 + 440, y0 + 490, 'clearing / huts', 21)
T(x0 + 420, y0 + 520, '(S04 to S06, S08)', 17)
d.ellipse([x0 + 300, y0 + 330, x0 + 350, y0 + 380], fill=(60, 120, 60)); T(x0 + 270, y0 + 300, 'big tree (S10)', 18)
d.rectangle([x0 + 420, y0 + 690, x0 + 660, y0 + 800], outline=(170, 130, 60), width=3); T(x0 + 455, y0 + 735, 'dry field (S05)', 19)
d.line([x0 + 660, y0 + 500, x0 + 760, y0 + 390, x0 + 850, y0 + 250], fill=(40, 110, 40), width=10)
d.polygon([(x0 + 770, y0 + 235), (x0 + 940, y0 + 235), (x0 + 855, y0 + 120)], outline=(80, 60, 40), width=4)
T(x0 + 790, y0 + 250, 'Chilakalagutta', 19, b=True)
T(x0 + 700, y0 + 560, 'forest path exits RIGHT', 18, (40, 110, 40), True)
T(x0 + 700, y0 + 584, 'S15 walk, S16 empty,', 17); T(x0 + 700, y0 + 606, 'S17 search, S18 casket', 17); T(x0 + 700, y0 + 628, 'at the foot of the hill', 17)
T(x0 + 20, y0 + 920, 'Rules: stream always frame-left of the settlement; hill always ahead-right.', 19)
T(x0 + 20, y0 + 948, 'The army always enters from the left, across the stream.', 19)

# TODAY
x0 = 1010
d.rectangle([x0, y0, x0 + 960, y0 + 1000], outline='black', width=3)
T(x0 + 20, y0 + 15, 'TODAY: current gaddelu (sketch; needs N01 photo)', 25, (20, 60, 120), True)
d.rectangle([x0 + 180, y0 + 260, x0 + 780, y0 + 700], outline=(90, 90, 90), width=4)
T(x0 + 195, y0 + 270, '46-pillar stone enclosure (text-verified)', 18)
d.ellipse([x0 + 380, y0 + 380, x0 + 580, y0 + 580], outline=(200, 120, 0), width=4)
T(x0 + 405, y0 + 465, '8-pillar circular', 17); T(x0 + 440, y0 + 488, 'platform', 17)
d.rectangle([x0 + 400, y0 + 830, x0 + 560, y0 + 858], fill=(150, 110, 60)); T(x0 + 330, y0 + 868, '50-ft arch facing the platforms', 18)
d.line([x0 + 480, y0 + 820, x0 + 480, y0 + 715], fill=(20, 60, 120), width=8)
T(x0 + 500, y0 + 735, 'family approaches', 18, (20, 60, 120)); T(x0 + 500, y0 + 757, 'from the arch (S22)', 18, (20, 60, 120))
d.line([x0 + 900, y0 + 130, x0 + 760, y0 + 270], fill=(160, 30, 30), width=8)
T(x0 + 560, y0 + 100, 'procession from the forest side', 18, (160, 30, 30)); T(x0 + 560, y0 + 122, '(S19, S20), entry point unconfirmed', 18, (160, 30, 30))
T(x0 + 40, y0 + 320, 'Outside the enclosure:', 18, b=True); T(x0 + 40, y0 + 345, 'scale (S01, S03, S23)', 17)
T(x0 + 40, y0 + 368, 'crowd approach (S02)', 17); T(x0 + 40, y0 + 391, 'Jampanna vagu (S13, S21)', 17)
for i, t in enumerate(['UNCONFIRMED until N01: platform order, whether the old tree remains,',
                       'where the procession enters, where the scale stands, camera positions.',
                       'Text sources: Hans India and Deccan Chronicle on the 2026 rebuild.']):
    T(x0 + 20, y0 + 920 + i * 26, t, 19)
im.save('/home/claude/temple-stories/review/medaram-layouts-v2.jpg', quality=90)
