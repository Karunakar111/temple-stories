"""Build the lamp map for a base image: flame cores, an unlit base, a nearest-lamp index map.
Usage: python3 lampmap.py base.png outdir"""
import sys, json, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
img = cv2.imread(src); H, W = img.shape[:2]
lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
b, g, r = [c.astype(np.int16) for c in cv2.split(img)]
bg = cv2.GaussianBlur(lum, (0, 0), 6).astype(np.int16)
TEMPLE = (600, 650, 985, 870)   # x0, y0, x1, y1 of the shrine body: its own light always stays on
FG_Y = 2000                       # below this line lamps are large foreground diyas
peak = lum.astype(np.int16) - bg
core = (((lum > 170) & (peak > 30) & (r >= b + 30)) | ((lum > 215) & (peak > 20))).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(core, 8)
def in_temple(c):
    return TEMPLE[0] <= c[0] <= TEMPLE[2] and TEMPLE[1] <= c[1] <= TEMPLE[3]
lamps = []
# large blobs above the foreground are lamps merged with their reflections: split them on the hottest pixels
for i in range(1, n):
    a, c = st[i][4], cen[i]
    w, h = st[i][2], st[i][3]
    if c[1] < FG_Y and not in_temple(c) and (a > 400 or (w > 1.6 * h and a > 30)):
        sub = ((lab == i) & (lum > 215)).astype(np.uint8)
        core[lab == i] = 0; core |= sub
n, lab, st, cen = cv2.connectedComponentsWithStats(core, 8)
for i in range(1, n):
    a, c = st[i][4], cen[i]
    if a < 2: continue
    if in_temple(c) and a > 30: continue          # shrine windows and doorway, not lamps
    if c[1] < FG_Y and a > 400: continue
    if c[1] >= FG_Y: continue                      # foreground diyas stay as painted; the camera reaches them last
    lamps.append((i, a, c))
# unlit base: inpaint flame cores, then pull the warm glow down around each lamp
inmask = np.zeros_like(core)
for i, a, c in lamps:
    inmask[lab == i] = 255
fgmask = inmask.copy(); fgmask[:FG_Y] = 0
inmask = cv2.dilate(inmask, np.ones((5, 5), np.uint8))
   # whole foreground flame incl. yellow fringe
dark = cv2.inpaint(img, inmask, 5, cv2.INPAINT_TELEA)
glow = np.zeros((H, W), np.float32)
for i, a, c in lamps:
    if in_temple(c): continue
    rad = 2.2 * np.sqrt(a)
    rad = min(max(3.0, rad), 40.0 if c[1] >= FG_Y else 9.0)
    cv2.circle(glow, (int(c[0]), int(c[1])), int(rad * 2.2), 0.8, -1)
glow = cv2.GaussianBlur(glow, (0, 0), 14)
glow = np.clip(glow, 0, 1)[..., None]
night = (dark.astype(np.float32) * np.array([1.0, 0.78, 0.62]) * 0.55)  # cool the warm spill
dark = (dark * (1 - 0.6 * glow) + night * 0.6 * glow).astype(np.uint8)
cv2.imwrite(f"{out}/base_unlit.png", dark)
# nearest-lamp index map within each lamp's light radius
seeds = np.ones((H, W), np.uint8)
order = sorted(range(len(lamps)), key=lambda k: (lamps[k][2][1] + np.random.default_rng(k).normal(0, 25)))
rank = np.empty(len(lamps), np.int32); rank[order] = np.arange(len(lamps))
lab_rank = np.full((H, W), -1, np.int32)
for k, (i, a, c) in enumerate(lamps):
    seeds[lab == i] = 0; lab_rank[lab == i] = rank[k]
dist, nl = cv2.distanceTransformWithLabels(seeds, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
# map each label (seed pixel) to its lamp rank
ys, xs = np.where(seeds == 0)
lut = np.full(nl.max() + 1, -1, np.int32); lut[nl[ys, xs]] = lab_rank[ys, xs]
idx = lut[nl]
size = np.zeros(len(lamps), np.float32); cxy = np.zeros((len(lamps), 2), np.float32)
for k, (i, a, c) in enumerate(lamps): size[rank[k]] = a; cxy[rank[k]] = c
reach = np.minimum(6 + 9 * np.sqrt(size), 160)                      # light radius per lamp, px
idx[dist > reach[np.clip(idx, 0, None)]] = -1
np.save(f"{out}/lamp_index.npy", idx)
json.dump({"lamps": len(lamps), "size": [int(s) for s in size], "xy": cxy.round(1).tolist()}, open(f"{out}/lamps.json", "w"))
print("lamps", len(lamps), "covered px", int((idx >= 0).sum()))
