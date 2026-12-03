"""Start/end frames for the strike clip (free). Start: P10 portrait crop, single-headed Tarakasura, linga intact.
End (v2): linga gone from the chest (inpainted, soft residual glow); the same five canonical fragments, small
(together about the size of the linga), just separated and moving outward."""
import math, sys
import cv2, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, str(Path(__file__).parent)); import fraglib
E = Path('/home/claude/temple-stories/episodes/ep-pancharama'); OUT = E / 'clips/strike'
start = Image.open(E / 'stills/P10.png').convert('RGB').crop((944, 0, 1808, 1536)); start.save(OUT / 'start.png')
W, H = start.size; cx, cy = 434, 707
a = cv2.cvtColor(np.asarray(start), cv2.COLOR_RGB2BGR); mask = np.zeros(a.shape[:2], np.uint8)
cv2.ellipse(mask, (cx, cy), (40, 44), 0, 0, 360, 255, -1)
end = Image.fromarray(cv2.cvtColor(cv2.inpaint(a, mask, 9, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB))
glow = Image.new('RGB', (W, H), (0, 0, 0)); ImageDraw.Draw(glow).ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(110, 140, 190))
end = ImageChops.screen(end, glow.filter(ImageFilter.GaussianBlur(30)))
for k in range(5):
    ang = math.radians(fraglib.ANGLES[k]); x, y = cx + 62 * math.cos(ang), cy + 62 * math.sin(ang)
    g = Image.new('RGB', (W, H), (0, 0, 0)); ImageDraw.Draw(g).ellipse((x - 22, y - 22, x + 22, y + 22), fill=(120, 140, 170))
    end = ImageChops.screen(end, g.filter(ImageFilter.GaussianBlur(10)))
    f = fraglib.sized(k, 28); end.paste(f, (int(x - f.width / 2), int(y - f.height / 2)), f)
end.save(OUT / 'end.png')
z = lambda im: im.crop((cx - 160, cy - 160, cx + 160, cy + 160)).resize((320, 320))
both = Image.new('RGB', (2 * 432 + 8 + 2 * 328, 768), 'white')
both.paste(start.resize((432, 768)), (0, 0)); both.paste(end.resize((432, 768)), (440, 0))
both.paste(z(start), (880, 0)); both.paste(z(end), (1208, 0)); both.save(OUT / 'start-end.jpg', quality=90); print('ok')
