"""Sabarimala narration v5: the approved continuous chant take (Karunakar, 3 Dec).

narration-v2.wav up to the chant start (99.45 s), then takes/D2-chant-continuous.mp3 unedited
(delivery and timing preserved), with a light echo that leaves the words clear (two short, quiet
reflections) and its natural tail. Writes takes/narration-v5.wav.
"""
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parents[3] / "episodes" / "ep-sabarimala-18-steps"
T = EP / "takes"
CHANT_START = 99.45
TAKE = "D2-chant-continuous.mp3"
TAKE_S = 3.28
VOICE_ON, SHA_ON, VOICE_OFF = 0.06, 1.40, 2.86   # measured in the take: first sound, "శ" onset, end of voice
ECHO = "aecho=in_gain=1.0:out_gain=0.95:delays=110|190:decays=0.16|0.08"
TAIL = 0.9


def main():
    out = T / "narration-v5.wav"
    fc = (f"[0:a]atrim=0:{CHANT_START},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono[pre];"
          f"[1:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur={TAIL},{ECHO}[chant];"
          f"[pre][chant]concat=n=2:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(T / "narration-v2.wav"), "-i", str(T / TAKE),
                    "-filter_complex", fc, "-map", "[out]", str(out)], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)]))
    print(out, f"{d:.2f} s; voice {CHANT_START + VOICE_ON:.2f}-{CHANT_START + VOICE_OFF:.2f}")


if __name__ == "__main__":
    main()
