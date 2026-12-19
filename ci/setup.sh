#!/usr/bin/env bash
# System libraries and Python packages for headless Blender (bpy).
set -euo pipefail
sudo apt-get update -qq || echo "apt update had errors, continuing"
sudo apt-get install -y -qq libegl1 libegl-mesa0 libgl1 libgl1-mesa-dri libglx-mesa0 libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libxrender1 ffmpeg >/dev/null
pip install -q -r requirements-render.txt
