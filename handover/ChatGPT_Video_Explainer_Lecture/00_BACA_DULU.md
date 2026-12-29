# Pakej "Video Explainer Lecture" untuk ChatGPT

Pakej ni bawa projek video kuliah **"Every kWh Counts"** (yang Claude bina) ke ChatGPT.
ChatGPT tak boleh guna fail skill Claude secara terus, jadi pakej ni disusun ikut cara ChatGPT:
**Custom GPT = arahan + fail knowledge**, dan **enjin render** untuk dijalankan di PC kau.

## Isi pakej
| Folder / fail | Guna untuk |
|---|---|
| `knowledge/01_GPT_INSTRUCTIONS.md` | **Tampal dalam kotak Instructions** Custom GPT |
| `knowledge/02`–`07` | **Upload sebagai Knowledge**: gaya visual, aliran kerja penuh, contoh episod EP6, pelan siri W6, teks slide W6, cara render di PC |
| `engine/` | Kod enjin (render, suara, muzik, mix) + aset (logo UniMAP, GSAP, three.js) + contoh episod lengkap |
| `voice/drfath_ref_15s.wav` | Rujukan suara English kau (untuk klon suara) |

## Langkah di ChatGPT (sekali sahaja, kira-kira 5 minit)
1. ChatGPT → **Explore GPTs** → **Create** → tab **Configure**.
2. **Name**: `Video Explainer Lecture (DrFath)`.
3. **Instructions**: salin semua teks di bawah garisan dalam `knowledge/01_GPT_INSTRUCTIONS.md`.
4. **Knowledge**: upload fail `02` hingga `07` dalam folder `knowledge/`.
   (Fail `04_example_episode_EP6_index.html.txt` ialah contoh kod satu episod: ChatGPT tiru struktur ni.)
5. **Capabilities**: hidupkan **Code Interpreter & Data Analysis** (supaya ia boleh beri fail untuk dimuat turun).
6. Tekan **Create** dan pilih **Only me**.

## Cara guna
- "Ni slide kuliah minggu 7, cadangkan pecahan siri video" → upload PPTX/PDF.
- "Tulis skrip EP 1" → semak → "approve".
- "Beri fail episod" → ChatGPT beri `index.html`, `audio/lines.json`, `audio/cues_base.json`.
- Letak fail tu dalam folder episod, kemudian jalankan **satu arahan** di PC (lihat `knowledge/07_RUN_ON_PC.md`).
- "Versi BM santai" → skrip dan subtitle dalam BM santai, dengan suara BM kau.

## Perkara yang jujur
- **ChatGPT tak boleh render video sendiri.** Sandbox ChatGPT tiada pelayar web dan tiada internet untuk
  muat turun model suara. Ia **tulis** fail episod; **PC kau** yang render (setup sekali, kemudian satu arahan).
- Alternatif tanpa PC: bawa fail episod yang ChatGPT tulis ke sesi Claude Code, dan minta Claude render.
- **Rujukan suara BM (A)** tak ada dalam pakej ni (fail tu tak pernah sampai ke GitHub). Guna fail
  `drfath_ref_bm_15s.wav` yang Claude hantar dalam chat pada 2 Dis, dan letak dalam folder `source/`.
- Rujukan suara ialah data peribadi kau. Upload ke ChatGPT hanya kalau kau selesa. Ia **tak perlu** di-upload
  ke ChatGPT pun, sebab suara dijana di PC kau.
