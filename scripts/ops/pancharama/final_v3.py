"""Pancharama final cut v3 (Karthika test reel 2). Run from /tmp:
    python3 /home/claude/temple-stories/scripts/ops/pancharama/final_v3.py
v3 (review 2, 1 Dec): L09 dropped. Action timeline v1: lamps light, linga bands light, map reveal, fragment
ring, throne push, dome and beam pulses, the paid strike clip (0.8x, hit on "పగలగొట్టాడు"), the same five
fragments separate, pulse, slide inward and fly to the map, temple names, map-to-linga finale."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories'); sys.path.insert(0, '/home/claude/temple-stories/scripts/ops/pancharama')
from gudi import film, captions, audio_mix
from PIL import Image, ImageFilter
import pmap, anim

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep-pancharama'
T, ST, CL = E / 'takes', E / 'stills', E / 'clips'
W = Path('/home/claude/work/pancharama-final3'); W.mkdir(parents=True, exist_ok=True)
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
ORDER = [1, 4, 2, 6, 7, 8, 10, 11, 12, 13, 14]
GAP = {1: 0.35, 4: 0.35, 2: 0.5, 6: 0.55, 9: 0.4, 10: 0.4, 11: 0.45, 12: 0.5, 13: 0.3}
FR = json.loads((E / 'shot-frames-v3.json').read_text())
LAB = {'today': 'నేటి కార్తీకం · భావచిత్రం', 'symbol': 'ప్రతీకాత్మక చిత్రం', 'legend': 'భావచిత్రం', 'none': None}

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
        line_of = lambda t: max((i for i in starts if starts[i] <= t + 0.05), key=lambda i: starts[i])
        if merged and line_of(p['start']) == line_of(merged[-1]['start']) and shot_of(p['start']) == shot_of(merged[-1]['start']) and len(merged[-1]['text']) + len(p['text']) < 37 and \
                (p['end'] - p['start'] < 0.7 or merged[-1]['end'] - merged[-1]['start'] < 0.7):
            merged[-1] = {'start': merged[-1]['start'], 'end': p['end'], 'text': merged[-1]['text'] + ' ' + p['text']}
        else:
            merged.append(dict(p))
    # keep phrases whole across caption breaks: "దండం | పెట్టినప్పుడు" -> "| దండం పెట్టినప్పుడు", "మళ్లీ | కలవబోయాయట" -> "| మళ్లీ కలవబోయాయట"
    for word in ('దండం', 'మళ్లీ'):
        for k in range(len(merged) - 1):
            a, b = merged[k], merged[k + 1]
            if a['text'].endswith(' ' + word) and b['start'] - a['end'] < 0.3:
                pos = text.index(word + ' ' + b['text'].split(' ')[0])
                a['text'] = a['text'][:-len(word) - 1]; a['end'] = en[pos - 2]
                b['text'] = word + ' ' + b['text']; b['start'] = st[pos]
    full = [dict(p) for p in merged]
    # opener: "పంచారామాలు" + the question stay on screen through all of L01 (sound-off viewers get the hook); no captions under it
    title_end = round(st[lo_of[1] + TXT[1].index('ఈ ఐదు')] - 0.15, 3)   # title block on the first shot only; the question then runs as a caption over the lamps
    # map: the five names are drawn on the map as they are spoken; no caption over it
    map_lo = st[lo_of[2] + TXT[2].index('అమరావతి')] - 0.15
    map_hi = st[lo_of[6] + TXT[6].index('మరి')] - 0.15
    names_lo = st[lo_of[12] + TXT[12].index('అవే')] - 0.15; names_hi = st[lo_of[13]] - 0.15
    phrases = [p for p in merged if p['start'] >= title_end - 0.05 and not (map_lo - 0.05 <= p['start'] < map_hi)
               and not (names_lo - 0.05 <= p['start'] < names_hi)]
    seen = set()
    for p in phrases:
        line = max((i for i in starts if starts[i] <= p['start'] + 0.2), key=lambda i: starts[i]); kw = KW[line]
        hit = any(w.startswith(kw.rstrip('.')) for w in p['text'].split(' '))
        p['names'] = [kw.rstrip('.')] if hit and line not in seen else []
        if hit: seen.add(line)

    segs = []
    for k, s in enumerate(shots):
        lo = st[lo_of[s['line']] + TXT[s['line']].index(s['phrase'])]
        segs.append({'id': s['id'], 'start': 0.0 if k == 0 else round(lo - 0.15, 3), 'f': s})
    for k, g in enumerate(segs): g['end'] = segs[k + 1]['start'] if k + 1 < len(segs) else total
    wt = lambda line, word: st[lo_of[line] + TXT[line].index(word)]
    seg_of = {g['id']: g for g in segs}
    for g in segs:
        f = g['f']; rel = lambda x, g=g: round(x - g['start'], 3); dur = g['end'] - g['start'] + 0.3; out = W / f"{g['id']}.mp4"
        kind = f.get('anim')
        if kind == 'lamps': anim.lamps(dur, [rel(wt(1, 'ఈ ఐదు')) + 0.22 * k for k in range(5)], out)
        elif kind == 'bands': anim.bands(dur, rel(wt(4, 'శివలింగాలూ')), rel(wt(4, 'ఒకే')), out)
        elif kind == 'question': anim.question(dur, [rel(wt(6, 'ఐదు')) + 0.15 * k for k in range(5)], out)
        elif kind == 'throne': anim.throne(dur, rel(wt(7, 'శివలింగం')), out)
        elif kind == 'dome': anim.pulse('P10', [944, 0, 864], dur, rel(wt(8, 'బలంతో')), out)
        elif kind == 'beam': anim.pulse('P12', None, dur, rel(wt(10, 'సలహాతో')), out, gain=0.45)
        elif kind == 'frags':
            nb = seg_of[f['pair']]; outb = W / f"{nb['id']}.mp4"
            anim.fragments_to_map(0.0, rel(wt(11, 'ఓంకారం')), rel(wt(11, 'మళ్లీ')), rel(ends[11]), rel(wt(12, 'వాటిని') - 0.15),
                                  [rel(wt(12, 'ఐదు')) + 0.13 * k for k in range(5)], dur, out,
                                  round(wt(12, 'అవే') - nb['start'], 3), nb['end'] - nb['start'] + 0.3, outb)
        elif kind == 'finale': anim.finale(dur, [rel(wt(14, 'ఐదు')) + 0.2 * k for k in range(5)], rel(wt(14, 'ఒకే')), out)
        if kind and kind != 'mapnames':
            g['f'] = dict(f, clip=out.name, clipdir=str(W))
    for g in segs:
        if g['f'].get('anim') == 'mapnames': g['f'] = dict(g['f'], clip=f"{g['id']}.mp4", clipdir=str(W))
    for g in segs:
        f = g.pop('f')
        if f.get('strike'):
            hit = wt(10, 'పగలగొట్టాడు'); sp = 0.8; ss = round(3.46 - (hit - g['start']) * sp, 3)
            g.update(kind='clip', src=str(E / 'clips/strike/strike-clip.mp4'), ss=ss, speed=sp)
        elif f.get('map'):
            names = ['అమరావతి', 'భీమవరం', 'పాలకొల్లు', 'ద్రాక్షారామం', 'సామర్లకోట']
            times = [round(st[lo_of[2] + TXT[2].index(n)] - g['start'] - 0.05, 3) for n in names]
            out = W / 'map.mp4'; pmap.build(times, g['end'] - g['start'] + 0.5, out)
            g.update(kind='clip', src=str(out), ss=0.0, speed=1.0)
        elif f.get('clip'):
            g.update(kind='clip', src=str(Path(f.get('clipdir', CL)) / f['clip']), ss=0.0, speed=f.get('speed', 1.0))
        else:
            png = W / f"{g['id']}.png"; still(f, png)
            g.update(kind='still', src=str(png), push=f.get('push', 0.04))
        g['layer'] = f['layer']
    marks = []
    for g in segs:
        L = LAB[g.pop('layer')]
        if L is None: continue
        if marks and marks[-1]['lines'][0] == L and abs(marks[-1]['end'] - g['start']) < 1e-6: marks[-1]['end'] = g['end']
        else: marks.append({'kind': 'mark', 'lines': [L], 'start': g['start'], 'end': g['end']})
    overlays = [{'kind': 'kicker', 'lines': ['కార్తీక మాసం ప్రత్యేకం'], 'top': 468, 'start': 0.0, 'end': title_end},
                {'kind': 'date', 'lines': ['పంచారామాలు', 'ఈ ఐదు గుళ్లకీ సంబంధమేంటి?'], 'top': 572, 'start': 0.0, 'end': title_end}] + marks
    spec = {'slug': 'pancharama-v3-pre', 'tag': 'gudi:pancharama:v3', 'fps': 30, 'scale': 1.0, 'out_dir': str(W), 'total_s': total,
            'narration': str(nar), 'narration_start': 0.0, 'segments': [{k: v for k, v in g.items() if k != 'id'} for g in segs],
            'phrases': phrases, 'names': [], 'overlays': overlays}
    timing = {'total': total, 'lines': {i: [round(starts[i], 2), round(ends[i], 2)] for i in starts},
              'shots': [[g['id'], round(g['start'], 2), round(g['end'], 2), g['kind']] for g in segs],
              'phrases': [[round(p['start'], 2), round(p['end'], 2), p['text'], (p['names'] or [''])[0]] for p in phrases]}
    (E / 'timing-final-v3.json').write_text(json.dumps(timing, ensure_ascii=False, indent=1))
    print(json.dumps(timing['shots'], ensure_ascii=False))
    (E / 'captions-v3.json').write_text(json.dumps({'burned': timing['phrases'], 'srt': [[round(p['start'], 2), round(p['end'], 2), p['text']] for p in full]}, ensure_ascii=False, indent=1))
    captions.write_srt(full + [{'start': total + 0.4, 'end': total + 3.2, 'text': 'ఓం నమః శివాయ'}], W / 'pancharama-yatra.te.srt')
    mp4, report, problems = film.make_film(spec)
    print('problems', problems, mp4)
