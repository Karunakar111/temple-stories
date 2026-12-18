"""Motion test composite over the raw Kling clip.

Kling lit the diyas itself (flames floating mid-bowl) and drifted the camera, so instead of
overlaying a fixed lamp map this pass:
  1. tracks the foreground diya and replaces Kling's mid-bowl flame with our flame on the wick tip,
     igniting on the exact frame his foot plants (frame 72, 3.00 s);
  2. detects every remaining flame each frame and adds the light it should throw:
     warm relight on stone, bowls, his face and clothes, and golden streaks on the wet stone;
  3. keeps contrast: no bloom pass, small halo only.
"""
import os, subprocess, sys, math
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "kling-raw.mp4")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "motion-test-composite.mp4")
FR = os.environ.get("FRAMES", "/tmp/lc"); os.makedirs(FR, exist_ok=True)
ONLY = os.environ.get("ONLY")
IGNITE = int(os.environ.get("IGNITE", "72"))
GAIN = float(os.environ.get("GAIN", "0.6"))
HALO = float(os.environ.get("HALO", "0.2"))
OURW = float(os.environ.get("OURW", "1.0"))

sys.path.insert(0, HERE)
from lamp_composite import flame_sprite, ease

cap = cv2.VideoCapture(RAW)
fps = cap.get(cv2.CAP_PROP_FPS)
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
H, W = frames[0].shape[:2]
q = 4; qw, qh = W // q, H // q

# ---- track the foreground diya's wick (template on frame 0, wick stick + rim) ----
WX, WY = 497, 1552                    # wick tip in frame 0
tx0, ty0, tx1, ty1 = 360, 1540, 560, 1700
tmpl = cv2.cvtColor(frames[0][ty0:ty1, tx0:tx1], cv2.COLOR_BGR2GRAY)
track = []
for f in frames:
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    sx0, sy0 = tx0 - 40, ty0 - 40
    win = g[sy0:ty1 + 40, sx0:tx1 + 40]
    r = cv2.matchTemplate(win, tmpl, cv2.TM_CCOEFF_NORMED)
    _, _, _, mx = cv2.minMaxLoc(r)
    track.append((mx[0] - 40, mx[1] - 40))
tr = np.array(track, np.float32)
k = np.ones(5, np.float32) / 5                      # smooth jitter
tr = np.stack([np.convolve(np.pad(tr[:, i], 2, mode='edge'), k, 'valid') for i in range(2)], 1)

FG_BOX = (0, 1380, 560, 1800)                         # where Kling's foreground flame lives


def flame_mask(img):
    b, g, r = [img[..., i].astype(np.int16) for i in range(3)]
    m = ((r > 225) & (g > 140) & (r - b > 55)) | ((r > 245) & (g > 235) & (b > 170))   # skirt | white core
    m[: int(0.24 * H)] = False                         # temple windows are not diyas
    m = m.astype(np.uint8) * 255
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))


