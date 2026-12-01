"""Trial Reel A/B for the opening (free). Cold open: the paid strike clip (arrow enters at once, hits, linga splits)
with L06 "మరి ఒకే లింగం ఐదు ముక్కలు ఎలా అయ్యింది?" and the question as the big text; then the published reel, unchanged."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, '/home/claude/temple-stories')
from gudi import film, audio_mix, captions
R = Path('/home/claude/temple-stories'); E = R / 'episodes/ep-pancharama'; P = R / 'publishing/ep-pancharama'
W = Path('/home/claude/work/pancharama-trial'); W.mkdir(parents=True, exist_ok=True)
run = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
take = E / 'takes/L06.mp3'
s, d = audio_mix.silences(str(take), '-40dB', 0.12); speech = s[-1][0] if s and s[-1][1] > d - 0.05 else d
lead = 0.35; total = round(lead + speech + 0.35, 3)
nar = W / 'nar.wav'
run('-i', str(take), '-af', f'atrim=0:{speech + 0.05:.3f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono,'
    f'loudnorm=I=-20:TP=-3:LRA=7,adelay={round(lead * 1000)}:all=1,apad=whole_dur={total}', '-t', str(total), '-c:a', 'pcm_s16le', str(nar))
sp = round(2.6 / total, 3)   # source 2.2 to 4.8 s (arrow already entering, hit at 3.46, split, five pieces) over the cold open
spec = {'slug': 'pancharama-trial-open', 'tag': 'gudi:pancharama:trial', 'fps': 30, 'scale': 1.0, 'out_dir': str(W), 'total_s': total,
        'narration': str(nar), 'narration_start': 0.0,
        'segments': [{'kind': 'clip', 'src': str(E / 'clips/strike/strike-clip.mp4'), 'ss': 2.2, 'speed': sp, 'start': 0.0, 'end': total}],
        'phrases': [], 'names': [],
        'overlays': [{'kind': 'title', 'lines': ['ఒకే లింగం', 'ఐదు ముక్కలు ఎలా?'], 'top': 1290, 'start': 0.0, 'end': total},
                     {'kind': 'mark', 'lines': ['ప్రతీకాత్మక చిత్రం'], 'start': 0.0, 'end': total}]}
mp4, rep, prob = film.make_film(spec); print('cold open', total, 's, speed', sp, prob, mp4)
out = P / 'pancharama-yatra-trial.mp4'
run('-i', str(mp4), '-i', str(P / 'pancharama-yatra.mp4'), '-filter_complex',
    '[0:v]fps=30,format=yuv420p,setsar=1[v0];[1:v]fps=30,format=yuv420p,setsar=1[v1];'
    '[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];'
    '[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]', '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(out))
# SRT: question cue, then the published cues shifted by the cold open
src = (P / 'pancharama-yatra.te.srt').read_text(encoding='utf-8')
def ts(x): h, r = divmod(x, 3600); m, s = divmod(r, 60); return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace('.', ',')
def back(t): h, m, s = t.replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
cues = [(lead, lead + speech, 'మరి ఒకే లింగం ఐదు ముక్కలు ఎలా అయ్యింది?')]
for block in src.strip().split('\n\n'):
    ln = block.split('\n'); a, b = ln[1].split(' --> '); cues.append((back(a) + total, back(b) + total, '\n'.join(ln[2:])))
(P / 'pancharama-yatra-trial.te.srt').write_text('\n\n'.join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t}" for i, (a, b, t) in enumerate(cues)) + '\n', encoding='utf-8')
run('-ss', '1.0', '-i', str(out), '-frames:v', '1', '-q:v', '2', str(P / 'cover-trial-1080x1920.jpg'))
print(json.dumps({'total': total, 'out': str(out)}))
