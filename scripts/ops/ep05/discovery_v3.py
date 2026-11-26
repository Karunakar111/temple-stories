"""EP05 discovery sequence v3: torch search -> sleep -> dream entrance -> she wakes -> leads uphill ->
recognises the entrance -> same entrance -> villagers arrive -> prayer scene. New clips and new narration lines."""
import subprocess, re, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import assemble, audio_mix

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep05-yadagirigutta'; A = E / 'assets'; TK = E / 'takes'
TAKE = TK / 'ep05-yadagirigutta-take.mp3'
SRT = R / 'exports/films/ep05-yadagirigutta/ep05-yadagirigutta.te.srt'
W = Path('/home/claude/work/ep05prev/v3'); W.mkdir(parents=True, exist_ok=True)
FPS, OW, OH = 30, 1080, 1920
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

# ---- timeline (sequence seconds; film time 39.80 = 0) ----
T0, TDREAM_END = 39.80, 57.06
t_d = TDREAM_END - T0                 # 17.26 end of dream line
WAKE_GAP = 1.3
t_up = t_d + WAKE_GAP                 # uphill line starts
UP_PAUSE, UP_END = 1.44, 4.06         # inside the uphill take
t_rec = t_up + UP_END + 0.40          # recognition line starts
REC_PAUSE, REC_END = 2.42, 4.42
t_hill = t_rec + REC_PAUSE
t_arr = t_rec + REC_END + 0.35        # original "అక్కడ అందరికీ..." starts
C0, C1 = 60.15, 64.40                 # original take slice for that line
t_pray = t_arr + 2.20
TOTAL = round(t_arr + (C1 - C0) + 0.45, 2)

shots = [
    ('a', lambda o: still(A / 'ep05-S02-still.png', 4.10, o, .5, .45, 1.0, 1.12)),
    ('b', lambda o: clip(A / 'ep05-S06b-clip.mp4', 3.98, o, 3.0, .26, .36, 1.8)),
    ('c', lambda o: clip(A / 'ep05-S07-clip.mp4', 4.30, o, 2.0, .4, .74, 1.7)),
    ('d', lambda o: still(A / 'ep05-E1-dream-plate.png', t_d - 12.38, o, .5, .5, 1.0, 1.10, ",eq=brightness='0.03*sin(2*PI*t/2.4)':eval=frame")),
    ('e', lambda o: clip(A / 'ep05-W-clip.mp4', t_up + UP_PAUSE - t_d, o, t_up + UP_PAUSE - t_d, .5, .66, 1.45, ss=1.0)),
    ('f', lambda o: clip(A / 'ep05-U-clip.mp4', t_rec - (t_up + UP_PAUSE), o, t_rec - (t_up + UP_PAUSE), ss=0.3)),
    ('g', lambda o: clip(A / 'ep05-R-clip.mp4', t_hill - t_rec, o, t_hill - t_rec, ss=0.3)),
    ('h', lambda o: still(A / 'ep05-E1-still.png', t_arr - t_hill, o, .5, .5, 1.0, 1.05, ",eq=brightness='0.02*sin(2*PI*t*3.1)+0.012*sin(2*PI*t*7.3)':eval=frame")),
    ('i', lambda o: clip(A / 'ep05-A-clip.mp4', t_pray - t_arr, o, t_pray - t_arr, ss=0.4)),
    ('j', lambda o: still(A / 'ep05-S08-still.png', TOTAL - t_pray, o, .45, .45, 1.08, 1.0)),
]
for name, fn in shots: fn(W / f'{name}.mp4')
(W / 'l.txt').write_text(''.join(f"file '{W/n}.mp4'\n" for n, _ in shots))
run('-f', 'concat', '-safe', '0', '-i', str(W / 'l.txt'), '-c', 'copy', str(W / 'pic.mp4'))

