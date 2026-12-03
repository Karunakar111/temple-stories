"""Phrase-level Telugu captions and the SRT.

Timing comes from the narration take itself:
- ElevenLabs /with-timestamps returns a start and end time for every character of the script;
  phrases are cut at punctuation and at word boundaries (at most MAX_CHARS each) and timed from
  their first and last spoken character.
- A take without alignment (EP01) supplies its phrases directly (measured from speech-to-text).
"""
import json
import re
from pathlib import Path

MAX_CHARS = 30          # one caption block, two short lines at most on a phone
BREAK = re.compile(r"([.?!,;:…]+)")
DROP_END = ".,;:…"      # end punctuation not shown; '?' and '!' are kept


def _split_long(words, limit):
    out, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > limit:
            out.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        out.append(cur)
    # avoid a lonely last word
    if len(out) > 1 and len(out[-1]) == 1 and len(" ".join(out[-2] + out[-1])) <= limit + 8:
        last = out.pop()
        out[-1] += last
    return out


def phrase_spans(text, lo=0, hi=None):
    """[(char_start, char_end_exclusive)] over text[lo:hi], offsets into the original text."""
    hi = len(text) if hi is None else hi
    sub = text[lo:hi]
    return [(a + lo, b + lo) for a, b in _spans(sub)]


def _spans(text):
    spans, i = [], 0
    for m in BREAK.finditer(text + "."):
        if text.count("‘", i, m.start()) > text.count("’", i, m.start()):
            continue  # punctuation inside a quotation
        seg_end = min(m.end(), len(text))
        seg = text[i:seg_end]
        # a quoted title stays in one piece
        words = [(w.start() + i, w.end() + i) for w in re.finditer(r"‘[^’]*’\S*|\S+", seg)]
        if words:
            groups = _split_long([text[a:b] for a, b in words], MAX_CHARS)
            k = 0
            for g in groups:
                a = words[k][0]
                b = words[k + len(g) - 1][1]
                spans.append((a, b))
                k += len(g)
        i = seg_end
    return spans


def from_alignment(text, alignment, ranges=None):
    """ranges: [(lo, hi)] character ranges (one per shot) so no caption straddles a cut."""
    chars = alignment["characters"]
    st, en = alignment["character_start_times_seconds"], alignment["character_end_times_seconds"]
    if "".join(chars) != text:
        raise ValueError("alignment does not match the script text")
    out = []
    spans = [sp for lo, hi in (ranges or [(0, len(text))]) for sp in phrase_spans(text, lo, hi)]
    for a, b in spans:
        words = text[a:b].strip().rstrip(DROP_END).strip()
        if words:
            out.append({"start": round(st[a], 3), "end": round(en[b - 1], 3), "text": words})
    return out


def estimated_alignment(text, seconds, pause=0.35):
    """Uniform speaking rate with pauses at punctuation (mock takes, or a take whose alignment was lost)."""
    weights = [pause * 14.68 if c in ".?!" else (pause * 7 if c in ",;:" else (0.0 if c == "\n" else 1.0)) for c in text]
    total = sum(weights) or 1.0
    t, st, en = 0.05, [], []
    scale = (seconds - 0.25) / total
    for wgt in weights:
        st.append(round(t, 4))
        t += wgt * scale
        en.append(round(t, 4))
    return {"characters": list(text), "character_start_times_seconds": st, "character_end_times_seconds": en}


