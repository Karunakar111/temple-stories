"""EP05 full film v2 (26 Nov): discovery sequence v3 integrated, opening / Yada-Anjaneya / five forms / ending rebuilt
from existing art with free local light work. One recurring motif: the warm light at the foot of the hill.
  python3 scripts/ops/ep05/full_v2.py   (run from /tmp)
Output: /home/claude/work/ep05full4/ep05-full-v4-pre.mp4 (+ .te.srt); blessing tail is added after."""
import subprocess, re, sys, json
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import assemble, audio_mix

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep05-yadagirigutta'; A = E / 'assets'; TK = E / 'takes'
TAKE = TK / 'ep05-yadagirigutta-take.mp3'
SRT = R / 'exports/films/ep05-yadagirigutta/ep05-yadagirigutta.te.srt'
W = Path('/home/claude/work/ep05full4'); W.mkdir(parents=True, exist_ok=True)
FPS, OW, OH = 30, 1080, 1920
AN_SS, AN_TAKE, AN_POINT = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])  # Anjaneya clip: start, source seconds used, recap start
NAMES = ["యాదగిరిగుట్ట", "యాద", "నరసింహ", "ఆంజనేయ"]
def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

def still(src, dur, out, cx=.5, cy=.5, z0=1.0, z1=1.06, extra=''):
    n = round(dur * FPS)
    run('-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', str(src), '-vf',
        f"scale=2160:3840,zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw*{cx}-(iw/zoom/2)':y='ih*{cy}-(ih/zoom/2)':d=1:s={OW}x{OH}:fps={FPS}{extra},format=yuv420p",
        '-frames:v', str(n), '-c:v', 'libx264', '-crf', '18', str(out))

def clip(src, dur, out, take, cx=.5, cy=.5, z=1.0, ss=0.0):
    k = dur / take; cw, ch = round(OW / z / 2) * 2, round(OH / z / 2) * 2
    run('-ss', f'{ss:.3f}', '-i', str(src), '-vf', f"setpts={k:.4f}*(PTS-STARTPTS),fps={FPS},scale={OW}:{OH},crop={cw}:{ch}:max(0\\,min({OW}-{cw}\\,{OW}*{cx}-{cw}/2)):max(0\\,min({OH}-{ch}\\,{OH}*{cy}-{ch}/2)),scale={OW}:{OH},format=yuv420p",
        '-t', f'{dur:.3f}', '-an', '-c:v', 'libx264', '-crf', '18', str(out))

def glow(fr, x, y, r, inten, col=(255, 200, 110)):
    R2 = int(r * 5); x0, y0 = int(x) - R2, int(y) - R2
    yy, xx = np.mgrid[-R2:R2 + 1, -R2:R2 + 1]; d = np.hypot(xx, yy)
    g = (np.exp(-(d / r) ** 2) + np.exp(-(d / (r * 3.2)) ** 2) * .35) * inten
    xs, ys = slice(max(0, x0), min(OW, x0 + 2 * R2 + 1)), slice(max(0, y0), min(OH, y0 + 2 * R2 + 1))
    if xs.stop <= xs.start or ys.stop <= ys.start: return
    fr[ys, xs] = np.minimum(255, fr[ys, xs] + g[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0][..., None] * np.array(col))

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def along(pts, s):
    L = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): L.append(L[-1] + np.hypot(x1 - x0, y1 - y0))
    s = min(max(s, 0), 1) * L[-1]
    for i in range(len(pts) - 1):
        if s <= L[i + 1]:
            f = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); return lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f)
    return pts[-1]

