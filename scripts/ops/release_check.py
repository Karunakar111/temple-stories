"""Final export checks for a release package.
  python3 scripts/ops/release_check.py VIDEO.mp4 SUBS.srt COVER.jpg
Prints JSON: container/stream facts, decode errors, loudness, true peak, black frames, audio presence,
subtitle sanity (order, overlaps, within duration, line length), cover size, sha256. Exit 1 on any failure."""
import hashlib, json, re, subprocess, sys
from pathlib import Path

def sh(*a):
    return subprocess.run(a, capture_output=True, text=True)

def check(video, srt, cover):
    out, fails = {}, []
    pr = json.loads(sh('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', video).stdout)
    v = next(s for s in pr['streams'] if s['codec_type'] == 'video'); a = next(s for s in pr['streams'] if s['codec_type'] == 'audio')
    dur = float(pr['format']['duration']); fps = eval(v['r_frame_rate'])
    out.update(duration_s=round(dur, 3), video=f"{v['codec_name']} {v['width']}x{v['height']} {fps:g} fps {v.get('pix_fmt')}",
               audio=f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch")
    if (v['width'], v['height']) != (1080, 1920): fails.append('not 1080x1920')
    if v.get('pix_fmt') != 'yuv420p': fails.append('pix_fmt')
    err = sh('ffmpeg', '-v', 'error', '-i', video, '-f', 'null', '-').stderr.strip()
    out['decode_errors'] = len(err.splitlines()) if err else 0
    if err: fails.append('decode errors')
    r = sh('ffmpeg', '-hide_banner', '-nostats', '-i', video, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr
    summ = r[r.rfind('Summary:'):]
    lufs = float(re.search(r'I:\s+(-?[\d.]+) LUFS', summ).group(1)); tp = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ).group(1))
    out.update(lufs=lufs, true_peak_dbtp=tp)
    if abs(lufs + 14.5) > 1.0: fails.append(f'loudness {lufs}')
    if tp > -1.0: fails.append(f'true peak {tp}')
    bd = sh('ffmpeg', '-hide_banner', '-nostats', '-i', video, '-vf', 'blackdetect=d=0.25:pix_th=0.06', '-an', '-f', 'null', '-').stderr
    blacks = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', bd)
    out['black_segments'] = [(float(s), float(e)) for s, e in blacks]
    if blacks: fails.append('black frames')
    sd = sh('ffmpeg', '-hide_banner', '-nostats', '-i', video, '-af', 'silencedetect=n=-45dB:d=2.0', '-vn', '-f', 'null', '-').stderr
    sil = re.findall(r'silence_start: ([\d.]+)', sd)
    out['silences_over_2s'] = [float(x) for x in sil]
    if sil: fails.append('long silence')
    def secs(t): h, m, s = t.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
    cues = []
    for b in re.split(r'\n\s*\n', Path(srt).read_text(encoding='utf-8').strip()):
        l = b.splitlines(); s, e = [secs(x.strip()) for x in l[1].split('-->')]; cues.append((s, e, ' '.join(l[2:])))
    probs = []
    for i, (s, e, t) in enumerate(cues):
        if e <= s: probs.append(f'cue {i+1} non-positive')
        if i and s < cues[i - 1][1] - 0.001: probs.append(f'cue {i+1} overlaps')
        if e > dur + 0.05: probs.append(f'cue {i+1} past end')
        if len(t) > 60: probs.append(f'cue {i+1} long ({len(t)} chars)')
    out.update(subtitle_cues=len(cues), subtitle_problems=probs)
    if probs: fails.append('subtitles')
    cw, ch = map(int, sh('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', cover).stdout.strip().split(','))
    out['cover'] = f'{cw}x{ch}'
    if (cw, ch) != (1080, 1920): fails.append('cover size')
    out['sha256'] = hashlib.sha256(Path(video).read_bytes()).hexdigest()[:16]
    out['ok'] = not fails; out['fails'] = fails
    return out

if __name__ == '__main__':
    res = check(*sys.argv[1:4]); print(json.dumps(res, ensure_ascii=False)); sys.exit(0 if res['ok'] else 1)
