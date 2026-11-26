"""EP05 preview v2: search -> dream entrance -> wake -> uphill -> recognition -> arrival -> prayer.
Existing footage plus free local builds. Stand-ins are tagged with the paid shot that replaces them."""
import subprocess, re, sys, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import assemble

R = Path('/home/claude/temple-stories')
A = R / 'episodes/ep05-yadagirigutta/assets'
FILM = R / 'exports/films/ep05-yadagirigutta/ep05-yadagirigutta.mp4'
SRT = Path(str(FILM).replace('.mp4', '.te.srt'))
W = Path('/home/claude/work/ep05prev/v2'); W.mkdir(parents=True, exist_ok=True)
FPS, OW, OH = 30, 1080, 1920
def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

def still(src, dur, out, cx=.5, cy=.5, z0=1.0, z1=1.06, extra=''):
    n = round(dur * FPS)
    run('-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', str(src), '-vf',
        f"scale=2160:3840,zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw*{cx}-(iw/zoom/2)':y='ih*{cy}-(ih/zoom/2)':d=1:s={OW}x{OH}:fps={FPS}{extra},format=yuv420p",
        '-frames:v', str(n), '-c:v', 'libx264', '-crf', '18', str(out))

def clip(src, dur, out, take, cx, cy, z):
    k = dur / take; cw, ch = round(OW / z / 2) * 2, round(OH / z / 2) * 2
    run('-i', str(src), '-vf', f"setpts={k:.4f}*PTS,fps={FPS},scale={OW}:{OH},crop={cw}:{ch}:max(0\\,min({OW}-{cw}\\,{OW}*{cx}-{cw}/2)):max(0\\,min({OH}-{ch}\\,{OH}*{cy}-{ch}/2)),scale={OW}:{OH},format=yuv420p",
        '-t', f'{dur:.3f}', '-an', '-c:v', 'libx264', '-crf', '18', str(out))

