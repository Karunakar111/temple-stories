"""Append the follow card after the blessing tail (free). The blessing text fades out as the card fades in
over the same dimmed still, so only one text element is on screen at a time.

  python3 scripts/ops/follow_card.py IN.mp4 BG_STILL.png OUT.mp4 [--seconds 2.4]
"""
import argparse, json, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1].parent
sys.path.insert(0, str(ROOT))
from gudi import assemble  # noqa: E402

W, H, FPS, XF = 1080, 1920, 30, 0.35
LINES = ['ఇలాంటి గుడి కథల కోసం', 'మమ్మల్ని ఫాలో అవ్వండి 🙏']


def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)]))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('film'); ap.add_argument('bg'); ap.add_argument('out')
    ap.add_argument('--seconds', type=float, default=2.4)
    ap.add_argument('--dip', action='store_true', help='dip through black instead of a crossfade, and lay a quiet drone under the card')
    a = ap.parse_args()
    out = Path(a.out); work = out.parent / (out.stem + '-card-work'); work.mkdir(parents=True, exist_ok=True)
    png = assemble.render_overlays([{'kind': 'blessing', 'lines': LINES}], work, 1.0)[0]
    shade = work / 'shade.png'; im = Image.new('RGBA', (W, H))
    for y in range(H):
        im.paste((0, 0, 0, int(150 * max(0.0, 1 - abs(y - 1010) / 520) ** 0.8)), (0, y, W, y + 1))
    im.save(shade)
    T = a.seconds; n = int(T * FPS); card = work / 'card.mp4'
    run('-loop', '1', '-framerate', str(FPS), '-t', str(T), '-i', a.bg, '-loop', '1', '-framerate', str(FPS), '-t', str(T), '-i', str(png),
        '-loop', '1', '-framerate', str(FPS), '-t', str(T), '-i', str(shade), '-filter_complex',
        f"[0:v]scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
        f"zoompan=z='1.04+0.015*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
        f"eq=brightness=-0.08:saturation=0.85,vignette=PI/4[b0];[b0][2:v]overlay[bg];"
        f"[1:v]format=rgba,fade=t=in:st=0.15:d=0.4:alpha=1[tx];[bg][tx]overlay,format=yuv420p[v]",
        '-map', '[v]', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', str(card))
    xf = 0.5 if a.dip else XF
    fd = dur(a.film); tot = round(fd + T - xf, 3)
    if a.dip:
        from gudi import audio_mix
        bed = audio_mix.make_bed(work / 'bed.wav', T + 0.5, 7)
        fcx = (f"[0:v][1:v]xfade=transition=fadeblack:duration={xf}:offset={fd - xf:.3f},format=yuv420p[v];"
               f"[2:a]volume=0.6,afade=t=in:d=0.6,afade=t=out:st={T - 0.6:.2f}:d=0.6,adelay={round((fd - xf) * 1000)}:all=1[b];"
               f"[0:a]apad=whole_dur={tot}[f];[f][b]amix=inputs=2:normalize=0:duration=first[a]")
        extra = ['-i', str(bed)]
    else:
        fcx = f'[0:v][1:v]xfade=transition=fade:duration={xf}:offset={fd - xf:.3f},format=yuv420p[v];[0:a]apad=whole_dur={tot}[a]'
        extra = []
    run('-i', a.film, '-i', str(card), *extra, '-filter_complex', fcx,
        '-map', '[v]', '-map', '[a]', '-t', str(tot), '-r', str(FPS), '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', str(out))
    subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(out), '-f', 'null', '-'], check=True)
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(out), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(e[e.rindex('{'):e.rindex('}') + 1])
    ok = abs(dur(out) - tot) < 0.1 and abs(float(j['input_i']) + 14) <= 1 and float(j['input_tp']) <= -1.0
    print(json.dumps({'out': str(out), 'total_s': tot, 'lufs': j['input_i'], 'true_peak': j['input_tp'], 'ok': ok}, ensure_ascii=False))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
