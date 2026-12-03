"""Sakshi Ganapathi final cut v1 (Karthika test reel 1). Free: no paid calls. Run from /tmp:
    python3 /home/claude/temple-stories/scripts/ops/sakshi/final_v1.py
Inputs: takes/L01-L08.mp3, stills, clips/S09-clip.mp4, shot-frames-v3.json. Output: film without the chant
frame; blessing_tail.py adds the chant (L08) on the R1 close-up."""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import film, captions, audio_mix
from PIL import Image

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep-sakshi-ganapathi'
T, ST, CL = E / 'takes', E / 'stills', E / 'clips'
W = Path('/home/claude/work/sakshi-final1'); W.mkdir(parents=True, exist_ok=True)
def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

TXT = {1: 'శ్రీశైలం సాక్షి గణపతి చేతుల్లో పుస్తకం, కలం ఎందుకు ఉంటాయి?',
       2: 'శ్రీశైలం వెళ్లే భక్తులు, దగ్గర్లోని ఈ చిన్న గుడిలో ఆగుతారు.',
       3: 'గణపతి ముందు చేతులు జోడించి, తమ పేరు, గోత్రం చెప్పుకుంటారు.',
       4: 'ఆ పేర్లన్నీ ఆయన ఆ పుస్తకంలో రాసుకుంటాడని నమ్మకం.',
       5: 'మన శ్రీశైల యాత్రకు కైలాసంలో పరమేశ్వరుడి దగ్గర సాక్ష్యం చెబుతాడని నమ్మకం. అందుకే ఆయన సాక్షి గణపతి.',
       6: 'ఈసారి శ్రీశైలంలో ఈ చిన్న గుడి దగ్గర ఆగినప్పుడు గుర్తు చేసుకోండి.',
       7: 'మన యాత్రకు సాక్షిగా నిలిచే గణపతి ఆయన.'}
KW = {1: 'పుస్తకం', 2: 'చిన్న', 3: 'గోత్రం', 4: 'పుస్తకంలో', 5: 'సాక్ష్యం', 6: 'గుర్తు', 7: 'సాక్షిగా'}
N = 7
GAP = {1: 0.45, 2: 0.4, 3: 0.4, 4: 0.45, 5: 0.5, 6: 0.4}
FR = json.loads((E / 'shot-frames-v3.json').read_text())
LAB = {'today': 'నేటి శ్రీశైలం · భావచిత్రం', 'symbol': 'ప్రతీకాత్మక చిత్రం'}

def speech_end(p):
    s, t = audio_mix.silences(str(p), '-40dB', 0.12)
    return s[-1][0] if s and s[-1][1] > t - 0.05 else t

def still(name, crop, out):
    im = Image.open(ST / f'{name}.png').convert('RGB')
    if crop:
        x, y, w = crop; h = int(w * 16 / 9); im = im.crop((x, y, x + w, y + h))
    im.resize((1620, 2880), Image.LANCZOS).save(out)

