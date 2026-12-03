# Sabarimala 18 steps: production log

## 3 Dec 2026
- Gate A approved (Karunakar): original hook wording, Manikandan in traditional iconography. Script v1 approved.
- Quote approved: 16 stills (3 anchors S01 pilgrim, S07 king, S09 Manikandan + 13 scenes) 32 credits, 3 clips 26.25, total 58.25 of 60. Narration about 1,300 ElevenLabs characters. No automatic retries.
- References checked by eye in Chrome (steps, palace, tiger-return mural, bow mural); sources and licences in assets/refs/sabarimala/CREDITS.md.
- Narration: ElevenLabs eleven_v4, voice JWn8KOVJuYWznmih5YXL (Karunakar Kadari clone), flow KhlTc8cZLTDXW0pPVhWF, one take each, four connected passages for natural flow (no added pauses): A hook L01-L07 352 chars (26.6 s), B legend L08-L19 667 (50.2 s), C meaning L20-L26 283 (22.4 s), D chant L27 22 (2.4 s). Total 1,324 characters. "18" spoken as పద్దెనిమిది.
- Anchors: S01 pilgrim (job 3b3e13f5), S07 king (c8252788): 4 credits. Running total 4.0. Style matches the series reference (STYLE-PATNAM, Pancharama P01): ink outlines, painted colour, lamplight. S07 pass. S01 pass as character anchor (face, black clothes, mala, red irumudi), FAIL as the opening shot: he faces the camera, so he reads as coming down the steps, and there are more than 18 steps. Not regenerated (no automatic retries); raised at the contact sheet.
- Anchor S09 Manikandan with the king (602ad60f): 2. Running total 6.0. Pass: same king as S07; boy with small gold crown, golden bell at the chest, blue silk with gold border, red sash, bow in left hand; series style, not mural style.
- Scene stills submitted: S02 S03 S04 S05 S06 S08 S10 S11 S12 S13 S14 S15 S16 (13 x 2 = 26). Running total 32.0 once charged.
- Scene stills charged: 13 x 2 = 26 (transactions confirm 16 Nano Banana 2 charges today). Higgsfield total 32.0 of 60.
- Self-check (style, characters, props against ICONOGRAPHY.md and the anchors): pass on S02 S03 S04 S06 S07 S08 S09 S10 S11 S13 S14 S16. Faults: S05 pilgrims face camera and read as walking down the steps (crop for L06 hides the feet; flagged). S12 shows the aim, not the slaying (flagged as static). S15 arrowhead points back at the archer (fault; no crop keeps the arrow and fixes it). S06 shows about 18 steps; count to be confirmed in the edit.
- Opening: S16 (from behind, climbing to the light) replaces S01 for L01 and as C1's start frame; S01 kept as the character anchor and the L02 crop on the bundle. Change from the approved mock-up: needs Karunakar's OK.
- Contact sheet with narration under each frame: review/sabarimala-stills-contact-v1.jpg (scripts/ops/sabarimala/contact_sheet.py).
- Option for the arrow: S15 v2 (2) + C3 shortened to 3 s (5.25, quoted) keeps the total at 56.75 of 60.
- Karunakar (13:07): S16 rear-view opening approved in principle; S15 direction fix approved (2). Asked: verify staircase and count before purchases; arrow animated in the edit; C3 to Mahishi's defeat; one clip plan within 60.
- Staircase verified: S06 exactly 18 steps (pass). S16 about 20, top fading into light (not a clean 18): options in motion-plan-v2.md.
- Narration windows measured: timing-v1.md (silence detection matched to every sentence break).
- Arrow sprite lifted from S15 v1 by colour key: edit/arrow-sprite.png (works).
- Motion plan v2: S15 v2 clean plate 2, C1 5 s 8.75, C3 Mahishi 5 s 8.75, C2 3 s 5.25 = 24.75; total 56.75 (58.75 with S16 v2). Nothing bought; awaiting approval.
- Karunakar (13:16): proceed S16 + S15, then three clips, cap 58.75; S16 exactly 18 steps checked against the real staircase before C1; opening = one or two steps; ending must place him at the top (composite from existing assets, flag if not clean); Mahishi = stylised struggle, no arrow strike; L06 straight after L01; no paid retries.
- Narration v2 (no re-recording): L01, L06 without "అందుకే", L02-L05, L07; cuts inside measured pauses; hook answered 4.9-7.9 s; 101.9 s (takes/narration-v2.wav, scripts/ops/sabarimala/narration_v2.py).
- S16 v2 (job 9283e49f) 2 + S15 v2 (08b833a7) 2. Running total 36.0. S15 v2 pass (empty sky, release pose). S16 v2 FAIL on count: about 28 steps (19 tread edges above, 9 below), though its surroundings (flagstaff, landing wall, red-roof shrines, rails) match the reference best. Not used for C1.
- Composite instead (0 credits, scripts/ops/sabarimala/stair_composite.py): pilgrim cut from S16 v2 by hue and blue-ratio key (edit/pilgrim-cut.png) placed on S06 (exactly 18 steps): S17 opening (feet on step 2) and S18 ending (on step 18 in the light). Both clean at film size. Surroundings vs the real staircase: S06 lacks the flagstaff and red-roof shrines, adds scroll rail-ends, and (like S16 v2) draws the flight much wider than the real one. Flagged; C1 held for Karunakar.
- C3 Mahishi (kling3_0 5 s from S12, job ec4a53a8) 8.75 and C2 tigress (3 s from S13, a31ceacc) 5.25. Running total 50.0. C3: he lowers the bow (no arrow fired), she lunges, brief struggle in dust, her silhouette vanishes, he ends calm; no blood. First 0.9 s still shows the nocked arrow from the start frame: start the cut at 0.9 s. C2: tigress walks through the gate, court steps back. Both pass.
- Remaining within the 58.75 cap: 8.75 = C1 only.
- Karunakar (13:38): opening = closer crop, less invented architecture, భావచిత్రం visible, one or two natural steps; ending = fix the float, both feet on the landing, scale and light to perspective, not animated from step 2; 5+8+3+2 on the separate 18-step graphic as an explanatory illustration; then C1 (8.75), total 58.75.
- Free fixes: cut-out rebuilt (stubs and step-line fragments removed, contour smoothed, ink outline redrawn); standing variant edit/pilgrim-standing.png (left lower leg and hem mirrored, seam blended) so both feet are planted. S17-open-crop.png: close 9:16 crop (pilgrim, feet, irumudi, nearby steps; only rail edges and wall corners). S18-end-composite / S18-end-crop.png: a short painted gold landing beyond step 18, both feet on it, scale 0.37 (step-width ratio 379/935), dimmed 0.78 against the glow, soft contact shadow; he is whole in the 9:16 crop. Labels previewed: భావచిత్రం on opening and ending, వివరణ చిత్రం on the S06 count graphic (review/sabarimala-labels-preview.jpg). Hook text to move below the irumudi in the edit.
- C1 (kling3_0 5 s from S17-open-crop, upload f76e644f, job 1aebf7a2) 8.75. Running total 58.75 = cap. Pass on motion: about two steps, feet land on the treads, weight transfers, camera rises behind him. Faults (no retry): the staircase drifts, so by 4.4 s 17 steps show in frame with him on about the fourth (implies about 20); a doorway edge appears at the top from about 4.2 s. Mitigation in the edit: use 0-3.6 s slowed to fill L01's 4.5 s, and crop the top so the doorway and upper steps stay out.

