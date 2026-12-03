"""Sabarimala burned captions (v2): one short phrase at a time, one highlighted keyword.

Timing: ElevenLabs Scribe word times of the recorded takes (takes/*.words.json, 0 credits),
mapped onto the film through the narration v2 reorder (narration_v2.py SEGS).
No caption under the opening question (on screen 0-4.71 s), the step-group labels
(81.33-90.45 s) or the chant text (from 99.30 s): they already say the words.
Positions keep clear of the irumudi, the coconut preparation and the battle.
"""
import json
from pathlib import Path

from PIL import ImageDraw

EP = Path(__file__).resolve().parents[3] / "episodes" / "ep-sabarimala-18-steps"
WORDS = {k: json.loads((EP / "takes" / f"{f}.words.json").read_text(encoding="utf-8"))["words"]
         for k, f in (("A", "A-hook"), ("B", "B-legend"), ("C", "C-meaning"))}

# take time -> film time (narration v2): (passage, word index range, take start, film start)
MAP = [("A", range(0, 8), 0.00, 0.00), ("A", range(38, 46), 20.15, 4.80), ("A", range(8, 38), 4.80, 8.18),
       ("A", range(46, 51), 23.53, 22.62), ("B", range(0, 93), 0.00, 26.03), ("C", range(0, 38), 0.00, 76.59)]
SEG_END = {("A", 4.80): 8.18, ("A", 20.15): 8.18, ("A", 23.53): 25.68}  # A segment ends on the film (A2 ends at 8.18)


def film(p, i, which):
    for q, rng, t0, f0 in MAP:
        if q == p and i in rng:
            return round(f0 + WORDS[p][i][which] - t0, 3)
    raise KeyError((p, i))


TOP, MID, LOW = 250, 1180, 1540
# (passage, first word, last word, keyword, y)
CAPS = [
    ("A", 39, 40, "దీక్ష", TOP), ("A", 41, 42, "ఇరుముడి", TOP), ("A", 43, 45, "వాళ్లకే", TOP),
    ("A", 8, 12, "మూట", LOW),
    ("A", 13, 16, "కొబ్బరికాయ", 60), ("A", 17, 19, "నెయ్యి", 60),
    ("A", 20, 22, "అభిషేకం", TOP), ("A", 23, 25, "ఇంటి", TOP), ("A", 26, 28, "నెయ్యి", TOP),
    ("A", 29, 31, "కట్టాలంటే", LOW), ("A", 32, 37, "దీక్ష", LOW),
    ("A", 46, 50, "18", LOW),
    ("B", 0, 2, "పందళ రాజు", TOP), ("B", 3, 4, "పిల్లలు", TOP),
    ("B", 5, 9, "పంపా నది", TOP), ("B", 10, 11, "మణితో", TOP), ("B", 12, 14, "పసిబిడ్డ", TOP),
    ("B", 15, 17, "మణికంఠుడు", LOW), ("B", 18, 20, "పేరు", LOW),
    ("B", 21, 23, "రాజభవనంలో", TOP), ("B", 24, 26, "వారసుడిగా", TOP), ("B", 27, 27, "చేయాలనుకున్నాడు", TOP),
    ("B", 28, 31, "మంత్రి", LOW), ("B", 32, 33, "కుట్ర", LOW), ("B", 34, 36, "నటించింది", LOW),
    ("B", 37, 38, "వైద్యుడు", LOW), ("B", 39, 41, "పులి పాలు", LOW), ("B", 42, 43, "నయమవుతుంది", LOW),
    ("B", 44, 45, "అడవికి", LOW), ("B", 46, 48, "రాడని", LOW), ("B", 49, 50, "ఆలోచన", LOW),
    ("B", 51, 53, "అడవికి", TOP), ("B", 54, 57, "మహిషి", TOP), ("B", 58, 58, "సంహరించాడు", TOP),
    ("B", 59, 60, "తిరిగి", TOP), ("B", 61, 64, "పులి", TOP),
    ("B", 65, 66, "అర్థమైంది", TOP), ("B", 67, 70, "సామాన్యుడు", TOP),
    ("B", 71, 74, "గుడి", TOP), ("B", 75, 78, "బాణం", TOP), ("B", 79, 83, "శబరి కొండ", TOP),
    ("B", 84, 88, "18 మెట్లు", TOP), ("B", 89, 92, "కథనం", TOP),
    ("C", 0, 2, "18", LOW), ("C", 3, 5, "అర్థాలు", LOW), ("C", 6, 8, "నమ్మకం", LOW),
    ("C", 24, 26, "మెట్టు", MID), ("C", 27, 29, "వదిలేస్తాడు", MID),
    ("C", 30, 32, "చివరి", LOW), ("C", 33, 35, "మిగిలేది", LOW), ("C", 36, 37, "భక్తి", LOW),
]
# hard stops: a caption never runs into these (cuts into battle, on-screen labels, chant)
STOPS = [8.18, 10.50, 22.62, 25.68, 54.79, 81.33, 99.30]
HOLD = {("C", 6): 81.33}
SPAN = {}  # per-caption (left, right) limits; none in use (v5 framing kept)  # "ఒక నమ్మకం ప్రకారం" stays up until the first step group appears
NUM = {"పద్దెనిమిది": "18"}


