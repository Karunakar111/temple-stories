"""Sabarimala 18 steps: cut v6 (picture lock) = v5 plus the two king clips (Karunakar, 3 Dec): K3 the king
draws the already-held infant to his chest (L09, from S08) and K4 the king deepens his bow, palms joined
(L17, from S14). Everything else as v5. v5 was v4 plus two action clips (Karunakar, 3 Dec): K1 ghee pouring
(L03, from S02) and K2 irumudi knot (L04, from S03), each one clear action timed to its line. v4 was v3 with the approved continuous chant take (narration_v5.py),
music held quiet under it, a light echo, chant text and final fade synced to the take. v3 was v2 plus: L06 rear-view pilgrim on the verified 18 steps (S17 composite)
instead of the camera-facing pilgrims, a larger readable "శబరిమల" above the irumudi, the chant as one
continuous call (narration_v3.py) with its text and the ending fade matched.

No new generation or recording. Writes rough-cut/sabarimala-rough-v6.mp4 and the matching SRT.
Usage: python3 scripts/ops/sabarimala/rough_cut_v3.py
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

# L06 (4.71-8.18): the rear-view pilgrim on the verified 18 steps, slow push toward him and the light
_s, _e, _k, _a, _l = rc.TL[1]
assert _a["s"] == "S05.png"
rc.TL[1] = (_s, _e, "still", dict(s="S17-open-composite.png", b0=rc.FULL, z=1.10, fx=0.5, fy=0.36), _l)
# the place name: larger, bold, readable above the irumudi, with a soft shade behind it
rc.TITLE = dict(path=rc.FB, size=96, y=6, fill=(255, 214, 120), stroke=8, shade=150)
# chant (v5 take, 99.45 s): "స్వామియే" up with the first sound (99.51), "శరణమయ్యప్ప" joins on the
# "శ" onset (100.85), held to the end of the voice (102.31), then the fade; the film runs to 103.70
rc.TOTAL = 103.70
rc.CHANT_AT = 99.49
rc.CHANT_TEXT = "స్వామియే శరణమయ్యప్ప"
rc.CHANT_SECOND_AT = 100.85
rc.END_FADE = (102.55, 103.70)
K4_SS, K4_SE = 0.0, 3.40  # the bow deepens over 2 s and is held; natural speed over L17
K2_SS, K2_SE = 0.80, 5.04  # skips most of the settling; the gather and the tightening fill the line at natural speed
# action clips replace the Ken Burns stills at L03 and L04 (same windows, no change to narration)
_s, _e, _k, _a, _l = rc.TL[3]
assert _a["s"] == "S02.png"
rc.TL[3] = (_s, _e, "clip", dict(c="K1", ss=0.0, se=4.04), _l)
_s, _e, _k, _a, _l = rc.TL[4]
assert _a["s"] == "S03.png"
rc.TL[4] = (_s, _e, "clip", dict(c="K2", ss=K2_SS, se=K2_SE), _l)
_s, _e, _k, _a, _l = rc.TL[8]
assert _a["s"] == "S08.png" and _s == 28.97
rc.TL[8] = (_s, _e, "clip", dict(c="K3", ss=0.0, se=5.04), _l)
_s, _e, _k, _a, _l = rc.TL[16]
assert _a["s"] == "S14.png" and _s == 62.82
rc.TL[16] = (_s, _e, "clip", dict(c="K4", ss=K4_SS, se=K4_SE), _l)
CHANT_HOLD = [(99.40, 103.70)]  # music stays quiet under the call and through the final fade


def main():
    caps = cv.timeline()
    cv.srt(caps, rc.OUT / "sabarimala-v6.te.srt")
    clips = {"C1": rc.Clip(rc.CL / "C1-climb.mp4"), "C2": rc.Clip(rc.CL / "C2-tigress.mp4"), "C3": rc.Clip(rc.CL / "C3-mahishi.mp4"),
             "K1": rc.Clip(rc.CL / "K1-ghee.mp4"), "K2": rc.Clip(rc.CL / "K2-knot.mp4"),
             "K3": rc.Clip(rc.CL / "K3-infant.mp4"), "K4": rc.Clip(rc.CL / "K4-bow.mp4")}
    end_img = rc.ending_upper()
    picture = rc.OUT / "picture-v6.mp4"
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
    mixf = rc.audio_mix.mix(rc.EP / "takes" / "narration-v5.wav", bed, rc.OUT / "mix.wav", rc.TOTAL, 0.0, hold=CHANT_HOLD)
    checks, problems = rc.audio_mix.verify_mix(mixf, rc.EP / "takes" / "narration-v5.wav", rc.TOTAL, 0.0)
    print("mix", "ok" if not problems else problems, checks)
    final = rc.OUT / "sabarimala-rough-v6.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(picture), "-i", str(mixf), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)], check=True)
    print(final, len(caps), "captions")


if __name__ == "__main__":
    main()
