# Keluarga Nara — Rig-Ready Ultra Low Poly Spec

Goal: model seminimal mungkin biar rigging + animasi 47 episode cepat.
Style: raw base mesh, flat color blocking, dot eyes, edge lines kelihatan.

## Budget
- Target: **< 500 tris per karakter** (Nara/Ayah ~350, Ibu/Nenek ~300 karena dress/sarong cone)
- Head: icosphere subdivision 1 (80 tris) — atau UV sphere 8x6 kalau mau lebih dikit
- Torso: 1 tapered box (12 tris), hips nyatu torso (no spine bend, atau 1 spine bone opsional)
- Arm: upper + forearm, masing-masing tapered box 6 sisi; hand = mitten box, **tanpa jari**
- Leg: thigh + shin tapered box; foot = box
- Ibu/Nenek: dress/sarong = 1 cone 8 sisi, kaki cuma 2 box feet di bawah; jalan = bobbing + cone sway, nggak perlu leg rig
- Hair/hijab/bun/glasses/star clip: chunk terpisah, parent ke head bone
- Face: dot eyes + mouth line sebagai texture/plane kecil di head; ekspresi ganti texture (blink/sad/happy = swap material), bukan shape key

## Rig (15 bones, sama untuk semua karakter)
root → hips → spine → neck → head
spine → shoulder.L/R → upper_arm.L/R → forearm.L/R → hand.L/R
hips → thigh.L/R → shin.L/R → foot.L/R

- Weight: **rigid 1.0 per part** (tiap part 100% ke 1 bone) — nggak perlu weight painting sama sekali
- Parts boleh jadi object terpisah parent ke bone (paling gampang), atau join + vertex group rigid
- Pivot tiap part di joint-nya (titik merah di sheet)
- T-pose buat modeling, animasi dari pose netral A-pose ringan
- Ibu/Nenek: thigh/shin/foot bones tetap ada tapi cuma foot yang gerak kecil di bawah cone

## Proporsi (unit = tinggi kepala)
- Nara: total ~3.5 kepala (anak 7th), head besar
- Ibu/Ayah: ~4.5 kepala
- Nenek: ~4 kepala, sedikit bungkuk (spine rotasi permanen ~10°)

## Warna (flat, no texture kecuali face)
- Nara: teal #14919B torso + star kuning #F2C230, cream #F3E9D2 legs, hair hitam
- Ibu Sari: dusty rose #C97B84 hijab+dress, apron cream
- Ayah Bimo: navy #24365E torso, coklat #8A5A33 legs
- Nenek Lastri: ungu muda #B79FD1 kebaya, sarong ungu tua #4B3570

## Animasi 47 episode
- Library pose reusable: idle sway, walk bob, wave, point, hug, sit, pray (tangan nyatu di dada), hold prop (parent prop ke hand bone)
- Celengan/kalender/lentera: prop ultra low poly, parent ke hand / static
- Render: Eevee, flat lighting / matcap, background dapur low poly terpisah
