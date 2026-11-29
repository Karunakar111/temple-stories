"""Medaram final cut v2 (independent-review fixes: pause-anchored captions and cuts, S04 re-crop, S18 crop, one gold keyword per line) (pilot of the daily pipeline). Free: no paid calls. Run from /tmp:
    python3 /home/claude/temple-stories/scripts/ops/medaram/final_v1.py
Inputs: takes/L01-L15.mp3, stills/*.png, clips/*.mp4, shots-v3.json (phrases + keywords),
shot-frames-v4.json (which still and crop each shot uses). Output: the film without the chant tail;
blessing_tail.py and follow_card.py then finish it (see docs/VIDEO-PLAYBOOK.md)."""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories'); sys.path.insert(0, '/home/claude/temple-stories/scripts/ops/medaram')
from gudi import film, captions, audio_mix
from contact_sheet import cut

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep-medaram'
T, ST, CL = E / 'takes', E / 'stills', E / 'clips'
W = Path('/home/claude/work/medaram-final2' + ('' if os.environ.get('OPEN', 'A') == 'A' else '-' + os.environ['OPEN'])); W.mkdir(parents=True, exist_ok=True)
def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

shots = json.loads((E / 'shots-v3.json').read_text())['shots']
frames = {s[0]: s for s in json.loads((E / 'shot-frames-v4.json').read_text())['shots']}
TXT = {}
for s in shots: TXT.setdefault(s['line'], []).append(s['phrase'])
TXT = {i: ' '.join(v) for i, v in TXT.items()}
KW = {s['line']: s['keyword'] for s in shots}; KW[1] = '‘బంగారం'
N = 14                      # L15 (chant) goes on the blessing frame
GAP = {i: 0.35 for i in range(1, N)}; GAP.update({2: 0.5, 3: 0.45, 6: 0.6, 7: 0.5, 8: 0.5, 11: 0.55})
PAD = {8: (5.10, 1.0)}      # L08: hold 1.0 s after "ఆ నీరు ఎర్రబడింది." so the red finishes spreading
import os
OPEN = os.environ.get('OPEN', 'A')   # opening variant: A as built, B mid-action start, C punch-in on the jaggery widening out
CLIPS = {'S01': {'A': ('G01-clip.mp4', 1.35), 'B': ('G01-clip-B.mp4', 1.14), 'C': ('G01-clip-C.mp4', 1.2)}[OPEN], 'S12': ('G12-clip.mp4', 1.35), 'S18': ('G18-clip-crop.mp4', 1.2)}  # file, speed

def speech_end(p):
    s, t = audio_mix.silences(str(p), '-40dB', 0.12)
    return s[-1][0] if s and s[-1][1] > t - 0.05 else t

def take(i):
    src = T / f'L{i:02d}.mp3'
    if i not in PAD: return src
    at, add = PAD[i]; out = W / f'L{i:02d}x.wav'
    run('-i', str(src), '-filter_complex',
        f'[0:a]aresample=44100,aformat=channel_layouts=mono,asplit=2[x][y];[x]atrim=0:{at},asetpts=PTS-STARTPTS[a];'
        f'[y]atrim={at},asetpts=PTS-STARTPTS[b];anullsrc=r=44100:cl=mono,atrim=0:{add}[s];[a][s][b]concat=n=3:v=0:a=1[o]',
        '-map', '[o]', str(out))
    return out