HILL = lambda b: (255 * (b / 255) ** 0.72 * np.array([1.0, .95, .88]))
def animate(src, dur, out, cam, lights, grade=None):
    """cam(u)->(z,cx,cy) with u in 0..1; lights(t)->[(x,y,r,inten,col)] in source px, r in output px."""
    base = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    if grade is not None: base = grade(base)
    bh, bw = base.shape[:2]; img = Image.fromarray(base.clip(0, 255).astype(np.uint8))
    N = round(dur * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    for f in range(N):
        t = f / FPS; z, cx, cy = cam(f / max(1, N - 1))
        ch = bh / z; cw = ch * OW / OH
        if cw > bw: cw = bw; ch = cw * OH / OW
        x0 = min(max(0, bw * cx - cw / 2), bw - cw); y0 = min(max(0, bh * cy - ch / 2), bh - ch)
        fr = np.asarray(img.crop((x0, y0, x0 + cw, y0 + ch)).resize((OW, OH), Image.BILINEAR)).astype(np.float32)
        k = OW / cw
        for (x, y, r, inten, *col) in lights(t):
            glow(fr, (x - x0) * k, (y - y0) * k, r, inten, *(col or [(255, 200, 110)]))
        p.stdin.write(fr.clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); assert p.wait() == 0

# ---------------- timeline (film seconds) ----------------
D3 = 11.75 - 14.30                    # take -> film for Yada .. dream line
T_WAKE, T_UP, T_REC = 54.51, 56.31, 58.31
T_HILL = T_REC + 2.42
T_ARR = T_REC + 4.42 + 0.35           # 63.08, "అక్కడ" of the five-forms line
D6 = T_ARR - 60.187
PAUSES = [65.96, 67.56, 69.225, 70.52, 71.855]   # take-time word gaps after each of the five names
PAUSE = 0.4
f3 = lambda t: t + D3
f6 = lambda t: t + D6 + PAUSE * sum(1 for p in PAUSES if p < t)
TOTAL = round(f6(87.68) + 0.50, 2)

S02 = A / 'ep05-S02-still.png'
FOOT = (760, 1640)                    # the first-darshan spot at the foot of the hill (S02 px)
UP = [FOOT, (720, 1390), (920, 1322), (1110, 1252), (1010, 1170), (890, 1100)]
GUIDE = [(330, 1705), (560, 1676), FOOT]

def foot_glow(inten=1.0, r=11):
    return [(FOOT[0], FOOT[1], r, .9 * inten, (255, 210, 130))]

def guide_shot(dur, out):
    def lights(t):
        u = ease(t / (dur * .8)); L = []
        L.append((*along(GUIDE, u), 13, 1.35, (255, 235, 190)))                 # the guiding light (the guide is not drawn)
        L.append((*along(GUIDE, max(0, u - .2)), 6, .85, (255, 170, 80)))        # the rishi's lamp, following
        if u > .92: L += foot_glow(ease((t - dur * .74) / (dur * .26)), 13)
        return L
    animate(S02, dur, out, lambda u: (lerp(2.3, 2.45, u), .40, .615), lights, grade=HILL)

shots = []
def add(name, fn, a, b):  # frame-exact: each shot spans round(b*FPS)-round(a*FPS) frames, so no drift accumulates
    shots.append((name, a, b)); fn(W / f'{name}.mp4', (round(b * FPS) - round(a * FPS)) / FPS)

# 1 opening: the cave entrance itself, title, the question
add('p01', lambda o, d: still(A / 'ep05-E1-still.png', d, o, .42, .5, 1.0, 1.07, ",eq=brightness='0.02*sin(2*PI*t*3.1)+0.012*sin(2*PI*t*7.3)':eval=frame"), 0, 4.45)
# 2 the hill today, then down to its foot; the foot light appears on "గుట్ట కింద"
add('p02', lambda o, d: animate(S02, d, o, lambda u: (lerp(1.0, 1.75, ease(u)), .5, lerp(.45, .615, ease(u))),
                                lambda t: foot_glow(ease((t - 4.75) / .6)) if t > 4.75 else [], grade=HILL), 4.45, 11.75)
# 3 Yada's penance (hilltop shrine kept out of frame)
T_AN = f3(18.56) - .10   # Anjaneya appears on "ఆంజనేయుణ్ని పంపాడు"
add('p03', lambda o, d: clip(A / 'ep05-S03-clip.mp4', d, o, d, .46, .66, 1.6), 11.75, T_AN)
# 4 Anjaneya shows the way: a light leads, the rishi's lamp follows to the foot of the hill
add('p04', lambda o, d: clip(A / 'ep05-AN-clip.mp4', d, o, AN_TAKE, .58, .60, 1.2, ss=AN_SS), T_AN, f3(22.43))
# 5 first darshan: his face lit from beyond frame
S03 = A / 'ep05-S03-still.png'
add('p05', lambda o, d: animate(S03, d, o, lambda u: (lerp(2.9, 3.1, u), .44, .42),
                                lambda t: [(1250, 760, 120 * (.5 + .5 * ease(t / 1.6)), .55 * ease(t / 1.6), (255, 220, 150))]), f3(22.43), f3(26.52))
# 6 "the first darshan happens at the foot of the hill": same foot light, wider
add('p06', lambda o, d: animate(S02, d, o, lambda u: (lerp(1.6, 1.5, u), .5, .645), lambda t: foot_glow(1.0, 13), grade=HILL), f3(26.52), f3(29.88))
# 7 years of worship: the same rishi, day into night
add('p07', lambda o, d: still(S03, d, o, .46, .62, 1.6, 1.7, f",eq=brightness='-0.16*t/{d:.2f}':saturation='1-0.3*t/{d:.2f}':eval=frame"), f3(29.88), f3(33.56))
# 8 the tribal worshippers at the foothill shrine (rangoli kept out of frame)
add('p08', lambda o, d: still(A / 'ep05-S06-still.png', d, o, .6, .27, 2.0, 2.12, ",eq=brightness='0.015*sin(2*PI*t*2.3)':eval=frame"), f3(33.56), f3(39.86))
# 9 the light leaves the foot and goes up the hill
def rise(t, d):
    u = ease((t - .5) / (d - 1.2)); fade = 1 - ease((t - (d - .9)) / .7)
    return [(*along(UP, u), 12, 1.1 * fade, (255, 215, 140))] if t > .5 else foot_glow(1.0, 12)
add('p09', lambda o, d: animate(S02, d, o, lambda u: (lerp(1.85, 1.8, u), .52, .62), lambda t: rise(t, d),
                                grade=lambda b: HILL(b) * np.array([.9, .9, .97])), f3(39.86), f3(43.94))
# 10 torch search (men only)
add('p10', lambda o, d: clip(A / 'ep05-S06b-clip.mp4', d, o, 3.0, .26, .36, 1.8), f3(43.94), f3(47.88))
# 11 she sleeps (tight on her, the mat and the lamp)
add('p11', lambda o, d: clip(A / 'ep05-S07-clip.mp4', d, o, 2.0, .30, .82, 2.15), f3(47.88), f3(52.18))
# 12 dream: the entrance
add('p12', lambda o, d: still(A / 'ep05-E1-dream-plate.png', d, o, .5, .5, 1.0, 1.10, ",eq=brightness='0.03*sin(2*PI*t/2.4)':eval=frame"), f3(52.18), T_WAKE)
# 13 she wakes (temple hall cropped out)
add('p13', lambda o, d: clip(A / 'ep05-W-clip.mp4', d, o, 2.2, .5, .68, 1.55, ss=1.2), T_WAKE, T_UP)
# 14 the climb, ending before she reaches the frame edge
add('p14', lambda o, d: clip(A / 'ep05-U-clip.mp4', d, o, 1.85, ss=0.0), T_UP, T_REC)
# 15 recognition, 16 the same entrance on the hill
add('p15', lambda o, d: clip(A / 'ep05-R-clip.mp4', d, o, d, ss=0.3), T_REC, T_HILL)
add('p16', lambda o, d: still(A / 'ep05-E1-still.png', d, o, .5, .5, 1.0, 1.05, ",eq=brightness='0.02*sin(2*PI*t*3.1)+0.012*sin(2*PI*t*7.3)':eval=frame"), T_HILL, T_ARR)
# 17 arrival, 18 the prayer scene
add('p17', lambda o, d: clip(A / 'ep05-A-clip.mp4', d, o, d, ss=0.4), T_ARR, T_ARR + 2.2)
add('p18', lambda o, d: still(A / 'ep05-S08-still.png', d, o, .45, .45, 1.08, 1.0), T_ARR + 2.2, f6(64.64) - .10)
# 19 five forms: one illustration per name (భావచిత్రం), then the two-row composition held for the పంచ నరసింహ క్షేత్రం line
FORMS = ['ep05-F1-jwala.png', 'ep05-F2-yogananda.png', 'ep05-F3-gandabherunda.png', 'ep05-F4-ugra.png', 'ep05-F5-lakshmi.png']
NAME_T = [64.64, 66.00, 67.60, 69.25, 70.56]
FORM_CUTS = [f6(t) - .10 for t in NAME_T] + [f6(71.87) - .10]
for k, img in enumerate(FORMS):
    add(f'p19{k}', lambda o, d, img=img: still(A / img, d, o, .5, .5, 1.0, 1.06, ",eq=brightness='0.012*sin(2*PI*t*2.7)':eval=frame"), FORM_CUTS[k], FORM_CUTS[k + 1])
add('p19c', lambda o, d: still(A / 'ep05-F6-pancha-composite.png', d, o, .5, .5, 1.0, 1.02), FORM_CUTS[5], f6(76.50))
# 20 recap: the guiding light again, 21 the dream entrance, 22 the villagers at the cave, 23 the temple today
T_RECAP_AN = f6(78.05)   # just after "ఆంజనేయుడు"
add('p20a', lambda o, d: clip(A / 'ep05-AN-clip.mp4', d, o, d, .58, .60, 1.2, ss=AN_POINT), f6(76.50), T_RECAP_AN)
add('p20', lambda o, d: guide_shot(d, o), T_RECAP_AN, f6(79.62))
add('p21', lambda o, d: still(A / 'ep05-E1-dream-plate.png', d, o, .5, .5, 1.04, 1.12), f6(79.62), f6(82.20))
add('p22', lambda o, d: clip(A / 'ep05-A-clip.mp4', d, o, d, ss=2.4), f6(82.20), f6(84.46))
add('p23', lambda o, d: still(A / 'ep05-S09-still.png', d, o, .5, .5, 1.0, 1.06), f6(84.46), TOTAL)

(W / 'l.txt').write_text(''.join(f"file '{W/n}.mp4'\n" for n, _, _ in shots))
run('-f', 'concat', '-safe', '0', '-i', str(W / 'l.txt'), '-c', 'copy', str(W / 'pic.mp4'))

# ---------------- narration and mix ----------------
parts = [(TAKE, 0.0, 4.02, 0.0),
         (TK / 'ep05-line2-revised.mp3', 0.0, 6.95, 4.45),
         (TAKE, 14.28, 57.08 - 14.28, f3(14.28)),
         (TK / 'ep05-recognition-line.mp3', 0.0, 4.52, T_REC),
         ]
cuts = [60.15] + PAUSES + [87.72]
for a, b in zip(cuts, cuts[1:]):
    parts.append((TAKE, a, b - a, f6(a + 1e-3) - 1e-3 if a > 60.15 else f6(60.15)))
args, fc = [], []
for k, (src, ss, du, at) in enumerate(parts):
    args += ['-ss', f'{ss:.3f}', '-t', f'{du:.3f}', '-i', str(src)]
    fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=mono,afade=t=in:d=0.02,afade=t=out:st={du-0.04:.3f}:d=0.04,adelay={int(at*1000)}|{int(at*1000)}[p{k}]")
fc.append(''.join(f'[p{k}]' for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad=whole_dur={TOTAL},atrim=duration={TOTAL}[vo]")
run(*args, '-filter_complex', ';'.join(fc), '-map', '[vo]', '-ar', '48000', str(W / 'vo.wav'))
audio_mix.make_bed(W / 'bed.wav', TOTAL, seed=5)
audio_mix.mix(W / 'vo.wav', W / 'bed.wav', W / 'mix.wav', TOTAL)

# ---------------- text ----------------
def secs(t): h, m, s = t.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
cues = []
for b in re.split(r'\n\s*\n', SRT.read_text(encoding='utf-8').strip()):
    l = b.splitlines(); s, e = [secs(x.strip()) for x in l[1].split('-->')]; txt = ' '.join(l[2:])
    if s < 4.3: cues.append((s, e, txt))
    elif 14.25 <= s < 57.06: cues.append((f3(s), f3(e), txt))
    elif s >= 60.1: cues.append((f6(s), f6(e), txt))
L2 = 4.45
cues += [(L2, L2 + 2.21, 'దేవస్థానం చెప్పే ఓ కథ ప్రకారం'), (L2 + 2.53, L2 + 4.49, 'ఈ కథ మొదలయ్యేది గుహలో కాదు'),
         (L2 + 4.92, L2 + 6.91, 'గుట్ట కింద, ఒక ఋషి దగ్గర'),
         (T_REC, T_REC + 2.25, 'ఆమెకు కలలో కనిపించిన చోటే…'), (T_HILL + .15, T_REC + 4.42, 'వాళ్లు వెతుకుతున్న ఆ గుహ')]
cues.sort()
srt_cues = list(cues)
cards = [({'kind': 'title', 'lines': ['యాదగిరిగుట్ట', 'లక్ష్మీ నరసింహ ఆలయం']}, 0.0, 2.15),
         ({'kind': 'card', 'lines': ['మొదటి దర్శనం', 'గుట్ట కింద']}, f3(27.55), f3(29.86))]
cards += [({'kind': 'questions', 'lines': ['మీ ఇంట్లో యాదగిరిగుట్ట కథ ఎట్లా చెప్పేవాళ్లు?']}, f6(84.48), TOTAL)]
HIDE = [(FORM_CUTS[0], f6(76.50))]   # names and the composition carry the text on screen
marks = [({'kind': 'mark', 'lines': ['ప్రతీకాత్మక చిత్రం']}, T_UP, T_ARR + 2.2)]
def covered(s, e): return any(a - .05 <= s and e <= b + .3 for _, a, b in cards) or any(a - .05 <= s < b for a, b in HIDE)
cues = [c for c in cues if not covered(c[0], c[1])]
items = [{'kind': 'caption', 'text': t, 'names': NAMES} for _, _, t in cues] + [c for c, _, _ in cards] + [m for m, _, _ in marks]
(W / 'caps').mkdir(exist_ok=True)
pngs = assemble.render_overlays(items, W / 'caps', 1.0)
starts = sorted([c[0] for c in cues] + [a for _, a, _ in cards])
def nxt(s): return min([x for x in starts if x > s + 1e-3] or [1e9])
wins = [(max(0, s - .05), min(e + .2, nxt(s) - .03)) for s, e, _ in cues] + [(a, b) for _, a, b in cards] + [(a, b) for _, a, b in marks]
from PIL import ImageDraw, ImageFont
FT = str(R / 'assets/fonts/NotoSansTelugu_')
def name_png(name, path, mark_only=False):
    im = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fm = ImageFont.truetype(FT + '700Bold.ttf', 34); t = 'భావచిత్రం'; w = d.textlength(t, font=fm)
    d.rounded_rectangle((OW - w - 84, 210, OW - 36, 268), 14, fill=(16, 12, 8, 215)); d.text((OW - w - 60, 212), t, font=fm, fill=(250, 238, 214, 255))
    if not mark_only:
        grad = Image.new('L', (1, 520)); grad.putdata([int(200 * min(1, i / 260)) for i in range(520)])
        im.alpha_composite(Image.merge('RGBA', [Image.new('L', (OW, 520), 8)] * 3 + [grad.resize((OW, 520))]), (0, OH - 520))
        fn = ImageFont.truetype(FT + '900Black.ttf', 96); fs = ImageFont.truetype(FT + '700Bold.ttf', 50)
        w = d.textlength(name, font=fn); assert w < OW - 80, (name, w)
        d.text(((OW - w) / 2, OH - 420), name, font=fn, fill=(255, 206, 102, 255))
        w = d.textlength('నరసింహుడు', font=fs); d.text(((OW - w) / 2, OH - 270), 'నరసింహుడు', font=fs, fill=(250, 238, 214, 255))
    im.save(path); return path
NAMES_TE = ['జ్వాల', 'యోగానంద', 'గండభేరుండ', 'ఉగ్ర', 'లక్ష్మీ']
MARK = name_png('', W / 'mark.png', mark_only=True)
extra = [(name_png(n, W / f'name{k}.png'), FORM_CUTS[k], FORM_CUTS[k + 1]) for k, n in enumerate(NAMES_TE)]
extra += [(MARK, T_AN, f3(22.43)), (MARK, f6(76.50), T_RECAP_AN)]
pngs = list(pngs) + [p for p, _, _ in extra]
wins = wins + [(a, b) for _, a, b in extra]
inputs = ['-i', str(W / 'pic.mp4'), '-i', str(W / 'mix.wav')] + sum((['-i', str(p)] for p in pngs), [])
chain, last = '', '0:v'
for j, (a, b) in enumerate(wins):
    chain += f"[{last}][{j+2}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{j}];"; last = f'v{j}'
OUT = W / 'ep05-full-v4-pre.mp4'
run(*inputs, '-filter_complex', chain.rstrip(';'), '-map', f'[{last}]', '-map', '1:a', '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', str(OUT))
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f'{h:02d}:{m:02d}:{s:06.3f}'.replace('.', ',')
(W / 'ep05-full-v4-pre.te.srt').write_text(''.join(f'{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n' for i, (s, e, t) in enumerate(srt_cues, 1)), encoding='utf-8')
json.dump({'total': TOTAL, 'form_cuts': [round(x, 2) for x in FORM_CUTS], 'f6_76_5': round(f6(76.5), 3), 'f6_84_48': round(f6(84.48), 3), 'shots': [(n, round(a, 2), round(b, 2)) for n, a, b in shots]}, open(W / 'timeline.json', 'w'), indent=1)
print(TOTAL, len(srt_cues), len(shots))
