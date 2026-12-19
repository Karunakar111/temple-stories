"use client";
import { useEffect, useRef, useState } from "react";
import { RELATIONS, dedicationLine, cleanName } from "@/lib/relations";
import { loadHill, bakeHill, drawHill, toScreen, lerpCam, litLamps, ease, Cam, HillData } from "./hill";
import { drawFlame } from "./flame";
import { ind, shareDedication, CardFormat } from "./share";
import { TOWNS, townById } from "@/lib/towns";

type Stats = { followers: number; dedications: number; total: number };
type Ded = { id: string; relation: string; name: string | null; town: string | null; lamp_rank: number };
type Episode = { url: string; label: string };
type Step = "intro" | "who" | "name" | "light" | "reveal";

const REST: Cam = { cx: 768, cy: 1880, z: 1.32 };
const WIDE: Cam = { cx: 768, cy: 1500, z: 1.0 };

export default function Experience({ initialStats, viewDedication, episode }: { initialStats: Stats; viewDedication?: Ded | null; episode: Episode }) {
  const [step, setStep] = useState<Step>(viewDedication ? "reveal" : "intro");
  const [stats, setStats] = useState<Stats>(initialStats);
  const [relation, setRelation] = useState<string>("");
  const [name, setName] = useState("");
  const [consent, setConsent] = useState(false);
  const [town, setTown] = useState("");
  const [townN, setTownN] = useState(0);
  const [err, setErr] = useState("");
  const [ded, setDed] = useState<Ded | null>(viewDedication || null);
  const [lit, setLit] = useState(false);
  const [sharing, setSharing] = useState<CardFormat | null>(null);
  const own = !viewDedication;

  const canvas = useRef<HTMLCanvasElement>(null);
  const S = useRef({ hill: null as HillData | null, baked: null as HTMLCanvasElement | null, bakedKey: "", t0: performance.now(), stepAt: performance.now(),
    drag: { x: 0, y: 0, active: false, init: false }, litAt: 0, diya: null as HTMLImageElement | null, diyaMeta: null as { w: number; h: number; wick: [number, number] } | null });

  useEffect(() => { S.current.stepAt = performance.now(); if (step === "light") { S.current.drag.init = false; setLit(false); } }, [step]);

  // load imagery once
  useEffect(() => {
    loadHill().then((h) => (S.current.hill = h));
    const i = new Image(); i.src = "/diya/diya.jpg"; i.onload = () => (S.current.diya = i);
    fetch("/diya/diya.json").then((r) => r.json()).then((m) => (S.current.diyaMeta = m));
  }, []);

  // frame loop
  useEffect(() => {
    let raf = 0;
    const frame = (now: number) => {
      raf = requestAnimationFrame(frame);
      const cv = canvas.current; if (!cv) return;
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      const W = Math.round(cv.clientWidth * dpr), H = Math.round(cv.clientHeight * dpr);
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
      const ctx = cv.getContext("2d")!; const st = S.current; const t = (now - st.t0) / 1000; const ts = (now - st.stepAt) / 1000;
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#05070d"; ctx.fillRect(0, 0, W, H);

      if (step === "light") {
        const img = st.diya, m = st.diyaMeta; if (!img || !m) return;
        const s = Math.max(W / m.w, H / m.h), ox = (W - m.w * s) / 2, oy = (H - m.h * s) / 2;
        ctx.drawImage(img, ox, oy, m.w * s, m.h * s);
        const wx = ox + m.wick[0] * s, wy = oy + m.wick[1] * s;
        if (!st.drag.init) { st.drag = { x: W * 0.62, y: H * 0.9, active: false, init: true }; }
        if (!st.litAt) {
          // hint ring at the wick, and the visitor's small flame they carry
          ctx.strokeStyle = `rgba(255,196,76,${0.35 + 0.25 * Math.sin(t * 3)})`; ctx.lineWidth = 2 * dpr;
          ctx.beginPath(); ctx.arc(wx, wy, (22 + 6 * Math.sin(t * 3)) * dpr, 0, Math.PI * 2); ctx.stroke();
          ctx.strokeStyle = "rgba(220,190,150,0.9)"; ctx.lineWidth = 5 * dpr; ctx.lineCap = "round";
          ctx.beginPath(); ctx.moveTo(st.drag.x, st.drag.y); ctx.lineTo(st.drag.x + 26 * dpr, st.drag.y + 90 * dpr); ctx.stroke();
          drawFlame(ctx, st.drag.x, st.drag.y, 46 * dpr, t, 1, 3);
          if (Math.hypot(st.drag.x - wx, st.drag.y - wy) < 34 * dpr) { st.litAt = now; setLit(true); ignite(); }
        } else {
          const k = ease((now - st.litAt) / 450);
          const glow = ctx.createRadialGradient(wx, wy, 0, wx, wy, 380 * dpr * k);
          glow.addColorStop(0, `rgba(255,160,60,${0.4 * k})`); glow.addColorStop(1, "rgba(255,140,40,0)");
          ctx.globalCompositeOperation = "lighter"; ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H); ctx.globalCompositeOperation = "source-over";
          drawFlame(ctx, wx, wy, 120 * dpr, t, k * (1 + 0.15 * Math.exp(-Math.pow(((now - st.litAt) / 1000 - 0.25) / 0.1, 2))), 1);
        }
        return;
      }

      const hill = st.hill; if (!hill) return;
      const total = stats.total, nLit = litLamps(total);
      const extra = ded ? [ded.lamp_rank] : [];
      const key = `${nLit}|${extra.join(",")}`;
      if (!st.baked || st.bakedKey !== key) { st.baked = bakeHill(hill, nLit, extra); st.bakedKey = key; }
      let cam: Cam = { ...REST, cy: REST.cy - 30 * Math.sin(t * 0.15), z: REST.z + 0.03 * Math.sin(t * 0.11) };
      let mine: [number, number] | null = null;
      if (step === "reveal" && ded && hill.byRank[ded.lamp_rank]) {
        const L = hill.byRank[ded.lamp_rank];
        const close: Cam = { cx: L.x, cy: L.y - 20, z: 4.2 };
        cam = ts < 1.2 ? close : lerpCam(close, { ...WIDE, cy: Math.min(1700, L.y - 120) }, (ts - 1.2) / 3.2);
        mine = [L.x, L.y];
      }
      drawHill(ctx, st.baked, hill, cam, W, H, t);
      if (mine) {
        const [sx, sy] = toScreen(hill, cam, W, H, mine[0], mine[1]);
        const pulse = 0.5 + 0.5 * Math.sin(t * 2.6);
        ctx.strokeStyle = `rgba(255,196,76,${0.55 + 0.35 * pulse})`; ctx.lineWidth = 2.5 * dpr;
        ctx.beginPath(); ctx.arc(sx, sy - 6 * dpr, (16 + 5 * pulse) * dpr, 0, Math.PI * 2); ctx.stroke();
        const lab = document.getElementById("mine-label");
        if (lab) { lab.style.transform = `translate(${sx / dpr}px, ${sy / dpr - 46}px) translate(-50%, -100%)`; lab.style.opacity = String(ease((ts - 1.0) / 0.6)); }
      }
      if (step === "who" || step === "name") { ctx.fillStyle = "rgba(5,7,13,0.55)"; ctx.fillRect(0, 0, W, H); }
    };
    raf = requestAnimationFrame(frame);
    return () => cancelAnimationFrame(raf);
  }); // re-bound each render so it sees current step/state

  async function ignite() {
    setErr("");
    try {
      const r = await fetch("/api/dedications", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ relation, name, town: town || undefined, consent }) });
      const j = await r.json();
      if (!r.ok) throw new Error(j.error || "error");
      setDed(j.dedication); setStats(j.stats); setTownN(j.townCount || 0);
      history.replaceState(null, "", `/d/${j.dedication.id}`);
      setTimeout(() => setStep("reveal"), 3200);
    } catch (e) {
      setErr((e as Error).message === "error" ? "క్షమించండి, దీపం నమోదు కాలేదు. మళ్ళీ ప్రయత్నించండి." : (e as Error).message);
      S.current.litAt = 0; setLit(false);
    }
  }

  const onPointer = (e: React.PointerEvent) => {
    if (step !== "light" || S.current.litAt) return;
    const cv = canvas.current!; const r = cv.getBoundingClientRect(); const dpr = cv.width / r.width;
    const x = (e.clientX - r.left) * dpr, y = (e.clientY - r.top) * dpr, d = S.current.drag;
    if (e.type === "pointerdown") { d.active = Math.hypot(x - d.x, y - d.y) < 90 * dpr; if (d.active) (e.target as Element).setPointerCapture(e.pointerId); }
    if (e.type === "pointerup" || e.type === "pointercancel") d.active = false;
    if (d.active && e.type === "pointermove") { d.x = x; d.y = y - 30 * dpr; }
  };

  const nameCheck = cleanName(name);
  const line = dedicationLine(ded?.relation || relation, ded ? ded.name : nameCheck.ok ? nameCheck.name : null);
  const link = typeof window !== "undefined" && ded ? `${window.location.origin}/d/${ded.id}` : "";

  return (
    <main className="stage">
      <canvas ref={canvas} className="cv" onPointerDown={onPointer} onPointerMove={onPointer} onPointerUp={onPointer} onPointerCancel={onPointer} />

      {step === "intro" && (
        <section className="panel bottom fade">
          <p className="kicker">కన్నె స్వామి యాత్ర</p>
          <h1>లక్ష దీపాల్లో…<br /><span className="gold">ఒకటి మీ పేరుతో</span></h1>
          <p className="sub">మీకిష్టమైన వారి కోసం కన్నె స్వామి దారిలో ఒక దీపం వెలిగించండి.</p>
          <button className="primary" onClick={() => setStep("who")}>దీపం వెలిగించండి</button>
          <p className="count">{ind(stats.total)} దీపాలు · లక్ష్యం 1,00,000</p>
        </section>
      )}

      {step === "who" && (
        <section className="panel center fade">
          <h2>ఈ దీపం ఎవరి కోసం?</h2>
          <div className="chips">
            {RELATIONS.map((r) => (
              <button key={r.id} className={"chip" + (relation === r.id ? " on" : "")} onClick={() => { setRelation(r.id); setStep("name"); }}>{r.label}</button>
            ))}
          </div>
        </section>
      )}

      {step === "name" && (
        <section className="panel center fade">
          <p className="preview">{dedicationLine(relation, nameCheck.ok ? nameCheck.name : null)}</p>
          <label className="lbl" htmlFor="nm">వారి మొదటి పేరు (ఐచ్ఛికం)</label>
          <input id="nm" className="input" value={name} maxLength={24} placeholder="ఉదా: లక్ష్మి" onChange={(e) => setName(e.target.value)} autoComplete="off" />
          <p className="hint">మొదటి పేరు మాత్రమే. పిల్లల కోసమైతే బంధుత్వం చాలు.</p>
          {!nameCheck.ok && <p className="err">{nameCheck.reason}</p>}
          <label className="lbl" htmlFor="town">మీ ఊరు (ఐచ్ఛికం)</label>
          <select id="town" className="input select" value={town} onChange={(e) => setTown(e.target.value)}>
            <option value="">చెప్పకూడదనుకుంటున్నాను</option>
            {TOWNS.map((t) => <option key={t.id} value={t.id}>{t.label}</option>)}
          </select>
          <p className="hint">మీ ఊరి నుండి ఎన్ని దీపాలు వెలిగాయో చూపిస్తాం.</p>
          <label className="consent"><input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
            <span>ఈ పేరు ఈ వెబ్‌సైట్‌లో, గుడి కథలు ఎపిసోడ్లలో కనిపించవచ్చు. తీసేయాలంటే @gudikathalu కి తెలియజేయండి.</span></label>
          <div className="row">
            <button className="ghost" onClick={() => setStep("who")}>వెనక్కి</button>
            <button className="primary" disabled={!consent || !nameCheck.ok} onClick={() => setStep("light")}>ముందుకు</button>
          </div>
        </section>
      )}

      {step === "light" && (
        <>
          {!lit && <p className="instr fade">జ్యోతిని వత్తి దగ్గరకు జరపండి</p>}
          {lit && <p className="dedication rise">{line}</p>}
          {err && <p className="err floating">{err}</p>}
        </>
      )}

      {step === "reveal" && ded && (() => {
        const line = dedicationLine(ded.relation, ded.name);
        const from = townById(ded.town)?.from || null;
        const share = async (f: CardFormat) => { setSharing(f); await shareDedication(line, stats.total, link, f, from); setSharing(null); };
        return (
          <>
            <div id="mine-label" className="mine">{own ? "మీ దీపం" : "ఈ దీపం"}<span>{line}</span>{from && <em>{from}</em>}</div>
            <section className="panel bottom fade slow">
              <p className="count big">{ind(stats.total)} <span>దీపాలు · లక్ష్యం 1,00,000</span></p>
              {own && from && townN > 0 && <p className="town">{from} <b>{ind(townN)}</b> {townN === 1 ? "దీపం" : "దీపాలు"}</p>}
              {own ? (
                <>
                  <button className="primary" disabled={!!sharing} onClick={() => share("post")}>కుటుంబంతో పంచుకోండి</button>
                  <div className="row">
                    <button className="ghost" disabled={!!sharing} onClick={() => share("story")}>స్టోరీలో పెట్టండి</button>
                    <a className="ghost gold" href={episode.url} target="_blank" rel="noreferrer">{episode.label}</a>
                  </div>
                  <button className="textbtn" onClick={() => { setDed(null); setName(""); setRelation(""); setConsent(false); setTownN(0); S.current.litAt = 0; history.replaceState(null, "", "/"); setStep("who"); }}>ఇంకో దీపం వెలిగించండి</button>
                </>
              ) : (
                <>
                  <button className="primary" onClick={() => { setDed(null); history.replaceState(null, "", "/"); setStep("who"); }}>మీరూ ఒక దీపం వెలిగించండి</button>
                  <a className="ghost gold" href={episode.url} target="_blank" rel="noreferrer">{episode.label}</a>
                </>
              )}
            </section>
          </>
        );
      })()}

      <p className="disclose">ఇవి వర్చువల్ దీపాలు. శబరిమలలో మీ పేరున ఎలాంటి పూజ, దీపారాధన జరగదు. దీపాల సంఖ్య = ఫాలోవర్లు + అంకితాలు.</p>
    </main>
  );
}
