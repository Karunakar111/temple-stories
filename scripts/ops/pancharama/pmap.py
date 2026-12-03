"""Simple, geographically accurate map of the five Pancharama towns (Natural Earth 10m land + rivers). Free.
Coordinates: Wikipedia infoboxes (Amararama, Somarama, Ksheerarama, Draksharama) and the East Godavari district site (Samalkot)."""
import json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

GEO = Path('/home/claude/work/geo'); FONT = '/home/claude/temple-stories/assets/fonts/NotoSansTelugu_{}.ttf'
W, H = 1620, 2880
LON0, LON1 = 79.75, 82.75; PXD = W / (LON1 - LON0); PYD = PXD / 0.957; LATC = 16.78
def xy(lon, lat): return ((lon - LON0) * PXD, H / 2 + (LATC - lat) * PYD)
# spoken order: town, temple, label side
PLACES = [('అమరావతి', 'అమరారామం', 80.3589, 16.5810, 'up'),
          ('భీమవరం', 'సోమారామం', 81.5351, 16.5413, 'left'),
          ('పాలకొల్లు', 'క్షీరారామం', 81.7333, 16.5333, 'right'),
          ('ద్రాక్షారామం', '', 82.0633, 16.7920, 'left'),
          ('సామర్లకోట', 'కుమారారామం', 82.2000, 17.0333, 'up')]
SEA, LAND, COAST, RIVER = (11, 18, 34), (46, 40, 28), (201, 162, 74), (88, 132, 168)
GOLD, CREAM, DIM = (240, 196, 92), (250, 240, 220), (150, 128, 90)

def base():
    im = Image.new('RGB', (W, H), SEA); d = ImageDraw.Draw(im)
    for f in json.load(open(GEO / 'ne_10m_land.geojson'))['features']:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in polys:
            ring = p[0]
            if not any(78 < x < 85 and 13 < y < 20 for x, y in ring[::50] + ring[-1:]): continue
            pts = [xy(x, y) for x, y in ring]; d.polygon(pts, fill=LAND); d.line(pts + pts[:1], fill=COAST, width=4)
    for f in json.load(open(GEO / 'ne_10m_rivers_lake_centerlines.geojson'))['features']:
        if (f['properties'].get('name') or '') not in ('Krishna', 'Godävari'): continue
        g = f['geometry']; lines = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
        for ln in lines: d.line([xy(x, y) for x, y in ln], fill=RIVER, width=6, joint='curve')
    v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-500, 300, W + 500, H - 300), fill=255)
    return Image.composite(im, Image.new('RGB', (W, H), (6, 9, 18)), v.filter(ImageFilter.GaussianBlur(220)))

def text(d, x, y, s, size, fill, anchor, weight='900Black'):
    f = ImageFont.truetype(FONT.format(weight), size, layout_engine=ImageFont.Layout.RAQM)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=max(3, size // 14), stroke_fill=(8, 6, 4))

def state(b, k):
    """k = how many places have been named; the k-th is the one being spoken."""
    im = b.copy(); glow = Image.new('RGB', (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    if k:
        x, y = xy(*PLACES[k - 1][2:4]); gd.ellipse((x - 120, y - 120, x + 120, y + 120), fill=(200, 140, 40))
        im = Image.blend(im, Image.composite(Image.new('RGB', (W, H), GOLD), im, glow.convert('L').filter(ImageFilter.GaussianBlur(50))), 0.55)
    d = ImageDraw.Draw(im)
    for i, (town, temple, lon, lat, side) in enumerate(PLACES):
        x, y = xy(lon, lat)
        if i + 1 == k: r, c = 26, GOLD
        elif i + 1 < k: r, c = 16, GOLD
        else: r, c = 13, DIM
        d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=(20, 12, 4), width=4)
        if i + 1 > k: continue
        big = i + 1 == k; s1 = 84 if big else 54; dx = 44
        ax, anc = {'up': (x, 'ms'), 'left': (x - dx, 'rs'), 'right': (x + dx, 'ls')}[side]
        if side == 'up':
            ty = y - 52
            text(d, ax, ty, town, s1, CREAM if big else (232, 220, 196), anc)
            if big: text(d, ax, ty - s1 - 8, temple, 52, GOLD, anc, '700Bold')
        else:
            ty = y + s1 * 0.35
            text(d, ax, ty, town, s1, CREAM if big else (232, 220, 196), anc)
            if big and temple: text(d, ax, ty + 70, temple, 52, GOLD, anc.replace('s', 'a'), '700Bold')
    return im

def build(times, dur, out):
    """times: 5 start times (s, relative to the segment) of each spoken name; dur: segment length."""
    b = base(); S = [state(b, k) for k in range(6)]
    fps = 30; n = int(round(dur * fps)) + 2
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    small = [s.resize((1188, 2112), Image.LANCZOS) for s in S]   # 10% headroom for a slow push
    for fi in range(n):
        t = fi / fps; k = sum(1 for x in times if x <= t)
        a = min(1.0, (t - times[k - 1]) / 0.18) if k else 1.0
        fr = Image.blend(small[k - 1], small[k], a) if k and a < 1 else small[k]
        z = 1.0 + 0.05 * fi / n; w, h = int(1188 / z), int(2112 / z); cx, cy = 594, 1056 + 30
        fr = fr.crop((cx - w // 2, cy - h // 2, cx - w // 2 + w, cy - h // 2 + h)).resize((1080, 1920), Image.BILINEAR)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    b = base(); s = state(b, 5); s.resize((540, 960)).save('/tmp/map_s5.jpg'); state(b, 2).resize((540, 960)).save('/tmp/map_s2.jpg')
