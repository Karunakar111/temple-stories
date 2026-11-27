"""EP06 full film v2 (27 Nov): new well hook, kept take middle, strike (N2), healing at the farm well
(N3a establishing + eyes, N3b hearing, N3c speech), new close + callback. Run from /tmp:
  python3 /home/claude/temple-stories/scripts/ops/ep06/full_v2.py
Output: /home/claude/work/ep06full2/ep06-kanipakam-v2-pre.mp4 (+ .te.srt, cover). Blessing tail added after."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import film, captions

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep06-kanipakam'; A = E / 'assets'; TK = E / 'takes'
W = Path('/home/claude/work/ep06full4'); W.mkdir(parents=True, exist_ok=True)
FPS, OW, OH = 30, 1080, 1920
TAKE = TK / 'ep06-kanipakam-take.mp3'
AL = json.loads((A / 'ep06-VO-narration.mp3.alignment.json').read_text())
TXT = ''.join(AL['characters']); ST, EN = AL['character_start_times_seconds'], AL['character_end_times_seconds']
HOOK_T = 'కాణిపాకంలో వినాయకుడిని నీళ్ల మధ్యే దర్శించుకుంటాం. ఆయన బావిలోనే ఎందుకున్నాడు?'
CLOSE_T = 'మరి ఆ బావి? ఈనాటికీ వరసిద్ధి వినాయకుడు నీళ్లు నిండిన బావిలోనే కొలువై ఉన్నాడు.'
CALL_T = 'ఈసారి కాణిపాకంలో నీళ్ల మధ్య స్వామిని చూసినప్పుడు గుర్తు చేసుకోండి. ఈ గుడి కథ మొదలైంది, నీళ్ల కోసం తవ్విన ఒక బావితో.'
def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]))
def at(s): return ST[TXT.index(s)]

# ---------------- narration stem ----------------
I0 = TXT.index('ఆ బావి నీళ్లతో'); I1 = TXT.index('కొబ్బరినీళ్లు. మరి') + len('కొబ్బరినీళ్లు.')
T0, T1 = 3.15, EN[I1 - 1] + 0.08                 # take span kept
P1_AT, P1 = 42.95, 0.5                           # pause after "ఒకరికి చూపు"
P2_AT, P2 = 44.17, 0.8                           # pause after "ఒకరికి వినికిడి"
HOOK_END, GAP_H = 5.60, 0.40
D1 = HOOK_END + GAP_H - T0; D2 = D1 + P1; D3 = D2 + P2
def f(t): return t + (D1 if t < P1_AT else D2 if t < P2_AT else D3)
CL0 = f(T1) + 0.55; CL_D = dur(TK / 'ep06-close-v2.mp3')
CB0 = CL0 + CL_D + 0.45; CB_D = dur(TK / 'ep06-callback.mp3')
TOTAL = round(CB0 + 8.52 + 0.95, 3)

def build_stem():
    parts = [(TK / 'ep06-hook-v2.mp3', 0.0, HOOK_END, 0.0),
             (TAKE, T0, P1_AT, f(T0)), (TAKE, P1_AT, P2_AT, f(P1_AT + 1e-3)), (TAKE, P2_AT, T1, f(P2_AT + 1e-3)),
             (TK / 'ep06-close-v2.mp3', 0.0, CL_D, CL0), (TK / 'ep06-callback.mp3', 0.0, CB_D, CB0)]
    ins, fc = [], []
    for k, (src, a, b, t) in enumerate(parts):
        ins += ['-i', str(src)]
        fc.append(f"[{k}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono,"
                  f"afade=t=in:d=0.01,afade=t=out:st={b - a - 0.012:.3f}:d=0.012,adelay={round(t * 1000)}:all=1[a{k}]")
    fc.append(''.join(f'[a{k}]' for k in range(len(parts))) + f'amix=inputs={len(parts)}:normalize=0,apad=whole_dur={TOTAL:.3f}[o]')
    out = W / 'narration.wav'
    run(*ins, '-filter_complex', ';'.join(fc), '-map', '[o]', '-t', f'{TOTAL:.3f}', '-c:a', 'pcm_s16le', str(out))
    return out

def stem_alignment():
    chars, st, en = [], [], []
    def add(text, al, off):
        if chars: chars.append(' '); st.append(st[-1] if st else 0.0); en.append(en[-1] if en else 0.0)
        for c, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
            chars.append(c); st.append(round(a + off, 4)); en.append(round(b + off, 4))
    add(HOOK_T, captions.pause_alignment(HOOK_T, TK / 'ep06-hook-v2.mp3'), 0.0)
    sub = {'characters': AL['characters'][I0:I1], 'character_start_times_seconds': [f(t) - 0 for t in ST[I0:I1]],
           'character_end_times_seconds': [f(t) for t in EN[I0:I1]]}
    add(TXT[I0:I1], sub, 0.0)
    add(CLOSE_T, captions.pause_alignment(CLOSE_T, TK / 'ep06-close-v2.mp3'), CL0)
    add(CALL_T, captions.pause_alignment(CALL_T, TK / 'ep06-callback.mp3'), CB0)
    return ''.join(chars), {'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}

# ---------------- local pictures ----------------
def n1_shimmer(dur_s, out):
    """N1: lamplight shimmering on the water, slow push. No idol, light only."""
    base = np.asarray(Image.open(A / 'ep06-N1-still.png').convert('RGB').resize((OW * 2 // 2, round(1376 * OW / 768)), Image.LANCZOS)).astype(np.float32)
    bh, bw = base.shape[:2]
    lum = base.mean(2); warm = (base[..., 0] - base[..., 2])
    yy, xx = np.mgrid[0:bh, 0:bw]
    mask = ((lum > 120) & (warm > 40) & (yy > bh * 0.46)).astype(np.float32)
    mask = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(6))).astype(np.float32) / 255
    rng = np.random.default_rng(6); ph = rng.uniform(0, 2 * np.pi, (bh // 24 + 2, bw // 24 + 2))
    ph = np.asarray(Image.fromarray(((ph / (2 * np.pi)) * 255).astype(np.uint8)).resize((bw, bh), Image.BICUBIC)).astype(np.float32) / 255 * 2 * np.pi
    N = round(dur_s * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    for k in range(N):
        t = k / FPS
        s = np.sin(2 * np.pi * 0.55 * t + ph + yy * 0.012)
        fr = base * (1 + mask[..., None] * 0.22 * s[..., None])
        z = 1.0 + 0.06 * (k / max(1, N - 1))
        ch, cw = bh / z, bw / z
        if cw / ch > OW / OH: cw = ch * OW / OH
        else: ch = cw * OH / OW
        x0, y0 = (bw - cw) / 2, (bh - ch) * 0.45
        im = Image.fromarray(fr.clip(0, 255).astype(np.uint8)).crop((x0, y0, x0 + cw, y0 + ch)).resize((OW, OH), Image.BILINEAR)
        p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait() == 0
    return out

def v2_reveal(dur_s, out):
    """V2: restrained reveal. Ripples move gently on the water around the stone form; the form itself stays still. Slow push."""
    from PIL import ImageFilter
    src = Image.open(A / 'ep06-V2b-still.png').convert('RGB'); sw, sh = src.size
    base = np.asarray(src.resize((OW, round(sh * OW / sw)), Image.LANCZOS)).astype(np.float32)
    bh, bw = base.shape[:2]; k = bw / sw
    yy, xx = np.mgrid[0:bh, 0:bw]
    ell = ((((xx - 400 * k) / (250 * k)) ** 2 + ((yy - 715 * k) / (335 * k)) ** 2) <= 1).astype(np.float32)
    fig = ((xx > 255 * k) & (xx < 545 * k) & (yy > 490 * k) & (yy < 815 * k)).astype(np.float32)
    m = ell * (1 - fig)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255
    rr = np.hypot(xx - 400 * k, (yy - 690 * k) * 0.8)
    N = round(dur_s * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', str(out)], stdin=subprocess.PIPE)
    for i in range(N):
        t = i / FPS
        fr = base * (1 + m[..., None] * 0.10 * np.sin(rr * 0.045 - 2 * np.pi * 0.6 * t)[..., None])
        z = 1.0 + 0.07 * (i / max(1, N - 1))
        ch, cw = bh / z, bw / z
        if cw / ch > OW / OH: cw = ch * OW / OH
        else: ch = cw * OH / OW
        x0, y0 = (bw - cw) / 2, (bh - ch) * 0.5
        p.stdin.write(Image.fromarray(fr.clip(0, 255).astype(np.uint8)).crop((x0, y0, x0 + cw, y0 + ch)).resize((OW, OH), Image.BILINEAR).tobytes())
    p.stdin.close(); assert p.wait() == 0
    return out

def n3a_push(lead, out, total):
    """N3a: single red well, push in to his face; the eye opening (first 0.4 s of the clip) plays at 0.4x so it reads."""
    src = A / 'ep06-N3a3-clip.mp4'
    rt = W / 'N3a3-retimed.mp4'
    run('-i', str(src), '-filter_complex',
        "[0:v]split[a][b];[a]trim=0:0.4,setpts=(PTS-STARTPTS)*2.5[a1];[b]trim=0.4,setpts=PTS-STARTPTS[b1];[a1][b1]concat=n=2:v=1[v]",
        '-map', '[v]', '-r', str(FPS), '-c:v', 'libx264', '-crf', '16', str(rt))
    n = round(total * FPS); m = max(1, n - 1)
    u = f"min(1,max(0,in/{m}))"; e = f"({u}*{u}*(3-2*{u}))"
    run('-i', str(rt), '-vf',
        f"fps={FPS},scale={OW * 2}:{OH * 2}:force_original_aspect_ratio=increase,crop={OW * 2}:{OH * 2},"
        f"tpad=start_mode=clone:start_duration={lead:.3f}:stop_mode=clone:stop_duration=2,"
        f"zoompan=z='1+0.55*{e}':x='iw*0.5-iw/zoom/2':y='max(0,min(ih-ih/zoom,ih*(0.5-0.20*{e})-ih/zoom/2))':d=1:s={OW}x{OH}:fps={FPS},format=yuv420p",
        '-frames:v', str(n), '-c:v', 'libx264', '-crf', '17', str(out))
    return out

def b1_still(out):
    """Youngest brother intro: N3a2 cropped above the rim (no red water), eyes closed."""
    im = Image.open(A / 'ep06-N3a2-still.png').convert('RGB')
    im.crop((159, 40, 609, 840)).resize((OW, OH), Image.LANCZOS).save(out)
    return out

def tail_bg(out):
    fz = json.loads((E / 'amendments.json').read_text())['focus']['S03']['from']
    im = Image.open(A / 'ep06-S03-still-noniche.png').convert('RGB'); w, h = im.size; cx, cy, z = fz
    cw, ch = w / z, h / z; x0 = min(max(0, w * cx - cw / 2), w - cw); y0 = min(max(0, h * cy - ch / 2), h - ch)
    im.crop((x0, y0, x0 + cw, y0 + ch)).resize((OW, OH), Image.LANCZOS).save(out)
    return out


# ---------------- borders: some farm-well sources carry a drawn paper frame; crop it off ----------------
BORDERED = {  # name: (left, right, top, bottom) in source pixels, with a few px margin
    'ep06-S04-clip.mp4': (22, 20, 30, 26), 'ep06-V3-clip.mp4': (17, 13, 30, 26),
    'ep06-S04-still.png': (32, 28, 42, 37), 'ep06-V1-still.png': (11, 10, 21, 18)}
def deborder(name):
    out = W / ('nb-' + name)
    if out.exists(): return out
    l, r, t, b = BORDERED[name]
    if name.endswith('.png'):
        im = Image.open(A / name).convert('RGB'); w, h = im.size
        im.crop((l, t, w - r, h - b)).save(out)
    else:
        run('-i', str(A / name), '-vf', f'crop=iw-{l + r}:ih-{t + b}:{l}:{t}', '-c:v', 'libx264', '-crf', '15', '-an', str(out))
    return out

# ---------------- timeline ----------------
def segments():
    c = lambda t: round(f(t) - 0.12, 3)
    s3 = json.loads((E / 'amendments.json').read_text())['focus']['S03']
    T_HIT = round(f(at('తగిలింది')) - 0.05, 3)
    N3A0, N3B0, N3C0 = c(39.12), c(42.99), c(44.19)
    eyes = f(42.32)                                   # "చూపు"
    lead = round(eyes - 0.17 - 0.375 - N3A0, 3)       # eyes fully open 0.375 s into the retimed clip, just before the word
    S, P = lambda src, push=0.05, **k: dict(kind='still', src=str(src), push=push, **k), lambda src, **k: dict(kind='clip', src=str(src), **k)
    S02A = {'from': [0.56, 0.70, 1.6], 'to': [0.56, 0.74, 1.7]}   # channel and field only; the canopied well stays out
    S02B = {'from': [0.60, 0.80, 1.7], 'to': [0.62, 0.84, 1.8]}
    seq = [
        (0.0, S(n1_shimmer(c(3.2), W / 'N1-shimmer.mp4')) | {'kind': 'clip'}),
        (c(3.2), S(A / 'ep06-S02-still.png', focus=S02A)),
        (c(9.04), S(A / 'ep06-S03-still-noniche.png', focus=s3)),
        (c(13.41), S(b1_still(W / 'B1.png'), 0.04)),
        (c(14.96), S(A / 'ep06-N3b3-still.png', 0.04)),
        (c(16.48), S(A / 'ep06-N3c-crop.png', 0.04)),
        (c(18.48), P(deborder('ep06-S04-clip.mp4'), speed=round(5.04 / (c(23.57) - c(18.48)), 3))),
        (c(23.57), P(A / 'ep06-S05-clip.mp4', speed=round(4.04 / (c(27.84) - c(23.57)), 3))),
        (c(27.84), S(A / 'ep06-S06-still.png')),
        (c(31.56), P(A / 'ep06-S06-clip.mp4')),
        (T_HIT, P(A / 'ep06-N2-clip.mp4', speed=round(5.04 / (N3A0 - T_HIT), 3))),
        (N3A0, P(n3a_push(lead, W / 'N3a-push.mp4', N3B0 - N3A0))),
        (N3B0, P(A / 'ep06-N3b-clip.mp4', ss=0.25, speed=round(2.3 / (N3C0 - N3B0), 3))),
        (N3C0, P(A / 'ep06-N3c-clip.mp4', ss=0.8)),
        (c(47.68), S(deborder('ep06-V1-still.png'), focus={'from': [0.52, 0.31, 1.6], 'to': [0.52, 0.30, 1.7]})),
        (c(49.44), P(v2_reveal(c(52.32) - c(49.44), W / 'V2-reveal.mp4'))),
        (c(52.32), P(deborder('ep06-V3-clip.mp4'), speed=round(5.04 / (c(58.32) - c(52.32)), 3))),
        (c(58.32), P(A / 'ep06-S09-clip.mp4', speed=round(5.04 / (c(63.6) - c(58.32)), 3))),
        (c(63.6), S(A / 'ep06-S02-still.png', focus=S02B)),
        (c(67.36), S(A / 'ep06-S05-still.png', focus={'from': [0.62, 0.80, 1.9], 'to': [0.62, 0.78, 2.0]})),
        (c(71.36), P(A / 'ep06-S09-clip.mp4', ss=2.6, speed=0.8)),
        (round(c(71.36) + 3.0, 3), S(deborder('ep06-S04-still.png'), focus={'from': [0.68, 0.80, 1.9], 'to': [0.66, 0.84, 2.05]})),
        (round(CL0 - 0.12, 3), S(A / 'ep06-S01-still.png', 0.07)),
        (round(CL0 + 1.68, 3), S(A / 'ep06-S08-still.png', 0.06)),   # decorated sanctum: today's worship
        (round(CB0 - 0.12, 3), S(A / 'ep06-N1-still.png', 0.05)),
        (round(CB0 + 4.75 - 0.12, 3), S(deborder('ep06-S04-still.png'), 0.06)),
    ]
    segs = []
    for k, (t, s) in enumerate(seq):
        s['start'] = t; s['end'] = seq[k + 1][0] if k + 1 < len(seq) else TOTAL; segs.append(s)
    return segs, dict(N3A0=N3A0, N3B0=N3B0, N3C0=N3C0, lead=lead, T_HIT=T_HIT)

def phrases_and_overlays(text, al):
    ranges, pos = [], 0
    for block in (HOOK_T, TXT[I0:I1], CLOSE_T, CALL_T):
        a = text.index(block, pos); ranges.append((a, a + len(block))); pos = a + len(block)
    ph = captions.from_alignment(text, al, ranges)
    ov = [{'kind': 'title', 'lines': ['కాణిపాకం', 'వరసిద్ధి వినాయక ఆలయం'], 'start': 0.0, 'end': 3.30},
          {'kind': 'card', 'lines': ['కాణిపాకం', 'చిత్తూరు జిల్లా · ఆంధ్రప్రదేశ్'], 'start': round(f(9.04) - 0.12, 3), 'end': round(f(13.41) - 0.16, 3)},
          {'kind': 'card', 'lines': ['నీళ్ల మధ్యే దర్శనం', 'కాణిపాకం వరసిద్ధి వినాయకుడు'], 'start': round(CL0 + 1.75, 3), 'end': round(CB0 - 0.16, 3)},
          {'kind': 'mark', 'lines': ['భావచిత్రం'], 'start': round(f(49.44) - 0.12, 3), 'end': round(f(52.32) - 0.12, 3)}]
    ph = [p for p in ph if not (0.0 <= p['start'] < 3.30)]
    blocks = [o for o in ov if o['kind'] != 'mark']
    ph = [p for p in ph if not any(o['start'] - 0.05 <= p['start'] < o['end'] for o in blocks)]
    for p in ph:
        nxt = [o['start'] for o in blocks if o['start'] > p['start']]
        if nxt and p['end'] + 0.30 > nxt[0] - 0.06: p['end'] = round(nxt[0] - 0.40, 3)
    ph = [p for p in ph if p['end'] > p['start'] + 0.3]
    return ph, ov

if __name__ == '__main__':
    stem = build_stem()
    text, al = stem_alignment()
    segs, marks = segments()
    ph, ov = phrases_and_overlays(text, al)
    spec = {'slug': 'ep06-kanipakam-v4-pre', 'tag': 'gudi:ep06-kanipakam:v2', 'fps': FPS, 'scale': 1.0, 'out_dir': str(W),
            'total_s': TOTAL, 'narration': str(stem), 'narration_start': 0.0, 'segments': segs, 'phrases': ph,
            'names': ['కాణిపాకం', 'వరసిద్ధి', 'వినాయక', 'చిత్తూరు'], 'overlays': ov,
            'cover': {'bg_src': str(tail_bg(W / 'tail-bg.png')), 'title': ['కాణిపాకం', 'వరసిద్ధి వినాయకుడు'],
                      'line': 'వినాయకుడు బావిలో ఎందుకున్నాడు?'}}
    (W / 'spec.json').write_text(json.dumps({k: v for k, v in spec.items()}, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({'total': TOTAL, 'CL0': round(CL0, 2), 'CB0': round(CB0, 2), **marks}, ensure_ascii=False))
    mp4, report, problems = film.make_film(spec)
    print('problems', problems); print(mp4)
