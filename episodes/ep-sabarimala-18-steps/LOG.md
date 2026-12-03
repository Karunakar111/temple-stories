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
