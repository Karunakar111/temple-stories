# Gudi Kathalu video playbook (daily agent)

The pipeline as actually run for the Medaram pilot (29 Nov 2026). A cloud agent on Linux can repeat it: no Mac step. Picture, mixing and muxing are FFmpeg; Telugu text layers are rendered as transparent PNGs by the repo's Remotion text composition in headless Chromium (Linux). Run Python from /tmp.

Budget: Higgsfield hard cap 60 credits per episode. Estimate before every paid call; keep a running total in the episode LOG.md. No paid retries.

## Gate A first (from 2 Dec 2026)
Before any paid call, including narration: write `episodes/<ep>/brief.md` and the muted opening mock-up per docs/CREATIVE-BRIEF.md (topic scorecard, audiences, central question and payoff, three hooks, mock-up, story direction with scene audit, platform plan and cost). Send it to Karunakar and wait for his approval of topic, hook, opening visual and direction (`python3 -m gudi brief approve`). `python3 -m gudi brief check <ep>` must say "Gate A: current" before the first estimate. Read docs/AUDIENCE-LESSONS.md before scoring a topic.

## 0. Topic and first frame (current test, see docs/PERFORMANCE.md)
- Topic: a ritual viewers have done themselves, then the story they don't know. Prefer rituals in season; temple curiosities (a growing Nandi) are reserves, not leads.
- The brief's three hooks follow the rules below; the recommended one is approved at Gate A, not chosen here.
- First frame (revised 1 Dec, from comparing the first 3 s of all ten reels with their skip rates): frame 1 shows the strange thing the question is about, already moving (a man tying a bull to a post, an elephant pouring water under a spider web, a crowd throwing turmeric). Not generic worship (praying, lighting a lamp, holding a pot, a still idol): those reels lost 53-73% in 3 s. The big text is the question; the temple name sits smaller. Under test: Pancharama Trial Reel with a cold open, 2 Dec.
- Held constant: question spoken within 2 s, 6 PM IST, one main post a day (a Trial Reel does not count; it goes to non-followers only).
- Script shape from EP03 (the only pattern with both retention and reach): answer the hook question within 20 s in human terms (what the devotee hopes for), then open a second question that carries the viewer into the legend. Never spend the opening explaining what viewers already know (Bonalu spent 25 s describing a bonam and answered at 1:14).
- These are hypotheses under test, not proven causes. Change one thing at a time and judge on same-age 24 h and 48 h insights.

## 0b. Inputs
- An approved script: one line per spoken sentence, a keyword per line, and the layer (legend / today). Hook first (question within 3 s), place named by about 4 s, one retellable sentence, last line returns to the first object, chant last.
- docs/SERIES_FORMAT.md and docs/VISUAL-LESSONS.md (read both before planning).

## 1. Reference bank (free)
1. Search Wikimedia Commons through its API in the browser (`/w/api.php?action=query&generator=search&gsrnamespace=6...`), plus government pages (PIB releases carry photos). The workspace shell cannot reach Commons; Higgsfield can.
2. Import each chosen photo with `media_import_url` (free) using the upload.wikimedia.org path (`/{md5[0]}/{md5[0:2]}/{File_Name}` or a `/thumb/.../1280px-` version); fetch the stored copy from the Higgsfield CDN into `assets/refs/<episode>/`.
3. Write `CREDITS.md` there: file, what it shows, use, media id, author and licence. List what was not found and the fallback chosen. Never ask the owner for missing photos.
4. Photos of identifiable people are style or object references only: never a likeness, never shown in frames.

