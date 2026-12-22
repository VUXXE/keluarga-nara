#!/bin/bash
cd ~/workspace/ramadan-mini-series/ep1
__EGL_VENDOR_LIBRARY_FILENAMES=$HOME/workspace/tools/egl-libs/usr/share/glvnd/egl_vendor.d/50_mesa.json LD_LIBRARY_PATH=$HOME/workspace/tools/egl-libs/usr/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH ~/workspace/tools/blender-4.2.9-linux-x64/blender -b ep1-sample.blend --python-expr "
import bpy
s=bpy.context.scene
s.render.resolution_x=540; s.render.resolution_y=960
s.eevee.taa_render_samples=4
if hasattr(s.eevee,'use_gtao'): s.eevee.use_gtao=False
s.use_nodes=False
s.frame_start=$1; s.frame_end=$2; s.frame_step=2
s.render.filepath='$3/f_'
" -a > /tmp/chunk_$1.log 2>&1
echo "chunk $1-$2 done"