def _ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(phrases, path):
    lines = []
    for i, p in enumerate(phrases, 1):
        lines += [str(i), f"{_ts(p['start'])} --> {_ts(p['end'])}", p["text"], ""]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def load_alignment(narration_path):
    f = Path(str(narration_path) + ".alignment.json")
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def pause_alignment(text, narration_path, noise="-35dB", min_pause=0.16):
    """Zero-cost timing for a take without character alignment: the narrator pauses at
    punctuation, so punctuation-delimited chunks are matched, in order, to the speech runs
    between detected pauses (by character count), and characters are spread evenly inside
    each chunk. Phrase-level accurate when the take pauses where the script punctuates."""
    from .audio_mix import silences

    sil, total = silences(narration_path, noise, min_pause)
    runs, t = [], 0.0
    for s, e in sil:
        if s - t > 0.05:
            runs.append((t, s))
        t = e
    if total - t > 0.05:
        runs.append((t, total))
    # chunks at punctuation
    chunks, i = [], 0
    for m in BREAK.finditer(text + "."):
        j = min(m.end(), len(text))
        if text[i:j].strip():
            chunks.append((i, j))
        i = j
    weights = [len(text[a:b].strip()) for a, b in chunks]
    # merge speech runs until counts match (runs >= chunks), else fall back to proportional spread
    if not runs:
        return estimated_alignment(text, total)
    while len(runs) > len(chunks):
        k = min(range(len(runs) - 1), key=lambda q: runs[q + 1][0] - runs[q][1])
        runs[k:k + 2] = [(runs[k][0], runs[k + 1][1])]
    if len(runs) < len(chunks):
        return estimated_alignment(text, total)
    st, en = [0.0] * len(text), [0.0] * len(text)
    for (a, b), (r0, r1) in zip(chunks, runs):
        n = max(1, b - a)
        for q in range(a, b):
            st[q] = round(r0 + (r1 - r0) * (q - a) / n, 4)
            en[q] = round(r0 + (r1 - r0) * (q - a + 1) / n, 4)
    for q in range(len(text)):  # characters between chunks (newlines) take the previous time
        if en[q] == 0.0 and q:
            st[q] = en[q] = en[q - 1]
    return {"characters": list(text), "character_start_times_seconds": st, "character_end_times_seconds": en, "method": "pauses"}


def _aksharas(word):
    """Telugu syllable count: consonants and independent vowels not following a virama."""
    n, prev = 0, ""
    for c in word:
        if ("అ" <= c <= "ఔ" or "క" <= c <= "హ") and prev != "్":
            n += 1
        prev = c
    return max(n, 1) if word.strip() else 0


def _syllable_peaks(path, runs):
    import subprocess
    import numpy as np
    from scipy.signal import find_peaks
    sr, hop, win = 16000, 160, 480
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"]), np.int16).astype(float)
    e = np.array([np.sqrt(np.mean(x[i:i + win] ** 2)) for i in range(0, max(len(x) - win, 1), hop)])
    db = 20 * np.log10(np.convolve(e, np.ones(5) / 5, "same") + 1)
    t = find_peaks(db, prominence=3, distance=8)[0] * hop / sr
    return [max(int(((t >= a) & (t < b)).sum()), 1) for a, b in runs]


