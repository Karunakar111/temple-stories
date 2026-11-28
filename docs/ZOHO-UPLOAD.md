# Scheduling a Gudi Kathalu video in Zoho Social without anyone attaching files

Works from a cloud session with Claude in Chrome on Karunakar's Chrome (Zoho Social signed in). Proven on EP03, 25 Nov 2026.

Why: the Chrome upload tool takes at most 3.8 MB per call and connector uploads (Drive) refuse files in the 30 MB+ range, while a full-quality Short is 60 to 110 MB. Higgsfield media links are removed after confirmation, so they cannot host it.

1. Make the publish file: `ffmpeg -i <film>.mp4 -c:v libx264 -preset slow -crf 20 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart pub.mp4` (about 60 MB for 88 s; visually the same as the review export). Note its sha256.
2. `split -b 3700000 -d -a 2 pub.mp4 part_`.
3. In the Zoho tab, add a hidden receiver input with JS (id `__chunkin`, multiple) whose change handler stores each file's ArrayBuffer in `window.__chunks[name]`. Find its ref and call file_upload once per part (and once for the cover JPG).
4. Rebuild in the page: `new Blob(sorted parts)`; check size and SHA-256 (crypto.subtle) against step 1. Keep as `window.__video`.
5. Patch `HTMLInputElement.prototype.click` so a file input's click is captured in `window.__fi` instead of opening the OS picker. Open New Post > media icon > Desktop, then set `__fi.files` from a DataTransfer holding `__video` and dispatch `change`. Wait for the upload, press Attach.
6. Thumbnail (Instagram): in "Choose a custom video thumbnail" press +, Desktop, same trick with the cover JPG, Attach.
7. Caption: click the editor, `document.execCommand('insertText', false, caption)`; compare innerText with the file (blank lines render as triple newlines).
8. YouTube icon: tick Post as Shorts, set Title and Description (form_input), Visibility Public; compare SHA-256 of both with youtube-description.txt; Update.
9. Instagram icon: Add to Instagram Feed on.
10. Schedule for a Specific Date: date, 06 : 00 PM, Time Zone IST; Schedule. Verify under Posts > Scheduled Posts, each channel tab.

## Bio link (from 25 Nov 2026)
Instagram bio link: https://gudikathalu.vercel.app/ (temple guides at /<temple>/, e.g. /vemulawada/).
- Instagram caption: one line before the comment question, "🛕 <guide label>: బయోలోని లింక్‌లో 🔗" (captions cannot hold clickable links). Without a guide page for the temple: "🛕 మరిన్ని గుడి కథలు, దర్శనం గైడ్‌లు: బయోలోని లింక్‌లో 🔗".
- YouTube description: the direct page URL under the 📍 location line.
- Zoho appends "#shorts" to Shorts descriptions, so the description file ends with a single "#shorts".

## Closing blessing (from 25 Nov 2026)
A devotional sign-off for the episode's deity, never an instruction ("type this", "share for good luck"): Instagram treats explicit asks for comments of a set word or for shares as engagement bait and stops recommending the post.
- Instagram caption: "🙏 <blessing>" just above the hashtags.
- Film: after the comment card, a 0.4 s fade to a temple still with the blessing large in gold and the temple name beneath, one bell, and the blessing spoken softly in the narration voice (`scripts/ops/blessing_tail.py film.mp4 still.png out.mp4 "<blessing>" "<temple>" --voice chant.mp3 --voice-gain 13.5`). First used on EP03.
- Sharing asks, if any, stay off Instagram and are tied to use ("send this to someone going to <temple>"), e.g. a pinned YouTube comment.
Blessings so far: Vemulawada and Srikalahasti "ఓం నమః శివాయ", Yadagirigutta "ఓం నమో నారసింహాయ", Kanipakam "ఓం గం గణపతయే నమః", Puri "జై జగన్నాథ్".

## Swapping the video in a scheduled post
Remove the old video (x on the thumbnail), attach the new one as in step 5, re-set the Instagram thumbnail. Replacing the video resets YouTube Video Options: tick Post as Shorts again and re-enter title and description, then compare hashes before Update Schedule.

