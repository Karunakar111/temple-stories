#!/usr/bin/env bash
# Usage: ci/render-chunk.sh FIRST LAST   (env: SCRIPT, W3D_ENGINE, W3D_ROOT)
set -euo pipefail
a=$1; b=$2
mkdir -p "$W3D_ROOT"
start=$(date +%s)
python "$SCRIPT" "$a" "$b" 2>&1 | grep -v "^Fra:" | tail -5
echo "seconds=$(( $(date +%s) - start ))" > "$W3D_ROOT/timing-$a.txt"
if [ -f "$W3D_ROOT/route2d.json" ]; then mv "$W3D_ROOT/route2d.json" "$W3D_ROOT/route2d-$a.json"; fi