def text_of(p, i0, i1):
    ws = [WORDS[p][i]["text"] for i in range(i0, i1 + 1)]
    s = " ".join(ws)
    for a, b in NUM.items():
        s = s.replace(a, b).replace("నలభై ఒక్క", "41")
    s = s.replace(",", "").replace(":", "")
    return s.rstrip(".").replace(". ", " ")


def timeline():
    out = []
    for p, i0, i1, key, y in CAPS:
        out.append(dict(p=p, i0=i0, start=round(film(p, i0, "start") - 0.05, 3), last=film(p, i1, "end"),
                        text=text_of(p, i0, i1), key=key, y=y, span=SPAN.get((p, i0), (55, None))))
    for k, c in enumerate(out):
        nxt = out[k + 1]["start"] if k + 1 < len(out) else 999
        end = min(c["last"] + 0.30, nxt - 0.02)
        if nxt - end < 0.45:          # no flicker between neighbours
            end = nxt - 0.02
        end = HOLD.get((c["p"], c["i0"]), end)
        for s in STOPS:
            if c["start"] < s < end:
                end = s
        c["end"] = round(end, 3)
        assert c["text"].find(c["key"]) >= 0, (c["text"], c["key"])
    return out


GOLD = (255, 198, 60)
WHITE = (255, 255, 255)
INK = (22, 12, 4)


def draw(im, c, font_fn, fb, W):
    d = ImageDraw.Draw(im)
    left, right = c.get("span", (55, None))
    right = right or W - 55
    size = 70
    while d.textlength(c["text"], font=font_fn(fb, size)) > right - left and size > 44:
        size -= 2
    f = font_fn(fb, size)
    pre, _, post = c["text"].partition(c["key"])
    total = d.textlength(c["text"], font=f)
    x = left + (right - left - total) / 2
    for part, col in ((pre, WHITE), (c["key"], GOLD), (post, WHITE)):
        if part:
            d.text((x, c["y"]), part, font=f, fill=col, stroke_width=7, stroke_fill=INK)
            x += d.textlength(part, font=f)


def at(caps, t):
    for c in caps:
        if c["start"] <= t < c["end"]:
            return c
    return None


def srt(caps, path):
    def ts(s):
        ms = int(round(s * 1000))
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    rows = [f"{k}\n{ts(c['start'])} --> {ts(c['end'])}\n{c['text']}\n" for k, c in enumerate(caps, 1)]
    Path(path).write_text("\n".join(rows), encoding="utf-8")


# ---------------------------------------------------------------- full subtitle file (not burned)
# The burned captions skip lines whose words are already on screen (opening question, step groups,
# chant). The SRT carries every spoken word, so those lines are added here as subtitle-only cues.
SRT_ONLY = [("A", 0, 2), ("A", 3, 7),                 # L01 opening question
            ("C", 9, 10), ("C", 11, 15), ("C", 16, 21), ("C", 22, 23)]   # L21-L24 step groups
CHANT_CUE = (99.49, 102.50, "స్వామియే శరణమయ్యప్ప")    # approved continuous take: voice 99.51-102.31, exhale to 102.55


def full_srt_cues():
    caps = [dict(start=c["start"], end=c["end"], text=c["text"]) for c in timeline()]
    for p, i0, i1 in SRT_ONLY:
        caps.append(dict(start=max(0.0, round(film(p, i0, "start") - 0.05, 3)), end=round(film(p, i1, "end") + 0.1, 3),
                         text=text_of(p, i0, i1)))
    caps.append(dict(start=CHANT_CUE[0], end=CHANT_CUE[1], text=CHANT_CUE[2]))
    caps.sort(key=lambda c: c["start"])
    for a, b in zip(caps, caps[1:]):       # no overlaps
        if a["end"] > b["start"] - 0.02:
            a["end"] = round(b["start"] - 0.02, 3)
    return caps
