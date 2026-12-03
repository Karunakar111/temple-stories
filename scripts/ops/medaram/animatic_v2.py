"""Medaram: reference board + silent animatic v2 (free; no paid calls). Run from /tmp.
Timing is estimated from the script at the voice's measured 13.19 non-space chars/s (EP07 takes),
plus 0.30 s per comma/ellipsis, 0.45 s per full stop inside a line, 0.45 s between lines.
Every frame is either a labelled stand-in reference photo (not for the film) or a labelled gap card."""
import json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep-medaram'; REF = E / 'refs'
OUT = R / 'review'; W = Path('/home/claude/work/medaram-animatic2'); W.mkdir(parents=True, exist_ok=True)
TE = str(R / 'public/exp01/fonts/NotoSansTelugu_700Bold.ttf')
LA = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; LAB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
RATE, P_COMMA, P_STOP, GAP, FPS = 13.19, 0.30, 0.45, 0.45, 30
EXTRA = {6: 0.6}  # breath after 'పోరాటం మొదలైంది' so the clash plays out before the aftermath
f = lambda p, s: ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM) if p == TE else ImageFont.truetype(p, s)

lines = {}
for row in (E / 'script-v2.md').read_text().splitlines():
    m = re.match(r'\| L(\d\d) \| (.+?) \| (\w+) \|', row)
    if m: lines[int(m.group(1))] = m.group(2)
shots = json.loads((E / 'shots-v2.json').read_text())['shots']

def spoken_len(s):
    ns = len(re.sub(r'[\s,.…?!–]', '', s))
    return ns / RATE + P_COMMA * len(re.findall(r'[,…]', s)) + P_STOP * len(re.findall(r'[.?!](?=\s)', s))

t, L = 0.6, {}
for i in sorted(lines):
    d = spoken_len(lines[i]); L[i] = (t, t + d); t += d + GAP + EXTRA.get(i, 0)
speech_end = L[max(L)][1]
for s in shots:
    txt = lines[s['line']]; k = txt.index(s['phrase'].rstrip('…'))
    s['start'] = round(L[s['line']][0] + (spoken_len(txt[:k]) if k else 0) - (0.15 if k else 0.3), 2)
shots[0]['start'] = 0.0
total = round(speech_end + 2.6, 2)  # chant tail
for j, s in enumerate(shots):
    s['end'] = shots[j + 1]['start'] if j + 1 < len(shots) else total
    s['dur'] = round(s['end'] - s['start'], 2)

def wrap(draw, text, font, width):
    out, cur = [], ''
    for w in text.split(' '):
        nxt = (cur + ' ' + w).strip()
        if draw.textlength(nxt, font=font) <= width: cur = nxt
        else: out.append(cur); cur = w
    return out + [cur]

NO_HINT = {'R-weighing-scale.jpg', 'R-pib2022-koya-dancers.jpg'}  # photos with identifiable people: no hint in frames
COL = {'ref': (46, 125, 50), 'gap-art': (230, 140, 20), 'gap-ref': (198, 40, 40)}
TAG = {'ref': 'REF PHOTO STAND-IN · not for the film', 'gap-art': 'GAP · new art needed', 'gap-ref': 'GAP · reference needed first'}
LAYER = {'today': 'నేటి జాతర · భావచిత్రం', 'legend': 'కోయల గాథ · భావచిత్రం'}

def frame(s, n):
    if s['status'] == 'ref' and s['ref']:
        bg = ImageOps.fit(Image.open(REF / s['ref']).convert('RGB'), (1080, 1920))
    else:
        base = (40, 33, 26) if s['layer'] == 'legend' else (22, 30, 44)
        bg = Image.new('RGB', (1080, 1920), base)
        if s['ref'] and s['ref'] not in NO_HINT:  # faint hint of the setting reference behind a gap card
            hint = ImageOps.fit(Image.open(REF / s['ref']).convert('L'), (1080, 1920)).filter(ImageFilter.GaussianBlur(6))
            bg = Image.blend(bg, Image.merge('RGB', [hint] * 3), 0.34)
    im = bg.convert('RGBA'); ov = Image.new('RGBA', im.size); d = ImageDraw.Draw(ov)
    d.rectangle([0, 0, 1080, 150], fill=(0, 0, 0, 200)); d.rectangle([0, 1180, 1080, 1920], fill=(0, 0, 0, 205))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1080, 14], fill=COL[s['status']])
    d.text((40, 36), f"{s['id']}   L{s['line']:02d}   {s['start']:.1f}-{s['end']:.1f} s", font=f(LAB, 40), fill='white')
    d.text((40, 92), TAG[s['status']] + ('   · ANIMATE' if s['anim'] else ''), font=f(LAB, 28), fill=COL[s['status']])
    d.text((1040, 36), LAYER[s['layer']], font=f(TE, 30), fill=(255, 220, 150), anchor='ra')
    d.text((1040, 96), 'layout: ' + s['layout'], font=f(LAB, 26), fill=(180, 200, 255), anchor='ra')
    y = 1220
    for ln in wrap(d, s['phrase'], f(TE, 52), 1000)[:4]:
        d.text((40, y), ln, font=f(TE, 52), fill='white'); y += 84
    y += 20
    for ln in wrap(d, s['picture'], f(LA, 34), 1000)[:8]:
        d.text((40, y), ln, font=f(LA, 34), fill=(210, 210, 210)); y += 48
    if s['id'] == 'S01':  # title preview, alone on the opening frame
        d.text((540, 520), 'మేడారం · సమ్మక్క–సారలమ్మ', font=f(TE, 64), fill=(255, 214, 90), anchor='mm', stroke_width=4, stroke_fill='black')
    p = W / f'{n:02d}-{s["id"]}.png'; im.convert('RGB').save(p); return p

