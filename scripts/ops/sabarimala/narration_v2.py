"""Sabarimala narration v2: hook answered right after the question (Karunakar, 3 Dec).

Reorders take A without re-recording: L01, then L06 without its opening "అందుకే,",
then L02-L05, then L07. Every cut sits inside a measured pause (timing-v1.md). Then B, C, D
follow with 0.35 s gaps, as before. Writes takes/narration-v2.wav and prints the line map.
"""
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parents[3] / "episodes" / "ep-sabarimala-18-steps"
T = EP / "takes"
GAP = 0.35

# (file, start, end, lines, speech windows inside the segment as (line, s0, s1) in take time)
SEGS = [
    ("A-hook.mp3", 0.00, 4.80, [("L01", 0.00, 4.50)]),
    ("A-hook.mp3", 20.15, 23.53, [("L06", 20.27, 23.24)]),
    ("A-hook.mp3", 4.80, 19.24, [("L02", 5.10, 6.85), ("L03", 7.38, 10.61), ("L04", 11.28, 14.92), ("L05", 15.49, 18.99)]),
    ("A-hook.mp3", 23.53, 26.59, [("L07", 23.82, 26.40)]),
    ("gap", 0, GAP, []),
    ("B-legend.mp3", 0.00, 50.21, [("L08", 0.00, 2.65), ("L09", 3.23, 7.50), ("L10", 8.12, 10.57), ("L11", 11.24, 16.26),
                                  ("L12", 16.82, 20.84), ("L13", 21.36, 24.81), ("L14", 25.32, 28.46), ("L15", 29.06, 33.67),
                                  ("L16", 34.24, 36.52), ("L17", 37.05, 39.85), ("L18", 40.38, 45.50), ("L19", 46.04, 49.97)]),
    ("gap", 0, GAP, []),
    ("C-meaning.mp3", 0.00, 22.36, [("L20", 0.00, 4.32), ("L21", 4.74, 5.64), ("L22", 6.09, 8.98), ("L23", 9.42, 12.15),
                                   ("L24", 12.69, 13.86), ("L25", 14.47, 17.41), ("L26", 17.96, 22.10)]),
    ("gap", 0, 0.5, []),
    ("D-chant.mp3", 0.00, 2.43, [("L27", 0.00, 1.26)]),
]


def main():
    inputs, parts, t, rows = [], [], 0.0, []
    for i, (f, s0, s1, lines) in enumerate(SEGS):
        if f == "gap":
            parts.append(f"anullsrc=r=44100:cl=mono,atrim=0:{s1 - s0:.3f}[p{i}]")
        else:
            inputs += ["-i", str(T / f)]
            k = len(inputs) // 2 - 1
            parts.append(f"[{k}:a]aresample=44100,aformat=channel_layouts=mono,atrim={s0:.3f}:{s1:.3f},asetpts=PTS-STARTPTS[p{i}]")
            for ln, a, b in lines:
                rows.append((ln, round(t + a - s0, 2), round(t + b - s0, 2)))
        t += s1 - s0
    fc = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(len(SEGS))) + f"concat=n={len(SEGS)}:v=0:a=1[out]"
    out = T / "narration-v2.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc, "-map", "[out]", str(out)], check=True)
    print(f"{out} {t:.2f} s")
    for ln, a, b in rows:
        print(f"{ln} {a:7.2f} {b:7.2f} {b - a:5.2f}")


if __name__ == "__main__":
    main()
