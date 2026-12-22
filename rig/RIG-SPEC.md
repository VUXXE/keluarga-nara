# Rig Keluarga Nara

Keenam karakter di [models/cast](../models/README.md) memakai hierarki tulang yang sama. Setiap karakter memiliki 754–811 segitiga. Dua tangan memakai 300 segitiga, termasuk telapak, ibu jari, dan keempat jari lainnya.

## Tulang dan kontrol

Blender menyimpan 50 tulang. Sebanyak 39 tulang ikut dalam skin GLB, termasuk `root`. Blender menggunakan 11 tulang tambahan untuk empat target IK, empat pengarah siku dan lutut, serta kontrol `Emosi`, `Mata`, dan `Bibir`.

| Bagian | Urutan tulang |
|---|---|
| Badan | root → hips → spine → neck → head |
| Lengan | spine → shoulder → upper_arm → forearm → hand |
| Jari | hand → Thumb.01 → Thumb.02, dengan pola yang sama untuk Index, Middle, Ring, dan Little |
| Kaki | hips → thigh → shin → foot |

Akhiran `.L` dan `.R` mengikuti sisi kiri dan kanan karakter. Untuk menekuk telunjuk kiri, pilih `Index.01.L` di pangkal dan `Index.02.L` di ruas selanjutnya. Kedua kontrol berada di koleksi tulang **Jari**.

## Batas rotasi

Blender menggunakan **Limit Rotation** dalam ruang lokal dengan **Affect Transform** aktif. Angka pada tabel menunjukkan derajat dari pose istirahat. Nilai nol pada Y dan Z berarti kedua sumbu dikunci.

| Sendi | X | Y | Z |
|---|---:|---:|---:|
| Pangkal ibu jari | −4 sampai 46 | 0 | 0 |
| Ujung ibu jari | 0 sampai 52 | 0 | 0 |
| Pangkal empat jari lain | −4 sampai 64 | 0 | 0 |
| Ruas kedua empat jari lain | 0 sampai 78 | 0 | 0 |
| Pergelangan tangan | ±52 | ±60 | ±42 |
| Kepala | ±15 | ±45 | ±10 |
| Leher | ±8 | ±12 | ±7 |
| Pergelangan kaki | ±45 | ±30 | ±30 |

Untuk memindahkan seluruh karakter, gunakan `root`. Tulang ini bebas berputar. Geser `hand_IK` dan `foot_IK` untuk mengarahkan anggota tubuh. Pergelangan tetap mengikuti batas lokal saat target IK diputar.

Dalam GLB, 38 sendi menyimpan `extras.rotationLimitsDeg`. Untuk menerapkannya, ambil rotasi lokal relatif terhadap rotasi istirahat sendi, ubah ke sudut Euler XYZ sesuai konvensi Blender, lalu batasi setiap sumbu dengan `min` dan `max` dalam derajat. Gabungkan kembali hasilnya dengan rotasi istirahat. Simpan rotasi istirahat sebelum memulai animasi.

## Deformasi dan ekspresi

Bobot di siku, pergelangan, dan jari dibagi di antara tulang yang berdekatan. Hijab memakai bobot tulang tanpa simulasi kain dan bisa disembunyikan secara terpisah dari kepala. Saat membuat pose baru, periksa peralihan di antara keyframe, terutama tangan di dekat wajah dan lipatan kain di bahu. Batas rotasi sendi tidak mendeteksi benturan antarobjek.

Mesh `Expressions` memuat 30 shape key di luar Basis. Untuk dialog, padukan satu ekspresi, satu pose mata, dan satu bentuk mulut. Gunakan perpindahan bobot antarbentuk mulut untuk membuat transisi suku kata. Lihat [panduan pose dan dialog](../models/README.md#pose-dan-dialog-di-blender).
