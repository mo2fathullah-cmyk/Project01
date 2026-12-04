# Panduan: Video Mengajar + Slide Kuliah (Dr Fathullah, UniMAP)

Panduan ringkas untuk minggu-minggu akan datang. Cara kerja ni dah digunakan untuk Week 6, Week 8 dan
Week 9 MMJ46102. Bahagian teknikal penuh ada dalam skill `lecture-video-sets`
(`.claude/skills/lecture-video-sets/`). Claude akan baca skill tu sendiri.

## Cara minta kerja baru (contoh ayat)

- **Mula minggu baru:** "Guna skill lecture-video-sets. Buat video set Week 10 dari nota ni [lampirkan DOCX/PPTX]. Cadangkan pecahan set dulu."
- **Teruskan:** "Ok, sambung set seterusnya." / "Siapkan semua Week 10 sampai habis, satu-satu."
- **Upload:** "Upload terus automatik macam Week 8." (kalau tak sebut, Claude tanya dulu sebelum upload)
- **Slide:** "Buat slide PPTX ikut flow video Week 10, masukkan link YouTube macam Week 9, dengan latihan."
- **Link:** "Bagi list link YouTube Week 10 dalam table."

## Apa yang kau dapat setiap minggu

| Hasil | Butiran |
|---|---|
| 5 video set | landscape 1280×720, 4–6 minit setiap satu, suara klon kau, English mudah, sari kata, muzik latar, satu Pause & Try setiap set |
| YouTube | unlisted, kategori Education, tajuk "Week N - Part 0n: <topik>", playlist sendiri untuk minggu tu |
| Slide PPTX + PDF | ±55–60 slaid: pembukaan, setiap set ada slaid QR + link video, isi ikut video, Pause & Try + jawapan, ringkasan, bahagian latihan (Tutorial Question / Practice Problem + jawapan) |
| Rekod | `MASTERPLAN.md` (pelan + status), `PUBLISHED.md` (semua link) dalam folder siri |

## Aliran kerja (5 langkah)

1. **Pelan:** Claude baca nota dan cadangkan jadual set (tajuk, hook, isi, contoh, Pause & Try) serta warna tema minggu tu. Kau luluskan.
2. **Video satu-satu:** bina set, semak gambar, jana suara (±30 minit), mix muzik, render, semak bunyi (LUFS) dan transkrip Whisper. Lepas tu hantar MP4 kepada kau.
3. **Kau semak dengan earphone.** Claude tak boleh dengar audio. Claude akan beritahu perkataan yang mungkin tersalah sebut.
4. **Upload YouTube** dan masukkan ke playlist. Kalau kuota harian YouTube habis, playlist ditangguh ke esok secara automatik.
5. **Slide PPTX:** ikut flow video, dengan link YouTube terus di setiap set, dan latihan di hujung.

## Peraturan SULIT (penting)

- Soalan final exam **tak boleh** dicopy. Hanya gaya soalan yang ditiru.
- **Semua nombor dan gambar mesti ditukar.** Bilangan item dan markah pun dibezakan.
- Perkataan "exam" tak ditulis langsung. Label yang dipakai: "Pause & Try", "Tutorial Question", "Practice Problem".
- Fail pemetaan soalan `SULIT_Pemetaan_Soalan_*.md` disimpan dalam repo tapi **tak pernah di-commit**. Kalau ada minggu baru, letak fail SULIT minggu tu dengan nama yang bermula `SULIT_` dalam folder nota.

## Pilihan kau (kekal)

- Suara: klon suara kau sendiri sahaja. Bahasa video: English mudah, tanpa perkenalan diri.
- Jangan guna gambar pelajar perempuan tu.
- Tiada servis berbayar.
- Video dibuat satu-satu, bukan serentak.
- Setiap minggu ada warna tema baru. Week 8 kuning-oren, Week 9 aqua.

## Link sedia ada

Senarai penuh ada dalam `.claude/skills/lecture-video-sets/references/series-log.md`:
- Week 6: playlist https://www.youtube.com/playlist?list=PLJKLy7g0VNQY
- Week 8–9: playlist https://www.youtube.com/playlist?list=PLQYr9wJQ0sCk

## Supaya skill ni ada dalam semua sesi Claude

- **Dalam repo Project01:** skill dah disimpan di `.claude/skills/lecture-video-sets/` dan dimuatkan automatik setiap kali sesi buka repo ni.
- **Di luar repo ni (semua sesi claude.ai):** upload fail `lecture-video-sets.skill` di claude.ai → Settings → Capabilities → Skills → Upload skill.