if __name__ == '__main__':
    pngs = [frame(s, n) for n, s in enumerate(shots)]
    # follow card
    fc = Image.new('RGB', (1080, 1920), (18, 14, 10)); d = ImageDraw.Draw(fc)
    d.text((540, 900), 'ఇలాంటి గుడి కథల కోసం', font=f(TE, 72), fill=(255, 214, 90), anchor='mm')
    d.text((540, 1010), 'మమ్మల్ని ఫాలో అవ్వండి', font=f(TE, 54), fill='white', anchor='mm')
    fcp = W / '99-follow.png'; fc.save(fcp)
    lst = W / 'list.txt'
    with open(lst, 'w') as fh:
        for s, p in zip(shots, pngs): fh.write(f"file '{p}'\nduration {s['dur']:.3f}\n")
        fh.write(f"file '{fcp}'\nduration 2.0\nfile '{fcp}'\n")
    mp4 = OUT / 'medaram-animatic-v2.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-vf', f'fps={FPS},format=yuv420p', '-shortest', '-c:v', 'libx264', '-crf', '22', '-c:a', 'aac', '-movflags', '+faststart', str(mp4)], check=True)
    # reference board: each ref with its use
    refs = json.loads((E / 'reference-board-v2.json').read_text())['references']
    tiles = []
    for r in refs:
        tile = Image.new('RGB', (520, 640), 'white'); dd = ImageDraw.Draw(tile)
        if r.get('file'):
            tile.paste(ImageOps.fit(Image.open(REF / r['file']).convert('RGB'), (520, 400)), (0, 0))
        else:
            dd.rectangle([0, 0, 520, 400], fill=(198, 40, 40)); dd.text((260, 200), 'NEEDED', font=f(LAB, 48), fill='white', anchor='mm')
        y = 412
        for ln in wrap(dd, r['id'] + '  ' + r['subject'], f(LAB, 20), 500)[:2]: dd.text((10, y), ln, font=f(LAB, 20), fill='black'); y += 26
        for ln in wrap(dd, 'Use: ' + r['use'], f(LA, 18), 500)[:4]: dd.text((10, y), ln, font=f(LA, 18), fill=(60, 60, 60)); y += 23
        for ln in wrap(dd, r['credit'], f(LA, 15), 500)[:3]: dd.text((10, y), ln, font=f(LA, 15), fill=(110, 110, 110)); y += 19
        tiles.append(tile)
    cols = 4; rows = -(-len(tiles) // cols)
    board = Image.new('RGB', (cols * 530 + 10, rows * 650 + 90), (235, 232, 226)); db = ImageDraw.Draw(board)
    db.text((20, 24), 'Medaram reference board v2 · drawing references only, not shown in the film · 29 Nov 2026', font=f(LAB, 30), fill='black')
    for k, tile in enumerate(tiles): board.paste(tile, (10 + (k % cols) * 530, 80 + (k // cols) * 650))
    board.save(OUT / 'medaram-reference-board-v2.jpg', quality=88)
    # phrase-to-picture sheet (thumbnails of the animatic frames)
    th = [ImageOps.contain(Image.open(p), (216, 384)) for p in pngs]
    sheet = Image.new('RGB', (7 * 222 + 6, 3 * 390 + 6), 'white')
    for k, im in enumerate(th): sheet.paste(im, (6 + (k % 7) * 222, 6 + (k // 7) * 390))
    sheet.save(OUT / 'medaram-animatic-v2-sheet.jpg', quality=88)
    (E / 'timing-estimate-v2.json').write_text(json.dumps({'speech_end_s': round(speech_end, 2), 'total_s': total,
        'lines': {i: [round(a, 2), round(b, 2)] for i, (a, b) in L.items()},
        'shots': [[s['id'], s['start'], s['end'], s['dur'], s['status'], s['anim']] for s in shots]}, ensure_ascii=False, indent=1))
    print(json.dumps({'speech_end': round(speech_end, 2), 'total': total, 'short': [(s['id'], s['dur']) for s in shots if s['dur'] < 1.6]}, ensure_ascii=False))
