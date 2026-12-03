"""Creative brief (Gate A): no paid call before Karunakar approves topic, hook, opening visual
and storytelling direction. See docs/CREATIVE-BRIEF.md.

brief.json pins a hash of brief.md plus every file in opening-mockup/. Editing either makes the
approval stale and every paid call for the episode is held. Episodes made before the gate
(2 Dec 2026) carry "brief_gate": "pre-gate" in episode.json and are not held by it.
"""
import hashlib
import json
import re
from datetime import datetime, timezone

from . import paths

PASS_MARK = 14
CRITERIA = ("Audience interest", "Cultural familiarity", "Curiosity", "Shareability")
SECTIONS = ("## 1. Topic scorecard", "## 2. Audiences", "## 3. Central question and payoff",
            "## 4. Three hooks", "## 5. Opening mock-up", "## 6. Story direction",
            "## 7. Platform plan and cost")
HARD_CHECKS = ("sourced [A] or [B]", "Sacred images:")
DECISIONS = ("topic", "hook", "opening visual", "storytelling direction")


def _sha(*blobs):
    h = hashlib.sha256()
    for b in blobs:
        h.update(hashlib.sha256(b).digest())
    return h.hexdigest()


def brief_sha(ep_dir):
    """Hash of brief.md and the opening mock-up folder (names and bytes, sorted)."""
    md = ep_dir / "brief.md"
    if not md.exists():
        return None
    blobs = [md.read_bytes()]
    mock = ep_dir / "opening-mockup"
    if mock.is_dir():
        for f in sorted(p for p in mock.rglob("*") if p.is_file()):
            blobs.append(str(f.relative_to(mock)).encode())
            blobs.append(f.read_bytes())
    return _sha(*blobs)


def is_pre_gate(ep_dir):
    meta = ep_dir / "episode.json"
    if not meta.exists():
        return False
    try:
        return json.loads(meta.read_text(encoding="utf-8")).get("brief_gate") == "pre-gate"
    except json.JSONDecodeError:
        return False


def scores(text):
    out = {}
    for c in CRITERIA:
        m = re.search(r"^\|\s*" + re.escape(c) + r"\s*\|\s*([0-5])\s*\|", text, re.M)
        out[c] = int(m.group(1)) if m else None
    return out


def check(ep_dir):
    """(blocking problems, warnings) for brief.md. Blocking problems stop approval."""
    md = ep_dir / "brief.md"
    if not md.exists():
        return ["brief.md missing (python3 -m gudi brief new <ep>)"], []
    text = md.read_text(encoding="utf-8")
    block, warn = [], []
    for s in SECTIONS:
        if s not in text:
            block.append(f"section missing: {s[3:]}")
    for h in ("Hook A", "Hook B", "Hook C"):
        if h not in text:
            block.append(f"{h} missing (three hooks needed)")
    if not re.search(r"^Recommended:\s*[ABC]\b", text, re.M):
        block.append("no recommended hook (line 'Recommended: A/B/C, because ...')")
    sc = scores(text)
    if any(v in (None, 0) for v in sc.values()):
        block.append("topic scorecard incomplete: " + ", ".join(k for k, v in sc.items() if v in (None, 0)))
    else:
        total = sum(sc.values())
        if total < PASS_MARK:
            warn.append(f"topic scores {total}/20, below the pass mark of {PASS_MARK}")
        for k in ("Cultural familiarity", "Curiosity"):
            if sc[k] == 1:
                warn.append(f"{k} scored 1")
    for hc in HARD_CHECKS:
        line = next((l for l in text.splitlines() if hc in l and l.lstrip().startswith("- [")), None)
        if line is None or not line.lstrip().startswith("- [x]"):
            block.append(f"hard check not ticked: {hc}")
    mock = ep_dir / "opening-mockup"
    if not (mock.is_dir() and any(p.is_file() for p in mock.rglob("*"))):
        block.append("opening-mockup/ is empty (the opening visual is approved from it)")
    return block, warn


def problems(ep_dir):
    """Why paid work must wait on the brief; [] when Gate A is current."""
    if is_pre_gate(ep_dir):
        return []
    rec_path = ep_dir / "brief.json"
    if not (ep_dir / "brief.md").exists():
        return ["creative brief missing (Gate A)"]
    if not rec_path.exists():
        return ["creative brief not approved (Gate A: topic, hook, opening visual, direction)"]
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    if rec.get("brief_sha256") != brief_sha(ep_dir):
        return ["creative brief or opening mock-up changed since Gate A approval"]
    return []


def approve(ep_dir, by, hook, note=None):
    block, warn = check(ep_dir)
    if block:
        raise SystemExit("brief not ready:\n  " + "\n  ".join(block))
    if hook not in ("A", "B", "C"):
        raise SystemExit("--hook must be A, B or C")
    sc = scores((ep_dir / "brief.md").read_text(encoding="utf-8"))
    rec = {
        "episode": ep_dir.name,
        "brief_sha256": brief_sha(ep_dir),
        "approved": list(DECISIONS),
        "hook": hook,
        "topic_scores": sc,
        "topic_total": sum(sc.values()),
        "warnings_seen": warn,
        "note": note,
        "approved_by": by,
        "approved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (ep_dir / "brief.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return rec


def template():
    doc = (paths.ROOT / "docs" / "CREATIVE-BRIEF.md").read_text(encoding="utf-8")
    m = re.search(r"## Template.*?```markdown\n(.*?)\n```\s*$", doc, re.S)
    if not m:
        raise SystemExit("template block not found in docs/CREATIVE-BRIEF.md")
    return m.group(1) + "\n"


def new(ep_dir, title=None):
    md = ep_dir / "brief.md"
    if md.exists():
        raise SystemExit(f"{md} exists; edit it instead")
    ep_dir.mkdir(parents=True, exist_ok=True)
    (ep_dir / "opening-mockup").mkdir(exist_ok=True)
    t = template().replace("<episode title>", title or ep_dir.name).replace("<slug>", ep_dir.name)
    t = t.replace("<YYYY-MM-DD>", datetime.now().strftime("%Y-%m-%d"))
    md.write_text(t, encoding="utf-8")
    return md
