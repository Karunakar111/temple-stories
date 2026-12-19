// Dedication storage. Supabase in production (service key stays on the server);
// a local JSON file when the Supabase env vars are absent (development only).
import { createClient, SupabaseClient } from "@supabase/supabase-js";
import fs from "fs";

export type Dedication = { id: string; seq: number; created_at: string; relation: string; name: string | null; town: string | null; lamp_rank: number };

export const GOAL = 100000;
export const LAMPS = 1300; // visible lamps on the hill; each stands for GOAL / LAMPS deepams

const url = process.env.SUPABASE_URL, key = process.env.SUPABASE_SERVICE_ROLE_KEY;
let sb: SupabaseClient | null = null;
if (url && key) sb = createClient(url, key, { auth: { persistSession: false } });

const LOCAL = "/tmp/naa-deepam-dev.json";
type Local = { followers: number; rows: (Dedication & { hidden?: boolean })[] };
const readLocal = (): Local => {
  try { return JSON.parse(fs.readFileSync(LOCAL, "utf8")); } catch { return { followers: Number(process.env.FOLLOWERS || 10964), rows: [] }; }
};
const writeLocal = (d: Local) => fs.writeFileSync(LOCAL, JSON.stringify(d));

export async function stats() {
  if (!sb) {
    const d = readLocal();
    const dedications = d.rows.filter((r) => !r.hidden).length;
    return { followers: d.followers, dedications, total: d.followers + dedications };
  }
  const [{ count }, { data: s }] = await Promise.all([
    sb.from("dedications").select("id", { count: "exact", head: true }).eq("hidden", false),
    sb.from("settings").select("value").eq("key", "followers").maybeSingle(),
  ]);
  const followers = Number(s?.value || process.env.FOLLOWERS || 0);
  const dedications = count || 0;
  return { followers, dedications, total: followers + dedications };
}

// How many dedications came from one town (followers carry no town).
export async function townCount(town: string | null): Promise<number> {
  if (!town) return 0;
  if (!sb) return readLocal().rows.filter((r) => !r.hidden && r.town === town).length;
  const { count } = await sb.from("dedications").select("id", { count: "exact", head: true }).eq("hidden", false).eq("town", town);
  return count || 0;
}

// Today's Kanne Swami episode. Change it each evening in the settings table, no redeploy needed.
export async function episode(): Promise<{ url: string; label: string }> {
  const fallback = { url: process.env.EPISODE_URL || "https://www.instagram.com/gudikathalu/", label: "ఈరోజు ఎపిసోడ్ చూడండి" };
  if (!sb) return fallback;
  const { data } = await sb.from("settings").select("key, value").in("key", ["episode_url", "episode_label"]);
  const m = Object.fromEntries((data || []).map((r: { key: string; value: string }) => [r.key, r.value]));
  return { url: /^https:\/\/(www\.)?instagram\.com\//.test(m.episode_url || "") ? m.episode_url : fallback.url, label: m.episode_label || fallback.label };
}

// The new deepam joins the lamp at today's frontier of the climb, and keeps that lamp for good.
export const frontierRank = (total: number) => Math.min(LAMPS - 1, Math.floor((total * LAMPS) / GOAL));

export async function addDedication(relation: string, name: string | null, town: string | null): Promise<Dedication> {
  const { total } = await stats();
  const lamp_rank = frontierRank(total + 1);
  if (!sb) {
    const d = readLocal();
    const row: Dedication = { id: crypto.randomUUID(), seq: d.rows.length + 1, created_at: new Date().toISOString(), relation, name, town, lamp_rank };
    d.rows.push(row); writeLocal(d); return row;
  }
  const { data, error } = await sb.from("dedications").insert({ relation, name, town, lamp_rank }).select("id, seq, created_at, relation, name, town, lamp_rank").single();
  if (error) throw error;
  return data as Dedication;
}

export async function getDedication(id: string): Promise<Dedication | null> {
  if (!/^[0-9a-f-]{36}$/i.test(id)) return null;
  if (!sb) return readLocal().rows.find((r) => r.id === id && !r.hidden) || null;
  const { data } = await sb.from("dedications").select("id, seq, created_at, relation, name, town, lamp_rank").eq("id", id).eq("hidden", false).maybeSingle();
  return (data as Dedication) || null;
}