# ---- narration: original take + new lines, then the pipeline's own bed and mix ----
parts = [(TAKE, T0, TDREAM_END - T0, 0.0),
         (TK / 'ep05-uphill-line.mp3', 0.0, UP_END + 0.15, t_up),
         (TK / 'ep05-recognition-line.mp3', 0.0, REC_END + 0.12, t_rec),
         (TAKE, C0, C1 - C0, t_arr - (60.187 - C0))]
args, fc = [], []
for k, (src, ss, du, at) in enumerate(parts):
    args += ['-ss', f'{ss:.3f}', '-t', f'{du:.3f}', '-i', str(src)]
    fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=mono,afade=t=in:d=0.02,afade=t=out:st={du-0.04:.3f}:d=0.04,adelay={int(at*1000)}|{int(at*1000)}[p{k}]")
fc.append(''.join(f'[p{k}]' for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad=whole_dur={TOTAL},atrim=duration={TOTAL}[vo]")
run(*args, '-filter_complex', ';'.join(fc), '-map', '[vo]', '-ar', '48000', str(W / 'vo.wav'))
audio_mix.make_bed(W / 'bed.wav', TOTAL, seed=5)
audio_mix.mix(W / 'vo.wav', W / 'bed.wav', W / 'mix.wav', TOTAL)

# ---- captions ----
def secs(t): h, m, s = t.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
cues = []
for b in re.split(r'\n\s*\n', SRT.read_text(encoding='utf-8').strip()):
    l = b.splitlines(); s, e = [secs(x.strip()) for x in l[1].split('-->')]
    txt = ' '.join(l[2:])
    if T0 - 0.05 <= s < TDREAM_END: cues.append((s - T0, e - T0, txt))
    elif 60.1 <= s < 64.3: off = t_arr - 60.187; cues.append((s + off, e + off, txt))
cues += [(t_up, t_up + UP_PAUSE, 'కలలో విన్న దారిలో'),
         (t_up + UP_PAUSE + 0.1, t_up + UP_END, 'ఆమె ఊరివాళ్లను గుట్ట మీదకు తీసుకెళ్లింది'),
         (t_rec, t_rec + 2.25, 'ఆమెకు కలలో కనిపించిన చోటే…'),
         (t_hill + 0.15, t_rec + REC_END, 'వాళ్లు వెతుకుతున్న ఆ గుహ')]
cues.sort()
items = [{'kind': 'caption', 'text': t, 'names': []} for _, _, t in cues] + [{'kind': 'mark', 'lines': ['రివ్యూ కాపీ']}]
(W / 'caps').mkdir(exist_ok=True)
pngs = assemble.render_overlays(items, W / 'caps', 1.0)
nxt = [c[0] for c in cues[1:]] + [1e9]
ovs = [(p, (max(0, s - .05), min(e + .2, n - .03))) for p, (s, e, _), n in zip(pngs, cues, nxt)] + [(pngs[-1], (0, TOTAL))]
inputs = ['-i', str(W / 'pic.mp4'), '-i', str(W / 'mix.wav')] + sum((['-i', str(p)] for p, _ in ovs), [])
chain, last = '', '0:v'
for j, (_, (a, b)) in enumerate(ovs):
    chain += f"[{last}][{j+2}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{j}];"; last = f'v{j}'
OUT = W / 'ep05-discovery-sequence-v3.mp4'
run(*inputs, '-filter_complex', chain.rstrip(';'), '-map', f'[{last}]', '-map', '1:a', '-c:v', 'libx264', '-crf', '20', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', str(OUT))
# SRT for the sequence
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f'{h:02d}:{m:02d}:{s:06.3f}'.replace('.', ',')
(W / 'ep05-discovery-sequence-v3.te.srt').write_text(''.join(f'{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n' for i, (s, e, t) in enumerate(cues, 1)), encoding='utf-8')
print(TOTAL, len(cues), {k: round(v, 2) for k, v in dict(t_d=t_d, t_up=t_up, t_rec=t_rec, t_hill=t_hill, t_arr=t_arr, t_pray=t_pray).items()})
