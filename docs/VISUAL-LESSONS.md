# Visual lessons (rules from Karunakar's corrections)

The daily agent reads this before planning any episode. Each line is a rule that came from a correction; the episode in brackets is where it was learned.

## Sacred images
1. No sacred image without a verified reference. If there is no photo, show it through light, people, hands and objects. (series rule)
2. Never invent a deity image. Where a deity has no idol (Medaram), the pole, turmeric, vermilion and casket stand for the goddesses. (Medaram)
3. Labels: భావచిత్రం for illustrations, ప్రతీకాత్మక చిత్రం for symbolic historical scenes; one label per shot, never two. (EP07)
4. A portrait of one person, or dress from another region, is not proof of what a ritual's priests wear. Use identified references of that ritual. (Medaram)

## Story to picture
5. Each spoken action gets its own picture, landing on the words that name it; each action plays to completion. (Bonalu, EP07)
6. When a name is spoken, show that person on the name and leave before the next name; never hold one deity while another is named. (EP07)
7. Open on the ritual action viewers know (the offering, the scale), not on a wide view of the temple. Identify the place immediately. (Medaram)
8. The last image returns to the first object. (series rule)
9. Lock locations before shots: one settlement layout, one path direction, one current layout of the shrine. Spatial repairs cost more than planning. (EP07, Medaram)
10. Check every frame for duplicates of unique objects (a fourth chariot, a second king). (EP07)
11. Crowd states must read correctly: a waiting rope is slack, people waiting stand upright and relaxed. (EP07)
12. A camera push suits a reflective still; it never replaces a narrated physical action. (Medaram draft)

## Text on screen
13. One readable text element at a time. No title over a caption. (EP07)
14. Ritual-name cards carry no subtitle beneath them. (EP07)
15. No AI-generated Telugu text inside images; all Telugu is added in the edit. (series rule)

## Craft
16. Keep the hero's clothes, props and setting identical across a sequence (same railing, canopy, broom). (EP07)
17. Every still passes a self-check against its spec and reference before it is animated. One miss falls back to a safe composition; no paid retries. (Medaram pilot)
18. When the narration names an object, that object is visible in the shot carrying those words (the casket on "కుంకుమ భరిణి"), next to whatever already stands for the deity, never turning into it. (Medaram)
19. Searchers follow the screen direction of the person they search for: from behind, moving away along her route. (Medaram)
20. Background shrines grow their own gods (Sakshi Ganapathi, 30 Nov 2026): any sanctum, niche or doorway in a crowd or road scene came back with an invented, wrongly coloured deity (K02, K04, K10, K11). Prompt "empty dark niche with a lamp" and crop or paint it dark before review; only the iconography-sheet idol may appear.
21. Vehicles and plaques get readable or fake text (K02 bus "APS RTC", K03 plaque). Check every vehicle and sign at full size; crop them out.
22. A symbolic count must match the line exactly: "five pieces" shows five detached pieces, never four around an intact object. (Pancharama)
23. When the narration names real places, show where they are (a simple accurate map, each lit as spoken) before any symbol. Lamps or lights do not tell viewers which temple is which. (Pancharama)
24. Props drift between shots: the same clay pot came back plain in the wide and painted with a zigzag band in the insert (Rajanna opening, O1 vs O3). Name prop details in every prompt ("plain unpainted clay pot, white cloth tied with jute string") and check props across shots, not just faces.
25. A reference image does not set the style if the prompt names another one. The Rajanna opening stills were prompted "Cinematic realistic film still ... shallow depth of field" with the illustrated anchors attached; the prompt won and all four came back photoreal. Lead every prompt with the anchor style in words, never write realism or camera words that imply photography, and compare style against the anchor sheet first in every self-check, before faces and props.
26. A prop described in the shared prompt block gets drawn into every shot. The Rajanna batch put the covered offering pot into the drought, vow, rain and paddy scenes, before the pot exists (fixed by crops and one clone, no retry). Describe a story prop only in the prompts of the shots where it belongs, and check story order (does this object exist yet?) in the self-check.

27. "Seen from behind, palms joined" makes the image model draw the joined hands on the person's back (Rajanna E3c). Joined palms can't show from directly behind: ask for a three-quarter rear or profile view so the hands are visible in front of the chest.
28. Naming an off-screen character in a lip-sync prompt ("answers the old man off-screen left") makes the video model draw that character into the frame edge, with a moving mouth (Rajanna R03). Describe only the speaker and his eyeline direction; never name who is off-screen.
29. This workspace's ffmpeg/libass draws Telugu without conjunct shaping (ప్ర came out as వ్ర with a visible virama; Rajanna Instagram captions). Never burn Telugu text with the subtitles/ass filter: render each caption with PIL using layout_engine=RAQM and overlay the PNGs. Check one conjunct-heavy caption by eye before export.

30. **Standing rule (Karunakar, 3 Dec 2026): the strongest moment plus the question in the first 2 seconds, before any title, logo or setup.** Every episode, every format, short or long. The title, logo, place card and scene-setting come after, or not at all. Rajanna opened on its title card and a slow setup: retention fell from 100% to about 30% in the first 10 to 15 s, then stayed almost flat to the end (about 25% watched all 2:58). The story held; the opening lost 70%, mostly non-followers from the Reels tab. Vemulawada (700K+) opened on the king's hunt. Checked at Gate A (hooks and mock-up) and in the rough-cut audit.

31. **Standing rule (Karunakar, 3 Dec 2026): important narrated actions need real movement in the picture; pans and zooms over a still don't count.** Pouring, tying, lifting, bowing and similar beats get a short image-to-video clip doing one clear action, timed to its narration line, start frame from the approved still so style and character designs hold. Quote durations and cost first.
32. A take's own pause inside a short call (the chant "స్వామియే శరణం | అయ్యప్ప") reads as a break in the call. Fix in the edit: keep the first word through its decaying tail, resume just before the next onset, 40 ms crossfade (Sabarimala narration_v3.py). Never close the gap by trimming into either word.
33. Word timings for captions: ElevenLabs Scribe on the recorded take node costs 0 credits (quote it first) and returns per-word start and end; save them next to the take (takes/*.words.json).
34. **Check (Karunakar, 3 Dec 2026): the irumudi keeps its two-compartment shape in every shot, including after it is tied or tightened** (front pouch with the ghee coconut, back pouch, knot between), never a single round pouch or a gift-wrapped parcel. Compare every bundle on screen with the on-head anchor before accepting a still or clip. Sabarimala v5: K2 (tied single pouch) and S02/K1 (boxed parcel) fail this; S01 and C1 pass.
