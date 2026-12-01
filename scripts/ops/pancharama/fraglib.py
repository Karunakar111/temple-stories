"""The five canonical linga fragments (cut once from P14) used everywhere: strike end frame, isolated fragments,
inward movement, map flight. Order and orientation are fixed so the shapes match from shot to shot."""
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

P14 = Path('/home/claude/temple-stories/episodes/ep-pancharama/stills/P14.png')
BOXES = [(300, 810, 610, 1140), (930, 740, 1250, 1070), (1000, 1680, 1290, 1980), (210, 1630, 530, 1970)]

@lru_cache(None)
def _src():
    im = Image.open(P14).convert('RGB'); return im, np.asarray(im).astype(int)

def _cut(box):
    im, A = _src(); x0, y0, x1, y1 = box; a = A[y0:y1, x0:x1]
    lum = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]; sat = a.max(-1) - a.min(-1)
    m = (lum < 120) & (sat < 45); lab, n = ndimage.label(m); sizes = ndimage.sum(m, lab, range(1, n + 1))
    m = ndimage.binary_dilation(ndimage.binary_fill_holes(ndimage.binary_closing(lab == 1 + int(np.argmax(sizes)), iterations=3)), iterations=2)
    al = Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    p = im.crop(box).convert('RGBA'); p.putalpha(al); return p.crop(al.getbbox())

@lru_cache(None)
def five():
    f = [_cut(b) for b in BOXES]
    f.append(_cut(BOXES[1]).transpose(Image.FLIP_LEFT_RIGHT).rotate(35, expand=True, resample=Image.BICUBIC))
    return tuple(f)

ANGLES = (-90, -18, 54, 126, 198)   # fragment k sits at this angle in every ring layout

def sized(k, px):
    f = five()[k]; s = px / max(f.size); return f.resize((max(1, int(f.width * s)), max(1, int(f.height * s))), Image.LANCZOS)
