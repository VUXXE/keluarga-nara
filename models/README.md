# Models — Keluarga Nara

> GLB hasil generate pertama dihapus atas permintaan ernst (2026-12-22) — kualitasnya belum cukup. Yang tersisa: generator + preview buat referensi.

![preview](preview.png)

| File | Tris | Bones |
|---|---|---|
| nara.glb | 424 | 19 |
| ibu-sari.glb | 348 | 19 |
| ayah-bimo.glb | 460 | 19 |
| nenek-lastri.glb | 524 | 19 |

- Format **.glb** (glTF binary) — import ke Blender: File > Import > glTF 2.0. Mesh + armature langsung jadi, siap pose/animasi.
- Skeleton sama untuk semua: root → hips → spine → neck → head; shoulder/upper_arm/forearm/hand L+R; thigh/shin/foot L+R.
- Weight **rigid 1.0 per part** — nggak ada weight painting, joint muter bersih kayak action figure.
- T-pose, flat color materials, dot eyes. Ibu/Nenek dress/sarong cone (kaki cuma foot di bawah cone).
- `build_models.py` — generator-nya (Python + numpy aja). Ubah proporsi/warna di situ, jalanin ulang, GLB ke-regenerate.

## Blender (current)

`blender/keluarga-nara.blend` — 6 karakter ultra-low-poly + armature 19 bones, dibangun di Blender 4.2.9 via `blender/build_in_blender.py` (jalankan: `blender --background --python build_in_blender.py`). Preview render: `blender/preview-blender.png`.
