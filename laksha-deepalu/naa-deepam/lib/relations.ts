// Who the deepam is for, and how the dedication line reads in Telugu.
// {n} = the first name the visitor typed (optional). Elders take "గారి".
export type Relation = { id: string; label: string; withName: string; noName: string };

export const RELATIONS: Relation[] = [
  { id: "amma", label: "అమ్మ", withName: "మా అమ్మ {n} గారి కోసం", noName: "మా అమ్మ కోసం" },
  { id: "nanna", label: "నాన్న", withName: "మా నాన్న {n} గారి కోసం", noName: "మా నాన్న కోసం" },
  { id: "ammamma", label: "అమ్మమ్మ", withName: "మా అమ్మమ్మ {n} గారి కోసం", noName: "మా అమ్మమ్మ కోసం" },
  { id: "nanamma", label: "నానమ్మ", withName: "మా నానమ్మ {n} గారి కోసం", noName: "మా నానమ్మ కోసం" },
  { id: "tatayya", label: "తాతయ్య", withName: "మా తాతయ్య {n} గారి కోసం", noName: "మా తాతయ్య కోసం" },
  { id: "bharya", label: "భార్య", withName: "నా భార్య {n} కోసం", noName: "నా భార్య కోసం" },
  { id: "bharta", label: "భర్త", withName: "నా భర్త {n} గారి కోసం", noName: "నా భర్త కోసం" },
  { id: "kuturu", label: "కూతురు", withName: "నా కూతురు {n} కోసం", noName: "నా కూతురు కోసం" },
  { id: "koduku", label: "కొడుకు", withName: "నా కొడుకు {n} కోసం", noName: "నా కొడుకు కోసం" },
  { id: "guruvu", label: "గురువు", withName: "మా గురువు {n} గారి కోసం", noName: "మా గురువు గారి కోసం" },
  { id: "priyamaina", label: "ప్రియమైన వారు", withName: "నా ప్రియమైన {n} కోసం", noName: "నా ప్రియమైన వారి కోసం" },
  { id: "naakosam", label: "నా కోసం", withName: "{n} · నా కోసం", noName: "నా కోసం" },
];

export const relationById = (id: string) => RELATIONS.find((r) => r.id === id);

export function dedicationLine(relationId: string, name?: string | null) {
  const r = relationById(relationId);
  if (!r) return "";
  const n = (name || "").trim();
  return n ? r.withName.replace("{n}", n) : r.noName;
}

// First names only: Telugu or Latin letters, spaces, a dot. No digits, links or handles.
const NAME_RE = /^[\p{Script=Telugu}A-Za-z .]{1,24}$/u;
const BLOCK = ["http", "www", ".com", "@", "#"]; // links and handles; unkind words are moderated by hand

export function cleanName(raw: unknown): { ok: true; name: string | null } | { ok: false; reason: string } {
  if (raw == null || String(raw).trim() === "") return { ok: true, name: null };
  const name = String(raw).normalize("NFC").replace(/\s+/g, " ").trim();
  if (!NAME_RE.test(name)) return { ok: false, reason: "మొదటి పేరు మాత్రమే, అక్షరాల్లో (24 లోపు)." };
  if (name.split(" ").length > 2) return { ok: false, reason: "మొదటి పేరు మాత్రమే రాయండి." };
  if (BLOCK.some((b) => name.toLowerCase().includes(b))) return { ok: false, reason: "లింకులు లేదా హ్యాండిల్స్ వద్దు." };
  return { ok: true, name };
}
