"""Sabarimala narration v3: v2 with the chant as one continuous call (Karunakar, 3 Dec).

The chant take paused about 0.35 s between "శరణం" and "అయ్యప్ప". Keep "స్వామియే శరణం" through the
nasal tail (to 1.40 s), resume just before the "అయ్యప్ప" onset (1.58 s), 40 ms crossfade. Nothing
else changes: narration-v2.wav up to the chant start (99.45 s) is copied as is.
"""
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parents[3] / "episodes" / "ep-sabarimala-18-steps"
T = EP / "takes"
CHANT_START = 99.45            # film time of the chant in narration v2
KEEP_A, KEEP_B, XF = 1.40, 1.58, 0.04


def main():
    out = T / "narration-v3.wav"
    fc = (f"[0:a]atrim=0:{CHANT_START},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono[pre];"
          f"[1:a]aresample=44100,aformat=channel_layouts=mono,asplit[d1][d2];"
          f"[d1]atrim=0:{KEEP_A + XF / 2},asetpts=PTS-STARTPTS[a];"
          f"[d2]atrim={KEEP_B - XF / 2},asetpts=PTS-STARTPTS[b];"
          f"[a][b]acrossfade=d={XF}:c1=tri:c2=tri[chant];"
          f"[pre][chant]concat=n=2:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(T / "narration-v2.wav"), "-i", str(T / "D-chant.mp3"),
                    "-filter_complex", fc, "-map", "[out]", str(out)], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)]))
    print(out, f"{d:.2f} s; chant {CHANT_START:.2f}-{d:.2f}")


if __name__ == "__main__":
    main()
