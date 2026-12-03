"""Sabarimala 18 steps: rough cut v2 = v1 picture and mix plus burned captions (captions_v2.py).

No new generation or recording. Writes rough-cut/sabarimala-rough-v2.mp4 and the matching SRT.
Usage: python3 scripts/ops/sabarimala/rough_cut_v2.py
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import captions_v2 as cv  # noqa: E402

spec = importlib.util.spec_from_file_location("rc1", HERE / "rough_cut_v1.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)


def main():
    caps = cv.timeline()
    cv.srt(caps, rc.OUT / "sabarimala-v2.te.srt")
    clips = {"C1": rc.Clip(rc.CL / "C1-climb.mp4"), "C2": rc.Clip(rc.CL / "C2-tigress.mp4"), "C3": rc.Clip(rc.CL / "C3-mahishi.mp4")}
    end_img = rc.ending_upper()
    picture = rc.OUT / "picture-v2.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{rc.W}x{rc.H}",
                           "-r", str(rc.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", str(picture)], stdin=subprocess.PIPE)
    n = int(round(rc.TOTAL * rc.FPS))
    for i in range(n):
        t = i / rc.FPS
        im = rc.frame(t, clips, end_img)
        c = cv.at(caps, t)
        if c:
            cv.draw(im, c, rc.font, rc.FB, rc.W)
        ff.stdin.write(im.tobytes())
        if i % 600 == 0:
            print(f"  frame {i}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    bed = rc.audio_mix.make_bed(rc.OUT / "bed.wav", rc.TOTAL, seed=18)
    mixf = rc.audio_mix.mix(rc.EP / "takes" / "narration-v2.wav", bed, rc.OUT / "mix.wav", rc.TOTAL, 0.0)
    checks, problems = rc.audio_mix.verify_mix(mixf, rc.EP / "takes" / "narration-v2.wav", rc.TOTAL, 0.0)
    print("mix", "ok" if not problems else problems, checks)
    final = rc.OUT / "sabarimala-rough-v2.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(picture), "-i", str(mixf), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    print(final, len(caps), "captions")


if __name__ == "__main__":
    main()
