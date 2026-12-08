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
git push -q -f "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" HEAD:refs/heads/render-out
echo "pushed to render-out"