if __name__ == '__main__':
    files = {i: T / f'L{i:02d}.mp3' for i in range(1, N + 1)}
    t, starts, ends = 0.1, {}, {}
    for i in range(1, N + 1):
        starts[i] = t; ends[i] = t + speech_end(files[i]); t = ends[i] + GAP.get(i, 0.4)
    total = round(ends[N] + 0.9, 3)
    ins, fc = [], []
    for k, i in enumerate(range(1, N + 1)):
        ins += ['-i', str(files[i])]
        fc.append(f'[{k}:a]atrim=0:{ends[i] - starts[i] + 0.05:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono,'
                  f'loudnorm=I=-20:TP=-3:LRA=7,adelay={round(starts[i] * 1000)}:all=1[a{k}]')
    fc.append(''.join(f'[a{k}]' for k in range(N)) + f'amix=inputs={N}:normalize=0,apad=whole_dur={total}[o]')
    nar = W / 'narration.wav'
    run(*ins, '-filter_complex', ';'.join(fc), '-map', '[o]', '-t', str(total), '-c:a', 'pcm_s16le', str(nar))

    chars, st, en, text, lo_of, runs = [], [], [], '', {}, []
    for i in range(1, N + 1):
        al, rr = captions.breath_alignment(TXT[i], files[i])
        if text: text += ' '; chars.append(' '); st.append(en[-1]); en.append(starts[i])
        lo_of[i] = len(text); text += TXT[i]
        runs += [(lo_of[i] + x, lo_of[i] + y) for x, y in rr]
        for c, a0, a1 in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
            chars.append(c); st.append(round(a0 + starts[i], 3)); en.append(round(a1 + starts[i], 3))
    al = {'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}
    shots = [f for f in FR if f['line'] <= N]
    cuts = sorted({lo_of[s['line']] + TXT[s['line']].index(s['phrase']) for s in shots})
    ranges = []
    for x, y in runs:
        pts = [x] + [c for c in cuts if x < c < y] + [y]
        ranges += [(pts[k], pts[k + 1]) for k in range(len(pts) - 1)]
    phrases = captions.from_alignment(text, al, ranges)
    cut_t = sorted(st[c] - 0.15 for c in cuts)
    shot_of = lambda t: sum(1 for c in cut_t if c <= t + 0.01)
    merged = []
    for p in phrases:
        if merged and shot_of(p['start']) == shot_of(merged[-1]['start']) and len(merged[-1]['text']) + len(p['text']) < 37 and \
                (p['end'] - p['start'] < 0.7 or merged[-1]['end'] - merged[-1]['start'] < 0.7):
            merged[-1] = {'start': merged[-1]['start'], 'end': p['end'], 'text': merged[-1]['text'] + ' ' + p['text']}
        else:
            merged.append(dict(p))
    # hook: the big title carries "శ్రీశైలం సాక్షి గణపతి"; its caption is dropped, the question follows
    title_end = st[lo_of[1] + TXT[1].index('చేతుల్లో')] - 0.1
    phrases = [p for p in merged if p['start'] >= title_end - 0.05]
    seen = set()
    for p in phrases:
        line = max(i for i in starts if starts[i] <= p['start'] + 0.2); kw = KW[line]
        hit = any(w.startswith(kw) for w in p['text'].split(' '))
        p['names'] = [kw] if hit and line not in seen else []
        if hit: seen.add(line)

    segs = []
    for k, s in enumerate(shots):
        lo = st[lo_of[s['line']] + TXT[s['line']].index(s['phrase'])]
        segs.append({'id': s['id'], 'start': 0.0 if k == 0 else round(lo - 0.15, 3), 'f': s})
    for k, g in enumerate(segs): g['end'] = segs[k + 1]['start'] if k + 1 < len(segs) else total
    for g in segs:
        f = g.pop('f')
        if f.get('clip'):
            g.update(kind='clip', src=str(CL / f['clip']), ss=0.0, speed=f.get('speed', 1.0))
        else:
            png = W / f"{g['id']}.png"; still(f['still'], f['crop'], png)
            g.update(kind='still', src=str(png), push=f.get('push', 0.04))
        g['layer'] = f['layer']
    marks = []
    for g in segs:
        L = LAB[g.pop('layer')]
        if marks and marks[-1]['lines'][0] == L and abs(marks[-1]['end'] - g['start']) < 1e-6: marks[-1]['end'] = g['end']
        else: marks.append({'kind': 'mark', 'lines': [L], 'start': g['start'], 'end': g['end']})
    overlays = [{'kind': 'title', 'lines': ['శ్రీశైలం', 'సాక్షి గణపతి'], 'start': 0.0, 'end': round(title_end, 3)}] + marks
    spec = {'slug': 'sakshi-ganapathi-v1-pre', 'tag': 'gudi:sakshi:v1', 'fps': 30, 'scale': 1.0, 'out_dir': str(W), 'total_s': total,
            'narration': str(nar), 'narration_start': 0.0, 'segments': [{k: v for k, v in g.items() if k != 'id'} for g in segs],
            'phrases': phrases, 'names': [], 'overlays': overlays}
    timing = {'total': total, 'lines': {i: [round(starts[i], 2), round(ends[i], 2)] for i in starts},
              'shots': [[g['id'], round(g['start'], 2), round(g['end'], 2), g['kind']] for g in segs],
              'phrases': [[round(p['start'], 2), round(p['end'], 2), p['text'], (p['names'] or [''])[0]] for p in phrases]}
    (E / 'timing-final-v1.json').write_text(json.dumps(timing, ensure_ascii=False, indent=1))
    print(json.dumps(timing['shots'], ensure_ascii=False))
    mp4, report, problems = film.make_film(spec)
    print('problems', problems, mp4)
