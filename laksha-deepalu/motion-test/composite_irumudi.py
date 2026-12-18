"""Replace the AI-drawn irumudi in the start frame with the Blender irumudi render.
Steps: matte the fingers -> remove old bundle + rebuild background -> place render (tone-matched) ->
contact shadow on the pad -> fingers back on top -> grain match."""
import json, os, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "start-frame.png")
RDIR = os.environ.get("RDIR", "/tmp/irm")
OUT = os.environ.get("OUT", os.path.join(HERE, "start-frame-irumudi-fixed.png"))
CX, BY = int(os.environ.get("CX", "1080")), int(os.environ.get("BY", "904"))  # where the asset origin lands

F = cv2.imread(SRC, cv2.IMREAD_COLOR)                       # BGR uint8
Hh, Ww = F.shape[:2]

# ---- 1. old bundle region (hand-traced around the AI irumudi, then grown) ----
poly = np.array([(903,762),(940,714),(998,688),(998,664),(1058,650),(1102,645),(1152,655),(1228,664),
                 (1230,688),(1302,702),(1352,738),(1376,800),(1370,862),(1350,898),(1200,908),
                 (1000,903),(925,898),(898,852)], np.int32)
old = np.zeros((Hh, Ww), np.uint8); cv2.fillPoly(old, [poly], 255)
old = cv2.dilate(old, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))

# ---- 2. finger matte (warm skin in the hand zone, kept from the original) ----
hand_zone = np.zeros_like(old)
cv2.fillPoly(hand_zone, [np.array([(850,1010),(850,760),(900,735),(950,760),(985,840),(990,1010)], np.int32)], 255)
b, g, r = [F[..., i].astype(np.int16) for i in range(3)]
skin = ((r > 70) & (r - b > 22) & (r >= g)).astype(np.uint8) * 255
skin = cv2.bitwise_and(skin, hand_zone)
skin = cv2.morphologyEx(skin, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(skin)
if n > 1:
    keep = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]); skin = np.where(lab == keep, 255, 0).astype(np.uint8)
finger_a = cv2.GaussianBlur(skin, (0, 0), 1.0).astype(np.float32) / 255

