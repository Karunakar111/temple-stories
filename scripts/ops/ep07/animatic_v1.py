"""EP07 Puri (Chhera Pahanra proposal) animatic v1, 28 Nov 2026. Free: no paid calls.
Run from /tmp:  python3 /home/claude/temple-stories/scripts/ops/ep07/animatic_v1.py
Silent (narration not recorded yet). Timing is ESTIMATED from this voice's measured rate on the
Bonalu takes: 13.19 non-space chars/s, + 0.25 s at commas/ellipses, 0.45 s at sentence ends, 0.7 s between paragraphs.
Every segment carries a top-left label: REUSE <asset>, CANDIDATE <asset> (usable with a caveat), or GAP (new picture needed)."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import film, captions, audio_mix
# silent animatic: no narration exists yet, so the narration and mix checks are switched off for this build only
audio_mix.verify_stem = lambda *a, **k: ({'silent_animatic': True}, [])
audio_mix.verify_mix = lambda *a, **k: ({'silent_animatic': True}, [])
from PIL import Image, ImageDraw, ImageFont

R = Path('/home/claude/temple-stories'); A = R / 'episodes/ep07-puri/assets'
W = Path('/home/claude/work/ep07-animatic1'); W.mkdir(parents=True, exist_ok=True)
FB = str(R / 'assets/fonts/NotoSansTelugu_700Bold.ttf'); FM = str(R / 'assets/fonts/NotoSansTelugu_500Medium.ttf')
RATE = 13.19

# (shot, spoken text, paragraph break before?)
UNITS = [
 ('P01', 'పూరీ జగన్నాథుడి రథాన్ని రాజే ఎందుకు ఊడుస్తాడు?', False),
 ('P02', 'రథయాత్ర రోజు జగన్నాథుడు,', True),
 ('P03', 'అన్న బలభద్రుడు,', False),
 ('P04', 'చెల్లెలు సుభద్ర…', False),
 ('P05', 'ఒక్కొక్కరూ ఒక్కో రథంలో కొలువుదీరుతారు.', False),
 ('P06', 'కానీ భక్తులు తాళ్లు పట్టి రథాలను లాగేముందు,', True),
 ('P07', 'పూరీ గజపతి మహారాజు ఓ సేవ చేస్తాడు.', False),
 ('P08', 'ఒక్కో రథం మీదికి ఎక్కి,', True),
 ('P09', 'బంగారు చీపురుతో రథం మీద నేలను ఊడుస్తాడు.', False),
 ('P10', 'ఈ ఆచారాన్నే ఛేరా పహంరా అంటారు.', False),
 ('P11', 'ఎందుకంటే, ఆలయ సంప్రదాయంలో గజపతి రాజు జగన్నాథుడి ప్రథమ సేవకుడు.', True),
 ('P12', 'దేవుడి ముందు రాజు కూడా సేవకుడే అని చాటే ఆచారం ఇది.', False),
 ('P13', 'ఆ తర్వాత భక్తులు తాళ్లు లాగుతారు.', True),
 ('P14', 'చక్రాలు కదులుతాయి.', False),
 ('P15a', 'మూడు రథాలూ పూరీ ప్రధాన వీధి మీదుగా', False),
 ('P15b', 'గుండిచా గుడికి వెళ్తాయి.', False),
 ('P16', 'కొన్ని రోజులు అక్కడ గడిపి తిరిగి వస్తారు. ఆ తిరుగు ప్రయాణమే బహుడా యాత్ర.', False),
 ('P17', 'ఈసారి పూరీ రథయాత్ర చూసినప్పుడు, రథం మీద చీపురు పట్టిన రాజునీ గుర్తు చేసుకోండి.', True),
 ('P18', 'జగన్నాథుడి ముందు ఆయన కూడా ఒక సేవకుడే. జై జగన్నాథ!', False),
]

# picture plan: ('reuse'|'cand'|'gap', asset or None, note)
PLAN = {
 'P01': ('gap', None, 'Close: golden broom sweeping the chariot deck, then the Gajapati and chariot. Title పూరీ జగన్నాథుడు · ఒడిశా. Chariot still.'),
 'P02': ('cand', 'crop:nandighosa', 'Nandighosa (Jagannath), red and yellow. Crop of S02: soft, neighbour chariot in frame.'),
 'P03': ('cand', 'crop:taladhwaja', 'Taladhwaja (Balabhadra), red and green. Crop of S02: soft at 1080.'),
 'P04': ('cand', 'crop:darpadalana', 'Darpadalana (Subhadra), red and black. Crop of S02: soft at 1080.'),
 'P05': ('reuse', 'ep07-S02-still.png', 'All three chariots on the same road.'),
 'P06': ('cand', 'ep07-S06-still.png', 'Hands on the rope, waiting. S06 still; men already lean into it.'),
 'P07': ('gap', None, 'Gajapati arrives at the chariot. Costume from a ritual reference; representative, face not shown.'),
 'P08': ('gap', None, 'He climbs onto the chariot platform (own view, own clip).'),
 'P09': ('cand', 'clip:ep07-S05-clip.mp4', 'Full sweep on the SAME platform as P01. S05 is a temple pavilion, not a chariot deck.'),
 'P10': ('cand', 'last:ep07-S05-clip.mp4', 'Hold the end of the sweep; ritual name card alone.'),
 'P11': ('gap', None, 'Gajapati facing the deities’ chariot shrine, palms joined; same deck, clothes, light.'),
 'P12': ('gap', None, 'Closer devotional reaction; meaning lands. No humiliating action.'),
 'P13': ('reuse', 'clip:ep07-S06-clip.mp4', 'Hands pull, rope goes taut.'),
 'P14': ('reuse', 'clip:ep07-S01-clip.mp4', 'Wheel begins to turn.'),
 'P15a': ('gap', None, 'Three chariots moving down Bada Danda (identified road).'),
 'P15b': ('cand', 'ep07-S08-still.png', 'Gundicha exterior. S08 must be checked against the Commons reference photo.'),
 'P16': ('reuse', 'ep07-S09-still.png', 'Return on the same road, direction reversed; బహుడా యాత్ర card alone.'),
 'P17': ('gap', None, 'Callback to the P01 broom detail (reuse P01 once made).'),
 'P18': ('gap', None, 'Devotional closing image held; chant జై జగన్నాథ. Optional follow card after.'),
}
CARDS = {'P10': ('ఛేరా పహంరా', 'ఈ ఆచారాన్నే ఛేరా పహంరా అంటారు.'), 'P16': ('బహుడా యాత్ర', 'ఆ తిరుగు ప్రయాణమే బహుడా యాత్ర.')}  # card, spoken words it replaces

def dur(text, para):
    n = len(text.replace(' ', ''))
    t = n / RATE + 0.25 * (text.count(',') + text.count('…')) + 0.45 * (text.count('.') + text.count('?') + text.count('!'))
    return t, (0.7 if para else 0.0)

def gap_card(shot, text, note, out):
    im = Image.new('RGB', (1080, 1920), '#1d1712'); d = ImageDraw.Draw(im)
    d.rectangle((60, 300, 1020, 1060), outline='#f6c454', width=6)
    fb = ImageFont.truetype(FB, 96, layout_engine=ImageFont.Layout.RAQM)
    fm = ImageFont.truetype(FM, 44, layout_engine=ImageFont.Layout.RAQM)
    d.text((540, 400), f'{shot} · GAP', font=fb, fill='#f6c454', anchor='mm')
    words, lines, cur = note.split(), [], ''
    for w in words:
        if d.textlength(cur + ' ' + w, font=fm) > 860: lines.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    lines.append(cur)
    y = 540
    for l in lines:
        d.text((540, y), l, font=fm, fill='#fff4dc', anchor='mm'); y += 64
    im.save(out); return out

def picture(shot):
    kind, asset, note = PLAN[shot]
    if kind == 'gap':
        return dict(kind='still', src=str(gap_card(shot, '', note, W / f'gap-{shot}.png')), push=0.0)
    if asset.startswith('crop:'):
        return dict(kind='still', src=f'/tmp/p7/crop-{asset[5:]}.png', push=0.04)
    if asset.startswith('clip:'):
        return dict(kind='clip', src=str(A / asset[5:]))
    if asset.startswith('last:'):
        f = W / f'last-{shot}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', str(A / asset[5:]), '-frames:v', '1', str(f)], check=True)
        return dict(kind='still', src=str(f), push=0.02)
    return dict(kind='still', src=str(A / asset), push=0.05)

if __name__ == '__main__':
    t, segs, ov, chars, st, en, ranges, table = 0.4, [], [], [], [], [], [], []
    text_all = ''
    for k, (shot, text, para) in enumerate(UNITS):
        d, gap = dur(text, para)
        t += gap
        a, b = t, t + d
        seg = picture(shot); seg['start'] = round(a - (gap if k else 0.4), 3); segs.append(seg)
        kind = PLAN[shot][0]
        lab = {'gap': 'GAP', 'reuse': 'REUSE', 'cand': 'CANDIDATE'}[kind] + ' ' + (PLAN[shot][1] or '').replace('ep07-', '').replace('-still.png', '').replace('-clip.mp4', ' clip').replace('clip:', '').replace('last:', 'end of ').replace('crop:', 'crop ')
        ov.append({'kind': 'label', 'text': f'{shot} · {lab.strip()}', 'start': seg['start'], 'end': None})
        if text_all: text_all += ' '; chars.append(' '); st.append(en[-1]); en.append(a)
        lo = len(text_all); text_all += text; ranges.append((lo, lo + len(text)))
        for i, c in enumerate(text):
            chars.append(c); st.append(round(a + d * i / len(text), 3)); en.append(round(a + d * (i + 1) / len(text), 3))
        table.append({'shot': shot, 'start': round(a, 2), 'end': round(b, 2), 'plan': kind, 'asset': PLAN[shot][1], 'note': PLAN[shot][2], 'text': text})
        t = b
    total = round(t + 1.2, 3)
    for k, s in enumerate(segs): s['end'] = segs[k + 1]['start'] if k + 1 < len(segs) else total
    for k, o in enumerate([o for o in ov if o['kind'] == 'label']):
        pass
    labs = [o for o in ov if o['kind'] == 'label']
    for k, o in enumerate(labs): o['end'] = labs[k + 1]['start'] if k + 1 < len(labs) else total
    silent = W / 'silent.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', str(total), str(silent)], check=True)
    al = {'characters': chars, 'character_start_times_seconds': st, 'character_end_times_seconds': en}
    ph = captions.from_alignment(text_all, al, ranges)
    # the ritual-name card is the only text while its words are spoken: no subtitle beneath it
    for shot, (card, words) in CARDS.items():
        i = text_all.index(words); a, b = st[i], en[i + len(words) - 1]
        ov.append({'kind': 'card', 'lines': [card], 'start': round(a, 3), 'end': round(b + 0.3, 3)})
        ph = [p for p in ph if not (p['start'] < b and p['end'] > a)]
    # no caption under a card: the card carries the words
    spec = {'slug': 'ep07-puri-animatic-v1', 'tag': 'gudi:ep07:animatic1', 'fps': 30, 'scale': 1.0, 'out_dir': str(W), 'total_s': total,
            'narration': str(silent), 'narration_start': 0.0, 'segments': segs, 'phrases': ph,
            'names': ['పూరీ', 'జగన్నాథుడి', 'జగన్నాథుడు', 'బలభద్రుడు', 'సుభద్ర', 'గజపతి', 'గుండిచా', 'బహుడా', 'ఛేరా'], 'overlays': ov}
    (W / 'shot-timing.json').write_text(json.dumps({'total_est_s': total, 'rate': RATE, 'shots': table}, ensure_ascii=False, indent=1))
    mp4, report, problems = film.make_film(spec)
    print('total', total, 'problems', problems); print(mp4)