def breath_alignment(text, narration_path, noise="-35dB", min_pause=0.16):
    """Zero-cost timing that follows the narrator's actual breaths, wherever they fall.
    Speech runs between pauses get contiguous word groups chosen so each group's Telugu
    syllable share matches the run's measured syllable-peak share. Returns (alignment,
    run_ranges); pass run_ranges to from_alignment so captions break where the voice does."""
    from .audio_mix import silences

    sil, total = silences(narration_path, noise, min_pause)
    runs, t = [], 0.0
    for s, e in sil:
        if s - t > 0.05:
            runs.append((t, s))
        t = e
    if total - t > 0.05:
        runs.append((t, total))
    words = [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    while len(runs) > len(words):
        k = min(range(len(runs) - 1), key=lambda q: runs[q + 1][0] - runs[q][1])
        runs[k:k + 2] = [(runs[k][0], runs[k + 1][1])]
    ak = [_aksharas(text[a:b]) for a, b in words]
    pk = _syllable_peaks(narration_path, runs)
    A, P, W, R = sum(ak), sum(pk), len(words), len(runs)
    pre = [0]
    for v in ak:
        pre.append(pre[-1] + v)
    INF = float("inf")
    best = [[INF] * (W + 1) for _ in range(R + 1)]
    back = [[0] * (W + 1) for _ in range(R + 1)]
    best[0][0] = 0.0
    for r in range(1, R + 1):
        for j in range(r, W - (R - r) + 1):
            for i in range(r - 1, j):
                if best[r - 1][i] == INF:
                    continue
                c = ((pre[j] - pre[i]) / A - pk[r - 1] / P) ** 2
                if r < R:                  # a breath usually lands on punctuation, longer ones on sentence ends
                    gap = min(runs[r][0] - runs[r - 1][1], 0.6) / 0.6
                    end = text[words[j - 1][1] - 1]
                    c -= (0.012 if end in ".?!" else 0.006 if end in ",;:" else 0.0) * gap
                if best[r - 1][i] + c < best[r][j]:
                    best[r][j], back[r][j] = best[r - 1][i] + c, i
    cuts, j = [], W
    for r in range(R, 0, -1):
        i = back[r][j]
        cuts.append((i, j))
        j = i
    cuts.reverse()
    st, en = [0.0] * len(text), [0.0] * len(text)
    ranges = []
    for (i, j), (a, b) in zip(cuts, runs):
        lo, hi = words[i][0], words[j - 1][1]
        ranges.append((lo, hi))
        n = hi - lo
        for k in range(lo, hi):
            st[k] = round(a + (b - a) * (k - lo) / n, 4)
            en[k] = round(a + (b - a) * (k - lo + 1) / n, 4)
    # characters between runs (spaces) sit in the gap
    last = 0.0
    for k in range(len(text)):
        if en[k] == 0.0:
            st[k] = en[k] = last
        last = en[k]
    al = {"characters": list(text), "character_start_times_seconds": st, "character_end_times_seconds": en}
    return al, ranges


def punct_alignment(text, narration_path, noise="-35dB", min_pause=0.16):
    """Zero-cost timing like pause_alignment, but when the narrator also breathes mid-sentence the
    punctuation breaks keep the pauses nearest their expected times (instead of merging the shortest
    gaps), and the extra breaths are skipped inside their chunk rather than smeared into it."""
    from .audio_mix import silences

    sil, total = silences(narration_path, noise, min_pause)
    sil = [(s, e) for s, e in sil if s > 0.05 and e < total - 0.05]
    head = 0.0
    tail = total
    s0, t0 = silences(narration_path, noise, min_pause)
    if s0 and s0[-1][1] >= t0 - 0.05:
        tail = s0[-1][0]
    chunks, i = [], 0
    for m in BREAK.finditer(text + "."):
        j = min(m.end(), len(text))
        if text[i:j].strip():
            chunks.append((i, j))
        i = j
    if len(chunks) == 1 or not sil:
        brk = []
    else:
        speech = (tail - head) - sum(e - s for s, e in sil)
        w = [len(text[a:b].strip()) for a, b in chunks]
        W = sum(w)
        exp, acc = [], 0
        for k in range(len(chunks) - 1):
            acc += w[k]
            exp.append(acc / W * speech)
        # speech-time position of each pause
        pos, used = [], 0.0
        for s, e in sil:
            pos.append(s - head - used)
            used += e - s
        P, B = len(sil), len(exp)
        if P < B:
            return pause_alignment(text, narration_path, noise, min_pause)
        INF = float("inf")
        best = [[INF] * (P + 1) for _ in range(B + 1)]
        back = [[0] * (P + 1) for _ in range(B + 1)]
        for q in range(P + 1):
            best[0][q] = 0.0
        for b in range(1, B + 1):
            for q in range(b, P + 1):
                for r in range(b - 1, q):
                    c = best[b - 1][r] + abs(pos[q - 1] - exp[b - 1]) - 0.15 * (sil[q - 1][1] - sil[q - 1][0])
                    if c < best[b][q]:
                        best[b][q], back[b][q] = c, r
        q = min(range(B, P + 1), key=lambda z: best[B][z])
        brk = []
        for b in range(B, 0, -1):
            brk.append(q - 1)
            q = back[b][q]
        brk.reverse()
    # chunk time spans
    bounds = [head] + [x for k in brk for x in sil[k]] + [tail]
    spans = [(bounds[2 * k], bounds[2 * k + 1]) for k in range(len(chunks))]
    inner = [sil[k] for k in range(len(sil)) if k not in brk]
    st, en = [0.0] * len(text), [0.0] * len(text)
    for (a, b), (ta, tb) in zip(chunks, spans):
        gaps = [(s, e) for s, e in inner if ta < s and e < tb]
        dur = (tb - ta) - sum(e - s for s, e in gaps)

        def at(x):  # speech-time offset inside the chunk -> clock time, skipping inner breaths
            t = ta + x
            for s, e in gaps:
                if t >= s:
                    t += e - s
            return t
        n = b - a
        for k in range(a, b):
            st[k] = round(at(dur * (k - a) / n), 4)
            en[k] = round(at(dur * (k - a + 1) / n), 4)
    last = 0.0
    for k in range(len(text)):
        if en[k] == 0.0:
            st[k] = en[k] = last
        last = en[k]
    return {"characters": list(text), "character_start_times_seconds": st, "character_end_times_seconds": en}