def frames_to_mp4(frames, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(np.ascontiguousarray(f, dtype=np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0

# ---- the cave entrance plate: S08 cave mouth above everyone's heads, full 9:16 (x 0-573, y 0-1018); one plate, two grades ----
S08 = Image.open(A / 'ep05-S08-still.png').convert('RGB')
BOX = (0, 0, 573, 1018)
def plate(dream):
    c = S08.crop(BOX).resize((OW, OH), Image.LANCZOS)
    a = np.asarray(c).astype(np.float32)
    yy, xx = np.mgrid[0:OH, 0:OW]
    if dream:
        glow = np.asarray(c.filter(ImageFilter.GaussianBlur(30))).astype(np.float32)
        a = 255 - (255 - a) * (255 - glow * .45) / 255
        a = np.asarray(Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32)
        a = a * [1.04, .99, .88] + 10
        d = np.hypot((xx - OW / 2) / (OW / 2), (yy - OH / 2) / (OH / 2)); v = np.clip((d - .7) / .55, 0, 1)[..., None]
        a = a * (1 - v * .75) + np.array([255, 238, 205]) * v * .75
    else:
        lum = a.mean(-1, keepdims=True) / 255; k = np.clip((lum - .45) / .3, 0, 1)      # keep the cave light, cool the rock
        a = a * (k + (1 - k) * np.array([.78, .82, .98]))
        d = np.hypot((xx - OW / 2) / (OW / 2), (yy - OH / 2) / (OH / 2)); v = np.clip((d - .6) / .7, 0, 1)[..., None]
        a = a * (1 - v * .45)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
P_DREAM, P_HILL = W / 'plate-dream.png', W / 'plate-hill.png'
plate(True).save(P_DREAM); plate(False).save(P_HILL)

# ---- torch dots ----
def glow_dot(img, x, y, r, inten, col=(255, 190, 90)):
    R2 = int(r * 5); x0, y0 = int(x) - R2, int(y) - R2
    yy, xx = np.mgrid[-R2:R2 + 1, -R2:R2 + 1]; d = np.hypot(xx, yy)
    g = (np.exp(-(d / r) ** 2) * 1.0 + np.exp(-(d / (r * 3.2)) ** 2) * .35) * inten
    xs, ys = slice(max(0, x0), min(OW, x0 + 2 * R2 + 1)), slice(max(0, y0), min(OH, y0 + 2 * R2 + 1))
    gs = g[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0][..., None]
    img[ys, xs] = np.minimum(255, img[ys, xs] + gs * np.array(col))

def along(pts, s):
    L = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): L.append(L[-1] + np.hypot(x1 - x0, y1 - y0))
    s = min(max(s, 0), 1) * L[-1]
    for i in range(len(pts) - 1):
        if s <= L[i + 1]:
            f = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return pts[i][0] + f * (pts[i + 1][0] - pts[i][0]), pts[i][1] + f * (pts[i + 1][1] - pts[i][1])
    return pts[-1]

rng = random.Random(5)
def procession(base, dur, path, s0, s1, n, gap, z0, z1, cx, cy, r=3.2):
    """base: PIL image already at output aspect; path in base px. Lead dot (her) brighter."""
    N = round(dur * FPS); bw, bh = base.size; ph = [rng.random() * 6 for _ in range(n)]
    out = []
    for f in range(N):
        t = f / N; z = z0 + (z1 - z0) * t
        cw, ch = bw / z, bh / z; x0 = min(max(0, bw * cx - cw / 2), bw - cw); y0 = min(max(0, bh * cy - ch / 2), bh - ch)
        fr = np.asarray(base.crop((x0, y0, x0 + cw, y0 + ch)).resize((OW, OH), Image.BILINEAR)).astype(np.float32)
        k = OW / cw; sl = s0 + (s1 - s0) * t
        for i in range(n):
            x, y = along(path, sl - i * gap); fl = .8 + .2 * np.sin(f * .9 + ph[i]) + .08 * rng.random()
            glow_dot(fr, (x - x0) * k, (y - y0) * k, r * (1.35 if i == 0 else 1) * k / 1.4, (1.25 if i == 0 else .85) * fl)
        out.append(fr)
    return out

# uphill: S02 hill at night, crop below the hilltop temple, torches climbing the path
s02 = np.asarray(Image.open(A / 'ep05-S02-still.png').convert('RGB')).astype(np.float32)
s02 = (s02 * .78 * np.array([.72, .82, 1.12]) - 8).clip(0, 255)
hill = Image.fromarray(s02.astype(np.uint8)).crop((400, 900, 400 + 774, 900 + 1376))   # 9:16, y below temple
UP_PATH = [(p[0] - 400, p[1] - 900) for p in [(470, 1660), (610, 1475), (720, 1390), (920, 1322), (1110, 1252), (1010, 1170), (890, 1100)]]

# ---- timeline (take time) ----
T0, T4, TEND = 39.80, 57.06, 64.60
WAKE, UP = 1.2, 4.0; GAP = WAKE + UP
segs = []
def add(name): segs.append(name)
still(A / 'ep05-S02-still.png', 4.10, W / 'a.mp4', .5, .45, 1.0, 1.12); add('a')                       # Lord goes up the hill
clip(A / 'ep05-S06b-clip.mp4', 3.98, W / 'b.mp4', 3.0, .26, .36, 1.8); add('b')                         # torch search, men only
clip(A / 'ep05-S07-clip.mp4', 4.30, W / 'c.mp4', 2.0, .4, .74, 1.7); add('c')                           # she sleeps
still(P_DREAM, 4.88, W / 'd.mp4', .5, .5, 1.0, 1.10, ",eq=brightness='0.03*sin(2*PI*t/2.4)':eval=frame"); add('d')  # dream entrance
still(A / 'ep05-S07-still.png', WAKE, W / 'e.mp4', .25, .585, 2.2, 2.3, ",eq=brightness='0.5*max(0\\,1-t/0.45)':eval=frame"); add('e')  # wake (stand-in)
frames_to_mp4(procession(hill, UP, UP_PATH, .32, .92, 9, .045, 1.0, 1.07, .5, .5), W / 'f.mp4'); add('f')  # uphill
still(S08_FACE := A / 'ep05-S08-still.png', 1.2, W / 'g.mp4', .53, .335, 2.6, 2.8); add('g')             # recognition (stand-in)
still(P_HILL, 1.92, W / 'h.mp4', .5, .5, 1.0, 1.05, ",eq=brightness='0.025*sin(2*PI*t*3.1)+0.015*sin(2*PI*t*7.3)':eval=frame"); add('h')  # real entrance
hillp = Image.open(P_HILL)
AR_PATH = [(1060, 1900), (820, 1700), (600, 1560), (470, 1500)]
frames_to_mp4(procession(hillp, 1.72, AR_PATH, .30, 1.0, 9, .075, 1.0, 1.04, .45, .5, r=8.0), W / 'i.mp4'); add('i')  # arrival (stand-in)
still(A / 'ep05-S08-still.png', 2.70, W / 'j.mp4', .45, .45, 1.08, 1.0); add('j')                      # prayer scene

(W / 'l.txt').write_text(''.join(f"file '{W/s}.mp4'\n" for s in segs))
run('-f', 'concat', '-safe', '0', '-i', str(W / 'l.txt'), '-c', 'copy', str(W / 'pic.mp4'))

# ---- audio: film to the end of the dream line, a soft drone under wake+uphill, film from the recognition line ----
run('-ss', f'{T0}', '-t', f'{T4-T0:.3f}', '-i', str(FILM), '-vn', '-af', f'afade=t=in:d=0.1,afade=t=out:st={T4-T0-0.2:.2f}:d=0.2', '-ar', '48000', '-ac', '2', str(W / 'a1.wav'))
run('-f', 'lavfi', '-i', f"aevalsrc='0.035*sin(2*PI*110*t)+0.025*sin(2*PI*164.8*t)+0.012*sin(2*PI*220.5*t)':s=48000:d={GAP}",
    '-af', f'afade=t=in:d=0.4,afade=t=out:st={GAP-0.4}:d=0.4', '-ac', '2', str(W / 'a2.wav'))
run('-ss', f'{T4}', '-t', f'{TEND-T4:.3f}', '-i', str(FILM), '-vn', '-af', f'afade=t=in:d=0.1,afade=t=out:st={TEND-T4-0.25:.2f}:d=0.25', '-ar', '48000', '-ac', '2', str(W / 'a3.wav'))
run('-i', str(W / 'a1.wav'), '-i', str(W / 'a2.wav'), '-i', str(W / 'a3.wav'), '-filter_complex', '[0][1][2]concat=n=3:v=0:a=1', str(W / 'aud.wav'))

# ---- captions + tags ----
def secs(t): h, m, s = t.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
cues = []
for b in re.split(r'\n\s*\n', SRT.read_text(encoding='utf-8').strip()):
    l = b.splitlines(); s, e = [secs(x.strip()) for x in l[1].split('-->')]
    if T0 - 0.05 <= s < TEND:
        off = (s - T0) if s < T4 else (s - T0 + GAP)
        cues.append((off, off + (e - s), ' '.join(l[2:])))
up0 = T4 - T0 + WAKE
cues.append((up0 + .3, up0 + UP - .1, 'కలలో విన్న దారిలో ఆమె ఊరివాళ్లను గుట్ట మీదకు తీసుకెళ్లింది'))
items = [{'kind': 'caption', 'text': t, 'names': []} for _, _, t in cues]
items.append({'kind': 'mark', 'lines': ['ప్రివ్యూ · ఇప్పుడున్న షాట్లతో']})
(W / 'caps').mkdir(exist_ok=True)
pngs = assemble.render_overlays(items, W / 'caps', 1.0)
total = TEND - T0 + GAP

font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
def tag(text, name):
    im = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=font); d.rounded_rectangle((OW - w - 70, 230, OW - 30, 286), 12, fill=(20, 20, 20, 190))
    d.text((OW - w - 50, 240), text, font=font, fill=(255, 214, 120, 255)); p = W / f'tag-{name}.png'; im.save(p); return p
o = T4 - T0
tags = [((o - 4.88, o), tag('dream entrance (plate E1)', 'd')),
        ((o, o + WAKE), tag('stand-in · W  she wakes', 'e')),
        ((o + WAKE, o + GAP), tag('uphill · U puts her in front', 'f')),
        ((o + GAP, o + GAP + 1.2), tag('stand-in · R  she recognises it', 'g')),
        ((o + GAP + 1.2, o + GAP + 3.12), tag('same entrance, on the hill', 'h')),
        ((o + GAP + 3.12, o + GAP + 4.84), tag('stand-in · A  villagers arrive', 'i'))]
cs = sorted(cues); nxt = [c[0] for c in cs[1:]] + [1e9]
win = {c: (max(0, c[0] - .05), min(c[1] + .2, n - .03)) for c, n in zip(cs, nxt)}
ovs = [(p, win[c]) for p, c in zip(pngs, cues)] + [(pngs[-1], (0, total))] + [(p, w) for w, p in tags]
inputs = ['-i', str(W / 'pic.mp4'), '-i', str(W / 'aud.wav')] + sum((['-i', str(p)] for p, _ in ovs), [])
chain, last = '', '0:v'
for j, (_, (a, b)) in enumerate(ovs):
    chain += f"[{last}][{j+2}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{j}];"; last = f'v{j}'
OUT = W / 'ep05-search-to-discovery-preview-v2.mp4'
run(*inputs, '-filter_complex', chain.rstrip(';'), '-map', f'[{last}]', '-map', '1:a', '-c:v', 'libx264', '-crf', '20', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', '-t', f'{total:.3f}', str(OUT))

# ---- continuity sheet: dream entrance | hill entrance | existing prayer scene ----
lab = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
pw, phh = 540, 960; sheet = Image.new('RGB', (pw * 3 + 80, phh + 150), (24, 22, 20)); d = ImageDraw.Draw(sheet)
for i, (img, t) in enumerate([(Image.open(P_DREAM), '1  Dream: she sees it'), (Image.open(P_HILL), '2  Hill: she recognises it'),
                               (S08.resize((OW, OH)), '3  Prayer scene (S08)')]):
    x = 20 + i * (pw + 20); sheet.paste(img.resize((pw, phh), Image.LANCZOS), (x, 110)); d.text((x, 40), t, font=lab, fill=(240, 220, 170))
d.rectangle((20 + 2 * (pw + 20), 110, 20 + 2 * (pw + 20) + round(573 / 1536 * pw), 110 + round(1018 / 2752 * phh)), outline=(255, 200, 80), width=4)
sheet.save(W / 'ep05-entrance-continuity.png')
print(round(total, 2), len(cues))
