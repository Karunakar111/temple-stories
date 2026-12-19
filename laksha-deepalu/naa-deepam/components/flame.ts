// Procedural diya flame for canvas: orange skirt, yellow body, white-hot core, faint blue root.
// (x, y) is the wick tip; h is the flame height in canvas px; t in seconds; k in 0..1 is how lit it is.
export function drawFlame(ctx: CanvasRenderingContext2D, x: number, y: number, h: number, t: number, k = 1, seed = 0) {
  if (k <= 0 || h < 1) return;
  const sway = h * 0.06 * (Math.sin(t * 7.3 + seed) * 0.6 + Math.sin(t * 15.1 + seed * 1.7) * 0.4);
  const stretch = 1 + 0.07 * Math.sin(t * 11 + seed) + 0.04 * Math.sin(t * 19 + seed * 1.3);
  const hh = h * stretch * (0.35 + 0.65 * Math.min(1, k));

  // soft warm halo, kept small (no bloom)
  const g = ctx.createRadialGradient(x, y - hh * 0.45, 0, x, y - hh * 0.45, hh * 1.6);
  g.addColorStop(0, `rgba(255,170,70,${0.28 * k})`);
  g.addColorStop(1, "rgba(255,140,40,0)");
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(x, y - hh * 0.45, hh * 1.6, 0, Math.PI * 2); ctx.fill();

  const tear = (scale: number, lift: number) => {
    ctx.beginPath();
    const n = 28;
    for (let i = 0; i <= n; i++) {
      const s = i / n, w = 0.25 * h * scale * Math.sin(Math.PI * Math.min(1, Math.pow(s, 0.55))) * Math.pow(1 - s, 0.35);
      const px = x + sway * Math.pow(s, 1.6) + w, py = y - lift * h - s * hh * scale;
      i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
    }
    for (let i = n; i >= 0; i--) {
      const s = i / n, w = 0.25 * h * scale * Math.sin(Math.PI * Math.min(1, Math.pow(s, 0.55))) * Math.pow(1 - s, 0.35);
      ctx.lineTo(x + sway * Math.pow(s, 1.6) - w, y - lift * h - s * hh * scale);
    }
    ctx.closePath();
  };
  ctx.save();
  ctx.globalAlpha = Math.min(1, k);
  ctx.filter = `blur(${Math.max(0.5, h * 0.04)}px)`;
  ctx.fillStyle = "rgb(235,95,20)"; tear(1.0, 0); ctx.fill();
  ctx.filter = `blur(${Math.max(0.4, h * 0.025)}px)`;
  ctx.fillStyle = "rgb(255,190,60)"; tear(0.8, 0.03); ctx.fill();
  ctx.fillStyle = "rgb(255,250,225)"; tear(0.52, 0.05); ctx.fill();
  ctx.filter = "none";
  ctx.fillStyle = "rgba(90,140,255,0.45)";
  ctx.beginPath(); ctx.ellipse(x, y - h * 0.06, h * 0.12, h * 0.07, 0, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}
