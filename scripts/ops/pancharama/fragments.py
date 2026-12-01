"""Five detached linga fragments (symbolic), edited from P14. Free. Writes stills/F5-wide.png and stills/F5-close.png."""
import math
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scipy import ndimage

E = Path('/home/claude/temple-stories/episodes/ep-pancharama'); ST = E / 'stills'
src = Image.open(ST / 'P14.png').convert('RGB'); A = np.asarray(src).astype(int)
BOXES = {'TL': (300, 810, 610, 1140), 'TR': (930, 740, 1250, 1070), 'BL': (210, 1630, 530, 1970), 'BR': (1000, 1680, 1290, 1980)}

def cut(box):
    x0, y0, x1, y1 = box; a = A[y0:y1, x0:x1]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b; sat = a.max(-1) - a.min(-1)
    m = (lum < 120) & (sat < 45)                       # grey stone + black outline, not the gold rings
    lab, n = ndimage.label(m); sizes = ndimage.sum(m, lab, range(1, n + 1))
    m = lab == (1 + int(np.argmax(sizes)))
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3))  # keep the glowing cracks inside
    m = ndimage.binary_dilation(m, iterations=2)
    alpha = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    im = src.crop(box).convert('RGBA'); im.putalpha(alpha)
    return im.crop(alpha.getbbox())

def compose(radius, out, scale=1.15, rings=7):
    W, H = src.size; bg_col = tuple(int(v) for v in A[40:200, 40:200].reshape(-1, 3).mean(0))
    canvas = src.copy(); d = ImageDraw.Draw(canvas)
    d.ellipse((60, 480, W - 60, 2290), fill=bg_col)       # clear the old picture, keep the stars at the edges
    canvas = Image.composite(canvas, src, Image.new('L', (W, H), 0).point(lambda v: 255)) if False else canvas
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).ellipse((-260, 330, W + 260, 2440), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(60))
    plain = Image.new('RGB', (W, H), bg_col); canvas = Image.composite(plain, src, mask)
    frags = [cut(BOXES[k]) for k in ('TL', 'TR', 'BR', 'BL')]
    frags.append(cut(BOXES['TR']).transpose(Image.FLIP_LEFT_RIGHT).rotate(35, expand=True, resample=Image.BICUBIC))
    cx, cy = W // 2, 1150
    glow = Image.new('RGB', (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    pos = []
    for k in range(5):
        ang = math.radians(-90 + 72 * k); x, y = cx + radius * math.cos(ang), cy + radius * math.sin(ang); pos.append((x, y))
        for i in range(rings):
            rr = 150 + i * 34; c = int(235 * (1 - i / rings) ** 1.3)
            gd.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(c, int(c * 0.78), int(c * 0.38)), width=5)
    halo = Image.new('RGB', (W, H), (0, 0, 0)); hd = ImageDraw.Draw(halo)
    for (x, y) in pos: hd.ellipse((x - 190, y - 190, x + 190, y + 190), fill=(150, 105, 40))
    halo = halo.filter(ImageFilter.GaussianBlur(70))
    glow = ImageChops.add(glow.filter(ImageFilter.GaussianBlur(2)), halo)
    canvas = ImageChops.lighter(canvas, glow)
    for f, (x, y) in zip(frags, pos):
        f = f.resize((int(f.width * scale), int(f.height * scale)), Image.LANCZOS)
        canvas.paste(f, (int(x - f.width / 2), int(y - f.height / 2)), f)
    canvas.save(out)

compose(480, ST / 'F5-wide.png')
compose(360, ST / 'F5-close.png', rings=8)
print('ok')
