"""Find lamp flames in an image: small bright warm blobs. Prints count, writes overlay."""
import sys, cv2, numpy as np
img = cv2.imread(sys.argv[1]); hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
b, g, r = cv2.split(img.astype(np.int16))
lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# flames: very bright, warm (r >= g >= b), local peak above surroundings
bg = cv2.GaussianBlur(lum, (0, 0), 6)
peak = (lum.astype(np.int16) - bg.astype(np.int16))
mask = ((lum > 150) & (peak > 25) & (r >= b + 20)).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
keep = [(i, stats[i]) for i in range(1, n) if 1 <= stats[i][4] <= 4000]
print(sys.argv[1], "blobs", len(keep))
areas = np.array([s[4] for _, s in keep]); print("area pct", np.percentile(areas, [10, 50, 90, 99]).round(1))
ov = img.copy()
for i, s in keep:
    cv2.circle(ov, tuple(int(v) for v in cent[i]), 4, (0, 255, 0), 1)
cv2.imwrite(sys.argv[2], ov)