## 2. Iconography sheet
`assets/refs/<episode>/ICONOGRAPHY.md`: what must and must never appear (deity representation, forbidden imagery, characters' fixed costumes, labels). Every prompt follows it; every self-check tests it.

## 3. Lock locations and characters
- Draw a top-down plan for each recurring place (screen directions: where armies enter, where paths exit). Keep it in review/.
- Generate the character anchor still first (all named characters together) and pass its job id as an `image_references` input to every later still of those characters. Same for the modern family.

## 4. Narration (ElevenLabs)
- Voice JWn8KOVJuYWznmih5YXL (cloned narrator), model eleven_v4, `generations_count` 1, one call per line, all on one flow. Credits = characters. Check `account_get_usage` first.
- Download with `creative_get_generations` (at most 4 ids per call) → `takes/Lnn.mp3`.
- Measure speech end and pauses (`gudi.audio_mix.silences`, -35 dB, 0.12 s).

## 5. Stills (Higgsfield nano_banana_2, 2k, 2 credits)
- Spec file per episode (`stills-v4.json`): id, aspect, which shots it feeds, references, prompt. Every prompt ends with the style line and "No text, letters, numbers or script anywhere in the image."
- Style reference on every still: STYLE-PATNAM (media 85b1b66a-3daa-4ab7-86e0-68bd5da05c9c).
- Save credits: make wide scenes 16:9 and cut two 9:16 shots from them; take close shots as crops of a 2k still or as the last frame of a clip.
- Submit with `generate_image_batch` (independent stills together; dependent ones after their anchor), poll with `jobs_wait`, download, confirm charges in `transactions`.
- Self-check every still: open it, compare with its spec, its reference and ICONOGRAPHY.md; write pass / fail with a reason to `selfcheck-v4.json`.
- A still that misses once is not regenerated: fall back to a safe composition (light, worshippers, hands, objects, an identified exterior) or a crop of a passing still, and note it in the log.

## 6. One review moment
- `scripts/ops/medaram/contact_sheet.py` cuts every shot exactly as it will appear, numbers it, marks clips and self-check results → `review/<episode>-stills-contact-v1.jpg`. Send it once. The owner replies with numbers to fix, or OK.
- Each correction becomes a rule in docs/VISUAL-LESSONS.md before the fix is generated. Fixes requested by the owner are not "retries"; they are logged as a review round.

## 7. Clips (Kling 3.0 pro, image-to-video, at most 3 to 4)
- Only for physical actions the narration names; the still is the start frame. Settings: `mode: pro`, `sound: "off"` (the string; `false` prices at 2/s instead of 1.5/s), 9:16, 4 to 5 s.
- `estimate_video_cost` each, then submit the exact quotes with `generate_video_batch` using `{"ref": "<quote_ref>"}`.
- Check each clip with a frame strip (`fps=1.5,tile`) before using it. In the edit, a clip may be sped up (≤1.35x) so its action finishes inside its shot. A stray artefact can be kept out with a moving ffmpeg crop that follows the action (Medaram S18).

## 8. Edit (`scripts/ops/<episode>/final_v1.py`, then the two tail scripts)
1. Narration stem: takes placed back to back with set gaps; pad inside a take where an action needs time (e.g. 1.0 s after "ఆ నీరు ఎర్రబడింది"). Each take loudnorm -20 LUFS.
2. Timing: `captions.breath_alignment` per line → character times and breath runs (punct_alignment ran up to 1 s early on long lines). Each shot starts 0.15 s before its first word. Caption ranges = breath runs split at every cut (`captions.from_alignment`); fold fragments under 0.7 s into their neighbour in the same shot.
3. Captions: one gold keyword per phrase (`phrase["names"] = [keyword]`; matching is "word starts with keyword").
4. Corner labels: "కోయల గాథ · భావచిత్రం" for legend, "నేటి జాతర · భావచిత్రం" for today; one per stretch.
5. `gudi.film.make_film(spec)`: picture (stills with a slow push, clips), text layers, sound bed, mix check, mux, SRT.
6. `scripts/ops/blessing_tail.py FILM BG OUT "<chant>" "<place>" --voice takes/L15.mp3 --voice-gain 7 --seconds 3.6` (the chant in the narrator's voice over the chant frame).
7. The reel ends on the chant (Karunakar, 29 Nov). No follow card or like/comment/follow ask. `scripts/ops/follow_card.py` stays available but is not used.
8. SRT: the film's phrases plus a cue for the chant. Cover: `assemble.render_cover` with the background copied into `public/` first (it only reads staged files).
9. `scripts/ops/release_check.py MP4 SRT COVER` must return ok (decode, -14 LUFS ±1, true peak ≤ -1, no black, no silence over 2 s, cues valid, 1080x1920 cover).
10. Trial cut (CREATIVE-BRIEF stage 8): copy the film spec, swap only the opening for the runner-up hook (its first frame from approved stills or clips, its on-screen text, its narration take), rebuild, run release_check on it too. Save as `publishing/<ep>/<ep>-trial.mp4`. No new stills or clips.

## 9. Independent review
Launch a separate agent that did not make the video, with the reel, SRT, script, timing file, shot list, iconography sheet and copy. It checks: facts sourced, hook in 3 s, caption sync, chant ending, iconography, shot-to-word, and the rough-cut scene audit from docs/CREATIVE-BRIEF.md (narration, repetition, pace, transitions, visual strength, hook answered by about 20 s, first 3 s readable muted). Apply its fixes in the edit only (timing, captions, labels, crops, copy, cuts); no new clips. The opening must match the mock-up approved at Gate A; a different opening goes back to Karunakar.

## 10. Virality Predictor (optional, never a deciding vote)
Real result: Medaram's opening C scored best here (hook 30) and the reel stalled at 2K views. Use it only to catch a broken edit, not to choose between openings.
Accepts videos up to 16 s only, so run it on the first 15.9 s (the hook and opening): `ffmpeg -t 15.9`, then `media_upload`, PUT with `If-None-Match: *`, `media_confirm`, and `virality_predictor` create with the video media id. It cost 0 credits on 29 Nov 2026. Poll the job with `jobs_wait` (it queues for a few minutes); the result is an HTML page whose embedded JSON holds the scores (overall, hook for 0 to 3 s, viral potential, sustain, peak second). It is a predicted brain-response proxy, not retention data; use it to compare openings, not as a verdict. Medaram test: starting the same clip later changed nothing (hook 24 to 25); opening close on the action and widening out (ffmpeg zoompan from 1.7x to 1x over 1.6 s) lifted the hook to 30 and the first second's engagement from 0.32 to 0.40. Default for new episodes: open close on the ritual action, then widen.

## 11. Publish
Posting time 6 PM IST (Instagram and YouTube). One post per day, never two (28 Nov had Bonalu at 10 AM and Kanipakam at 6 PM; both stalled). Karthika Mondays get the strongest topic. Publishing and scheduling are separate decisions the owner approves.

Trial Reel: every episode also goes out as one Instagram Trial Reel with the runner-up hook, at 1 PM IST the day after the main reel (a festival or date-bound reel: 1 PM the same day, or no trial), via Metricool, share to followers manual, Instagram only (CREATIVE-BRIEF stage 8). It goes to non-followers only and does not count as a main post. The independent review (section 9) checks the trial's first 3 s muted as well.

Platform openings: one story master. A separate opening only for a reason named in the brief (aspect ratio, music licence, a Trial Reel test, a platform title), built from assets already bought.

## 12. Analysis (24 h, 48 h, 7 days)
Read Metricool at each age (YouTube Studio in Chrome for anything missing, such as subscribers gained). Write `episodes/<ep>/RESULTS.md` from the template in docs/AUDIENCE-LESSONS.md and add the row to docs/PERFORMANCE.md. Propose at most one rule per episode; it goes into docs/AUDIENCE-LESSONS.md only when Karunakar accepts it.

## Files per episode
`episodes/<ep>/`: brief.md, brief.json, opening-mockup/, RESULTS.md, script, shots, stills spec, shot-frames map, selfcheck, LOG.md, takes/, stills/, clips/, timing-final. `publishing/<ep>/`: MP4, SRT, cover, captions, release-check.txt.
