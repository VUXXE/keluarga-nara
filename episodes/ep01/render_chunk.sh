#!/usr/bin/env bash
# Usage: ./render_chunk.sh [first frame] [last frame] [output directory]
set -euo pipefail
first=${1:-1}
last=${2:-1440}
scene_dir=$(cd "$(dirname "$0")" && pwd)
frames=${3:-${EP1_FRAMES:-"$scene_dir/frames"}}
mkdir -p "$frames"
frames=$(realpath "$frames")

# Blender in background uses EGL, including on dual-GPU laptops.
vendor=/usr/share/glvnd/egl_vendor.d/10_nvidia.json
if [[ -r "$vendor" && -c /dev/nvidia0 ]]; then
    export __EGL_VENDOR_LIBRARY_FILENAMES=${EP1_EGL_VENDOR:-"$vendor"}
    export __NV_PRIME_RENDER_OFFLOAD=1
    export __GLX_VENDOR_LIBRARY_NAME=nvidia
fi
exec blender -b "$scene_dir/ep1-sample.blend" -t "${EP1_THREADS:-6}" --python-exit-code 1 \
    --python-expr '
import bpy, os
s = bpy.context.scene
s.eevee.taa_render_samples = int(os.environ.get("EP1_SAMPLES", "16"))
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGB"
s.render.image_settings.compression = 0
s.render.use_overwrite = False
s.render.use_placeholder = False
s.render.use_persistent_data = True
' -o "$frames/f_####" -s "$first" -e "$last" -j 1 -a
