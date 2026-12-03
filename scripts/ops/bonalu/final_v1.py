"""Bonalu final v1 (28 Nov): corrected opening lines 1-2 (new takes), v2 visuals and shrine transition, captions on actual speech. Run from /tmp:
  python3 /home/claude/temple-stories/scripts/ops/bonalu/final_v1.py
Natural takes L01-L18 laid end to end with short gaps (no padding pauses); each picture cut at its line.
Output: /home/claude/work/bonalu-final1/bonalu-final-v1-pre.mp4 (blessing tail added after)."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import film, captions

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep-bonalu'; A = E / 'assets'; T = E / 'takes'
W = Path('/home/claude/work/bonalu-final1'); W.mkdir(parents=True, exist_ok=True)
def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]))
TXT = {1: 'సికింద్రాబాద్ ఉజ్జయిని మహంకాళికి బోనం ఎందుకు సమర్పిస్తాం?',
       2: 'ఇంట్లో వండి, తలపై మోసుకొచ్చే ఆ భోజనాన్నే బోనం అంటారు.', 3: 'కొత్త మట్టికుండలో గానీ, ఇత్తడి పాత్రలో గానీ, పాలు, బెల్లంతో అన్నం వండుతారు.',
       4: 'పసుపు, కుంకుమ, వేపాకులతో పాత్రను అలంకరిస్తారు.', 5: 'ఇంటి నుంచి బయల్దేరిన బోనం, డప్పుల చప్పుళ్ల మధ్య అమ్మవారి గుడికి చేరుతుంది.',
       6: 'ఈ బోనాలను లష్కర్ బోనాలని కూడా అంటారు. లష్కర్ అంటే సైనిక శిబిరం.',
       7: 'ఆలయ సంప్రదాయం చెప్పే కథ ప్రకారం, ఒకప్పుడు సికింద్రాబాద్ నుంచి ఒక సైనిక దళం ఉజ్జయినికి బదిలీ అయింది.',
       8: 'ఆ దళంలో పల్లకీ మోసే సురిటి అప్పయ్య కూడా ఉన్నాడు.', 9: 'అదే సమయంలో ఇక్కడ మహమ్మారి వ్యాపించి, వేలమంది చనిపోయారట.',
       10: 'ఆ కబురు ఉజ్జయినికి చేరింది.', 11: 'అప్పయ్య, అతని సహచరులు ఉజ్జయిని మహంకాళి సన్నిధికి వెళ్లారు.',
       12: 'ప్రజలు గండం గట్టెక్కితే, తమ ఊరిలో అమ్మవారిని ప్రతిష్ఠిస్తామని మొక్కుకున్నారు.', 13: 'మహమ్మారి తగ్గిందని కథ చెబుతుంది.',
       14: 'తిరిగొచ్చాక, చెక్కతో చేసిన అమ్మవారి విగ్రహాన్ని సికింద్రాబాద్‌లో ప్రతిష్ఠించి, మొక్కు చెల్లించుకున్నారు.',
       15: 'అలా సికింద్రాబాద్ ఉజ్జయిని మహంకాళి ఆలయం మొదలైందని ఆలయ కథ.', 16: 'అందుకే ఈ బోనంలో మొక్కు ఉంది. కృతజ్ఞత ఉంది.',
       17: 'ఈసారి ఉజ్జయిని మహంకాళి బోనాల్లో, తలపై బోనంతో వెళ్తున్న అమ్మను చూసినప్పుడు గుర్తు చేసుకోండి.',
       18: 'ఆ కుండలో ఉన్నది ఇంట్లో వండిన అన్నం మాత్రమే కాదు. ఒక మొక్కు.'}
GAP = {i: 0.35 for i in range(1, 19)}; GAP.update({1: 0.6, 5: 0.7, 15: 0.7})   # a beat after the opening question   # longer breath into the history and back to today
SPEECH_END = {}  # trailing silence trimmed per take
def speech_end(p):
    from gudi import audio_mix
    sil, tot = audio_mix.silences(str(p), '-40dB', 0.12)
    return sil[-1][0] if sil and sil[-1][1] > tot - 0.05 else tot

# L01 caption timing from the new take's measured breath (silence 2.23-2.55 s); syllable peaks 9:8 and
# per-syllable durations fit this split (14 syllables in 2.23 s, 9 in 1.45 s).
L01_ANCHORS = [('సికింద్రాబాద్ ఉజ్జయిని మహంకాళికి', 0.0, 2.23), ('బోనం ఎందుకు సమర్పిస్తాం?', 2.55, 4.0)]
# L02 word timings from the ElevenLabs Scribe transcript of the new take (spelling kept as approved;
# Scribe wrote భోజనాన్ని, but the vowel's formants F1 419 / F2 2141 Hz match this take's ే (416 / 2062), not ి (332 / 2272)).
L02_WORDS = [(0.06, 0.42), (0.48, 0.80), (1.20, 1.56), (1.60, 2.16), (2.38, 2.46), (2.56, 3.18), (3.50, 3.82), (4.10, 4.46)]
def anchored(pieces):
    ch, st, en = [], [], []
    for k, (p, a, b) in enumerate(pieces):
        if k: ch.append(' '); st.append(en[-1]); en.append(a)
        for n, c in enumerate(p):
            ch.append(c); st.append(round(a + (b - a) * n / len(p), 4)); en.append(round(a + (b - a) * (n + 1) / len(p), 4))
    return {'characters': ch, 'character_start_times_seconds': st, 'character_end_times_seconds': en}
def l01_alignment():
    assert ' '.join(p for p, _, _ in L01_ANCHORS) == TXT[1]
    return anchored(L01_ANCHORS)
def l02_alignment():
    w = TXT[2].split(' '); assert len(w) == len(L02_WORDS)
    return anchored([(x, a, b) for x, (a, b) in zip(w, L02_WORDS)])

def timeline():
    t = 0.25; starts = {}
    for i in range(1, 19):
        p = T / f'L{i:02d}.mp3'; starts[i] = t; SPEECH_END[i] = speech_end(p)
        t += SPEECH_END[i] + GAP[i]
    return starts, round(t + 0.6, 3)

def stem(starts, total):
    ins, fc = [], []
    for k, i in enumerate(range(1, 19)):
        ins += ['-i', str(T / f'L{i:02d}.mp3')]
        fc.append(f"[{k}:a]atrim=0:{SPEECH_END[i] + 0.05:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono,"
                  f"loudnorm=I=-20:TP=-3:LRA=7,afade=t=out:st={SPEECH_END[i]:.3f}:d=0.05,adelay={round(starts[i] * 1000)}:all=1[a{k}]")
    fc.append(''.join(f'[a{k}]' for k in range(18)) + f'amix=inputs=18:normalize=0,apad=whole_dur={total:.3f}[o]')
    out = W / 'narration.wav'
    run(*ins, '-filter_complex', ';'.join(fc), '-map', '[o]', '-t', f'{total:.3f}', '-c:a', 'pcm_s16le', str(out))
    return out

def alignment(starts):
    chars, st, en = [], [], []
    for i in range(1, 19):
        al = l01_alignment() if i == 1 else l02_alignment() if i == 2 else captions.punct_alignment(TXT[i], T / f'L{i:02d}.mp3')
        if chars: chars.append(' '); st.append(st[-1]); en.append(en[-1])
        for c, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
            chars.append(c); st.append(round(a + starts[i], 4)); en.append(round(b + starts[i], 4))
    return ''.join(chars), {'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}

if __name__ == '__main__':
    starts, total = timeline()
    nar = stem(starts, total)
    text, al = alignment(starts)
    c = lambda i, off=0.0: round(starts[i] + off - 0.1, 3)
    S = lambda f, push=0.05, **k: dict(kind='still', src=str(A / f), push=push, **k)
    C = lambda f, **k: dict(kind='clip', src=str(A / f), **k)
    seq = [(0.0, C('bon-B1-clip.mp4')),                         # 6 s offering; question plays on its held end
           (c(2), S('bon-B2.png', 0.06)), (c(4), C('bon-B3-clip.mp4')), (c(5), C('bon-B4-clip-v2.mp4')),
           (c(6), S('bon-B5c.png')), (c(7), S('bon-S1c.png')), (c(8), S('bon-S2.png')), (c(9), S('bon-S3.png')),
           (c(10), S('bon-S4c.png')), (c(11), S('bon-S5.png')), (c(12), C('bon-S6-clip.mp4')), (c(13), S('bon-S7.png')),
           (c(14), S('bon-S7b.png')), (c(14, 1.17), C('bon-S8-cut.mp4')), (c(14, 2.82), C('bon-S8e-clip.mp4', lead=2.48)),
           (c(15, 1.2), S('bon-S9.png')), (c(16), C('bon-B10-clip.mp4')), (c(17), S('bon-B12r.png')), (c(18), S('bon-B11r.png', 0.04))]
    segs = []
    for k, (t, s) in enumerate(seq):
        s['start'] = t; s['end'] = seq[k + 1][0] if k + 1 < len(seq) else total; segs.append(s)
    P, B = 'ప్రతీకాత్మక చిత్రం', 'భావచిత్రం'
    mk = lambda a, b, lab: {'kind': 'mark', 'lines': [lab], 'start': a, 'end': b}
    ov = [mk(c(6), c(11), P), mk(c(11), c(13), B), mk(c(13), c(14, 2.82), P), mk(c(14, 2.82), c(15, 1.2), B),
          mk(c(15, 1.2), c(16), P), mk(c(18), total, B)]
    ranges, pos = [], 0
    for i in range(1, 19):
        a = text.index(TXT[i], pos); pos = a + len(TXT[i])
        if i == 1:
            for p, _, _ in L01_ANCHORS:
                b = text.index(p, a); ranges.append((b, b + len(p))); a = b + len(p)
        else:
            ranges.append((a, pos))
    ph = captions.from_alignment(text, al, ranges)
    spec = {'slug': 'bonalu-final-v1-pre', 'tag': 'gudi:bonalu:final1', 'fps': 30, 'scale': 1.0, 'out_dir': str(W), 'total_s': total,
            'narration': str(nar), 'narration_start': 0.0, 'segments': segs, 'phrases': ph,
            'names': ['ఉజ్జయిని', 'మహంకాళి', 'లష్కర్', 'సురిటి', 'అప్పయ్య'], 'overlays': ov,
            'cover': {'bg_src': str(A / 'bon-B12r.png'), 'title': ['లష్కర్ బోనాలు'], 'line': 'బోనం ఎందుకు సమర్పిస్తాం?'}}
    (W / 'spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    print(json.dumps({'total': total, 'starts': {i: round(starts[i], 2) for i in starts}}, ensure_ascii=False))
    mp4, report, problems = film.make_film(spec)
    print('problems', problems); print(mp4)
