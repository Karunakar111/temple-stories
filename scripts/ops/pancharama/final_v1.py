"""Pancharama final cut v1 (Karthika test reel 2). Free: no paid calls. Run from /tmp:
    python3 /home/claude/temple-stories/scripts/ops/pancharama/final_v1.py
Option A (approved 1 Dec): L03 and L05 dropped. Opens on the P01 lamp clip (motion in the first second).
blessing_tail.py adds the chant (L15) after."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import film, captions, audio_mix
from PIL import Image, ImageFilter

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep-pancharama'
T, ST, CL = E / 'takes', E / 'stills', E / 'clips'
W = Path('/home/claude/work/pancharama-final1'); W.mkdir(parents=True, exist_ok=True)
def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

TXT = {1: 'కార్తీకంలో చాలామంది పంచారామాల యాత్ర చేస్తారు. ఈ ఐదు గుళ్లకీ ఉన్న సంబంధమేంటి?',
       2: 'అమరావతి, భీమవరం, పాలకొల్లు, ద్రాక్షారామం, సామర్లకోట.',
       4: 'ఎందుకంటే, ఈ ఐదు గుళ్లలోని శివలింగాలూ ఒకే లింగం నుంచి వచ్చాయని నమ్మకం.',
       6: 'మరి ఒకే లింగం ఐదు ముక్కలు ఎలా అయ్యింది?',
       7: 'తారకాసురుడనే రాక్షసుడి మెడలో ఒక శివలింగం ఉండేదట.',
       8: 'దాని బలంతో అతన్ని ఎవరూ గెలవలేకపోయారు.',
       9: 'కుమారస్వామి అతన్ని ఎన్నిసార్లు ముక్కలు చేసినా, ఆ ముక్కలు మళ్లీ కలిసిపోయేవి.',
       10: 'విష్ణువు సలహాతో, కుమారస్వామి అగ్ని అస్త్రంతో ఆ లింగాన్నే పగలగొట్టాడు.',
       11: 'లింగం ఐదు ముక్కలైంది. ఆ ముక్కలు ఓంకారం చేస్తూ మళ్లీ కలవబోయాయట.',
       12: 'వాటిని ఐదు చోట్ల ప్రతిష్ఠించారని కథ. అవే నేటి పంచారామాలు.',
       13: 'ఈసారి పంచారామాల్లో ఒక్కో గుడిలో దండం పెట్టినప్పుడు గుర్తు చేసుకోండి:',
       14: 'మీరు దర్శించుకుంటున్నది ఐదు గుళ్లలోని ఒకే లింగం.'}
KW = {1: 'పంచారామాల', 2: 'ద్రాక్షారామం', 4: 'ఒకే', 6: 'ముక్కలు', 7: 'శివలింగం', 8: 'బలంతో', 9: 'మళ్లీ',
      10: 'అగ్ని', 11: 'ఓంకారం', 12: 'పంచారామాలు.', 13: 'గుర్తు', 14: 'ఒకే'}
ORDER = [1, 2, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14]
GAP = {1: 0.4, 2: 0.45, 4: 0.5, 6: 0.55, 9: 0.4, 10: 0.4, 11: 0.45, 12: 0.5, 13: 0.3}
FR = json.loads((E / 'shot-frames-v1.json').read_text())
LAB = {'today': 'నేటి కార్తీకం · భావచిత్రం', 'symbol': 'ప్రతీకాత్మక చిత్రం', 'legend': 'భావచిత్రం'}

def speech_end(p):
    s, t = audio_mix.silences(str(p), '-40dB', 0.12)
    return s[-1][0] if s and s[-1][1] > t - 0.05 else t

def still(f, out):
    im = Image.open(ST / f"{f['still']}.png").convert('RGB')
    if 'fit' in f:
        box = f['fit']; src = im.crop(tuple(box)) if box else im
        bg = im.resize((1620, 2880), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
        bg = Image.eval(bg, lambda v: int(v * 0.45))
        w = 1620; h = int(src.height * w / src.width)
        bg.paste(src.resize((w, h), Image.LANCZOS), (0, (2880 - h) // 2)); im = bg
    elif f.get('crop'):
        x, y, w = f['crop']; h = int(w * 16 / 9); im = im.crop((x, y, x + w, y + h))
    im.resize((1620, 2880), Image.LANCZOS).save(out)

if __name__ == '__main__':
    files = {i: T / f'L{i:02d}.mp3' for i in ORDER}
    t, starts, ends = 0.1, {}, {}
    for i in ORDER:
        starts[i] = t; ends[i] = t + speech_end(files[i]); t = ends[i] + GAP.get(i, 0.4)
    last = ORDER[-1]; total = round(ends[last] + 0.9, 3)
    ins, fc = [], []
    for k, i in enumerate(ORDER):
        ins += ['-i', str(files[i])]
        fc.append(f'[{k}:a]atrim=0:{ends[i] - starts[i] + 0.05:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono,'
                  f'loudnorm=I=-20:TP=-3:LRA=7,adelay={round(starts[i] * 1000)}:all=1[a{k}]')
    fc.append(''.join(f'[a{k}]' for k in range(len(ORDER))) + f'amix=inputs={len(ORDER)}:normalize=0,apad=whole_dur={total}[o]')
    nar = W / 'narration.wav'
    run(*ins, '-filter_complex', ';'.join(fc), '-map', '[o]', '-t', str(total), '-c:a', 'pcm_s16le', str(nar))

    chars, st, en, text, lo_of, runs = [], [], [], '', {}, []
    for i in ORDER:
        al, rr = captions.breath_alignment(TXT[i], files[i])
        if text: text += ' '; chars.append(' '); st.append(en[-1]); en.append(starts[i])
        lo_of[i] = len(text); text += TXT[i]
        runs += [(lo_of[i] + x, lo_of[i] + y) for x, y in rr]
        for c, a0, a1 in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
            chars.append(c); st.append(round(a0 + starts[i], 3)); en.append(round(a1 + starts[i], 3))
    al = {'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}
    shots = FR
    cuts = sorted({lo_of[s['line']] + TXT[s['line']].index(s['phrase']) for s in shots[1:]})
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
    # hook: the big title "పంచారామాలు" covers "కార్తీకంలో చాలామంది పంచారామాల"; captions start at "యాత్ర"
    title_end = st[lo_of[1] + TXT[1].index('యాత్ర')] - 0.1
    phrases = [p for p in merged if p['start'] >= title_end - 0.05]
    seen = set()
    for p in phrases:
        line = max(i for i in starts if starts[i] <= p['start'] + 0.2); kw = KW[line]
        hit = any(w.startswith(kw.rstrip('.')) for w in p['text'].split(' '))
        p['names'] = [kw.rstrip('.')] if hit and line not in seen else []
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
            png = W / f"{g['id']}.png"; still(f, png)
            g.update(kind='still', src=str(png), push=f.get('push', 0.04))
        g['layer'] = f['layer']
    marks = []
    for g in segs:
        L = LAB[g.pop('layer')]
        if marks and marks[-1]['lines'][0] == L and abs(marks[-1]['end'] - g['start']) < 1e-6: marks[-1]['end'] = g['end']
        else: marks.append({'kind': 'mark', 'lines': [L], 'start': g['start'], 'end': g['end']})
    overlays = [{'kind': 'title', 'lines': ['పంచారామాలు'], 'start': 0.0, 'end': round(title_end, 3)}] + marks
    spec = {'slug': 'pancharama-v1-pre', 'tag': 'gudi:pancharama:v1', 'fps': 30, 'scale': 1.0, 'out_dir': str(W), 'total_s': total,
            'narration': str(nar), 'narration_start': 0.0, 'segments': [{k: v for k, v in g.items() if k != 'id'} for g in segs],
            'phrases': phrases, 'names': [], 'overlays': overlays}
    timing = {'total': total, 'lines': {i: [round(starts[i], 2), round(ends[i], 2)] for i in starts},
              'shots': [[g['id'], round(g['start'], 2), round(g['end'], 2), g['kind']] for g in segs],
              'phrases': [[round(p['start'], 2), round(p['end'], 2), p['text'], (p['names'] or [''])[0]] for p in phrases]}
    (E / 'timing-final-v1.json').write_text(json.dumps(timing, ensure_ascii=False, indent=1))
    print(json.dumps(timing['shots'], ensure_ascii=False))
    mp4, report, problems = film.make_film(spec)
    print('problems', problems, mp4)
