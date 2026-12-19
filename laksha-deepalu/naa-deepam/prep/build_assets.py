"""Pack the V1 hill for the web: a fully unlit base plate + one sprite per lamp (cut from the lit painting)."""
import json, os
import numpy as np, cv2
LD = "/home/claude/temple-stories/laksha-deepalu"; WORK = "/home/claude/work/c"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "hill"); os.makedirs(OUT, exist_ok=True)
lit = cv2.imread(f"{LD}/look/concept-C-magical-devotional.png").astype(np.float32)
base = cv2.imread(f"{WORK}/base_unlit.png").astype(np.float32)
idx = np.load(f"{WORK}/lamp_index.npy"); XY = np.array(json.load(open(f"{WORK}/lamps.json"))["xy"], np.float32)
H, W = idx.shape; NL = len(XY)
# darken the leftover warm glow everywhere (lamps restore their own light), keep the shrine and foreground lit
warm = np.clip((base[..., 2] - base[..., 0] - 12) / 55.0, 0, 1)
tm = np.zeros((H, W), np.float32); tm[600:900, 560:1000] = 1; tm = cv2.GaussianBlur(tm, (0, 0), 25)
fg = np.clip((np.arange(H, dtype=np.float32)[:, None] - 1960) / 80, 0, 1) * np.ones((1, W), np.float32)
dm = warm * (1 - tm) * (1 - fg)
plate = base * (1 - 0.72 * dm[..., None]) + base.mean(2, keepdims=True) * np.array([1.05, 0.92, 0.8], np.float32) * 0.18 * dm[..., None]
cv2.imwrite(f"{OUT}/plate.jpg", np.clip(plate, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])
# per-lamp sprites
order = np.argsort(-XY[:, 1], kind="stable")
rank = np.empty(NL, np.int32); rank[order] = np.arange(NL)
sprites = []; boxes = []
ys, xs = np.nonzero(idx >= 0); ids = idx[ys, xs]
srt = np.argsort(ids, kind="stable"); ys, xs, ids = ys[srt], xs[srt], ids[srt]
starts = np.searchsorted(ids, np.arange(NL)); ends = np.searchsorted(ids, np.arange(NL), side="right")
for k in range(NL):
    yy, xx = ys[starts[k]:ends[k]], xs[starts[k]:ends[k]]
    if len(yy) == 0: boxes.append(None); continue
    y0, y1, x0, x1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    m = (idx[y0:y1, x0:x1] == k).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    rgb = lit[y0:y1, x0:x1]
    # only keep pixels the lamp actually brightens
    gain = np.clip((lit[y0:y1, x0:x1] - plate[y0:y1, x0:x1]).max(2) / 40.0, 0, 1)
    a = (m * np.maximum(gain, 0.15) * 255).astype(np.uint8)
    sprites.append(np.dstack([rgb.astype(np.uint8), a])); boxes.append([int(x0), int(y0), int(x1 - x0), int(y1 - y0)])
# shelf-pack into an atlas
AW = 2048; x = y = rowh = 0; place = []
for k, s in enumerate(sprites if False else []): pass
items = sorted([(k, s) for k, s in zip(range(NL), sprites)], key=lambda t: -t[1].shape[0])
pos = {}
for k, s in items:
    h, w = s.shape[:2]
    if x + w > AW: x = 0; y += rowh + 1; rowh = 0
    pos[k] = (x, y); x += w + 1; rowh = max(rowh, h)
AH = y + rowh + 1
atlas = np.zeros((AH, AW, 4), np.uint8)
valid_ids = [k for k in range(NL) if boxes[k] is not None]
for k, s in zip(valid_ids, sprites):
    px, py = pos[valid_ids.index(k)] if False else pos[k] if k in pos else (0, 0)
for (k, s) in items:
    px, py = pos[k]; h, w = s.shape[:2]; atlas[py:py + h, px:px + w] = s
cv2.imwrite(f"{OUT}/lamps.png", atlas, [cv2.IMWRITE_PNG_COMPRESSION, 9])
meta = []
vi = 0
for k in range(NL):
    if boxes[k] is None: meta.append(None); continue
    meta.append({"x": round(float(XY[k, 0]), 1), "y": round(float(XY[k, 1]), 1), "r": int(rank[k]), "b": boxes[k], "a": list(pos[valid_ids.index(k)] if False else pos[[i for i, (kk, _) in enumerate(items) if kk == k][0]] if False else pos.get(k, (0, 0)))})
json.dump({"w": W, "h": H, "atlas": [AW, AH], "lamps": meta}, open(f"{OUT}/lamps.json", "w"), separators=(",", ":"))
print("lamps", NL, "sprites", len(sprites), "atlas", AW, AH, "plate+atlas sizes", os.path.getsize(f"{OUT}/plate.jpg") // 1024, "KB", os.path.getsize(f"{OUT}/lamps.png") // 1024, "KB")
