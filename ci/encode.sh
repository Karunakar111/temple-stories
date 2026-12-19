#!/usr/bin/env bash
# Joins chunk outputs in ./out, encodes preview.mp4 on a paper-coloured background,
# merges route2d chunks, and force-pushes the results to the render-out branch.
# env: FPS, RUN_ID, GITHUB_REPOSITORY, GITHUB_TOKEN
set -euo pipefail
n=$(ls out/frames | wc -l); echo "frames: $n"
read -r W H < <(python3 -c "from PIL import Image;import glob;im=Image.open(sorted(glob.glob('out/frames/*.png'))[0]);print(*im.size)" 2>/dev/null || echo "810 1440")
mkdir -p dist
ffmpeg -v error -framerate "$FPS" -i out/frames/f%04d.png \
  -filter_complex "color=c=0xF0DCBE:s=${W}x${H}[bg];[bg][0:v]overlay=shortest=1,format=yuv420p" \
  -c:v libx264 -crf 18 -preset veryfast dist/preview.mp4
if [ -f out/tag.txt ]; then ffmpeg -v error -framerate "$FPS" -i out/frames/f%04d.png -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p dist/master.mp4; mkdir -p dist/stills; for f in $(ls out/frames | awk -v n="$n" 'n<=8 || NR%60==1'); do cp out/frames/$f dist/stills/; done; fi
python3 - <<'PY'
import glob, json
m = {}
for p in sorted(glob.glob("out/route2d-*.json")):
    m.update(json.load(open(p)))
if m:
    json.dump(m, open("dist/route2d.json", "w"))
t = {p.split("timing-")[1][:-4]: open(p).read().strip() for p in glob.glob("out/timing-*.txt")}
json.dump(t, open("dist/timing.json", "w"), indent=1)
PY
cd dist
git init -q
git checkout -q --orphan render-out
git add .
git -c user.name="render-bot" -c user.email="render-bot@users.noreply.github.com" commit -qm "Render output, run $RUN_ID"
BR=render-out; [ -f ../out/tag.txt ] && BR="render-out-$(cat ../out/tag.txt)"
git push -q -f "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" HEAD:refs/heads/$BR
echo "pushed to $BR"
