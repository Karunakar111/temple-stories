# Laksha Deepalu · లక్ష దీపాలు

One lakh virtual deepams for Lord Ayyappa, on @gudikathalu.
Launch 20 Dec 2026 · Finale on Makara Jyothi, 14 Jan 2027 (confirm 14 vs 15 Jan with the Travancore Devaswom Board)

Status: **planning, 17 Dec 2026.** No paid assets generated. No production code built. Visual direction awaits approval.

Campaign plan (mechanic, goal maths, rules, calendar): [Makara Jyothi deepam campaign plan](https://claude.ai/artifact/8wj5aizyQhSeJxN5ap4KNy)

---

## 1. Decisions

| # | Decision | Why |
|---|---|---|
| D1 | Every follower is one deepam at a fixed, numbered position on one Sabarimala-inspired night hill. Deepam #N never moves. | Devotees can trust "my deepam" across days. A seeded layout file is generated once and never regenerated. |
| D2 | Blender renders the **3D plates only**: hill, deepams, light, camera. **No text in Blender.** | Blender and this workspace's ffmpeg/libass can't shape Telugu conjuncts (VISUAL-LESSONS #29). Keeping names out of the 3D render also keeps them out of the public repo. |
| D3 | All text (counter, names, captions, labels) is composited afterwards with PIL `layout_engine=RAQM` + ffmpeg, using the repo's Noto Sans Telugu fonts. | This is the shaping path the repo has already proved. RAQM is available in this workspace. |
| D4 | Names are pinned to deepams via 2D anchor points that Blender exports per frame (same idea as `route2d.json` in the existing render CI). | A name card can track its own deepam through a moving camera without rendering text in 3D. |
| D5 | 3D renders run on the **existing `render.yml` GitHub Actions workflow, unchanged.** Laksha code lives on its own branch (`laksha-deepalu-render`), passed as the workflow's `ref` input, and its own `ci/encode.sh` pushes to a separate `laksha-out` branch. | The workflow already loads all its logic from `ci/*.sh` on the `ref` branch, so main, `render-jobs`, `render-out` and every existing episode stay untouched. Standard runners cost nothing on a public repo. |
| D6 | Engine: **Eevee, 16 samples, 1080x1920 native, 30 fps.** Not Cycles. | Cycles on these runners took about 115 s/frame (Gudimallam look test), and its noise conflicts with the no-grain rule. Eevee has no sampling noise. |
| D7 | Daily reels use **0 Higgsfield and 0 ElevenLabs credits.** Spoken audio is limited to clips already recorded (the chant) plus a fixed bank of lines recorded once, if you approve. Numbers appear on screen only and are never spoken. | Spoken numbers change daily and would need new TTS every day. |
| D8 | Devotee names, handles and follower data live only in `laksha-deepalu/data/` (gitignored), on your Mac or in the Claude workspace. | The repo is public. Collecting commenters' handles in a public repo would be publishing their data. |
| D9 | Every reel carries a small "భావచిత్రం · వర్చువల్ దీపాలు" label, and the finale says plainly that the deepams are a virtual offering. | Requirement 9, VISUAL-LESSONS #3. It also stays clear of any claim about the real Makara Jyothi. |
| D10 | Lamps never go out on screen. The lit count equals the real net follower count for that day, and if it dips, the next render simply shows that number. | The count stays honest, with no sad "lamps dying" moments. |

---

## 2. Infrastructure audit (temple-stories, as of 17 Dec 2026)

### What exists

| Area | What's there | Reuse for Laksha Deepalu |
|---|---|---|
| **Repo** | Public, `Karunakar111/temple-stories`, about 4 GB, 1,669 files. Remotion 4.0.545 project (React, `@remotion/three`) + Python package `gudi/` (daily runner, ledger, caps, review, render verify). | Folder conventions, review flow, caps discipline. |
| **3D render CI** | `.github/workflows/render.yml` (workflow_dispatch). Splits frames across up to 20 runners (`chunks`), each runs `ci/setup.sh` + `ci/render-chunk.sh`, then `ci/encode.sh` stitches and force-pushes to `render-out`. The scripts live on the `render-jobs` branch. | **Reused as is.** Laksha gets its own `ci/` on its own branch (D5). |
| **Blender** | Headless `bpy==5.3.0` from pip on Python 3.13, Mesa software GL (no GPU). Scenes: `tirumala_v2.py` (Eevee, 810x1440, 16 samples), `gudimallam_layout.py` (Eevee), `gudimallam_look.py` (Cycles 1080x1920). Kit: `scripts/ops/kit/kit.py` (flat illustrated pieces, baked colour attribute, swami, `steps18`, chariot). | Same bpy version and CI. Kit style is flat and illustrative, so it's **not** the target look (requirement 8). Its `steps18` piece is a usable starting point for the summit. |
| **Remotion** | `src/three/HillFlyover.tsx`, devotee and courtyard test components. | Optional later for UI motion. Not on the critical path (Chrome download in this workspace is uncertain). |
| **Text** | `assets/fonts/NotoSansTelugu_{500,700,900}.ttf`. VISUAL-LESSONS #29: PIL + RAQM for Telugu. | Counter, names and captions (D3). |
| **Higgsfield** | `gudi/paid/higgsfield.py`, `config/production.json` (nano_banana_2 at `resolution: 2k`, 2 credits/image; kling3_0 pro at 1.5 credits/s), via the MCP connector. Caps in `config/pipeline.json`. | **Optional, launch only:** one hero still or clip, quoted before spending. |
| **ElevenLabs** | `gudi/paid/elevenlabs.py`, `tts_once.py`, `scripts/fetch-narration.sh` (Speech History download on the Starter plan), about 1 credit/character on eleven_v4. Scribe word timings cost 0 credits (#33). | **Optional, once:** a small bank of fixed Telugu lines in your cloned voice, quoted before spending. Existing chant take: "స్వామియే శరణం అయ్యప్ప" (Sabarimala, #32). |
| **Rules** | `docs/VISUAL-LESSONS.md` (34 rules), standing rules on the 2-second hook (#30), sacred images (#1 and #2), one text element at a time (#13). | All apply. |

### Gaps

- `config/pipeline.json` caps are the week-1 numbers (Higgsfield 355.5, ElevenLabs 8,098). Laksha needs its own cap block, set by you, before any paid step.
- Audio takes are gitignored and live on your Mac. The chant take has to be copied into `laksha-deepalu/audio/` locally.
- There's no Instagram data access. The follower count is typed in by you each day. Comments come from a manual export or the Graph API (decision needed).
- The existing `encode.sh` puts frames over a paper-coloured background and pushes to `render-out`. Laksha needs its own encode (opaque night frames, its own output branch).

---

## 3. Reference analysis: @indiakifauj (Day 2 reel, 80 s screen recording)

| Element | What they do | What we take | What we change |
|---|---|---|---|
| **Mechanic** | Follow = 1 sainik, live count vs a 1 lakh target, deadline (1 Jan, "22 din baaki"). | Follow = 1 deepam, live count, deadline. | No enemy and no "vs" board. The opponent is darkness: the hill starts dark and fills with light. |
| **Story arc** | Recap ("yesterday he stood alone") → reveal ("today 21,000 stand with him") → stakes → flashback to 1 → "you followed" → each follow drops a new soldier → named heroes → wall of handles → deadline → target card ("79,000 aur chahiye") → mock Follow button tap → "comment ME" → "din ginte raho". | The same arc, compressed to 25 to 30 s. | Devotional tone, Telugu captions, chant ending. |
| **Personalisation** | Lower-third cards "SAINIK #1 · SAKSHAM DANGWAL" on hero close-ups, white handle pills floating over the crowd, a full-screen scrolling grid of handles. | Numbered name cards pinned to a specific deepam, plus a scrolling name wall. | Name cards follow the deepam's own on-screen position (D4). No mascot faces. |
| **Counter design** | Top bar: two team boxes + thin progress line. Day badge top-left, red deadline chip top-right. A tiny counter that **counts up from 1 to today's number** across the first shots. Mid-reel big target card: huge outlined yellow number, green bar, red "still needed". | Day badge, count-up across the opening shots, deadline chip, big target card mid-reel. | One clean strip (no vs), brass and saffron on deep night blue, no outlined comic type. |
| **Camera** | About 35 cuts in 80 s (about 2.3 s per shot). Slow push-ins on the hero, crane-up pull-back reveals over the crowd, low lateral tracks along the front row, high wide shots with names floating. | Same rhythm and move types. | A daily camera library with seeded variation (section 5), so day 9 doesn't look like day 8. |
| **Captions** | Bottom third, 2 lines, 1 or 2 highlighted words in yellow, changing every shot. | Same placement and highlight rule. | Telugu via RAQM, one text element at a time (#13). |
| **Call to action** | Fake Instagram follow sheet with an animated tap, then "Following", then a "ME" comment typed. | Teach the action visually. | Use a simple drawn gesture, not a fake Instagram UI. |

---

## 4. Recommended architecture

```
                 ONCE                                   DAILY (0 credits)
 ┌──────────────────────────────┐      ┌───────────────────────────────────────────────┐
 │ layout/make_layout.py        │      │ You: today's follower count + day number      │
 │  seeded 100,000 positions    │      │          │                                    │
 │  + fill order (summit out)   │      │          ▼                                    │
 │  → deepams_v1.npz (committed)│─────▶│ days/day-NN/plan.json  (count, shots, seed)   │
 │ blender/scene.py             │      │          │ workflow_dispatch(ref=laksha-...)  │
 │  hill, forest, mist, shrine  │      │          ▼                                    │
 │  silhouette, diya proto, GN  │      │ GitHub Actions, up to 20 runners, Eevee       │
 │ blender/cameras.py           │      │  → 3D plates (no text) + anchors.json         │
 │  library of camera moves     │      │          │  laksha-out branch                 │
 │ look/ approved stills        │      │          ▼                                    │
 └──────────────────────────────┘      │ compose/build_reel.py (workspace or Mac)      │
                                       │  + data/names.csv (local only)                │
                                       │  counter, name cards, captions, label, chant  │
                                       │  → 1080x1920, 30 fps, H.264 reel              │
                                       │          ▼                                    │
                                       │ Your review on phone → you schedule in        │
                                       │ Meta Business Suite (Instagram audio added    │
                                       │ in-app, as with the Sabarimala route reel)    │
                                       └───────────────────────────────────────────────┘
```

**Deepams in Blender (procedural, Geometry Nodes):**

- One point cloud of 100,000 vertices from `deepams_v1.npz`. A Geometry Nodes tree instances a single linked diya prototype on points where `index < lit_count`. The order fills from the summit and the 18 steps outward and down the hill, so growth reads as light spreading from the shrine.
- Per-instance random attributes (seeded): yaw, small scale jitter and flicker phase. Flame flicker is a noise texture driven by frame number, with no simulation and nothing baked per day.
- **LOD:** deepams near the camera get the full clay diya mesh. Far ones get a 2-triangle emissive card. Distance comes from the camera, computed in Geometry Nodes.
- **Ground glow without noisy shadows:** a small density texture of lit positions is computed in numpy each day and fed to the ground material as soft warm emission. Flames cast no shadows. There's one moonlight key and no point light per deepam.
- Look controls for "premium, no grain": Eevee has no sampling noise, film grain is off, glare is a low Fog Glow in the compositor, and the filmic tone mapping is locked in `config/campaign.json`.

**Camera library (fresh moves every day without new work):** crane-up reveal from a single near deepam to the full hill, lateral dolly along the nearest row, slow push-in to a named deepam, high orbit over the summit, tilt down from the stars, and a rack focus from a foreground diya to the shrine. Each day's `plan.json` picks 5 or 6 moves and a seed for their path and speed. No sequence repeats on consecutive days.

**Milestone set pieces (built once, used when crossed):** the 18 steps lighting at 18,000, a path of lamps to the summit at 25,000, and the summit ring at 50,000. The finale is the full hill plus the name wall.

---

## 5. Folder structure (created, empty until approval)

```
laksha-deepalu/
  PROJECT.md            this file
  .gitignore            data/, audio/, renders never committed
  config/               campaign.json: goal, dates, palette, fonts, render settings, paid caps (0 by default)
  layout/               make_layout.py, deepams_v1.npz (positions, fill order, seed)
  blender/              scene.py, diya.py, cameras.py, render_day.py (count + plan -> plates + anchors.json)
  ci/                   setup.sh, render-chunk.sh, encode.sh (copied to the laksha-deepalu-render branch)
  compose/              counter.py, namecards.py, captions.py, build_reel.py (PIL RAQM + ffmpeg)
  copy/                 lines.te.json: fixed Telugu caption bank
  days/day-NN/          plan.json, review notes (renders local only)
  look/                 approved look stills
  bench/                deepam_bench.py (feasibility test used below)
  data/   (local only)  followers.json, names.csv
  audio/  (local only)  chant take, music bed
```

Branches: `laksha-deepalu` (this folder, off main) and `laksha-deepalu-render` (CI scripts plus scene code, used as `ref`). Output goes to `laksha-out`. Nothing else changes.

---

## 6. Feasibility and render time

### Measured in this workspace (17 Dec 2026)

2 vCPU, no GPU, bpy 5.3.0, Eevee on Mesa software GL, 1080x1920, crude test scene (hill + 100,000 numbered positions, Geometry Nodes instancing of a clay bowl + emissive flame):

| Lit deepams | Eevee samples | Seconds per frame (steady state) |
|---|---|---|
| 0 (hill only) | 16 | 35 |
| 10,800 (today) | 16 | 39 |
| 100,000 (goal) | 4 | 24 |
| 100,000 (goal) | 16 | 70 |

Scene build (100,000 positions + Geometry Nodes) takes 0.2 s. **100,000 individually positioned deepams is feasible.** Most of the time goes to per-sample shading on the CPU, not to instance count, and LOD cards (section 4) will cut the 100,000-lit case further.

### Measured on your GitHub runners (from past render.yml runs)

| Scene | Engine, resolution | Seconds per frame per runner | Runner setup |
|---|---|---|---|
| tirumala_v2 (8 Dec) | Eevee 16 samples, 810x1440 | about 8 to 10 | 20 to 125 s |
| gudimallam_layout (10 Dec) | Eevee, 24 fps | about 14 | 31 s |
| gudimallam_look (10 Dec) | Cycles, 1080x1920, 24 samples | about 115 | 30 s |

### Estimate for a daily reel

Assumes runners at about 2x this workspace (4 vCPU vs 2), so about 35 s/frame for the full hill. **To be confirmed in milestone M2.**

| Item | Estimate |
|---|---|
| Reel length | 25 to 30 s; about 20 s of it 3D (600 frames). Cards and the name wall reuse plates. |
| 3D render, 20 runners | 600 x 35 s / 20 = about 18 min, plus about 2 min setup |
| Worst case (900 frames at 70 s) | about 53 min |
| Compositing (PIL + ffmpeg, 900 frames) | about 3 to 6 min |
| **Turnaround, count in to reel out** | **about 30 to 60 min, 0 credits** |

GitHub's free plan allows 20 concurrent jobs, and standard runners cost nothing on public repos ([concurrency](https://docs.github.com/en/actions/reference/limits), [billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). That's why the workflow already uses 20 chunks. Fallback if runners are slower than estimated: 8 Eevee samples on wide shots and 16 on close-ups.

---

## 7. Technical risks

| Risk | Impact | Mitigation |
|---|---|---|
| Runner Eevee speed at 100,000 lamps is estimated, not measured | Daily turnaround could reach 1 to 2 h | M2 runs a 30-frame test on a real runner before anything else is built. LOD cards; per-shot sample counts. |
| Public repo | Names or data could leak | D8: names never committed; plates contain no text. |
| Telugu shaping | Broken conjuncts on screen | D2 and D3: RAQM only. Eye-check one conjunct-heavy line per reel (#29). |
| 25 days of the same hill feel repetitive | Retention falls | Camera library + seeded variation; milestone set pieces; a tighter count-up hook each day. |
| Comment collection | Names missing or late | Decide on Graph API vs manual export before launch. Never scrape. |
| Instagram may treat "comment X" as engagement bait | Lower reach | Phrase the ask as joining ("మీ పేరుతో దీపం"), not "comment to win". Vary the wording. Watch reach on days 1 to 3. |
| Sacred depiction | Wrong or invented imagery | Shrine as an identified silhouette and light only (#1, #2). No depiction or claim about the Makara Jyothi itself. "భావచిత్రం" label. |
| Layout drift | "My deepam moved" | `deepams_v1.npz` is versioned and never regenerated. A new layout is a new version with a migration map. |
| bpy 5.3 API changes | Scripts break (the Compare node's sockets differed in the benchmark) | Pin `bpy==5.3.0`, as the existing CI does. |
| 3-day runway to 20 Dec | Launch quality | The launch reel can be hand-directed from the same scene. The daily pipeline matures over days 1 to 3. |
| Makaravilakku date (sources say 14 or 15 Jan) | Wrong countdown | Confirm before the first countdown goes on screen. |

---

## 8. Milestones

| # | Date | Deliverable | Approval gate |
|---|---|---|---|
| M0 | 17 Dec | Audit, architecture, benchmark, this file | ✔ done |
| M1 | 18 Dec | **Visual direction:** 3 look stills of the night hill (Blender, free), counter strip and name card mock (PIL, free) | You approve one look |
| M2 | 18 to 19 Dec | Runner benchmark (30 frames at the approved look), `deepams_v1.npz`, camera library v1 (6 moves) | Render time confirmed |
| M3 | 19 Dec | Compositor v1 and a full day-0 reel at the real count, end to end | You check it on your phone |
| M4 | 20 Dec | **Launch reel.** Optional paid hero shot or line bank, **only after showing you the exact price** | Price approved, reel approved |
| M5 | 21 Dec to 13 Jan | Daily: you send the count, then a reel comes back in under 1 h. Milestone set pieces as crossed. | Daily phone review |
| M6 | 14 to 15 Jan | Finale (full real count + name wall), then the Shivaratri handoff | Date confirmed |

## 9. Needed from you before M1

1. The follower count on launch morning, and every morning after that.
2. Comments: Graph API (automatic) or a manual export each evening.
3. The chant take from your Mac, copied into `laksha-deepalu/audio/`.
4. Whether to cap paid spend at 0 for the whole campaign, or allow a one-time launch budget (quote first).
