"""Rough cut v1 of రాజన్నకు పెట్టిన అన్నం (16:9, 25 fps).

Pictures follow timing-v2 (word-accurate cuts); voice is the measured recording placed by
timing-v1.json; temporary room tone only (no music). The fiction label never appears on video.
"""
import json, shutil, subprocess, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[3]
EP = ROOT / "episodes/ep-rajanna-annam"
ST, CL, REC = EP / "stills", EP / "clips", EP / "recording"
OUT = EP / "rough-cut"; OUT.mkdir(exist_ok=True)
TMP = OUT / "tmp"; shutil.rmtree(TMP, ignore_errors=True); TMP.mkdir()
FPS, W, H = 25, 1920, 1080
T = json.load(open(EP / "timing-v1.json"))
EV = {}
for e in T["events"]:
    if e["kind"] == "say": EV.setdefault(e["take"], []).append(e)
def at(take, t=0.0, i=0):            # film time of a moment inside a placed take
    e = EV[take][i]; return e["at"] + t - e["src_in"]
NG_CHETULU = float(sys.argv[1]) if len(sys.argv) > 1 else 8.85

# (start, kind, source, options)  kind: open | black | still | clip | card
S = [
 (0.00, "open", "opening-test/opening-test-v3.mp4", {}),
 (7.16, "black", None, {}),
 (at("NA", 1.49), "still", "V1-fix", {}),
 (at("NA", 4.95), "still", "V2", {}),
 (at("NB"), "still", "V3-fix", {"zoom": 1.10}),
 (at("NC", 0.0), "still", "H1-fix", {}),
 (at("NC", 1.15), "still", "H2-fix", {}),
 (at("NC", 3.60), "still", "H3", {}),
 (at("NC", 5.74, 1), "still", "K1-fix", {}),
 (at("NC", 8.60, 1), "still", "K2", {"zoom": 1.10}),
 (at("NC", 15.82, 2), "still", "D1", {}),
 (at("ND"), "still", "T4", {}),
 (at("ND", 4.80), "still", "T5", {}),
 (at("O01"), "still", "T6", {}),
 (at("NE", 0.00), "still", "T7", {}),
 (at("NE", 3.12), "clip", "C2.mp4", {"in": 0.0, "out": 5.0}),
 (at("NE", 9.20), "clip", "C3.mp4", {"in": 0.0, "out": 3.52}),
 (at("NE", 12.72), "still", "T9b", {}),
 (at("NE", 14.29), "still", "T5", {"zoom": 1.12}),
 (at("NE", 18.40), "still", "T10p-from-T4", {"zoom": 1.08}),
 (at("NE", 22.76), "still", "T10", {}),
 (at("NE", 25.64), "still", "O1-v2", {}),
 (at("NE", 26.49) , "still", "O3-v2", {"zoom": 1.10}),
 (at("S00-opening-reuse", 1.18), "still", "O2-v2", {}),
 (at("S00-opening-reuse", 3.40), "still", "O4-v2", {}),
 (at("R02"), "still", "T10d", {}),
 (at("R02", 5.33), "clip", "C1.mp4", {"in": 0.0, "out": 5.04}),
 (at("NF"), "still", "T11", {}),
 (at("R03", 3.85), "still", "T12", {"zoom": 1.12}),
 (at("NG"), "still", "E1-fix", {}),
 (at("NG", 3.85), "still", "E2-fix", {}),
 (at("NG", 8.10), "still", "E1-push", {"zoom": 1.15}),
 (at("NG", NG_CHETULU), "still", "E3b", {}),
 (at("NH"), "still", "N1", {}),
 (at("NH", 6.54) + 0.05, "still", "N2", {"zoom": 1.12}),
 (at("NI") - 0.0, "clip", "C4.mp4", {"in": 2.8, "out": 5.0}),
 (at("NI", 2.19), "still", "W1", {}),
 (at("R05"), "still", "W2-fix", {}),
 (at("NJ"), "still", "W3", {}),
 (at("NK", 0.0), "still", "W4", {}),
 (at("NK", 1.86, 1), "still", "R1", {}),
 (at("NL"), "still", "R2-fix", {}),
 (at("R07", 6.55), "clip", "C5.mp4", {"in": 0.0, "out": 3.5, "speed": 0.7}),
 (T["total"] - 3.0, "card", "రాజన్నకు పెట్టిన అన్నం", {}),
]
END = T["total"]
FONT = ROOT / "assets/fonts/NotoSansTelugu_700Bold.ttf"

def fit(im):  # cover-crop to 16:9 and scale to 110% of the frame for headroom
    w, h = im.size; tw = round(h * 16 / 9)
    if tw <= w: x = (w - tw) // 2; im = im.crop((x, 0, x + tw, h))
    else: th = round(w * 9 / 16); y = (h - th) // 2; im = im.crop((0, y, w, y + th))
    return im.resize((round(W * 1.15), round(H * 1.15)), Image.LANCZOS)

