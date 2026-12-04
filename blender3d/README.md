# Blender 3D untuk video pengajaran (DrFath / UniMAP)

Visual 3D yang dibina dan dirender dengan Blender (skrip Python), kemudian
diletakkan dalam bingkai 9:16 gaya EP1 (latar navy, tajuk krim, label pill,
logo UniMAP, watermark DrFath). Folder ini menjadi alat tambahan kepada skill
`video-explainer-lecture`.

![overview](samples/overview.png)

## Contoh yang sudah ada (`samples/`)

| Fail | Konsep MMJ46102 | Teknik 3D |
|---|---|---|
| `kettle.png` | Design for Disassembly | Exploded view, label bahan per komponen |
| `lifecycle.png` | Life Cycle Thinking | 5 peringkat LCA + bar impak (hotspot fasa guna) |
| `chairs.png` | Mono-material vs bahan campur | Perbandingan dua reka bentuk, warna = mudah/sukar dikitar semula |
| `tangible.png` | 1 kWh → CO₂ | Kuantiti abstrak dijadikan objek fizikal (kotak gas ≈ 68 cm) |

Angka dalam contoh ini **ilustrasi sahaja**; tukar dengan data sebenar
(contoh: faktor grid Malaysia terkini) sebelum guna dalam kuliah.

## Cara jalankan (sesi cloud Claude Code)

```bash
# 1. Blender sebagai modul Python (sekali setiap sesi, ~1 min). Perlukan python3.11.
python3.11 -m venv /tmp/bvenv && /tmp/bvenv/bin/pip install -q bpy==4.2.0

# 2. Render satu babak (PNG lutsinar 1080x1100 + JSON titik label)
/tmp/bvenv/bin/python blender3d/scenes.py out kettle 100 96

# 3. Letak dalam bingkai EP1 + screenshot 2x -> 1080x1920
NODE_PATH=$(npm root -g) blender3d/build.sh out frames
```

`download.blender.org` disekat oleh rangkaian sesi; `pip install bpy` dari PyPI berfungsi.

## Masa render (CPU 4 teras, tiada GPU)

- Satu imej pegun 1080x1100, 96 sampel: ~1.5 minit.
- Animasi 30 fps perlu sampel rendah (16–24, denoise) ≈ 15–25 s/bingkai,
  jadi satu syot 3D 4–6 s ≈ 40–60 minit. Guna 3D untuk **1–3 syot utama**
  setiap episod, bukan keseluruhan video.

## Cara masuk ke dalam video episod

1. Dalam `scenes.py`, animasikan objek (keyframe), contoh: komponen cerek
   bercantum → meletup keluar, kamera berpusing perlahan, bar LCA naik.
2. Render sebagai urutan PNG lutsinar (`frame_start..frame_end`, 30 fps).
3. Dalam `episode.html`, letak `<img>` di zon stage (top ≈ 372 px) dan dalam
   `seek(t)` tukar `src` ke bingkai `round((t - mula) * 30)`. Ini kekal
   deterministik, sama seperti animasi lain dalam `render.js`.
4. Label pill + garis putus-putus guna koordinat dari fail JSON (titik 3D
   yang diunjurkan ke skrin), supaya label sentiasa menunjuk objek yang betul.
