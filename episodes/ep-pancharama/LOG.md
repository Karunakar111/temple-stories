# Pancharama LOG

## Spend (Higgsfield cap 60)
- Stills v1: 13 x 2 = 26.0 (nano_banana_2, 2k, style ref). Running total: 26.0
- Clips: none yet. Quote sent separately.

## ElevenLabs
- Flow j22oZBSxwRVCFsJyD1u3, voice JWn8KOVJuYWznmih5YXL, eleven_v4, 1 take per line.
- L01-L15 recorded: 884 credits. Speech total 73.1 s (takes/durations.txt).

## Self-check v1
- No temple architecture used: Commons refs unreachable from mobile session (no Chrome). Five temples shown as five lamps (P02) and five landing lights (P15).
- P13: model drew Kumaraswamy with six faces and Tarakasura with many heads, which clashes with P09/P10/P11/P12. Fix free: crop to fire arrow + glowing linga, x 0.40-0.85, y 0.30-1.0 (heads excluded).
- P05 bus: no readable text. P07 small generic gopuram far right, acceptable.
- P09 linga hangs at chest, not throat; reads fine for "మెడలో".
- P14 reads as a broken linga plus four pieces (five total).

## 1 Dec 2026
- Approved: option A (L03, L05 dropped) and the P01 opening clip.
- Clip P01: kling3_0 pro, 5 s, sound off: 7.5. Running total: 33.5 of 60.
- Cut v1: 61.2 s film + 3.2 s chant tail = 64.4 s. -14.3 LUFS, TP -1.4. Hook answered at L04, 11.9 s.
- Added S02b (P05 bus, fit) on L02 so P02 doesn't hold for 8 s.
- Review 1 (1 Dec): v2, all free. Order L01 -> L04 -> L02 -> L06 (answer starts 6.5 s). Map of the five towns on L02 (Natural Earth 10m; coordinates from Wikipedia infoboxes and the East Godavari district site), each name lit as spoken, no caption over it. F5-wide / F5-close: exactly five detached fragments edited from P14 (scripts/ops/pancharama/fragments.py), replace P14. Opener starts at the lamp lift (P01-clip from 2.8 s, 0.85x, last frame held), title + question on screen through L01. Caption breaks fixed (దండం పెట్టినప్పుడు, మళ్లీ కలవబోయాయట). Full SRT includes every spoken line + chant.
- v2: 64.3 s, -14.3 LUFS, TP -1.2. Higgsfield total unchanged: 33.5.
- Review 2 (1 Dec): L09 dropped. Strike clip bought: kling3_0 pro 5 s, start P10 crop, end frame = linga removed + five small canonical fragments (fraglib.py): 7.5. Running total: 41.0 of 60.
- Clip read frame by frame: arrow enters 2.33, touches the visible linga 3.44-3.48, flash 3.52-3.73, linga splits 3.77-4.03, five pieces move outward 4.03-4.8. Count holds at five. Used 1.63-4.32 at 0.8x so the hit lands on "పగలగొట్టాడు" (33.14); nothing trimmed out of the strike or split.
- v3: all motion from timeline v1 built in the edit (anim.py). P06 has four bands, not five, so they light together (no count) on "ఒకే లింగం". Same five fragment shapes in the question ring, the isolated scene, Om pulse, inward slide (stops short) and map flight. Captions never merge across lines. 58.8 s, -14.3 LUFS, TP -1.3.
- Release prep (1 Dec): cover = hook frame at 1.7 s; IG caption and YouTube title/description/tags written; release check ok (58.8 s, -14.2 LUFS, TP -1.3, 29 cues, sha 9cb801d8098c004c). Audio check via ElevenLabs Scribe (323 ElevenLabs credits): words complete, captions lead by 0.03-0.38 s; two words flagged for an ear check (see publishing/ep-pancharama/audio-check.txt). Higgsfield total stays 41.0.
- Seasonal kicker "కార్తీక మాసం ప్రత్యేకం" added above the title on frame 1 (0 to 6.57 s) and the cover (new 'kicker' text kind in src/preview/TextLayers.tsx). Audio and timing unchanged. Release check ok, sha a10d4f54c577faa0. Higgsfield total 41.0.
- Title block (kicker, title, question) now on the first shot only (0 to 3.91 s); over the lamps the spoken question runs as a normal caption. Release check ok.
