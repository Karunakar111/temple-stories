import { NextResponse } from "next/server";
import { addDedication, stats, townCount } from "@/lib/store";
import { townById } from "@/lib/towns";
import { relationById, cleanName } from "@/lib/relations";

// Very small abuse guard: one dedication per IP every 20 s (per server instance).
const last = new Map<string, number>();

export async function POST(req: Request) {
  const ip = (req.headers.get("x-forwarded-for") || "local").split(",")[0].trim();
  const now = Date.now();
  if (now - (last.get(ip) || 0) < 20000) return NextResponse.json({ error: "కొద్దిసేపు ఆగి మళ్ళీ ప్రయత్నించండి." }, { status: 429 });
  let body: { relation?: string; name?: string; town?: string; consent?: boolean };
  try { body = await req.json(); } catch { return NextResponse.json({ error: "bad request" }, { status: 400 }); }
  if (!body.relation || !relationById(body.relation)) return NextResponse.json({ error: "ఎవరి కోసమో ఎంచుకోండి." }, { status: 400 });
  if (!body.consent) return NextResponse.json({ error: "అనుమతి అవసరం." }, { status: 400 });
  const nm = cleanName(body.name);
  if (!nm.ok) return NextResponse.json({ error: nm.reason }, { status: 400 });
  if (body.town && !townById(body.town)) return NextResponse.json({ error: "ఊరు ఎంచుకోండి." }, { status: 400 });
  last.set(ip, now);
  const town = body.town || null;
  const row = await addDedication(body.relation, nm.name, town);
  const [s, tc] = await Promise.all([stats(), townCount(town)]);
  return NextResponse.json({ dedication: row, stats: s, townCount: tc });
}

export async function GET() {
  return NextResponse.json(await stats(), { headers: { "Cache-Control": "s-maxage=30, stale-while-revalidate=120" } });
}