if __name__ == '__main__':
    files = {i: take(i) for i in range(1, N + 1)}
    t, starts, ends = 0.15, {}, {}
    for i in range(1, N + 1):
        starts[i] = t; ends[i] = t + speech_end(files[i]); t = ends[i] + GAP.get(i, 0.35)
    total = round(ends[N] + 1.0, 3)
    ins, fc = [], []
    for k, i in enumerate(range(1, N + 1)):
        ins += ['-i', str(files[i])]
        fc.append(f'[{k}:a]atrim=0:{ends[i] - starts[i] + 0.05:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono,'
                  f'loudnorm=I=-20:TP=-3:LRA=7,adelay={round(starts[i] * 1000)}:all=1[a{k}]')
    fc.append(''.join(f'[a{k}]' for k in range(N)) + f'amix=inputs={N}:normalize=0,apad=whole_dur={total}[o]')
    nar = W / 'narration.wav'
    run(*ins, '-filter_complex', ';'.join(fc), '-map', '[o]', '-t', str(total), '-c:a', 'pcm_s16le', str(nar))

    # character timing per line from the narrator's actual breaths (captions.breath_alignment);
    # caption breaks fall where the voice breaks and at every cut
    chars, st, en, text, lo_of, runs = [], [], [], '', {}, []
    for i in range(1, N + 1):
        al, rr = captions.breath_alignment(TXT[i], files[i])
        if text: text += ' '; chars.append(' '); st.append(en[-1]); en.append(starts[i])
        lo_of[i] = len(text); text += TXT[i]
        runs += [(lo_of[i] + x, lo_of[i] + y) for x, y in rr]
        for c, a0, a1 in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
            chars.append(c); st.append(round(a0 + starts[i], 3)); en.append(round(a1 + starts[i], 3))
    al = {'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}
    film_shots = [s for s in shots if s['line'] <= N]
    cuts = sorted({lo_of[s['line']] + TXT[s['line']].index(s['phrase']) for s in film_shots})
    ranges = []
    for x, y in runs:   # split each breath run at any cut inside it
        pts = [x] + [c for c in cuts if x < c < y] + [y]
        ranges += [(pts[k], pts[k + 1]) for k in range(len(pts) - 1)]
    phrases = captions.from_alignment(text, al, ranges)
    cut_t = sorted(st[c] - 0.15 for c in cuts)
    shot_of = lambda t: sum(1 for c in cut_t if c <= t + 0.01)
    merged = []
    for p in phrases:   # fold breath fragments under 0.7 s into the neighbour inside the same shot
        if merged and shot_of(p['start']) == shot_of(merged[-1]['start']) and len(merged[-1]['text']) + len(p['text']) < 37 and \
                (p['end'] - p['start'] < 0.7 or merged[-1]['end'] - merged[-1]['start'] < 0.7):
            merged[-1] = {'start': merged[-1]['start'], 'end': p['end'], 'text': merged[-1]['text'] + ' ' + p['text']}
        else:
            merged.append(dict(p))
    phrases = merged
    seen = set()
    for p in phrases:   # one gold keyword per line: only the first caption of the line that contains it
        line = max(i for i in starts if starts[i] <= p['start'] + 0.2); kw = KW[line]
        hit = any(w.startswith(kw) for w in p['text'].split(' '))
        p['names'] = [kw] if hit and line not in seen else []
        if hit: seen.add(line)
    anchors = [(s, st[lo_of[s['line']] + TXT[s['line']].index(s['phrase'])]) for s in film_shots]

    # picture: one segment per shot, starting on its phrase
    segs = []
    for k, (s, lo) in enumerate(anchors):
        a = 0.0 if k == 0 else round(lo - 0.15, 3)
        segs.append({'id': s['id'], 'start': a})
    for k, g in enumerate(segs): g['end'] = segs[k + 1]['start'] if k + 1 < len(segs) else total
    for g in segs:
        sid = g['id']; _, src, (cx, cy, z), move = frames[sid]
        if sid in CLIPS:
            f, sp = CLIPS[sid]; g.update(kind='clip', src=str(CL / f), ss=0.0, speed=sp)
        else:
            png = W / f'{sid}.png'
            if sid == 'S03':   # close on the settled jaggery pan: last frame of the S01 clip
                from PIL import Image
                lf = W / 'G01-clip-last.png'
                run('-sseof', '-0.1', '-i', str(CL / 'G01-clip.mp4'), '-frames:v', '1', str(lf))
                im = Image.open(lf).convert('RGB'); w, h = im.size; cw, ch = int(w / 1.5), int(h / 1.5)
                x0 = min(max(int(w * cx - cw / 2), 0), w - cw); y0 = min(max(int(h * cy - ch / 2), 0), h - ch)
                img = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((1620, 2880))
            else:
                img = cut(src, cx, cy, z, 1620, 2880)
            img.save(png); g.update(kind='still', src=str(png), push=0.05 if 'push' in move or 'hold' not in move else 0.02)
    # one corner label per stretch of the same layer
    lab = {'legend': 'కోయల గాథ · భావచిత్రం', 'today': 'నేటి జాతర · భావచిత్రం'}
    layer = {s['id']: s['layer'] for s in shots}; marks = []
    for g in segs:
        L = lab[layer[g['id']]]
        if marks and marks[-1]['lines'][0] == L and abs(marks[-1]['end'] - g['start']) < 1e-6: marks[-1]['end'] = g['end']
        else: marks.append({'kind': 'mark', 'lines': [L], 'start': g['start'], 'end': g['end']})
    spec = {'slug': 'medaram-v2-pre' + ('' if OPEN == 'A' else '-' + OPEN), 'tag': 'gudi:medaram:v2', 'fps': 30, 'scale': 1.0, 'out_dir': str(W), 'total_s': total,
            'narration': str(nar), 'narration_start': 0.0, 'segments': [{k: v for k, v in g.items() if k != 'id'} for g in segs],
            'phrases': phrases, 'names': [], 'overlays': marks}
    timing = {'total': total, 'lines': {i: [round(starts[i], 2), round(ends[i], 2)] for i in starts},
              'shots': [[g['id'], round(g['start'], 2), round(g['end'], 2), g['kind']] for g in segs],
              'phrases': [[round(p['start'], 2), round(p['end'], 2), p['text'], (p['names'] or [''])[0]] for p in phrases]}
    (E / ('timing-final-v2.json' if OPEN == 'A' else f'timing-final-v2-{OPEN}.json')).write_text(json.dumps(timing, ensure_ascii=False, indent=1))
    print(json.dumps(timing['shots'], ensure_ascii=False))
    mp4, report, problems = film.make_film(spec)
    print('problems', problems, mp4)
