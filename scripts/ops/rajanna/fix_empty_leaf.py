"""T11-empty: the old man's leaf after the meal (rice painted off the leaf, midrib redrawn). No generation."""
import cv2, numpy as np, pathlib
ST = pathlib.Path(__file__).resolve().parents[3] / "episodes/ep-rajanna-annam/stills"
im = cv2.imread(str(ST / "T11.png")); H, W = im.shape[:2]
x0, y0, x1, y1 = 900, 1280, 1210, 1420
roi = im[y0:y1, x0:x1].astype(np.int32); b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
white = ((r > 170) & (g > 170) & (b > 150) & (np.abs(r - g) < 40)).astype(np.uint8) * 255
heap = cv2.morphologyEx(cv2.dilate(white, np.ones((9, 9), np.uint8)), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
mask = np.zeros((H, W), np.uint8); mask[y0:y1, x0:x1] = cv2.dilate(heap, np.ones((9, 9), np.uint8))
ring = cv2.dilate(mask, np.ones((41, 41), np.uint8)) - mask
px = im[ring > 0].astype(np.int32); green = px[(px[:, 1] > px[:, 2] + 25) & (px[:, 1] > px[:, 0] + 10)]
col = np.median(green, axis=0)
fill = np.zeros_like(im); fill[:] = col.astype(np.uint8)
fill = np.clip(fill.astype(np.float32) + (np.random.default_rng(3).standard_normal((H, W)) * 4)[..., None], 0, 255).astype(np.uint8)
out = im.copy(); m = mask > 0; out[m] = fill[m]; lay = out.copy()
cv2.line(lay, (793, 1467), (1262, 1312), tuple(int(v) for v in col * 0.55), 4, cv2.LINE_AA)
for t in np.linspace(0.35, 0.85, 6):
    a = int(793 + (1262 - 793) * t); c = int(1467 + (1312 - 1467) * t); v = tuple(int(x) for x in col * 0.75)
    cv2.line(lay, (a, c), (a + 38, c - 46), v, 2, cv2.LINE_AA); cv2.line(lay, (a, c), (a + 52, c + 18), v, 2, cv2.LINE_AA)
out[m] = lay[m]
soft = cv2.GaussianBlur(mask, (0, 0), 3)[..., None] / 255.0
cv2.imwrite(str(ST / "T11-empty.png"), (im * (1 - soft) + out * soft).astype(np.uint8))
print("T11-empty.png")
