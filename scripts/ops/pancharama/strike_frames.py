"""Start/end frames for the quoted strike clip (free). Start: P10 portrait crop (single-headed Tarakasura, linga at throat).
End: same frame, a white-gold burst where the linga was, exactly five fragments flying out (patches from P14)."""
import math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scipy import ndimage
E = Path('/home/claude/temple-stories/episodes/ep-pancharama'); OUT = E / 'clips/strike'
src = Image.open(E / 'stills/P14.png').convert('RGB'); A = np.asarray(src).astype(int)
BOXES = [(300, 810, 610, 1140), (930, 740, 1250, 1070), (1000, 1680, 1290, 1980), (210, 1630, 530, 1970)]
def cut(box):
    x0, y0, x1, y1 = box; a = A[y0:y1, x0:x1]
    lum = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]; sat = a.max(-1) - a.min(-1)
    m = (lum < 120) & (sat < 45); lab, n = ndimage.label(m); sizes = ndimage.sum(m, lab, range(1, n + 1))
    m = ndimage.binary_dilation(ndimage.binary_fill_holes(ndimage.binary_closing(lab == 1 + int(np.argmax(sizes)), iterations=3)), iterations=2)
    al = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    im = src.crop(box).convert('RGBA'); im.putalpha(al); return im.crop(al.getbbox())
start = Image.open(E / 'stills/P10.png').convert('RGB').crop((944, 0, 1808, 1536)); start.save(OUT / 'start.png')
W, H = start.size; cx, cy = 434, 704
flare = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(flare)
for r, c in [(150, (70, 48, 16)), (95, (150, 110, 50))]:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
end = ImageChops.screen(start, flare.filter(ImageFilter.GaussianBlur(40)))
core = Image.new('L', (W, H), 0); ImageDraw.Draw(core).ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=255)
end = Image.composite(Image.new('RGB', (W, H), (255, 244, 214)), end, core.filter(ImageFilter.GaussianBlur(14)))
frags = [cut(b) for b in BOXES] + [cut(BOXES[1]).transpose(Image.FLIP_LEFT_RIGHT).rotate(35, expand=True, resample=Image.BICUBIC)]
for k, (f, a) in enumerate(zip(frags, (-160, -20, 25, 155, 95))):
    ang = math.radians(a); dist = 205 if a != 95 else 175
    f = f.rotate(25 * k, expand=True, resample=Image.BICUBIC); s = 118 / max(f.size); f = f.resize((int(f.width * s), int(f.height * s)), Image.LANCZOS)
    x, y = cx + dist * math.cos(ang), cy + dist * math.sin(ang)
    g = Image.new('RGB', (W, H), (0, 0, 0)); ImageDraw.Draw(g).ellipse((x - 75, y - 75, x + 75, y + 75), fill=(120, 85, 30))
    end = ImageChops.screen(end, g.filter(ImageFilter.GaussianBlur(28)))
    end.paste(f, (int(x - f.width / 2), int(y - f.height / 2)), f)
end.save(OUT / 'end.png')
both = Image.new('RGB', (2 * 432 + 8, 768), 'white'); both.paste(start.resize((432, 768)), (0, 0)); both.paste(end.resize((432, 768)), (440, 0))
both.save(OUT / 'start-end.jpg', quality=88); print('ok')
