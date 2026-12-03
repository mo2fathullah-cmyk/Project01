# Langkah Pertama Tasnim

Video kenangan sinematik Majlis Anugerah Prestasi (konvokesyen) PASTI Al-Huda
Lembah Palas. Saiz Instagram Reels: 720 × 1280 (9:16), 30fps, ± 77 saat.

| Fail | Kegunaan |
|---|---|
| `konsep.html` | Papan cerita, panduan rakaman sinematik, pembahagian tugas hari majlis |
| `projek.json` | Semua teks (nama, anugerah, tarikh, kapsyen) dan susunan babak |
| `bina_video.py` | Enjin render: potong, gred warna, slow-mo, teks, lintas-pudar, audio |
| `muzik.py` | Muzik latar asli (piano + strings), dijana sendiri: bebas hak cipta |
| `rakaman/<babak>/` | Tempat letak klip dan foto untuk setiap babak |

## Cara guna

1. Letak klip/foto dalam `rakaman/01_bersiap/` hingga `rakaman/09_penutup/`.
   Fail disusun ikut nama (`a_…`, `b_…`, `c_…`).
2. Isi `tarikh`, `anugerah` dan ubah kapsyen dalam `projek.json` jika perlu.
3. Render:

   ```bash
   python3 bina_video.py           # kualiti penuh -> keluaran/Tasnim_Konvokesyen_720p.mp4
   python3 bina_video.py --cepat   # semakan pantas
   ```

Babak yang belum ada rakaman dipaparkan sebagai papan cerita, jadi video
sentiasa boleh dirender untuk semakan.

## Apa yang enjin buat secara automatik

- Klip menegak diisi penuh; klip/foto melintang diletak atas latar kabur.
- Klip 50/60/120fps dijadikan **slow-mo sebenar** (bukan bingkai berulang).
- Babak `audio_asal` (nama dipanggil, temubual) main kelajuan biasa dan
  **kekalkan bunyi asal**; muzik diperlahankan automatik di bawahnya.
- Nama fail mengandungi `_asal` = paksa kelajuan biasa + bunyi asal;
  `_slow` = paksa slow-mo.
- Foto diberi gerakan Ken Burns perlahan.
- Gred sinematik (hitam lembut, bayang teal, sorotan hangat), vignet dan
  butiran filem; rakaman HDR iPhone ditukar ke SDR.
- Audio dinormalkan ke −15 LUFS untuk Instagram.

Keperluan: Python 3 dengan `numpy` dan `Pillow`, serta `ffmpeg`.
Fon Cormorant Garamond dan Montserrat (lesen SIL OFL) disertakan dalam `fon/`.