sel = set(int(v) for v in ONLY.split(",")) if ONLY else None
warm_mul = np.array([0.32, 0.64, 1.0], np.float32)
for fi, fr in enumerate(frames):
    if sel is not None and fi not in sel: continue
    t = fi / fps
    img = fr.copy()
    dx, dy = tr[fi]
    wx, wy = WX + dx, WY + dy
    fm = flame_mask(fr)

    # 1. remove Kling's mid-bowl flame on the foreground diya
    x0, y0, x1, y1 = FG_BOX
    kf = np.zeros_like(fm); kf[y0:y1, x0:x1] = fm[y0:y1, x0:x1]
    kf[int(wy) - 60:int(wy) + 40, int(wx) - 40:int(wx) + 40] = 0     # never touch the wick tip
    if kf.any():
        # remove the flame and its bright pool, but only inside the bowl's interior (rim untouched);
        # fill each row by interpolating between the clean interior pixels on either side
        interior = np.zeros_like(fm)
        cv2.ellipse(interior, (int(262 + dx), int(1628 + dy)), (196, 68), 0, 0, 360, 255, -1)
        core = cv2.bitwise_and(kf, interior)
        ys_, xs_ = np.where(core > 0)
        rm = np.zeros_like(fm)
        if len(xs_):
            cxe = int(np.median(xs_))
            cv2.ellipse(rm, (cxe, int(1628 + dy)), (int((xs_.max() - xs_.min()) / 2 + 55), 80), 0, 0, 360, 255, -1)
            rm = cv2.bitwise_and(rm, interior)
            yy, xx = np.where(rm > 0)
            for y in np.unique(yy):
                row = np.where(rm[y] > 0)[0]
                xl, xr = row.min() - 3, row.max() + 3
                if xl < 0 or xr >= W: continue
                cl = img[y, max(0, xl - 4):xl + 1].astype(np.float32).mean(0)
                cr = img[y, xr:xr + 5].astype(np.float32).mean(0)
                w_ = np.linspace(0, 1, row.max() - row.min() + 1)[:, None]
                img[y, row.min():row.max() + 1] = (cl * (1 - w_) + cr * w_).astype(np.uint8)
            sm = cv2.GaussianBlur(img, (0, 0), 3)
            a = cv2.GaussianBlur(rm.astype(np.float32) / 255, (0, 0), 3)[..., None]
            img = (img * (1 - a) + sm * a).astype(np.uint8)
        fm = cv2.bitwise_and(fm, cv2.bitwise_not(cv2.dilate(rm, np.ones((9, 9), np.uint8))))
        fm = cv2.bitwise_and(fm, cv2.bitwise_not(kf))

    # 2. our flame on the wick, igniting at foot contact
    dt = (fi - IGNITE) / fps
    I = 0.0
    if dt >= 0:
        I = ease(dt / 0.25) * (1 + 0.15 * math.exp(-((dt - 0.22) / 0.1) ** 2))
        I *= 1 + 0.04 * math.sin(t * 13.1) + 0.03 * math.sin(t * 23.7)
    our = np.zeros((qh, qw), np.float32)
    if I > 0:
        our[int(wy / q) - 8:int(wy / q), int(wx / q) - 2:int(wx / q) + 3] = 255 * I * OURW

    # 3. light from every flame
    fq = cv2.resize(fm, (qw, qh), interpolation=cv2.INTER_AREA).astype(np.float32) + our
    near = cv2.GaussianBlur(fq, (0, 0), sigmaX=10, sigmaY=6)
    far = cv2.GaussianBlur(fq, (0, 0), sigmaX=34, sigmaY=20)
    Lq = GAIN * (near * 0.055 + far * 0.10)
    Lq = Lq / (1 + Lq * 0.6)                              # soft shoulder: no blow-outs
    streak = cv2.GaussianBlur(fq, (0, 0), sigmaX=1.6, sigmaY=14)
    streak = np.roll(streak, 12, axis=0) * 0.06 * GAIN
    L = cv2.resize(Lq, (W, H), interpolation=cv2.INTER_LINEAR)
    S = cv2.resize(streak, (W, H), interpolation=cv2.INTER_LINEAR)
    lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    wet = np.clip((lum - cv2.GaussianBlur(lum, (0, 0), 6)) / 14.0, 0, 1) * 0.8 + 0.2
    keep = 1 - cv2.GaussianBlur((fm > 0).astype(np.float32), (0, 0), 2)   # don't relight the flames themselves
    keep *= np.clip(1 - lum / 210.0, 0, 1) ** 1.5                          # already-bright pixels stay put: no blow-outs
    f32 = img.astype(np.float32)
    lm = (L * keep)[..., None]
    f32 = f32 * (1 + 2.0 * lm * warm_mul) + lm * np.array([6, 30, 70], np.float32)
    f32 += (S * wet * keep)[..., None] * np.array([30, 120, 235], np.float32)

    # 4. draw our flame last, with a small warm halo
    if I > 0:
        h = 118 * min(1.0, 0.35 + 0.65 * I)
        rgb, a, axp, ayp = flame_sprite(h, t, 0)
        fx0, fy0 = int(round(wx - axp)), int(round(wy - ayp))
        hh, ww = a.shape
        cx0, cy0 = max(0, fx0), max(0, fy0); cx1, cy1 = min(W, fx0 + ww), min(H, fy0 + hh)
        sa = a[cy0 - fy0:cy1 - fy0, cx0 - fx0:cx1 - fx0] * min(1.0, I)
        reg = f32[cy0:cy1, cx0:cx1]
        reg[:] = reg * (1 - sa[..., None]) + rgb[cy0 - fy0:cy1 - fy0, cx0 - fx0:cx1 - fx0] * sa[..., None]
        hr = int(h * (1.5 if HALO >= 0.2 else 0.9))
        gy, gx = np.mgrid[max(0, int(wy - h) - hr):min(H, int(wy) + hr), max(0, int(wx) - hr):min(W, int(wx) + hr)].astype(np.float32)
        halo = np.exp(-((gx - wx) ** 2 + (gy - (wy - 0.45 * h)) ** 2) / (0.9 * hr) ** 2) * HALO * min(1, I)
        f32[int(gy[0, 0]):int(gy[-1, 0]) + 1, int(gx[0, 0]):int(gx[0, -1]) + 1] += halo[..., None] * np.array([40, 140, 255], np.float32)
    out = np.clip(f32, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(FR, f"f{fi:04d}.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 95])

if sel is None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(FR, "f%04d.jpg"),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], check=True)
    print("wrote", OUT)
