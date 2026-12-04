# Creative brief (Gate A)

Approved by Karunakar on 2 Dec 2026. Every episode gets a brief before anything paid happens: no narration, no still, no clip, no paid test. The brief costs zero credits. Karunakar approves four things in it: **topic, hook, opening visual, storytelling direction**. Then the existing gates follow unchanged: script approval, contact-sheet review, publishing approval.

Unchanged by this: the illustrated style and locked designs, ICONOGRAPHY sheets, VISUAL-LESSONS, no invented deity image, verified references for sacred images, one readable text element at a time, the chant ending, an estimate before every paid call, no paid retries.

## Files

| File | What |
|---|---|
| `episodes/<ep>/brief.md` | The brief, from the template below (`python3 -m gudi brief new <ep>`) |
| `episodes/<ep>/opening-mockup/` | The muted opening mock-up (MP4 or PNG frames) and anything it is built from |
| `episodes/<ep>/brief.json` | Written only by `python3 -m gudi brief approve`; pins the hash of brief.md and the mock-up folder |

`python3 -m gudi brief check <ep>` validates the brief. Any paid call through gudi is held while the brief is missing, unapproved or changed since approval. Hand-run (operator) episodes follow the same rule: run `brief check` before the first estimate.

## The stages

1. **Topic scorecard.** Four criteria, 1 to 5 each, one line of evidence each. Read `docs/AUDIENCE-LESSONS.md` and `docs/PERFORMANCE.md` first.

   | Criterion | Question | Evidence |
   |---|---|---|
   | Audience interest | Will people want this now? | Season and festival dates, results of similar past reels, comments asking for it |
   | Cultural familiarity | How many Telugu viewers have seen or done this? | Done at many temples or one; part of everyday speech or not |
   | Curiosity | Is there a "why" most of them can't answer? | The question fits in one short line |
   | Shareability | Is there one sentence they will repeat? | The retell sentence, written out. Ritual hooks share more than original moral stories (AUDIENCE-LESSONS 6) |

   Pass mark: see "Calibration" below. A topic below the pass mark can still go ahead if Karunakar chooses it; the brief says so plainly.
   Two hard checks block a topic whatever its score: every claim the story rests on is sourced [A] or [B] (PRODUCTION_CHECKLIST tags), and every sacred image shown has a verified reference, or the plan shows it through light, people and objects.

2. **Audiences.** Name who the opening is for and where the story serves the other two.

   | Audience | Who | Already knows | Keeps watching for |
   |---|---|---|---|
   | Core | Followers, regular devotees of this temple | The temple and the ritual | A detail even they didn't know |
   | Casual | Telugu viewers who do the ritual but don't know its story | The act, not the why | Their own act on screen, then the why |
   | New | Viewers who know neither | Nothing | A strange image that needs no context |

   Default opening audience: Casual. Instagram reach is mostly non-followers (EP03: 99%).

3. **Central question and payoff**, written before any script.
   - Central question: one line; the hook asks it or leads to it.
   - Payoff: the emotional or informational answer at the end, returning to the first object.
   - First answer by about 20 s in human terms, then a second question into the legend (EP03 shape).

4. **Three hooks.** Standing rule (VISUAL-LESSONS 30): the strongest moment plus the question in the first 2 seconds, before any title, logo or setup. Different angles so the choice is real: A the strange act, B the stakes (what devotees hope for or fear), C the viewer's own memory of doing it. Each gives: first frame (what moves in second 1), Telugu narration (question spoken within 2 s), on-screen text (one element: the question big, the place small). Recommend one, with the reason, and name the runner-up: it becomes the episode's Trial Reel (stage 8). Karunakar approves both in the same reply.

5. **Opening mock-up, watched muted.** The first 3 to 5 s of the recommended hook, from our own approved stills and free-licence photos (never copyrighted reference photos), Telugu text rendered with PIL/RAQM exactly as it will appear (not libass: lesson 29). Karunakar watches it on his phone with the sound off. Pass: in 3 s a stranger can tell what is happening and what is being asked. If nothing we own fits, a labelled layout sketch, plus a separate quote for one still that he approves or declines.

6. **Story direction and scene audit.** Beat outline, one line per beat with its picture type (action, hands, object, place, light, map). Audit every beat (table below). Estimated length = words ÷ 2.0 s. The story decides the length: no cap, no target.

7. **Platform plan and cost.** Platforms, whether any needs its own opening and why (allowed reasons: aspect ratio, music licence, a Trial Reel test, a platform-specific title; taste alone is not a reason), and the full quote by provider.

