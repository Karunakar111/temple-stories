// The V1 hill on a canvas: an unlit plate plus one painted sprite per lit lamp.
// Lamps light in path order (rank 0 = nearest the viewer); today's share of the goal is lit,
// plus the visitor's own lamp, which is highlighted.
export type LampMeta = { x: number; y: number; r: number; b: [number, number, number, number]; a: [number, number] };
export type HillData = { w: number; h: number; lamps: (LampMeta | null)[]; plate: HTMLImageElement; atlas: HTMLImageElement; byRank: LampMeta[] };

const load = (src: string) => new Promise<HTMLImageElement>((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; });

let cache: Promise<HillData> | null = null;
export function loadHill(): Promise<HillData> {
  if (!cache) cache = (async () => {
    const [meta, plate, atlas] = await Promise.all([fetch("/hill/lamps.json").then((r) => r.json()), load("/hill/plate.jpg"), load("/hill/lamps.webp")]);
    const byRank: LampMeta[] = [];
    for (const l of meta.lamps as (LampMeta | null)[]) if (l) byRank[l.r] = l;
    return { w: meta.w, h: meta.h, lamps: meta.lamps, plate, atlas, byRank };
  })();
  return cache;
}

// Pre-render the lit hill once (full resolution); the frame loop only transforms and flickers it.
export function bakeHill(d: HillData, litCount: number, extraRanks: number[] = []) {
  const c = document.createElement("canvas"); c.width = d.w; c.height = d.h;
  const g = c.getContext("2d")!;
  g.drawImage(d.plate, 0, 0);
  const draw = (l: LampMeta) => { const [x, y, w, h] = l.b; g.drawImage(d.atlas, l.a[0], l.a[1], w, h, x, y, w, h); };
  for (let r = 0; r < Math.min(litCount, d.byRank.length); r++) draw(d.byRank[r]);
  for (const r of extraRanks) if (r >= litCount && d.byRank[r]) draw(d.byRank[r]);
  return c;
}

export type Cam = { cx: number; cy: number; z: number }; // z = 1: hill width fills the screen width

export function drawHill(ctx: CanvasRenderingContext2D, baked: HTMLCanvasElement, d: HillData, cam: Cam, W: number, H: number, t: number) {
  const s = (W / d.w) * cam.z;
  ctx.setTransform(s, 0, 0, s, W / 2 - s * cam.cx, H / 2 - s * cam.cy);
  ctx.fillStyle = "#05070d"; ctx.fillRect(0, 0, d.w, d.h);
  ctx.drawImage(baked, 0, 0);
  // a breath of flicker over the whole lit layer
  ctx.globalAlpha = 0.05 + 0.04 * Math.sin(t * 6.1);
  ctx.globalCompositeOperation = "lighter";
  ctx.drawImage(baked, 0, 0);
  ctx.globalCompositeOperation = "source-over"; ctx.globalAlpha = 1;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  return s;
}

export const toScreen = (d: HillData, cam: Cam, W: number, H: number, x: number, y: number) => {
  const s = (W / d.w) * cam.z;
  return [W / 2 - s * cam.cx + s * x, H / 2 - s * cam.cy + s * y];
};

export const ease = (u: number) => { const x = Math.min(1, Math.max(0, u)); return x * x * (3 - 2 * x); };
export const lerpCam = (a: Cam, b: Cam, u: number): Cam => { const k = ease(u); return { cx: a.cx + (b.cx - a.cx) * k, cy: a.cy + (b.cy - a.cy) * k, z: a.z + (b.z - a.z) * k }; };

export const GOAL = 100000, LAMPS = 1300;
export const litLamps = (total: number) => Math.min(LAMPS, Math.round((total * LAMPS) / GOAL));
