"""Kanne Swami motion test: light the path's diyas over the Kling clip.
Our engine owns ignition timing; the AI clip only owns the character's performance.

Inputs : raw Kling mp4, boy matte mp4 (background remover output, optional), start frame (for the wet-stone map).
Output : composited mp4 (no audio, no captions).
"""
import json, math, os, subprocess, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = sys.argv[1] if __name__ == "__main__" else None
MATTE = sys.argv[2] if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] != "-" else None
OUTMP4 = sys.argv[3] if __name__ == "__main__" and len(sys.argv) > 3 else os.path.join(HERE, "motion-test-composite.mp4")
T_CONTACT = float(os.environ.get("T_CONTACT", "3.0"))
FRAMES_DIR = os.environ.get("FRAMES", "/tmp/lampframes")
ONLY = os.environ.get("ONLY")              # comma list of frame indices to render (stills check)
os.makedirs(FRAMES_DIR, exist_ok=True)

SRC_W, SRC_H = 1536, 2752                  # start-frame coordinates the lamp map was measured in

# wick tip (x, y) in start-frame px, bowl width px, role
LAMPS = [
    (873, 1888, 312, "foot"),              # the diya beside his foot: ignites at foot contact
    (712, 2206, 650, "fg"),                # big foreground diya
    (1330, 1484, 165, "right"),
    (912, 1553, 130, "path"), (742, 1448, 145, "path"), (497, 1372, 120, "path"),
    (797, 1335, 100, "path"), (622, 1302, 95, "path"), (302, 1318, 105, "path"),
    (497, 1272, 85, "path"), (183, 1285, 90, "path"), (478, 1246, 80, "path"),
    (100, 1244, 75, "path"), (408, 1214, 70, "path"), (92, 1218, 70, "path"),
    (133, 1188, 65, "path"), (418, 1186, 60, "path"), (192, 1170, 60, "path"),
    # terrace diyas toward the temple (flame at bowl centre)
    (445, 1136, 42, "terrace"), (292, 1082, 40, "terrace"), (545, 1062, 40, "terrace"),
    (422, 1031, 38, "terrace"), (657, 1012, 40, "terrace"), (18, 963, 38, "terrace"),
    (225, 963, 38, "terrace"), (445, 962, 38, "terrace"), (588, 959, 38, "terrace"),
    (755, 962, 38, "terrace"), (15, 864, 32, "terrace"), (210, 866, 32, "terrace"),
    (400, 866, 32, "terrace"), (635, 869, 32, "terrace"), (830, 852, 32, "terrace"),
    (110, 737, 28, "terrace"), (305, 735, 28, "terrace"), (478, 735, 28, "terrace"),
    (655, 737, 28, "terrace"),
]


def ignition_times():
    t = []
    path = [l for l in LAMPS if l[3] == "path"]
    ys = sorted({l[1] for l in path}, reverse=True)
    for l in LAMPS:
        x, y, s, role = l
        if role == "foot": t.append(T_CONTACT)
        elif role == "fg": t.append(T_CONTACT + 0.32)
        elif role == "right": t.append(T_CONTACT + 0.55)
        elif role == "path":
            # travelling wave: nearest first, reaching the far end of the path by ~5.0 s
            k = (1553 - y) / (1553 - 1170)
            t.append(T_CONTACT + 0.75 + k * (5.0 - T_CONTACT - 0.75))
        else:
            k = (1136 - y) / (1136 - 735)
            t.append(4.75 + k * 0.55)
    return t


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def intensity(i, t, t_on):
    """0 before ignition, a quick catch with a small flare, then a gentle flicker."""
    dt = t - t_on
    if dt <= 0: return 0.0
    catch = ease(dt / 0.22)
    flare = 1.0 + 0.18 * math.exp(-((dt - 0.20) / 0.10) ** 2)
    ph = i * 1.7
    flick = 1.0 + 0.045 * math.sin(t * 13.1 + ph) + 0.03 * math.sin(t * 23.7 + 2 * ph) + 0.02 * math.sin(t * 5.3 + 3 * ph)
    return catch * flare * flick


