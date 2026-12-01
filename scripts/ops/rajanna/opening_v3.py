"""Opening test v3: C1 untying (wide, knot loosens, cover still on), boy, O3 hold, O4 brief,
the hungry old man, title. About 7.9 s. The fiction label never appears on video."""
import subprocess, shutil, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import opening_test as ot

EP = ot.EP
TMP = ot.OUT / "tmp3"
shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir(parents=True)
ot.TMP = TMP
FPS = ot.FPS

C1 = EP / "clips/C1.mp4"
C1_IN, C1_LEN = 0.45, 1.75          # fingers on the knot, string pulled loose; cut before the cloth lifts (~2.55 s)
SON = EP / "voice-test/son.mp3"
SPLIT = 0.87                        # inside the take's pause after "బాపూ…"
P1_AT, P2_AT = 0.25, C1_LEN         # "బాపూ…" over the wide; "అది వేములాడ రాజన్నకు గదా!" from the cut to the boy

def clip_frames():
    d = TMP / "c1"; d.mkdir()
    subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{C1_IN}", "-t", f"{C1_LEN}", "-i", str(C1),
                    "-vf", f"fps={FPS},scale=1920:1080:flags=lanczos", "-q:v", "2", str(d / "%04d.jpg")], check=True)
    # gentle push to 1.2x so the string being drawn out reads better; old man, pot, Ramayya and boy stay in frame
    from PIL import Image
    fs = sorted(d.glob("*.jpg")); n = len(fs)
    for i, f in enumerate(fs):
        t = i / max(n - 1, 1); t = t * t * (3 - 2 * t)
        w = 1920 + (1600 - 1920) * t; cx = 960 + (980 - 960) * t; cy = 540 + (600 - 540) * t
        h = w * 9 / 16; x0 = min(max(cx - w / 2, 0), 1920 - w); y0 = min(max(cy - h / 2, 0), 1080 - h)
        Image.open(f).crop((x0, y0, x0 + w, y0 + h)).resize((1920, 1080), Image.LANCZOS).save(f, quality=92)
    return d

def main():
    parts = [clip_frames()]
    parts.append(ot.frames("O2-v2.png", 2.65, (1376, 768, 2752), (1750, 760, 2000), "o2"))
    parts.append(ot.frames("O3-v2.png", 0.70, (1500, 700, 1900), (1520, 690, 1750), "o3"))
    parts.append(ot.frames("O4-v2.png", 0.80, (1550, 740, 2300), (1560, 720, 2150), "o4"))
    parts.append(ot.frames("O1-v2.png", 0.80, (900, 900, 1500), (860, 880, 1350), "oldman"))
    parts.append(ot.card(ot.TITLE[0], 1.20, ot.TITLE[2], ot.TITLE[3], "title"))
    seq = TMP / "seq"; seq.mkdir()
    i = 0; cuts = []
    for d in parts:
        cuts.append(i / FPS)
        for f in sorted(d.glob("*.jpg")):
            (seq / f"{i:05d}.jpg").symlink_to(f); i += 1
    dur = i / FPS
    pic_end = cuts[-1]
    out = ot.OUT / "opening-test-v3.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(FPS), "-i", str(seq / "%05d.jpg"),
        "-i", str(SON), "-i", str(SON),
        "-f", "lavfi", "-t", f"{pic_end:.2f}", "-i", "anoisesrc=color=brown:amplitude=0.6:sample_rate=48000",
        "-filter_complex",
        f"[1:a]atrim=0:{SPLIT},asetpts=PTS-STARTPTS,adelay={int(P1_AT*1000)}|{int(P1_AT*1000)},apad[a1];"
        f"[2:a]atrim={SPLIT},asetpts=PTS-STARTPTS,adelay={int(P2_AT*1000)}|{int(P2_AT*1000)},apad[a2];"
        f"[3:a]lowpass=f=500,volume=0.05,afade=t=out:st={pic_end-0.3:.2f}:d=0.3,apad[n];"
        f"[a1][a2][n]amix=inputs=3:normalize=0,atrim=0:{dur:.2f}[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{dur:.2f}", str(out)], check=True)
    print(out, f"{dur:.2f}s", "cuts", [round(c, 2) for c in cuts])

if __name__ == "__main__":
    main()