def still_frames(name, n, zoom, d):
    base = fit(Image.open(ST / f"{name}.png").convert("RGB")); bw, bh = base.size
    z0, z1 = 1.0, zoom
    for i in range(n):
        t = i / max(n - 1, 1); t = t * t * (3 - 2 * t)
        z = z0 + (z1 - z0) * t
        cw, ch = bw / 1.15 / z * 1.0, bh / 1.15 / z * 1.0
        cw, ch = min(bw, W * 1.15 / z), min(bh, H * 1.15 / z)
        x, y = (bw - cw) / 2, (bh - ch) / 2
        base.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR).save(d / f"{i:05d}.jpg", quality=90)

def video_frames(path, t_in, n, d, speed=1.0, src_out=None):
    vf = f"setpts=PTS/{speed}," if speed != 1.0 else ""
    vf += f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    args = ["ffmpeg", "-v", "error", "-ss", f"{t_in}"]
    if src_out is not None: args += ["-t", f"{src_out - t_in}"]
    subprocess.run(args + ["-i", str(path), "-vf", vf, "-q:v", "3", str(d / "%05d.jpg")], check=True)
    got = sorted(d.glob("*.jpg"))
    for i in range(len(got), n):                    # hold the last frame if the shot runs longer
        shutil.copy(got[-1], d / f"{i+1:05d}.jpg")
    for f in sorted(d.glob("*.jpg"))[n:]: f.unlink()

def card_frames(text, n, d):
    f = ImageFont.truetype(str(FONT), 92, layout_engine=ImageFont.Layout.RAQM)
    for i in range(n):
        a = max(0.0, min(1.0, i / 8, (n - 1 - i) / 10)); c = int(235 * a)
        im = Image.new("RGB", (W, H)); ImageDraw.Draw(im).text((W / 2, H / 2), text, font=f, fill=(c, int(c * .86), int(c * .6)), anchor="mm")
        im.save(d / f"{i:05d}.jpg", quality=90)

seq = TMP / "seq"; seq.mkdir(); k = 0; cuts = []
for j, (t0, kind, src, o) in enumerate(S):
    t1 = S[j + 1][0] if j + 1 < len(S) else END
    f0, f1 = round(t0 * FPS), round(t1 * FPS); n = f1 - f0
    assert n > 0, (src, t0, t1)
    d = TMP / f"s{j:02d}"; d.mkdir()
    if kind == "open": video_frames(EP / src, 0, n, d)
    elif kind == "black":
        for i in range(n): Image.new("RGB", (W, H)).save(d / f"{i:05d}.jpg")
    elif kind == "still": still_frames(src, n, o.get("zoom", 1.06), d)
    elif kind == "clip": video_frames(CL / src, o["in"], n, d, o.get("speed", 1.0), o["out"])
    elif kind == "card": card_frames(src, n, d)
    for f in sorted(d.glob("*.jpg")):
        (seq / f"{k:06d}.jpg").symlink_to(f); k += 1
    cuts.append((round(t0, 2), round(t1 - t0, 2), kind, src))

# audio: the locked opening's own track for 0 to 7.16 s, then every placed take; dream echo; faint room tone
inputs = ["-i", str(EP / "opening-test/opening-test-v3.mp4")]; filt = ["[1:a]atrim=0:7.16,asetpts=PTS-STARTPTS[o]"]; labels = ["[o]"]; n_in = 2   # input 0 is the picture sequence
for e in T["events"]:
    if e["kind"] != "say": continue
    inputs += ["-i", str(REC / f"{e['take']}.mp3")]
    fx = ",apad=pad_dur=1.2,aecho=0.8:0.6:180|360:0.28|0.14" if e["take"].startswith("O04") else ""
    ms = int(e["at"] * 1000)
    filt.append(f"[{n_in}:a]atrim={e['src_in']}:{e['src_out']},asetpts=PTS-STARTPTS{fx},adelay={ms}|{ms},aresample=48000,aformat=channel_layouts=mono[v{n_in}]")
    labels.append(f"[v{n_in}]"); n_in += 1
inputs += ["-f", "lavfi", "-t", f"{END}", "-i", "anoisesrc=color=brown:amplitude=0.5:sample_rate=48000"]
filt.append(f"[{n_in}:a]lowpass=f=450,volume=0.035,aformat=channel_layouts=mono[n]"); labels.append("[n]")
filt[0] = filt[0].replace("[o]", ",aresample=48000,aformat=channel_layouts=mono[o]")
filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{END},loudnorm=I=-16:TP=-1.5:LRA=11[a]")
out = OUT / "rajanna-rough-cut-v1.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(seq / "%06d.jpg"), *inputs,
                "-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[a]",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{END}", str(out)], check=True)
json.dump(cuts, open(OUT / "cuts-v1.json", "w"), ensure_ascii=False, indent=1)
print(out, k / FPS, "s,", len(cuts), "shots")