## 2026-12-03 Rough cut v1 (no new spend)
- rough-cut/sabarimala-rough-v1.mp4: 1080x1920, 30 fps, 103.0 s. Mix -14.4 LUFS, peak -1.5 dBTP, 0 clipped, narration corr 0.966, lag 0 ms. No black frames detected.
- Layout fixes: hook "శబరిమల" above the bundle, question line auto-fitted and clear of head and hands; step groups 5 / 8 / 3 / 2 light fully within 0.25 s of each word (tread plus riser); ending is an upper-body crop toward the light (S19), bg crop above the step edges; L25 callback zoom 1.12 top-anchored, head and bundle in frame; arrow trail stronger.
- C1 used 0 to 4.0 s only (clean count). No retries. Spend unchanged: Higgsfield 58.75, ElevenLabs 1,324 chars.
- Known for v2: captions not burned (after picture lock); ending pilgrim is a 2.1x upscale, slightly soft.

## 2026-12-03 Rough cut v2: burned captions (no new spend)
- Word timings: ElevenLabs Scribe v1 on the recorded takes A, B, C (0 credits, quoted first), saved as takes/*.words.json; mapped onto the film through the narration v2 reorder.
- 51 captions (scripts/ops/sabarimala/captions_v2.py, rough_cut_v2.py): one short phrase at a time, one gold keyword (script keyword where the phrase holds it). None under the opening question (0-4.71 s), the step-group labels (81.33-90.45 s) or the chant text (99.30 s on). "ఒక నమ్మకం ప్రకారం" held 79.77-81.33 s, until "5 ఇంద్రియాలు" appears.
- Placement checked frame by frame: top on S05, coconut (raised to y 110 to clear the pouring hand), S03, legend palace and riverbank shots, the battle, the tiger return, king bows, the arrow sky and the faces crop; low elsewhere, mid on the climb callback. Clear of the irumudi, coconut preparation and battle action.
- rough-cut/sabarimala-rough-v2.mp4 (103.0 s, same picture and mix as v1, -14.4 LUFS, no black frames) and sabarimala-v2.te.srt. Spend unchanged: Higgsfield 58.75, ElevenLabs 1,324 chars.

## 2026-12-03 Rough cut v3 (no new spend)
- L06 (4.71-8.18 s): the camera-facing pilgrims (S05) replaced by the rear-view pilgrim on the verified 18-step staircase (S17-open-composite), slow push toward him and the light.
- "శబరిమల": Noto Sans Telugu Bold 96 px (was Medium 56), gold with an 8 px ink stroke over a soft top shade, clear of the irumudi through the whole hook (knot top measured at 120 px or lower).
- Chant: one continuous call (scripts/ops/sabarimala/narration_v3.py, takes/narration-v3.wav). The take's 0.37 s pause between శరణం and అయ్యప్ప removed: శరణం kept through its nasal tail (1.40 s), resumed at 1.58 s before the అయ్యప్ప onset, 40 ms crossfade, no added pause. Chant 99.45-101.67 s; text up at 99.40, held through the call, picture fades to dark 101.95-103.0.
- rough-cut/sabarimala-rough-v3.mp4 (103.0 s, -14.4 LUFS, 0 clipped, no black frames) and sabarimala-v3.te.srt (captions unchanged).
- Quote, not bought (kling3_0 std, sound off, 1.25 credits/s): K1 ghee pour from S02 4 s = 5.00; K2 irumudi tying from S03 5 s = 6.25; K3 king lifts the infant from S08 5 s = 6.25; K4 king joins palms and bows from S14 4 s = 5.00. All four 22.50 (total 81.25); K1 + K2 only 11.25 (total 70.00).

## 2026-12-03 Chant v4 for approval (film not rebuilt; paid action clips on hold)
- Checked the exported v3 audio (pitch, level, zero-crossing every 10 ms): after "శరణం" the voice decayed, then the ducked tanpura bed swelled back for about 0.26 s (the held drone heard in the gap), then an in-breath before "అయ్యప్ప". The first join (స్వామియే -> శరణం) has no pause: it is the "శ" hiss.
- narration_v4.py: 30 ms trimmed from the middle of the "శ" hiss; "శరణం" kept to the end of its voiced nasal (1.305 s, fade on its own decay), the click and breath skipped, "అయ్యప్ప" from 1.645 s just before its onset; no overlap, no syllable cut. Chant 2.03 s (take 2.43).
- gudi/audio_mix.mix gains hold=[(start, end)]: an inaudible key keeps the bed ducked through a continuous call. In the export the second join is now a 40 ms dip with no drone and no breath.
- review/chant/chant-v4-in-film.wav (as it will sound in the film) and chant-v4-dry.wav. Fallback if it still reads as two phrases: one fresh continuous take, 22 characters on ElevenLabs (about 22 credits).

## 2026-12-03 Chant re-recorded as one continuous take (dry, for approval)
- Karunakar: re-record "స్వామియే శరణమయ్యప్ప" as one take, స్వామియే stretched, శరణమయ్యప్ప in one breath, same voice, warm devotional.
- ElevenLabs eleven_v4, voice JWn8KOVJuYWznmih5YXL, flow KhlTc8cZLTDXW0pPVhWF, node x445zpkWTAjblOmVzAEW, one take: "[warmly] [devotional call, drawn out] స్వామియే శరణమయ్యప్ప." 58 credits (quoted 58 before generating; the earlier "about 22" counted the words only, not the direction tags). ElevenLabs total 1,382.
- takes/D2-chant-continuous.mp3, 3.28 s. Measured: స్ 0.06-0.27, వామియే stretched 0.28-1.39 (pitch rising 113 to 262 Hz), శ hiss 1.40-1.61, voice unbroken through రణమయ్య 1.62-2.30 (held high, then falling), the ప్ప stop closure 2.38-2.45 (the consonant, not a pause), final ప్పా 2.46-2.85 falling to 98 Hz, soft exhale to 3.1. No breath or silence between శరణం and అయ్యప్ప. Not mixed, no echo, not in the film.

## 2026-12-03 Rough cut v4: approved continuous chant locked (no new spend)
- Karunakar approved chant-v5-dry-continuous-take.mp3 (takes/D2-chant-continuous.mp3). Locked: used unedited at 99.45 s (narration_v5.py, takes/narration-v5.wav), delivery and timing preserved.
- Light echo on the chant only: two short, quiet reflections (110 ms at 0.16, 190 ms at 0.08) so the words stay clear.
- Music held quiet under the call and through the final fade (audio_mix hold 99.40-103.70); checked in the export: voice continuous 99.51-102.31, bed only fades after it.
- Chant text now matches the take, "స్వామియే శరణమయ్యప్ప": "స్వామియే" up at its first sound (99.49), "శరణమయ్యప్ప" joins in place on the "శ" onset (100.85), held to the end of the voice, picture fades 102.55-103.70. Film runs 103.70 s (was 103.0) to keep the take's natural ending.
- rough-cut/sabarimala-rough-v4.mp4: -14.3 LUFS, -1.5 dBTP, 0 clipped, no black frames, 51 captions unchanged. Paid action clips still on hold.

## 2026-12-03 Rough cut v5: two action clips (Higgsfield total 70.00)
- Chant and its ending locked (v4).
- K1 ghee pouring (kling3_0 std, sound off, 4 s, start S02 upload 7547c6b6, job fde111c0) 5.00. Running total 63.75. Pass: one continuous stream into the coconut hole for about 3.2 s, then the same brass jug tips back upright and the stream stops; hands, bangles, rudraksha band, coconut, bundle, lamp and bowls match S02; style holds. Used whole (4.04 s over 10.50-14.33, 1.05x).
- K2 irumudi knot (5 s, start S03's own generation 42f16008: the S03 re-upload was rejected by Higgsfield moderation, not retried; job 8a32a27d) 6.25. Running total 70.00 = quoted plan. Pass: settles the coconut, gathers the two red ends, pulls the neck tight with a clear tug; man, mala, bundle and lamp match; doorway figures stay still. Note: the finished neck reads as a cinched twist with a couple of wraps rather than one tidy knot. Cut from 0.80 s (natural speed over 14.33-18.58), so the gather and tightening fill L04 and the tug lands on "మోసుకొచ్చే నెయ్యి అది".
- Captions unchanged except: the L02 caption now stops at the cut into the ghee shot (10.50), and the ghee-shot captions sit at y 60 above the pouring hand.
- rough-cut/sabarimala-rough-v5.mp4: 103.7 s, -14.3 LUFS, -1.5 dBTP, 0 clipped, no black frames, 51 captions. King clips (K3, K4) on hold.

## 2026-12-03 Irumudi shape check on v5 (no spend; v5 not yet picture-approved)
- Karunakar: twisted knot acceptable if the coconut stays enclosed and the bundle matches the next shot; new check: the irumudi keeps two compartments after tightening (added to ICONOGRAPHY.md and VISUAL-LESSONS 34).
- K2: coconut stays enclosed (pass). Two compartments: FAIL, it ends as one round pouch (the S03 still already showed a single open bag). Next shot (S04, the mala) shows no bundle; the nearest irumudi shots (C1 climb, S01 on head at 8.2-10.5 s) show two lobes with the coconut face showing, so the tied pouch doesn't match them.
- Also found: the bundle in the ghee shot (S02/K1) is a boxed parcel with a bow, not an irumudi.
- review/irumudi-shape-check-v5.jpg. Nothing re-cut or bought; options held for Karunakar's v5 review.

## 2026-12-03 Ghee crop + new tying still S03v2 (Higgsfield total 72.00)
- Ghee shot: parcel cropped out (K1 box 420,180-1080,1353, about 1.6x, softer); pour, jug and coconut stay fully in view, a thin cloth corner remains at the left edge behind the coconut; its two captions sit in the band above the pouring hand (y 14). In rough_cut_v6.py; not rendered yet.
- Irumudi structure verified by eye (Google Images in Chrome; copyrighted photos, verification only, nothing used as a generation input): one long cloth bag, a pouch at each end (munmudi front with the ghee coconut, pinmudi back), opening at the centre, each pouch's mouth bound tight with cord near the middle so the bundle is two rounded lobes joined by a short tied waist; coconut fully enclosed. Text sources: oneandonlykerala.blogspot.com (two compartments, opening at the centre, coconuts inside mudra bags), incredibleindia.gov.in (two-compartment bundle), team-bhp.com (2 sections, small coconut pouches). The on-head anchor (S01, C1) is not accurate on this: exposed coconut and a flared top knot.
- S03v2 (nano_banana_2, refs S03 job 42f16008 for scene and character + STYLE-PATNAM, job 29d763d1) 2.00. Running total 72.00. Check: PASS on two compartments, coconut hidden, no bow or box, same man, doorway figures, stool, lamp, style. FAIL on the tying arrangement: the cord is wrapped around the body of the front compartment (trussed in loops), and the back compartment is tied at its outer end with a frill, not at the centre; the middle is a twisted waist, not a short tied band. Not animated; no retry. Held for Karunakar.

## 2026-12-03 Bundle-detail review closed (Karunakar)
- Decision: keep the original v5 tying clip (K2) and the v5 ghee-shot framing; the simplified irumudi depiction is accepted. S03v2 not used, no further tying clip bought. The ghee crop (rough_cut_v6.py) is withdrawn; captions_v2.py is back to the v5 placement. Approved chant unchanged.
- Current cut stays rough-cut/sabarimala-rough-v5.mp4. Higgsfield total 72.00 (S03v2 2.00 spent, unused). King clips on hold. v5 awaits Karunakar's whole-film review; not picture-approved.

## 2026-12-03 King clips, picture lock v6, release package (Higgsfield total 83.25)
- K3 infant (kling3_0 std, sound off, 5 s, start S08's own generation e0387848, job 520f1a5c) 6.25. Running total 78.25. Pass: the king draws the already-held baby smoothly to his chest and cradles him; crown, face, jewellery and the bell carry; style holds (crown detail shifts slightly mid-move). Whole clip over L09 (28.97-33.84, 1.03x).
- K4 bow (4 s, start S14's own generation caa26157, job a975cdce) 5.00. Running total 83.25 = approved. Pass: palms joined throughout, the bow deepens over about 2 s and is held; boy and tiger still; crown, face, jewellery hold. 0-3.40 s over L17 (62.82-66.15), natural speed.
- Flagged, not changed (v5 kept as instructed): the L10 bell close-up (33.84 s, S08 crop) still shows the baby held up, right after K3 ends with him at the king's chest.
- Renderer: clips now decode lazily, at most two in memory (the seven clips at full size ran the 8 GB box out of memory; output unchanged).
- Picture lock: rough-cut/sabarimala-rough-v6.mp4, 103.7 s, 1080x1920, 30 fps, -14.3 LUFS, -1.5 dBTP, 0 clipped, no black frames, 51 captions, approved chant unchanged.
- Release package (release/): master mp4 (same file for Reels and Shorts), cover and grid check, Telugu SRT, METADATA.md (titles, descriptions with Kerala Tourism sources and the illustration note, tags, Instagram caption with a ritual share line, posting notes). Not published or scheduled: waits for Karunakar's full phone watch and yes.
- Totals: Higgsfield 83.25 credits (stills 38.00 incl. the unused S03v2; clips C1 C2 C3 22.75; action clips K1 K2 K3 K4 22.50), ElevenLabs 1,382 characters (Scribe transcriptions 0).

## 2026-12-03 Final: picture approved, subtitles completed
- Karunakar: picture stays approved; no more visual changes or purchases. Final Higgsfield spend 83.25 credits.
- release/sabarimala-18-steps-telugu.srt now carries every spoken word (58 cues): the 51 burned-caption phrases plus subtitle-only cues for the opening question (L01), the step groups (L21-L24) and the approved chant "స్వామియే శరణమయ్యప్ప" (99.49-102.50). Checked word by word against the Scribe word lists; nothing missing. Burned captions unchanged (captions_v2.full_srt_cues, subtitle file only).
- METADATA.md: the "upload unpublished, for search only" instruction removed.

## 2026-12-03 Scheduled
- Karunakar (17:08): schedule for 6 PM today. Metricool: Instagram Reel 452411018 and YouTube Short 452411097, both PENDING for 18:00 IST (publishing/ep-sabarimala-18-steps/scheduled.txt).