8. **Trial Reel (every episode, from 4 Dec 2026).** A second cut of the same film for Instagram's Trial Reels, which go to non-followers only. Its job is to test one hook against another every day, so the channel learns twice as fast without making twice the films.
   - Only the opening changes: the runner-up hook's first frame, on-screen text and spoken opening line. The rest of the film, the caption, the AI label and the chant ending stay identical, so the hook is the only variable.
   - Built only from the episode's approved stills and clips (crop, reorder, speed up to 1.35x). Zero Higgsfield credits. One extra ElevenLabs line for the new opening, included in the stage 7 quote. If the runner-up needs a picture the episode doesn't have, use the third hook; if neither fits, skip the trial that day and say so in the brief.
   - Posted through Metricool as an Instagram Trial Reel at 1 PM IST on the day AFTER the main reel (6 PM), so the main reel gets its first 24 h to itself and non-followers who saw it are less likely to see the trial straight after. Exception: a festival or date-bound reel posts its trial at 1 PM the same day, or skips the trial if the date has passed. Share to followers set to manual (Instagram doesn't allow changing it later). Instagram only: not YouTube, not Facebook. At most one trial a day. It does not count as a main post (AUDIENCE-LESSONS 4).
   - Read at 24 h and 48 h of its own age: skip rate in the first 3 s, average watch percent, shares per reach. Compare trials with trials first (they always reach fewer people than a main reel, and post on a different day), and the trial's skip rate with its main reel's at the same age as a loose check. Log the hook type (A, B or C) of both in docs/PERFORMANCE.md.
   - When one hook type wins on skip rate and watch percent in two or more episodes, propose it as a lesson in docs/AUDIENCE-LESSONS.md. A trial that clearly beats its main reel can be shared to followers by Karunakar in the app.

## Scene audit (outline before Gate A, rough cut before publishing)

| Check | Fails when | Fix |
|---|---|---|
| Narration | The line says what the picture already shows, or what viewers already know | Cut the line; let the picture carry it |
| Repetition | A fact, line or composition appears twice | Keep the stronger one |
| Pace | No new picture or information for over 10 s (series beat rule: 5 to 10 s) | Cut the hold or move the next beat up |
| Transition | A move or hold exists only to bridge two shots | Hard cut |
| Visual strength | A still under a line that names an action; generic worship | Action, hands, an object, or a crop of the named detail |
| Hook answered | First answer after about 20 s | Move it up |
| First 2 seconds (rough cut) | A title card, logo or setup comes before the strongest moment and the question (VISUAL-LESSONS 30) | Move the moment and question to 0.0 s; title after, or cut |
| Sound-off (rough cut) | Muted, the first 3 s don't show what is happening and what is asked | Fix frame or text before anything else |

Each beat gets keep, cut or merge with its reason. The rough cut states its measured length and what was cut.

## After publishing

Read at 24 h, 48 h and 7 days (Metricool; YouTube Studio in Chrome for anything Metricool lacks). Write `episodes/<ep>/RESULTS.md` (template in `docs/AUDIENCE-LESSONS.md`). Rules Karunakar accepts go into `docs/AUDIENCE-LESSONS.md`, which stage 1 reads.

## Calibration

The pass mark starts at 14 of 20, with no 1 on familiarity or curiosity. Before first use it is checked against the published reels: a separate agent scores their topics without seeing results, and the scores are compared with the results in `docs/PERFORMANCE.md`. Outcome recorded in `docs/AUDIENCE-LESSONS.md`.

## Template (copied by `gudi brief new`)

```markdown
# Brief: <episode title>

Episode: <slug> · Date: <YYYY-MM-DD> · Status: draft (Gate A not approved)

## 1. Topic scorecard

| Criterion | Score | Evidence |
|---|---|---|
| Audience interest | 0 | |
| Cultural familiarity | 0 | |
| Curiosity | 0 | |
| Shareability | 0 | |

Total: 0 / 20

Retell sentence: <one sentence a viewer repeats>

- [ ] Every claim the story rests on is sourced [A] or [B]
- [ ] Sacred images: verified reference, or shown through light, people and objects

## 2. Audiences

| Audience | What they know | What keeps them |
|---|---|---|
| Core | | |
| Casual | | |
| New | | |

Opening is for: Casual

## 3. Central question and payoff

- Central question:
- Payoff:
- First answer at about: s · Second question:

## 4. Three hooks

### Hook A (the strange act)
- First frame:
- Narration:
- On-screen text:

### Hook B (the stakes)
- First frame:
- Narration:
- On-screen text:

### Hook C (the viewer's memory)
- First frame:
- Narration:
- On-screen text:

Recommended: <A, B or C>, because
Runner-up (Trial Reel): <A, B or C>

## 5. Opening mock-up

- File: opening-mockup/
- Built from:
- Muted check:

## 6. Story direction

| # | Beat | Picture type | Audit |
|---|---|---|---|

Estimated length: s (words ÷ 2.0)

## 7. Platform plan and cost

| Platform | Opening | Reason |
|---|---|---|

| Provider | Quote |
|---|---|
| Higgsfield | |
| ElevenLabs | (include the Trial Reel's opening line) |

## 8. Trial Reel

- Hook: <runner-up letter> · Opening built from: <approved stills or clips>
- Posts: <day after the main reel> 13:00 IST (festival reel: same day), Instagram Trial Reel via Metricool, share to followers manual
- Skipped today because: <only if skipped>
```