## Release time test (from 25 Nov 2026)
EP01 at 6:00 PM got about 300 views; EP02 at 4:30 PM got about 28K. One post each cannot separate time from content or account age, so: EP03 at 6:00 PM (25 Nov), the next release at 4:30 PM (26 Nov). Compare each post's views at 24 hours on both channels, then fix one time. Baselete and personal posts at the same time do not compete for reach (separate accounts).
Actual publish times (Zoho Published Posts): EP01 23 Nov, Instagram 7:40 PM, YouTube 7:56 PM; EP02 24 Nov, Instagram 4:26 PM, YouTube 4:24 PM; EP03 25 Nov, Instagram 6:02 PM, YouTube 6:00 PM.

## Stats snapshot, 26 Nov 2026 10:25 IST (Zoho Post Stats for Instagram, YouTube Studio)
| Ep | IG views | IG reach | Likes | Comments | Shares | Saves | YT views | YT stayed to watch |
| EP01 Komuravelli (23 Nov 7:40 PM) | 1.65K | 1.17K | 131 | 4 | 35 | 23 | 6.4K | 75.2% |
| EP02 Kolanupaka (24 Nov 4:26 PM) | 48K | 36.5K | 3.37K | 17 | 2.06K | 495 | 209 | 44.3% |
| EP03 Vemulawada (25 Nov 6:02 PM, blessing ending) | 345K | 280K | 24.7K | 148 | 8.15K | 3.66K | 1.4K | 75.7% |

## Separate YouTube cut (from EP04, 26 Nov 2026)
YouTube gets its own shorter cut (about 55 to 60 s, whole sentences only, scripts/ops/short_cut.py) as a separate YouTube-only post; Instagram keeps the full film. In New Post, the + channel selector unticks a channel.

## Stats snapshot, 28 Nov 2026 11:25 IST (Zoho Post Stats; followers from the Instagram profile)
Instagram followers 3,834 (Zoho Brand Health still showed 3,531). YouTube subscribers 17 (Zoho, may lag).
| Ep | IG views | IG reach | Likes | Comments | Shares | Saves | YT views (Zoho) |
| EP01 Komuravelli (23 Nov 7:40 PM) | 3.82K | 2.83K | 312 | 4 | 87 | 50 | 18,547 |
| EP02 Kolanupaka (24 Nov 4:26 PM) | 56K | 42.6K | 3.84K | 20 | 2.32K | 568 | 363 |
| EP03 Vemulawada (25 Nov 6:02 PM) | 769K | 651K | 54.7K | 367 | 21.9K | 7.27K | 23,044 |
| EP04 Srikalahasti (26 Nov 6:02 PM) | 57.1K | 47.8K | 3.98K | 26 | 1.01K | 310 | 61 (59 s cut) |
| EP05 Yadagirigutta (27 Nov 6:02 PM, 17 h) | 12.5K | 10.1K | 955 | 4 | 253 | 120 | 84 (67 s cut) |
| Bonalu (28 Nov 10:02 AM, 1 h 15 m) | 1.43K | 1.16K | 36 | 0 | 0 | 4 | 37 |

## Profile conversion (from 28 Nov 2026)
- Pinned (by Karunakar, in the app): Vemulawada, Kolanupaka, Srikalahasti. Bio: "రోజూ ఒక గుడి కథ, ఆచారం వెనుక కారణం 🛕". Instagram web has no pin option.
- Covers: the profile grid shows only the middle 1080x1440 of a 9:16 cover (y 240 to 1680). The Cover title now starts at y 290 (src/preview/TextLayers.tsx). Covers already posted can be fixed in the app: reel > Edit > Edit cover / profile grid crop. Grid-safe versions: publishing/ep06/cover-1080x1920-gridsafe.jpg, publishing/ep-bonalu/cover-1080x1920-gridsafe.jpg. Zoho cannot upload a new thumbnail when editing a scheduled post (only Choose Frame).
- Ending: blessing_tail.py --next "రేపు: <next temple> కథ" adds a next-episode line under the blessing (a reason to follow, not an ask).
- Highlights need stories, which Instagram web and this Zoho plan do not post: share each reel to the story in the app, then add to a highlight. Covers: publishing/highlights/.
