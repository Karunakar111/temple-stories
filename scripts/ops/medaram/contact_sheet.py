"""One-review contact sheet: every shot as it will be cut (9:16), numbered, with its self-check result. Free."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
E = Path('/home/claude/temple-stories/episodes/ep-medaram'); ST = E / 'stills'
TE = '/home/claude/temple-stories/public/exp01/fonts/NotoSansTelugu_700Bold.ttf'; LB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; LA = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def cut(src, cx, cy, zoom, w=1080, h=1920):
    im = Image.open(ST / f'{src}.png').convert('RGB'); W, H = im.size
    ch = H / zoom if W / H < w / h else H / zoom
    cw = ch * w / h
    if cw > W: cw = W / zoom; ch = cw * h / w
    x0 = min(max(cx * W - cw / 2, 0), W - cw); y0 = min(max(cy * H - ch / 2, 0), H - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
if __name__ == '__main__':
    frames = json.loads((E / 'shot-frames-v4.json').read_text())['shots']
    checks = json.loads((E / 'selfcheck-v4.json').read_text())
    shots = {s['id']: s for s in json.loads((E / 'shots-v3.json').read_text())['shots']}
    tw, th = 300, 533; cols = 8; rows = 3
    sheet = Image.new('RGB', (cols * (tw + 10) + 10, rows * (th + 120) + 70), (240, 236, 228)); d = ImageDraw.Draw(sheet)
    d.text((14, 18), 'Medaram stills for review: reply with shot numbers to fix, or OK', font=ImageFont.truetype(LB, 30), fill='black')
    for k, (sid, src, (cx, cy, z), move) in enumerate(frames):
        x = 10 + (k % cols) * (tw + 10); y = 70 + (k // cols) * (th + 120)
        sheet.paste(cut(src, cx, cy, z, tw, th), (x, y))
        c = checks[src]; col = (30, 120, 40) if c['result'].startswith('pass') else (190, 40, 40)
        d.rectangle([x, y, x + 64, y + 34], fill='black'); d.text((x + 6, y + 4), sid[1:], font=ImageFont.truetype(LB, 24), fill='white')
        d.text((x, y + th + 4), shots[sid]['phrase'][:28], font=ImageFont.truetype(TE, 17, layout_engine=ImageFont.Layout.RAQM), fill='black')
        d.text((x, y + th + 34), f'{src} · {move[:34]}', font=ImageFont.truetype(LA, 14), fill=(60, 60, 60))
        d.text((x, y + th + 54), c['result'][:40], font=ImageFont.truetype(LB, 14), fill=col)
        if 'clip' in move: d.text((x + tw - 70, y + 6), 'CLIP', font=ImageFont.truetype(LB, 22), fill=(255, 210, 60), stroke_width=2, stroke_fill='black')
    sheet.save('/home/claude/temple-stories/review/medaram-stills-contact-v1.jpg', quality=88)
    print('ok')