# ---- 3. clean plate: remove old bundle, rebuild background ----
# fingers and the pad must not bleed into the fill, so they are treated as unknown too
padzone = np.zeros_like(old)
cv2.fillPoly(padzone, [np.array([(915,868),(1380,868),(1380,1000),(915,1000)], np.int32)], 255)
grow = cv2.dilate(skin, np.ones((9, 9), np.uint8))
unknown = cv2.bitwise_or(old, cv2.bitwise_or(grow, padzone))
unknown[1000:] = 0
# fill: smooth propagation from the background only (downscaled for a softer, wider fill)
small = cv2.resize(F, (Ww // 4, Hh // 4), interpolation=cv2.INTER_AREA)
smask = cv2.resize(unknown, (Ww // 4, Hh // 4), interpolation=cv2.INTER_NEAREST)
sfill = cv2.inpaint(small, smask, 6, cv2.INPAINT_TELEA)
fill = cv2.resize(sfill, (Ww, Hh), interpolation=cv2.INTER_CUBIC)
plate = F.copy()
um = cv2.GaussianBlur(unknown, (0, 0), 2).astype(np.float32)[..., None] / 255
plate = (F * (1 - um) + fill * um).astype(np.uint8)
# the wall block on the right: continue its texture leftward
y0, y1, x0, x1 = 772, 905, 1300, 1392
src = F[y0:y1, x0 + 92:x1 + 92].astype(np.float32)
ramp = np.clip((np.arange(x1 - x0)[None, :]) / 25.0, 0, 1)[..., None]
plate[y0:y1, x0:x1] = (plate[y0:y1, x0:x1] * (1 - ramp) + src * ramp).astype(np.uint8)
# put the real pad back (only the part the old bundle never covered)
padkeep = cv2.bitwise_and(padzone, cv2.bitwise_not(old)).astype(np.float32)[..., None] / 255
plate = (plate * (1 - padkeep) + F * padkeep).astype(np.uint8)
# rebuild the top of the folded pad where the old bundle hid it: propagate pad colours upward
padtop = np.zeros_like(old)
xs = np.arange(915, 1385)
top = (884 + 8 * ((xs - 1150) / 235.0) ** 2).astype(int)
for x, t in zip(xs, top):
    padtop[t:935, x] = 255
padtop = cv2.bitwise_and(padtop, old)
known_pad = cv2.bitwise_and(padzone, cv2.bitwise_not(old))
tmp = F.copy(); tmp[known_pad == 0] = 0
fillmask = cv2.bitwise_and(cv2.bitwise_not(known_pad), padzone)
padfill = cv2.inpaint(tmp, fillmask, 5, cv2.INPAINT_NS)
pm = cv2.GaussianBlur(padtop, (0, 0), 1.2).astype(np.float32)[..., None] / 255
# soft occlusion under the bundle
occ = np.ones((Hh, Ww), np.float32)
for x, t in zip(xs, top):
    occ[t:t + 26, x] = np.linspace(0.45, 1.0, 26)
plate = (plate * (1 - pm) + padfill * occ[..., None] * pm).astype(np.uint8)
rng = np.random.default_rng(3)
gn = rng.normal(0, 2.0, plate.shape).astype(np.float32)
plate = np.clip(plate.astype(np.float32) + gn * um, 0, 255).astype(np.uint8)

# ---- 4. the Blender render ----
meta = json.load(open(os.path.join(RDIR, "irumudi_matched.json")))
full = cv2.imread(os.path.join(RDIR, "irumudi_matched.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
body = cv2.imread(os.path.join(RDIR, "irumudi_matched_body.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
ox, oy = meta["origin_px"]
rh, rw = body.shape[:2]
X0, Y0 = int(round(CX - ox)), int(round(BY - oy))

ba = body[..., 3] / 255
sh = np.clip(full[..., 3] / 255 - ba, 0, 1)                  # shadow-catcher only
rgb = body[..., :3]

# tone match the cloth to the original irumudi's tonal range (histogram matching, per channel)
ref = F[old > 0]
ref = ref[(ref.astype(int).sum(1) < 200)]                    # dark cloth pixels of the old bundle
mine_m = ba > 0.98
MATCH = float(os.environ.get('MATCH', '0.45'))
out = rgb.copy()
for c in range(3):
    s_vals = np.sort(rgb[..., c][mine_m]); r_vals = np.sort(ref[:, c].astype(np.float32))
    q = np.linspace(0, 1, 256)
    sq = np.quantile(s_vals, q); rq = np.quantile(r_vals, q)
    sq = np.maximum.accumulate(sq + np.arange(256) * 1e-4)
    mapped = np.interp(rgb[..., c], sq, rq)
    out[..., c] = MATCH * mapped + (1 - MATCH) * rgb[..., c]
rgb = out
# soften to the frame's render sharpness
rgb = cv2.GaussianBlur(rgb, (0, 0), 0.45)
ba_s = cv2.GaussianBlur(ba, (0, 0), 0.35)

comp = plate.astype(np.float32)
roi = comp[Y0:Y0 + rh, X0:X0 + rw]
# contact shadow only on the pad (bright area), softened
pad_mask = (cv2.cvtColor(F[Y0:Y0 + rh, X0:X0 + rw], cv2.COLOR_BGR2GRAY) > 70).astype(np.float32)
pad_mask = cv2.GaussianBlur(pad_mask, (0, 0), 2)
shadow = cv2.GaussianBlur(sh, (0, 0), 3.0) * 0.55 * pad_mask
roi *= (1 - shadow[..., None])
roi[:] = roi * (1 - ba_s[..., None]) + rgb * ba_s[..., None]
# fingers back in front
comp = comp * (1 - finger_a[..., None]) + F.astype(np.float32) * finger_a[..., None]
# matching grain on the new cloth
gm = np.zeros((Hh, Ww), np.float32); gm[Y0:Y0 + rh, X0:X0 + rw] = ba_s
comp += rng.normal(0, 1.6, comp.shape).astype(np.float32) * gm[..., None]
comp = np.clip(comp, 0, 255).astype(np.uint8)
cv2.imwrite(OUT, comp)
cv2.imwrite("/tmp/irm/plate.png", plate)
cv2.imwrite("/tmp/irm/skin.png", skin)
print("wrote", OUT, "render placed at", X0, Y0)
