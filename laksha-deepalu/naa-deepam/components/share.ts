import { drawFlame } from "./flame";

export const ind = (n: number) => {
  const s = String(Math.max(0, Math.round(n)));
  if (s.length <= 3) return s;
  let head = s.slice(0, -3); const tail = s.slice(-3); const parts: string[] = [];
  while (head.length > 2) { parts.unshift(head.slice(-2)); head = head.slice(0, -2); }
  if (head) parts.unshift(head);
  return parts.concat(tail).join(",");
};

const load = (src: string) => new Promise<HTMLImageElement>((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });

function wrap(ctx: CanvasRenderingContext2D, text: string, maxW: number) {
  const words = text.split(" "); const lines: string[] = []; let cur = "";
  for (const w of words) { const t = cur ? cur + " " + w : w; if (ctx.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }
  if (cur) lines.push(cur);
  return lines;
}

export type CardFormat = "post" | "story";

// post: 1080 x 1350 for WhatsApp. story: 1080 x 1920 for Instagram Stories, text kept inside the safe zone.
export async function makeCard(line: string, total: number, link: string, format: CardFormat = "post", from: string | null = null): Promise<Blob> {
  await Promise.all([document.fonts.load('900 80px "NotoTelugu"'), document.fonts.load('700 40px "NotoTelugu"'), document.fonts.load('500 30px "NotoTelugu"')]);
  const [img, meta] = await Promise.all([load("/diya/diya.jpg"), fetch("/diya/diya.json").then((r) => r.json())]);
  const story = format === "story";
  const W = 1080, H = story ? 1920 : 1350, c = document.createElement("canvas"); c.width = W; c.height = H;
  const g = c.getContext("2d")!;
  const s = Math.max(W / meta.w, H / meta.h) * 1.12;
  const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));
  // aim the wick low and towards the centre, but never leave an empty edge
  const ox = clamp(W * 0.5 - meta.wick[0] * s, W - meta.w * s, 0), oy = clamp(H * (story ? 0.7 : 0.74) - meta.wick[1] * s, H - meta.h * s, 0);
  g.drawImage(img, ox, oy, meta.w * s, meta.h * s);
  const wx = ox + meta.wick[0] * s, wy = oy + meta.wick[1] * s;
  // the diya's own warm light on the stone and bowl
  const lg = g.createRadialGradient(wx, wy, 0, wx, wy, 520); lg.addColorStop(0, "rgba(255,160,60,0.42)"); lg.addColorStop(1, "rgba(255,140,40,0)");
  g.globalCompositeOperation = "lighter"; g.fillStyle = lg; g.fillRect(0, 0, W, H); g.globalCompositeOperation = "source-over";
  drawFlame(g, wx, wy, 150, 0.6, 1, 1);
  const topH = story ? H * 0.5 : H * 0.55;
  const top = g.createLinearGradient(0, 0, 0, topH); top.addColorStop(0, "rgba(5,7,13,0.92)"); top.addColorStop(1, "rgba(5,7,13,0)");
  g.fillStyle = top; g.fillRect(0, 0, W, topH);
  const y0 = story ? 330 : 120; // Instagram covers roughly the top 250 px of a story with its own bar
  g.textAlign = "center"; g.textBaseline = "alphabetic";
  g.fillStyle = "#FFC44C"; g.font = '700 40px "NotoTelugu"'; g.fillText("లక్ష దీపాల్లో… ఒకటి", W / 2, y0);
  g.font = '900 78px "NotoTelugu"'; g.fillStyle = "#FFFCF4";
  g.shadowColor = "rgba(255,150,50,0.55)"; g.shadowBlur = 28;
  const lines = wrap(g, line, 940);
  lines.forEach((l, i) => g.fillText(l, W / 2, y0 + 130 + i * 110));
  g.shadowBlur = 0;
  if (from) { g.fillStyle = "#FFC44C"; g.font = '700 38px "NotoTelugu"'; g.fillText(from, W / 2, y0 + 130 + lines.length * 110); }
  const botY = story ? H - 300 : H; // and roughly the bottom 250 px with its reply bar
  const bot = g.createLinearGradient(0, botY - 300, 0, H); bot.addColorStop(0, "rgba(5,7,13,0)"); bot.addColorStop(0.5, "rgba(5,7,13,0.85)"); bot.addColorStop(1, "rgba(5,7,13,0.92)");
  g.fillStyle = bot; g.fillRect(0, botY - 300, W, H - botY + 300);
  g.fillStyle = "#FFFCF4"; g.font = '700 38px "NotoTelugu"';
  g.fillText(`కన్నె స్వామి యాత్ర · ${ind(total)} దీపాలు`, W / 2, botY - 150);
  g.fillStyle = "rgba(230,226,214,0.85)"; g.font = '500 30px "NotoTelugu"';
  g.fillText(`వర్చువల్ దీపం · ${new URL(link).host} · @gudikathalu`, W / 2, botY - 92);
  return new Promise((res) => c.toBlob((b) => res(b!), "image/jpeg", 0.9));
}

export async function shareDedication(line: string, total: number, url: string, format: CardFormat = "post", from: string | null = null) {
  const blob = await makeCard(line, total, url, format, from);
  const file = new File([blob], format === "story" ? "lakshadeepalu-story.jpg" : "lakshadeepalu.jpg", { type: "image/jpeg" });
  const text = `${line} 🪔\nలక్ష దీపాల్లో… ఒకటి మా పేరుతో.\n${url}`;
  const nav = navigator as Navigator & { canShare?: (d: ShareData) => boolean };
  if (nav.canShare && nav.canShare({ files: [file] })) {
    // Stories ignore text, so a story share sends the picture alone
    try { await nav.share(format === "story" ? { files: [file] } : { files: [file], text }); return "shared"; } catch { return "cancelled"; }
  }
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = file.name; a.click();
  if (format === "post") window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, "_blank");
  return "fallback";
}
