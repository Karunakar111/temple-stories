"""Sabarimala narration v4: the chant as one continuous call (Karunakar, 3 Dec, second pass).

Measured on the chant take (pitch, zero-crossing and level every 10 ms, review/chant/):
- స్వామియే -> శరణం: no pause; the gap is the "శ" hiss itself (0.82-0.94 s, 0.12 s). 30 ms trimmed from
  the middle of the steady hiss (0.86-0.89 s, 10 ms crossfade inside the consonant), no syllable touched.
- శరణం -> అయ్యప్ప: the voiced nasal "ం" ends at 1.30 s; after it a long decay (to 1.38), near-silence,
  a lip click (1.50) and an in-breath (1.60-1.64), then the "అ" onset at 1.66. Keep to 1.305 s
  (25 ms fade on the nasal's own decay), resume at 1.645 s (10 ms fade-in), butt-joined, no overlap.
In the film the bed is held ducked through the call (audio_mix.mix hold=), so it can't swell in a gap.
"""
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parents[3] / "episodes" / "ep-sabarimala-18-steps"
T = EP / "takes"
CHANT_START = 99.45
SH_A, SH_B, SH_XF = 0.86, 0.89, 0.010      # inside the "శ" hiss
NAS_END, ONSET, FO, FI = 1.305, 1.645, 0.025, 0.010


def chant_filter(src):
    return (f"[{src}]aresample=44100,aformat=channel_layouts=mono,asplit=3[c1][c2][c3];"
            f"[c1]atrim=0:{SH_A + SH_XF / 2},asetpts=PTS-STARTPTS[p1];"
            f"[c2]atrim={SH_B - SH_XF / 2}:{NAS_END},asetpts=PTS-STARTPTS,afade=t=out:st={NAS_END - (SH_B - SH_XF / 2) - FO}:d={FO}[p2];"
            f"[c3]atrim={ONSET},asetpts=PTS-STARTPTS,afade=t=in:d={FI}[p3];"
            f"[p1][p2]acrossfade=d={SH_XF}:c1=tri:c2=tri[j1];"
            f"[j1][p3]concat=n=2:v=0:a=1[chant]")


def main():
    dry = EP / "review" / "chant" / "chant-v4-dry.wav"
    dry.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(T / "D-chant.mp3"), "-filter_complex",
                    chant_filter("0:a"), "-map", "[chant]", str(dry)], check=True)
    out = T / "narration-v4.wav"
    fc = (f"[0:a]atrim=0:{CHANT_START},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono[pre];"
          + chant_filter("1:a") + ";[pre][chant]concat=n=2:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(T / "narration-v2.wav"), "-i", str(T / "D-chant.mp3"),
                    "-filter_complex", fc, "-map", "[out]", str(out)], check=True)
    dur = lambda f: float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)]))
    print(dry, f"{dur(dry):.3f} s (take 2.429)")
    print(out, f"{dur(out):.2f} s; chant {CHANT_START:.2f}-{dur(out):.2f}")


if __name__ == "__main__":
    main()
