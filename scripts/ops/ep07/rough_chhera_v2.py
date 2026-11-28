"""EP07 Puri (Chhera Pahanra version) phone-review cut v2 (opens on Jagannath + title; sweep leads into joined palms) on the recorded narration, 28 Nov 2026. Free: no paid calls.
Run from /tmp:  python3 /home/claude/temple-stories/scripts/ops/ep07/rough_chhera_v1.py
Stills only where clips are not yet made (animation is on hold); existing S01/S06 clips are used.
Deity names: 0.3 s of silence added inside the two breaths between the names (L02), so each deity holds ~1.7 s
and no picture is held while the next name is spoken."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import film, captions, audio_mix

R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep07-puri'; A = E / 'assets'; T = E / 'takes-chhera'
W = Path('/home/claude/work/ep07-chhera-rough2'); W.mkdir(parents=True, exist_ok=True)
def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

TXT = [l for l in (E / 'voice-chhera-v1.te.txt').read_text().splitlines() if l.strip()]
TXT[5] = 'ఆలయ సంప్రదాయంలో గజపతి రాజు జగన్నాథుడి ప్రథమ సేవకుడు.'       # approved: ఎందుకంటే dropped
TXT[1] = 'రథయాత్ర రోజు జగన్నాథుడు… అన్న బలభద్రుడు… చెల్లెలు సుభద్ర… ఒక్కొక్కరూ ఒక్కో రథంలో కొలువుదీరుతారు.'  # as recorded
N = len(TXT)  # 13; L13 (జై జగన్నాథ!) goes to the blessing tail
NAME_BREATHS = [2.505, 3.92]   # mid-points of L02's pauses after జగన్నాథుడు and బలభద్రుడు
ADD = 0.30
OPEN = 1.2   # Jagannath's face with the title, alone, before the opening question
GAP = {i: 0.35 for i in range(1, N)}; GAP.update({1: 0.5, 2: 0.6, 3: 0.4, 5: 0.5, 7: 0.6, 10: 0.6, 11: 0.4})

def speech_end(p):
    s, t = audio_mix.silences(str(p), '-40dB', 0.12)
    return s[-1][0] if s and s[-1][1] > t - 0.05 else t

def l02_padded():
    src = T / 'L02.mp3'; out = W / 'L02x.wav'
    a, b = NAME_BREATHS
    run('-i', str(src), '-filter_complex',
        f'[0:a]aresample=44100,aformat=channel_layouts=mono,asplit=3[x][y][z];'
        f'[x]atrim=0:{a},asetpts=PTS-STARTPTS[p1];[y]atrim={a}:{b},asetpts=PTS-STARTPTS[p2];[z]atrim={b},asetpts=PTS-STARTPTS[p3];'
        f'anullsrc=r=44100:cl=mono,atrim=0:{ADD}[s1];anullsrc=r=44100:cl=mono,atrim=0:{ADD}[s2];'
        f'[p1][s1][p2][s2][p3]concat=n=5:v=0:a=1[o]', '-map', '[o]', str(out))
    return out

if __name__ == '__main__':
    files = {i: (l02_padded() if i == 2 else T / f'L{i:02d}.mp3') for i in range(1, N)}
    t, starts, ends = OPEN + 0.15, {}, {}
    for i in range(1, N):
        starts[i] = t; ends[i] = t + speech_end(files[i]); t = ends[i] + GAP[i]
    total = round(ends[N - 1] + 0.9, 3)
    ins, fc = [], []
    for k, i in enumerate(range(1, N)):
        ins += ['-i', str(files[i])]
        fc.append(f'[{k}:a]atrim=0:{ends[i] - starts[i] + 0.05:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono,'
                  f'loudnorm=I=-20:TP=-3:LRA=7,adelay={round(starts[i] * 1000)}:all=1[a{k}]')
    fc.append(''.join(f'[a{k}]' for k in range(N - 1)) + f'amix=inputs={N - 1}:normalize=0,apad=whole_dur={total}[o]')
    nar = W / 'narration.wav'
    run(*ins, '-filter_complex', ';'.join(fc), '-map', '[o]', '-t', str(total), '-c:a', 'pcm_s16le', str(nar))

    # captions: punctuation-anchored timing per line; L02 from its measured breaths
    chars, st, en, ranges, text = [], [], [], [], ''
    for i in range(1, N):
        al = captions.punct_alignment(TXT[i - 1], files[i])
        if text: text += ' '; chars.append(' '); st.append(en[-1]); en.append(starts[i])
        lo = len(text); text += TXT[i - 1]; ranges.append((lo, len(text)))
        for c, a, b in zip(al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']):
            chars.append(c); st.append(round(a + starts[i], 3)); en.append(round(b + starts[i], 3))
    al = {'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}
    ph = captions.from_alignment(text, al, ranges)

    def at(i, off): return round(starts[i] + off, 3)
    # L02 measured onsets in the padded take: జగన్నాథుడు 1.44, బలభద్రుడు 2.73+0.3, సుభద్ర 4.15+0.6, ఒక్కొక్కరూ 5.67+0.6
    S = lambda f, push=0.05: dict(kind='still', src=str(A / f), push=push)
    C = lambda f: dict(kind='clip', src=str(A / f))
    seq = [
        (0.0, S('ep07-K02-jagannath.png', 0.03)),                    # identify the temple: title only
        (OPEN, S('ep07-K01-broom.png', 0.04)),                      # L01 opening question on the broom
        (at(2, -0.3), S('ep07-S02-still.png', 0.03)),                # రథయాత్ర రోజు: three-chariot wide
        (at(2, 1.44 - 0.12), S('ep07-K02-jagannath.png', 0.03)),     # జగన్నాథుడు, on the name
        (at(2, 2.73 + 0.30 - 0.12), S('ep07-K03-balabhadra.png', 0.03)),
        (at(2, 4.15 + 0.60 - 0.12), S('ep07-K04r-subhadra.png', 0.03)),
        (at(2, 5.67 + 0.60 - 0.15), S('ep07-S02-still.png', 0.06)),  # ఒక్కొక్కరూ ఒక్కో రథంలో: back to the wide
        (at(3, -0.3), S('ep07-K08r2-rope-slack.png', 0.04)),
        (at(3, 3.81 - 0.15), S('ep07-K09-king-arrives.png')),
        (at(4, -0.3), S('ep07-K10-king-ascends.png')),
        (at(4, 1.76 - 0.15), S('ep07-K11r-sweep-start.png', 0.03)),  # బంగారు చీపురుతో: one completed stroke (clip pending)
        (at(5, -0.3), S('ep07-K13-palms.png', 0.03)),               # sweep leads straight into joined palms; card + explanation here
        (at(7, -0.3), S('ep07-K14-reaction.png', 0.04)),
        (at(8, -0.3), C('ep07-S06-clip.mp4')),                       # ఆ తర్వాత భక్తులు తాళ్లు లాగుతారు
        (at(8, 3.12 - 0.15), C('ep07-S01-clip.mp4')),                # చక్రాలు కదులుతాయి
        (at(9, -0.3), S('ep07-S02-still.png', 0.08)),                # ప్రధాన వీధి మీదుగా (S02 moving, clip to come)
        (at(9, 3.07 - 0.15), S('ep07-S08-still.png')),               # గుండిచా
        (at(10, -0.3), S('ep07-K15r2-bahuda.png', 0.05)),            # Bahuda (clip to come)
        (at(11, -0.3), S('ep07-K05-nandighosha.png')),               # ఈసారి పూరీ రథయాత్ర చూసినప్పుడు
        (at(11, 2.75 - 0.15), S('ep07-K01-broom.png', 0.04)),        # చీపురు పట్టిన రాజునీ: callback
        (at(12, -0.3), S('ep07-K16r-closing.png', 0.04)),
    ]
    segs = []
    for k, (a, s) in enumerate(seq):
        s['start'] = a; s['end'] = seq[k + 1][0] if k + 1 < len(seq) else total; segs.append(s)
    P, B = 'ప్రతీకాత్మక చిత్రం', 'భావచిత్రం'
    mk = lambda a, b, lab: {'kind': 'mark', 'lines': [lab], 'start': a, 'end': b}
    i5, i10 = text.index(TXT[4]), text.index('ఆ తిరుగు ప్రయాణమే బహుడా యాత్ర.')
    card5 = (st[i5], en[i5 + len(TXT[4]) - 1] + 0.3)
    card10 = (st[i10], en[i10 + len('ఆ తిరుగు ప్రయాణమే బహుడా యాత్ర.') - 1] + 0.3)
    nm = lambda s: Path(s['src']).name
    idx = lambda name, k=0: [j for j, s in enumerate(segs) if nm(s) == name][k]
    ov = [{'kind': 'title', 'lines': ['పూరీ జగన్నాథుడు'], 'start': 0.0, 'end': OPEN},
          mk(0.0, OPEN, B), mk(OPEN, segs[1]['end'], P),
          mk(segs[idx('ep07-K02-jagannath.png', 1)]['start'], segs[idx('ep07-K04r-subhadra.png')]['end'], B),
          mk(segs[idx('ep07-K09-king-arrives.png')]['start'], segs[idx('ep07-K14-reaction.png')]['end'], P),
          mk(segs[idx('ep07-K01-broom.png', 1)]['start'], segs[idx('ep07-K01-broom.png', 1)]['end'], P),
          mk(segs[idx('ep07-K16r-closing.png')]['start'], total, B),
          {'kind': 'card', 'lines': ['Chhera Pahanra · ఊడ్చే సేవ'], 'start': round(card5[0], 3), 'end': round(card5[1], 3)},
          {'kind': 'card', 'lines': ['బహుడా యాత్ర'], 'start': round(card10[0], 3), 'end': round(card10[1], 3)}]
    for a, b in (card5, card10):
        ph = [p for p in ph if not (p['start'] < b and p['end'] > a)]
    spec = {'slug': 'ep07-puri-chhera-v2-pre', 'tag': 'gudi:ep07:chhera-v2', 'fps': 30, 'scale': 1.0, 'out_dir': str(W),
            'total_s': total, 'narration': str(nar), 'narration_start': 0.0, 'segments': segs, 'phrases': ph,
            'names': ['పూరీ', 'జగన్నాథుడి', 'జగన్నాథుడు', 'బలభద్రుడు', 'సుభద్ర', 'గజపతి', 'గుండిచా', 'బహుడా'], 'overlays': ov}
    timing = {'total': total, 'lines': {i: [round(starts[i], 2), round(ends[i], 2)] for i in range(1, N)},
              'shots': [[round(s['start'], 2), round(s['end'], 2), Path(s['src']).name] for s in segs]}
    (W / 'timing.json').write_text(json.dumps(timing, ensure_ascii=False, indent=1))
    print(json.dumps(timing['lines']))
    mp4, report, problems = film.make_film(spec)
    print('problems', problems); print(mp4)
