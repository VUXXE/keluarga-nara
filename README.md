# Keluarga Nara — Ramadan Mini Series

47 episode × 1 menit, countdown menyambut Ramadan, untuk Facebook Reels.
Ep.1: 23 Des 2026 ("47 hari lagi") → Ep.47: 7 Feb 2027 (malam tarawih pertama).

## Isi repo
- `design/rig-ready/` — character sheet terbaru: ultra low-poly rig-ready (T-pose, part terpisah, pivot joint, exploded view)
- `design/base-mesh/` — sheet base-mesh sebelumnya + `design/style-reference.png` referensi style
- [Model 3D](models/README.md) — enam karakter dalam format Blender dan GLB, dengan kontrol jari, ekspresi, dan bentuk mulut untuk dialog
- [Prototipe Blender gabungan](models/blender/) — versi awal enam karakter dalam satu file beserta skrip dan pratinjau render
- `design/environments.md` — 9 environment / 5 master set, detail per set
- [Spesifikasi rig](rig/RIG-SPEC.md) — 39 tulang deformasi, batas rotasi sendi, dan bobot kulit pada model low-poly
- `scripts/scripts-47.md` — script dialog lengkap 47 episode
- `scripts/narrator-format.md` — format POV narator (Nara dewasa) + dialog keluarga, line narator 47 episode
- `scripts/series-bible.md` — bible series (karakter, motif, arc)
- `scripts/episodes-47.md` — peta 47 episode

## Karakter
- **Nara** (7) — POV utama, jepit bintang kuning, kaos teal
- **Ibu Sari** (32) — hijab + dress dusty rose, apron cream
- **Ayah Bimo** (35) — kacamata bulat, kemeja navy
- **Nenek Lastri** (65) — kebaya ungu muda, sarong ungu tua
- **Bu Ratna** — tetangga yang tinggal sendiri, kebaya mustard, sarong hijau sage
- **Dimas** — teman Nara, kaos oranye lingkaran cream, sneakers merah

Karakter bergaya low-poly dengan warna datar, garis tepi, dan mata bersegi.
Ekspresi wajah, gerak bibir, dan gestur tangan mendukung dialog dan gerak tubuh.

## Environment (Blender, 9 set)
Semua set ultra-low-poly, palet hangat natural (sage muted, terracotta, jute,
linen, rattan, kayu), kamera 9:16. Tiap folder berisi script build
(`build_<slug>.py`), file `.blend`, dan preview render.

- `environments/kitchen/` — A1 Dapur + ruang makan, kalender raksasa, celengan tabung (`preview-dapur.png`)
- `environments/living-room/` — A2 Ruang keluarga, sofa + album foto (`preview-living-room.png`)
- `environments/prayer-corner/` — A3 Sudut salat + wudu, sajadah bintang + mukena (`preview-prayer-corner.png`)
- `environments/bedroom/` — A4 Kamar Nara, selimut bintang + jam alarm (`preview-bedroom.png`)
- `environments/porch-street/` — B Teras + jalan kampung, lentera kertas menyala; redress Bu Ratna/Dimas di collection `REDRESS_BU_RATNA` / `REDRESS_DIMAS` (hidden, toggle di outliner) (`preview-porch-street.png`)
- `environments/school/` — C Sekolah, papan tulis + kotak bekal (`preview-school.png`)
- `environments/warung/` — D1 Warung, etalase toples + rentengan sachet (`preview-warung.png`)
- `environments/market/` — D2 Pasar pagi, 3 lapak kurma/pisang/sirup (`preview-market.png`)
- `environments/mosque/` — E Masjid, kubah sage + menara; interior bedug di collection `MOSQUE_INTERIOR` (`preview-mosque.png`, `preview-mosque-interior.png`)

## Production skill
Cara produksi tiap episode (animasi Eevee cinematic, VO Gemini
`gemini-3.8-flash-tts` batch 2-speaker per hit, casting suara per karakter,
sinkron caption, QA checklist) ada di
[`skills/keluarga-nara-production/SKILL.md`](skills/keluarga-nara-production/SKILL.md).
