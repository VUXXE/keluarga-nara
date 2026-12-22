# Models — Keluarga Nara

![Enam karakter Keluarga Nara](cast/cast.png)

| Karakter | Blender 4.5 LTS | GLB | Tris |
|---|---|---|---:|
| Nara | [Blender](cast/nara.blend) | [GLB](cast/nara.glb) | 496 |
| Ayah Bimo | [Blender](cast/ayah-bimo.blend) | [GLB](cast/ayah-bimo.glb) | 496 |
| Ibu Sari | [Blender](cast/ibu-sari.blend) | [GLB](cast/ibu-sari.glb) | 473 |
| Nenek Lastri | [Blender](cast/nenek-lastri.blend) | [GLB](cast/nenek-lastri.glb) | 499 |
| Bu Ratna | [Blender](cast/bu-ratna.blend) | [GLB](cast/bu-ratna.glb) | 450 |
| Dimas | [Blender](cast/dimas.blend) | [GLB](cast/dimas.glb) | 492 |

## Hijab dan kepala

Pada Nara, Ibu Sari, Nenek Lastri, dan Bu Ratna, koleksi **Head** berisi tiga objek terpisah. `Hijab` mencakup kain sampai bahu dan aksesori yang menempel. `Face` adalah kepala utuh tanpa rambut. `Expressions` memuat mata, alis, dan mulut.

Di Outliner Blender, klik ikon mata pada baris **Hijab** untuk menyembunyikan atau menampilkannya di viewport. Gunakan ikon kamera untuk mengatur tampilannya saat render. Di GLB, atur visibilitas node `Hijab` saja.

Kain mengikuti tulang lewat bobot setiap vertex, tanpa simulasi kain. Saat membuat gerakan baru, periksa juga frame di antara pose, terutama di bawah dagu, bahu, dan ujung rok.

## Pose dan dialog di Blender

1. Buka file `.blend` dalam **Pose Mode**. Geser kotak tangan dan kaki dengan **G**. Geser kontrol berbentuk belah ketupat untuk mengarahkan siku dan lutut. Putar lingkaran kepala atau badan dengan **R**.
2. Tekan **Alt+A** di viewport untuk melepas pilihan tulang. Klik dua kali gambar di **Asset Shelf**. Cari `Pose`, `Emosi`, `Mata`, atau `Bibir`. Keempat kelompok bisa digabung. Misalnya, pilih `Emosi • Senyum`, lalu `Bibir • AA`.
3. Untuk mengatur intensitas, pilih ikon wajah, mata, atau bibir di samping kepala. Buka **N → Item → Properties**. Arahkan kursor ke nilai yang ingin dianimasikan, lalu tekan **I** untuk menyimpan keyframe.
4. Untuk memutar contoh gerak mulut tanpa audio, buka **Dope Sheet → Action Editor**, pilih `Dialog • Assalamualaikum`, lalu tekan **Space**. Contoh ini memakai 64 frame pada 24 fps.

Untuk menggunakan karakter di adegan lain, pilih **File → Append → [file .blend] → Collection** dan pilih nama karakter. Preset pose ada di bagian **Action** dalam file yang sama.

## GLB

Setiap GLB memakai T-pose, 19 tulang, dan 30 morph target pada mesh `Expressions`. Ada 10 ekspresi, 8 kontrol mata, dan 12 bentuk mulut. Gunakan `AA`, `I`, `U`, `E`, `O`, `MBP`, `FV`, `L`, `TDN`, `SZ`, `KG`, dan `CH` untuk dialog. Kembalikan bobot bentuk mulut ke nol saat diam. Kontrol IK, pustaka pose, dan contoh dialog tersedia di file Blender.

## Prototipe awal

Generator dan gambar di bawah mendokumentasikan versi pertama. Sumber untuk mengedit enam model terbaru ada di [cast](cast/) dalam format Blender.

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

## Adegan Blender gabungan

`blender/keluarga-nara.blend` — 6 karakter ultra-low-poly + armature 19 bones, dibangun di Blender 4.2.9 via `blender/build_in_blender.py` (jalankan: `blender --background --python build_in_blender.py`). Preview render: `blender/preview-blender.png`.