def flame_sprite(h, t, i, glow=True):
    """Procedural diya flame: teardrop with white-yellow core, orange skirt, faint blue root.
    Returns (rgb float32 BGR 0..255, alpha 0..1, anchor_x, anchor_y) at 1x."""
    ss = 3                                     # supersample
    H = max(6, int(h * 1.9)); W = max(6, int(h * 1.3))
    cw, ch = W * ss, H * ss
    ax, ay = cw // 2, int(ch * 0.82)           # wick point in the sprite
    ph = i * 2.3
    sway = 0.08 * h * ss * (math.sin(t * 7.3 + ph) * 0.6 + math.sin(t * 15.1 + ph) * 0.4)
    stretch = 1.0 + 0.07 * math.sin(t * 11.0 + ph) + 0.04 * math.sin(t * 19.0 + 1.3 * ph)
    hh = h * ss * stretch

    def tear(scale, yshift=0.0):
        pts = []
        n = 40
        for k in range(n + 1):                 # right side bottom->tip, then left side tip->bottom
            s = k / n
            w = 0.25 * h * ss * scale * math.sin(math.pi * min(1, s ** 0.55)) * (1 - s) ** 0.35
            y = ay - s * hh * scale + yshift * h * ss
            x = ax + sway * s ** 1.6 + w
            pts.append((x, y))
        for k in range(n, -1, -1):
            s = k / n
            w = 0.25 * h * ss * scale * math.sin(math.pi * min(1, s ** 0.55)) * (1 - s) ** 0.35
            y = ay - s * hh * scale + yshift * h * ss
            x = ax + sway * s ** 1.6 - w
            pts.append((x, y))
        return np.array(pts, np.float32)

    rgb = np.zeros((ch, cw, 3), np.float32); a = np.zeros((ch, cw), np.float32)

    def layer(poly, color, alpha, blur):
        m = np.zeros((ch, cw), np.uint8)
        cv2.fillPoly(m, [np.round(poly * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2)
        m = m.astype(np.float32) / 255
        if blur > 0: m = cv2.GaussianBlur(m, (0, 0), blur * ss)
        m *= alpha
        rgb[:] = rgb * (1 - m[..., None]) + np.array(color, np.float32) * m[..., None]
        a[:] = a + m * (1 - a)

    layer(tear(1.00), (20, 95, 235), 0.9, 0.05 * h)          # orange skirt (BGR)
    layer(tear(0.80, 0.03), (60, 190, 255), 1.0, 0.035 * h)   # yellow
    layer(tear(0.52, 0.05), (225, 250, 255), 1.0, 0.025 * h)   # white-hot core
    root = np.zeros((ch, cw), np.float32)
    cv2.ellipse(root, (ax, int(ay - 0.06 * h * ss)), (max(1, int(0.12 * h * ss)), max(1, int(0.07 * h * ss))), 0, 0, 360, 0.45, -1)
    root = cv2.GaussianBlur(root, (0, 0), 0.05 * h * ss + 0.5)
    rgb[:] = rgb * (1 - root[..., None]) + np.array((255, 140, 70), np.float32) * root[..., None]
    a[:] = np.maximum(a, root)
    rgb = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_AREA)
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    return rgb, a, W // 2, int(H * 0.82)


def main():
    cap = cv2.VideoCapture(RAW)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    vw, vh = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    sx, sy = vw / SRC_W, vh / SRC_H
    mcap = cv2.VideoCapture(MATTE) if MATTE else None
    q = 4                                                   # light maps at quarter res
    qw, qh = vw // q, vh // q

    # wet-stone reflectivity from the start frame (bright specks on wet stone)
    sf = cv2.resize(cv2.imread(os.path.join(HERE, "start-frame.png")), (vw, vh), interpolation=cv2.INTER_AREA)
    lum = cv2.cvtColor(sf, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hp = np.clip((lum - cv2.GaussianBlur(lum, (0, 0), 9)) / 18.0, 0, 1)
    wet = np.clip(0.25 + 0.9 * hp + 0.4 * np.clip((lum - 40) / 60, 0, 1), 0, 1.2)
    wet[: int(0.36 * vh)] *= 0.3                            # little reflection up on the terraces

    lamps = [(x * sx, y * sy, b * sx, r) for x, y, b, r in LAMPS]
    t_on = ignition_times()
    yy, xx = np.mgrid[0:qh, 0:qw].astype(np.float32)
    G, Rf, Bf = [], [], []
    for x, y, b, role in lamps:
        fh = b * (0.30 if role not in ("terrace",) else 0.36)
        bx, by = x / q, (y + 0.22 * b) / q                  # light source sits in the bowl
        dx, dy = xx - bx, (yy - by) / 0.45                  # ground plane foreshortening
        d = np.sqrt(dx * dx + dy * dy)
        R = 5.5 * b / q
        g = np.exp(-(d / R) ** 2) * (1.0 / (1.0 + (d / (0.6 * b / q)) ** 2) * 0.6 + 0.4)
        G.append(g.astype(np.float32))
        # reflection streak on the wet stone just in front of the bowl
        rx, ry = x / q, (y + 0.65 * b) / q
        r = np.exp(-((xx - rx) / (0.16 * b / q + 0.6)) ** 2 - ((yy - ry) / (0.9 * b / q + 0.6)) ** 2)
        Rf.append(r.astype(np.float32))
        # broad light that reaches the boy
        d2 = np.sqrt((xx - bx) ** 2 + (yy - by) ** 2)
        Bf.append(np.exp(-(d2 / (9.0 * b / q)) ** 2).astype(np.float32))

    warm_mul = np.array([0.30, 0.62, 1.0], np.float32)       # BGR tint of diya light
    warm_add = np.array([10, 48, 110], np.float32)
    sel = set(int(v) for v in ONLY.split(",")) if ONLY else None
    foot_x, foot_y = lamps[0][0], lamps[0][1]
    for f in range(n):
        ok, fr = cap.read()
        if not ok: break
        mt = None
        if mcap is not None:
            okm, mf = mcap.read()
            if okm:
                mt = cv2.cvtColor(mf, cv2.COLOR_BGR2GRAY) if mf.ndim == 3 else mf
                mt = cv2.resize(mt, (vw, vh)).astype(np.float32) / 255
        if sel is not None and f not in sel: continue
        t = f / fps
        I = [intensity(i, t, t_on[i]) for i in range(len(lamps))]
        L = np.zeros((qh, qw), np.float32); RF = np.zeros_like(L); BL = np.zeros_like(L)
        for i, v in enumerate(I):
            if v <= 0: continue
            L += v * G[i]; RF += v * Rf[i]; BL += v * Bf[i]
        boy = np.zeros((vh, vw), np.float32) if mt is None else mt
        # the boy's own shadow from the foot diya, thrown away from it across the stone
        if I[0] > 0 and mt is not None:
            mq = cv2.resize(boy, (qw, qh), interpolation=cv2.INTER_AREA)
            ys = np.where(mq.max(1) > 0.5)[0]
            if len(ys):
                yf = float(ys.max())
                fx = foot_x / q
                M = np.float32([[1, -0.85 * np.sign(fx - qw * 0.6) * -1, 0], [0, -0.22, 0]])
                M[0, 2] = -M[0, 1] * yf; M[1, 2] = yf * 1.22
                sh = cv2.warpAffine(mq, M, (qw, qh))
                sh = cv2.GaussianBlur(sh, (0, 0), 6) * (1 - mq)
                L -= I[0] * G[0] * 0.8 * np.clip(sh, 0, 1)
        L = np.clip(L, 0, 3)
        Lf = cv2.resize(L, (vw, vh), interpolation=cv2.INTER_LINEAR)
        RFf = cv2.resize(RF, (vw, vh), interpolation=cv2.INTER_LINEAR) * wet
        BLf = cv2.resize(np.clip(BL, 0, 2), (vw, vh), interpolation=cv2.INTER_LINEAR)
        img = fr.astype(np.float32)
        bg = 1 - boy
        # ground and walls: relight the existing texture, then a little warm bounce
        lightm = (Lf * bg)[..., None]
        img = img * (1 + 2.4 * lightm * warm_mul) + lightm * warm_add * 0.35
        img += (RFf * bg)[..., None] * np.array([18, 95, 210], np.float32) * 0.55
        # the boy: warm key from below-left, stronger on the edge facing the lamps
        if mt is not None and BLf.max() > 0:
            edge = np.clip(boy - cv2.warpAffine(boy, np.float32([[1, 0, -14 * sx / 0.703], [0, 1, 0]]), (vw, vh)), 0, 1)
            edge = cv2.GaussianBlur(edge, (0, 0), 4)
            k = (BLf * (0.55 + 1.2 * edge))[..., None] * boy[..., None]
            img = img * (1 + 1.5 * k * warm_mul) + k * warm_add * 0.25
        # flames (behind the boy except the foreground diya)
        for i, (x, y, b, role) in enumerate(lamps):
            v = I[i]
            if v <= 0: continue
            h = b * (0.30 if role != "terrace" else 0.36) * (0.35 + 0.65 * min(1, v))
            if h < 2: continue
            rgb, a, axp, ayp = flame_sprite(h, t, i)
            x0, y0 = int(round(x - axp)), int(round(y - ayp))
            x1, y1 = x0 + rgb.shape[1], y0 + rgb.shape[0]
            cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(vw, x1), min(vh, y1)
            if cx1 <= cx0 or cy1 <= cy0: continue
            sa = a[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] * min(1.0, v)
            if role != "fg":
                sa = sa * (1 - boy[cy0:cy1, cx0:cx1])
            reg = img[cy0:cy1, cx0:cx1]
            reg[:] = reg * (1 - sa[..., None]) + rgb[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] * sa[..., None]
            # restrained halo: a soft warm haze, no bloom blow-out
            hr = int(h * 1.6)
            gx0, gy0, gx1, gy1 = max(0, int(x - hr)), max(0, int(y - 0.5 * h - hr)), min(vw, int(x + hr)), min(vh, int(y - 0.5 * h + hr))
            if gx1 > gx0 and gy1 > gy0:
                gy, gx = np.mgrid[gy0:gy1, gx0:gx1].astype(np.float32)
                halo = np.exp(-(((gx - x) ** 2 + (gy - (y - 0.45 * h)) ** 2) / (0.9 * hr) ** 2)) * 0.22 * min(1, v)
                if role != "fg": halo *= (1 - boy[gy0:gy1, gx0:gx1])
                img[gy0:gy1, gx0:gx1] += halo[..., None] * np.array([40, 140, 255], np.float32)
        img = np.clip(img, 0, 255).astype(np.uint8)
        # subtle push-in over the whole shot (camera was locked in generation)
        s = 1.0 + 0.035 * ease(t / (n / fps))
        cxp, cyp = 0.56 * vw, 0.47 * vh
        A = np.float32([[s, 0, cxp - s * cxp], [0, s, cyp - s * cyp]])
        img = cv2.warpAffine(img, A, (vw, vh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        cv2.imwrite(os.path.join(FRAMES_DIR, f"f{f:04d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
    if sel is None:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(FRAMES_DIR, "f%04d.jpg"),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUTMP4], check=True)
        print("wrote", OUTMP4)


if __name__ == "__main__":
    main()
