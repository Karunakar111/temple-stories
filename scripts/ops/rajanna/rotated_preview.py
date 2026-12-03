"""Preview of two Instagram layouts for Rajanna (first 35 s): A = the 16:9 film turned 90 degrees to fill the 9:16 frame
(viewers turn the phone to watch full screen), subtitles inside the film frame; B = 16:9 on plain black with subtitles below."""
import json, subprocess, sys, pathlib
from PIL import Image
EP = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam"; RC = EP / "rough-cut"; REL = EP / "release"
FPS = 25; T0, DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0, float(sys.argv[2]) if len(sys.argv) > 2 else 35.0
full = len(sys.argv) > 3 and sys.argv[3] == "full"
caps = json.load(open(REL / "igcap/cues.json")); capim = {p: Image.open(EP / p) for _, _, p in caps}
def cap_at(t):
    for a, b, p in caps:
        if a <= t < b: return capim[p]
def run(layout, out):
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                           "-ss", str(T0), "-t", str(DUR), "-i", str(RC / "mix-v8.wav"), "-map", "0:v", "-map", "1:a",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                           "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-t", str(DUR), str(out)], stdin=subprocess.PIPE)
    for k in range(int(DUR * FPS)):
        t = T0 + k / FPS; n = int(round(t * FPS)) + 1
        fr = Image.open(RC / f"tmp8/seq/{min(n, 4458):06d}.jpg").convert("RGB"); c = cap_at(t)
        if layout == "A":
            if c: fr.paste(c, (420, 815), c)                            # subtitles low in the film frame
            img = fr.rotate(-90, expand=True)                            # top of the picture to the right: turn the phone to the left
        else:
            img = Image.new("RGB", (1080, 1920), (0, 0, 0)); img.paste(fr.resize((1080, 608), Image.LANCZOS), (0, 656))
            if c: img.paste(c, (0, 1290), c)
        ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait(); print(out)
if full: run("A", REL / "rajanna-annam-instagram-rotated.mp4"); run("B", REL / "rajanna-annam-instagram-black.mp4")
else:
    run("A", REL / "preview-rotated.mp4"); run("B", REL / "preview-black-bars.mp4")
