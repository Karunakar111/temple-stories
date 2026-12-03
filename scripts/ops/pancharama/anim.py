"""Edit-made motion for Pancharama v3 (free). Every function renders a 1080x1920 30 fps mp4 of `dur` seconds;
event times are seconds from the segment start, taken from the real word timings."""
import math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, str(Path(__file__).parent)); import fraglib, pmap

E = Path('/home/claude/temple-stories/episodes/ep-pancharama'); ST = E / 'stills'
FPS, CW, CH = 30, 1620, 2880
clamp = lambda v: max(0.0, min(1.0, v))
ease = lambda v: (lambda x: x * x * (3 - 2 * x))(clamp(v))

class Writer:
    def __init__(self, out):
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
                                   '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    def put(self, im, z=1.0, c=(CW / 2, CH / 2)):
        w, h = CW / z, CH / z; x0 = min(max(c[0] - w / 2, 0), CW - w); y0 = min(max(c[1] - h / 2, 0), CH - h)
        self.p.stdin.write(im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((1080, 1920), Image.BILINEAR).tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()

def frames(dur): return [i / FPS for i in range(int(round(dur * FPS)) + 2)]

def fit(name, box=None):
    im = Image.open(ST / f'{name}.png').convert('RGB'); src = im.crop(box) if box else im
    bg = Image.eval(im.resize((CW, CH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40)), lambda v: int(v * 0.45))
    h = int(src.height * CW / src.width); bg.paste(src.resize((CW, h), Image.LANCZOS), (0, (CH - h) // 2))
    return bg, CW / src.width, (CH - h) // 2

def crop(name, c=None):
    im = Image.open(ST / f'{name}.png').convert('RGB')
    if c: x, y, w = c; im = im.crop((x, y, x + w, int(y + w * 16 / 9)))
    return im.resize((CW, CH), Image.LANCZOS)

def soft_mask(size, pts, r, blur):
    m = Image.new('L', size, 0); d = ImageDraw.Draw(m)
    for x, y in pts: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))

# --- A: five lamps light left to right ---------------------------------------------------------------
FLAMES = [(660, 633), (1152, 592), (1562, 556), (1907, 520), (2188, 492)]   # P02 flame centres (detected)
def lamps(dur, times, out):
    lit, s, oy = fit('P02'); pts = [(x * s, y * s + oy) for x, y in FLAMES]
    dark = Image.eval(lit, lambda v: int(v * 0.30))
    masks = [soft_mask(lit.size, [p], 42, 16) for p in pts]
    glows = [soft_mask(lit.size, [p], 120, 60) for p in pts]
    unlit = lit.copy()
    for m, g in zip(masks, glows): unlit = Image.composite(Image.blend(lit, dark, 0.55), unlit, g); unlit = Image.composite(dark, unlit, m)
    w = Writer(out)
    for t in frames(dur):
        im = unlit
        for tk, m, g in zip(times, masks, glows):
            a = clamp((t - tk) / 0.15)
            if a > 0: im = Image.composite(lit, im, Image.eval(ImageChops.lighter(m, g), lambda v, a=a: int(v * a)))
        w.put(im, 1.0 + 0.04 * t / dur)
    w.close()

# --- B: linga bands light together on "ఒకే లింగం" -----------------------------------------------------
def band_images():
    im = crop('P06'); A = np.asarray(Image.open(ST / 'P06.png').convert('RGB')).astype(int)
    m = np.zeros(A.shape[:2], bool); sub = A[940:1350, 520:1020]
    m[940:1350, 520:1020] = (sub[..., 0] > 140) & (sub[..., 0] - sub[..., 2] > 55)
    mk = Image.fromarray((m * 255).astype('uint8')).resize((CW, CH)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    stone = Image.new('RGB', (CW, CH), (38, 40, 52)); dark = Image.composite(stone, im, mk)
    halo = Image.new('RGB', (CW, CH), (0, 0, 0)); halo.paste((150, 100, 40), mask=mk.filter(ImageFilter.GaussianBlur(30)))
    bright = ImageChops.screen(im, halo)
    return dark, im, bright
def bands(dur, t_on, t_full, out, hold_bright=False):
    dark, lit, bright = band_images(); w = Writer(out)
    for t in frames(dur):
        a = ease((t - t_on) / 0.6); b = ease((t - t_full) / 0.4)
        im = Image.blend(dark, lit, a) if a < 1 else lit
        if b > 0: im = Image.blend(im, bright, b)
        if hold_bright: im = bright
        w.put(im, 1.0 + 0.05 * t / dur, (CW / 2, CH * 0.43))
    w.close()

# --- C: throne push to the chest, linga flares on "శివలింగం" -----------------------------------------
def throne(dur, t_flare, out):
    im = crop('P09'); s = CW / 1536; c = (783 * s, 1370 * s)
    fl = Image.new('RGB', (CW, CH), (0, 0, 0)); ImageDraw.Draw(fl).ellipse((c[0] - 150, c[1] - 150, c[0] + 150, c[1] + 150), fill=(170, 190, 230))
    fl = fl.filter(ImageFilter.GaussianBlur(70)); w = Writer(out)
    for t in frames(dur):
        f = ease((t - t_flare) / 0.25) * (1 - 0.5 * ease((t - t_flare - 0.5) / 0.6))
        fr = ImageChops.screen(im, Image.eval(fl, lambda v, f=f: int(v * f))) if f > 0 else im
        z = 1.0 + 0.45 * ease(t / dur); w.put(fr, z, (CW / 2 + (c[0] - CW / 2) * ease(t / dur), CH / 2 + (c[1] - CH / 2) * ease(t / dur)))
    w.close()

# --- D/E: luminance pulse (dome of light on "బలంతో", Vishnu's beam on "సలహాతో") ------------------------
def pulse(name, c, dur, t_pulse, out, gain=0.55):
    im = crop(name, c); L = im.convert('L').point(lambda v: 255 if v > 175 else 0).filter(ImageFilter.GaussianBlur(18))
    glow = Image.new('RGB', (CW, CH), (0, 0, 0)); glow.paste((255, 230, 180), mask=L); w = Writer(out)
    for t in frames(dur):
        f = gain * ease((t - t_pulse) / 0.3) * (1 - 0.6 * ease((t - t_pulse - 0.6) / 0.8))
        w.put(ImageChops.screen(im, Image.eval(glow, lambda v, f=f: int(v * f))) if f > 0 else im, 1.0 + 0.04 * t / dur)
    w.close()

# --- G: fragments (isolated scene, Om pulse, inward slide, flight to the map) --------------------------
def plate():
    src = Image.open(ST / 'P14.png').convert('RGB'); A = np.asarray(src)
    bg = tuple(int(v) for v in A[40:200, 40:200].reshape(-1, 3).mean(0))
    m = Image.new('L', src.size, 0); ImageDraw.Draw(m).ellipse((-260, 330, src.width + 260, 2440), fill=255)
    return Image.composite(Image.new('RGB', src.size, bg), src, m.filter(ImageFilter.GaussianBlur(60))).resize((CW, CH), Image.LANCZOS)

def ring_sprite(R=420, rings=7, phase=0.0):
    sz = 2 * (R + 10); im = Image.new('RGB', (sz, sz), (0, 0, 0)); d = ImageDraw.Draw(im); c = sz / 2
    for i in range(rings):
        rr = (0.36 + 0.09 * (i + phase)) * R; k = (1 - (i + phase) / rings); col = int(235 * max(0, k) ** 1.3)
        d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(col, int(col * 0.78), int(col * 0.38)), width=6)
    halo = Image.new('RGB', (sz, sz), (0, 0, 0)); ImageDraw.Draw(halo).ellipse((c - 0.45 * R, c - 0.45 * R, c + 0.45 * R, c + 0.45 * R), fill=(150, 105, 40))
    return np.asarray(ImageChops.add(im.filter(ImageFilter.GaussianBlur(2)), halo.filter(ImageFilter.GaussianBlur(60)))).astype(np.float32)

def lighten(base, spr, x, y, a):
    if a <= 0.01: return
    h, w = spr.shape[:2]; x0, y0 = int(x - w / 2), int(y - h / 2)
    bx0, by0 = max(x0, 0), max(y0, 0); bx1, by1 = min(x0 + w, base.shape[1]), min(y0 + h, base.shape[0])
    if bx1 <= bx0 or by1 <= by0: return
    s = spr[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] * a
    np.maximum(base[by0:by1, bx0:bx1], s, out=base[by0:by1, bx0:bx1])

CX, CY = CW / 2, 1150 * CW / 1536   # ring centre (same place as the F5 stills)
FRAG_PX = 270
def ring_pos(k, r): a = math.radians(fraglib.ANGLES[k]); return CX + r * math.cos(a), CY + r * math.sin(a)

def draw_frags(base_rgb, pos, size, ring_a, phase=0.0, scale_ring=1.0):
    arr = np.asarray(base_rgb).astype(np.float32).copy()
    if max(ring_a) > 0.01:
        spr = ring_sprite(int(330 * scale_ring), phase=phase)
        for (x, y), a in zip(pos, ring_a): lighten(arr, spr, x, y, a)
    im = Image.fromarray(arr.clip(0, 255).astype('uint8'))
    for k, (x, y) in enumerate(pos):
        f = fraglib.sized(k, size); im.paste(f, (int(x - f.width / 2), int(y - f.height / 2)), f)
    return im

def question(dur, beats, out):
    """L06: five fragments in a ring, dim; each one's rings light on its beat."""
    pl = plate(); w = Writer(out)
    for t in frames(dur):
        rot = 3 * t / dur; pos = [(CX + 430 * math.cos(math.radians(fraglib.ANGLES[k] + rot)), CY + 430 * math.sin(math.radians(fraglib.ANGLES[k] + rot))) for k in range(5)]
        ring_a = [0.25 + 0.75 * ease((t - b) / 0.2) for b in beats]
        w.put(draw_frags(pl, pos, FRAG_PX, ring_a), 1.0 + 0.03 * t / dur, (CX, CY + 250))
    w.close()

def town_xy(k):
    lon, lat = pmap.PLACES[k][2:4]; return pmap.xy(lon, lat)

TEMPLES = ['అమరారామం', 'సోమారామం', 'క్షీరారామం', 'ద్రాక్షారామం', 'కుమారారామం']
def map_frame(b, lit, labels=None, pulse=None):
    """b: base map; lit: per-town glow 0..1; labels: 'temples' to name all five."""
    im = b.copy(); glow = Image.new('L', (CW, CH), 0); gd = ImageDraw.Draw(glow)
    for k, a in enumerate(lit):
        if a > 0:
            x, y = town_xy(k); r = 70 + (pulse[k] if pulse else 0) * 40; gd.ellipse((x - r, y - r, x + r, y + r), fill=int(255 * a))
    im = Image.composite(Image.new('RGB', (CW, CH), pmap.GOLD), im, Image.eval(glow.filter(ImageFilter.GaussianBlur(40)), lambda v: int(v * 0.6)))
    d = ImageDraw.Draw(im)
    for k in range(5):
        x, y = town_xy(k); r = 13 + 7 * lit[k]
        d.ellipse((x - r, y - r, x + r, y + r), fill=pmap.GOLD if lit[k] > 0.5 else pmap.DIM, outline=(20, 12, 4), width=4)
    if labels == 'temples':
        for k in range(5):
            x, y = town_xy(k); side = pmap.PLACES[k][4]; dx = 44
            ax, anc = {'up': (x, 'ms'), 'left': (x - dx, 'rs'), 'right': (x + dx, 'ls')}[side]
            ty = y - 52 if side == 'up' else y + 22
            pmap.text(d, ax, ty, TEMPLES[k], 64, pmap.GOLD, anc)
    return im

def fragments_to_map(t_split, t_om, t_in0, t_in1, t_map, flights, dur, out_a, t_names, dur_b, out_b):
    """One continuous shot written as two files: A (symbolic, fragments then flight onto the map) and B (map, all five temple names)."""
    pl = plate(); b = pmap.base(); w = Writer(out_a)
    def radius(t):
        if t < t_in0: return 140 + 290 * ease((t - t_split) / 0.8)
        return 430 - 145 * ease((t - t_in0) / max(0.1, t_in1 - t_in0))
    for t in frames(dur):
        if t < t_map:
            r = radius(t); pos = [ring_pos(k, r) for k in range(5)]
            ph = ((t - t_om) * 2.2) % 1.0 if t_om <= t < t_om + 1.6 else 0.0
            amp = 1.0 + (0.35 * math.sin(math.pi * clamp((t - t_om) / 1.6)) if t_om <= t < t_om + 1.6 else 0)
            w.put(draw_frags(pl, pos, FRAG_PX, [min(1.0, amp)] * 5, phase=ph, scale_ring=amp), 1.0, (CX, CY + 250))
        else:
            x = ease((t - t_map) / 0.35); bgim = Image.blend(pl, b, x) if x < 1 else b
            pos, sizes, lit = [], [], []
            for k in range(5):
                f = ease((t - flights[k]) / 0.55); sx, sy = ring_pos(k, 285); tx, ty = town_xy(k)
                pos.append((sx + (tx - sx) * f, sy + (ty - sy) * f - 160 * math.sin(math.pi * f))); sizes.append(int(FRAG_PX + (34 - FRAG_PX) * f))
                lit.append(ease((t - flights[k] - 0.5) / 0.2))
            im = map_frame(bgim, lit) if x >= 1 else bgim
            for k, (p, s) in enumerate(zip(pos, sizes)):
                if lit[k] < 1:
                    fr = fraglib.sized(k, s); a = 1 - lit[k]
                    if a < 1: fr = fr.copy(); fr.putalpha(Image.eval(fr.getchannel('A'), lambda v, a=a: int(v * a)))
                    im.paste(fr, (int(p[0] - fr.width / 2), int(p[1] - fr.height / 2)), fr)
            w.put(im, 1.0, (CX, CY + 250 - 250 * x))
    w.close()
    w = Writer(out_b); full = [1.0] * 5
    for t in frames(dur_b):
        w.put(map_frame(b, full, 'temples' if t >= t_names else None), 1.0 + 0.03 * t / dur_b)
    w.close()

def finale(dur, beats, t_cross, out):
    """L14: map, five dots pulse on "ఐదు గుళ్లలోని"; cross-fade to the glowing linga on "ఒకే లింగం"."""
    b = pmap.base(); _, _, bright = band_images(); w = Writer(out)
    for t in frames(dur):
        pul = [math.sin(math.pi * clamp((t - bt) / 0.4)) for bt in beats]
        lit = [0.4 + 0.6 * ease((t - bt) / 0.2) for bt in beats]
        m = map_frame(b, lit, pulse=pul); x = ease((t - t_cross) / 0.35)
        w.put(Image.blend(m, bright, x) if x > 0 else m, 1.0)
    w.close()
