# Research: LCA, Footprint Analysis, Impact per Life-Cycle Stage (Weeks 10–11, Chapter 6)

Rumusan carian untuk slide 2 jam dan mini project case study (15 markah).
CO: *Ability to evaluate the environmental problems and risks posed by a product throughout its entire life cycle.* Aras C5/C6.
Alat: Consensus, SciSpace, web search. Elicit tak boleh dipakai sebab plan tiada akses API.

---

## A. Cara universiti lain mengajar LCA (2022–2025)

| Dapatan | Sumber |
|---|---|
| Projek "learning-by-doing" bersama industri sebenar → pelajar paling faham bila data datang dari kilang/syarikat sebenar | Rumayor et al. 2024, *Education for Chemical Engineers* |
| Urutan ajar yang berjaya: banding 2 bahan (keluli vs PP) untuk komponen sama, kemudian banding senario end-of-life | Navajas et al. 2024, *Sustainability* |
| PBL: jejak karbon "as-built" guna data ukuran sebenar di tapak | Quilligan et al. 2024 |
| Mula dengan "initial simplification", kemudian minta pelajar cabar andaian sendiri ("assumption challenging") | Reich et al. 2025 |
| Pejabat sustainability kampus dijadikan "klien" projek LCA pelajar | Malladi et al. 2024, ASEE |
| Streamlined LCA: banding 2 barangan pengguna (cukup untuk tahun awal) | Malladi, FYEE |
| Pelajar lebih terlibat bila produk ialah barang harian mereka sendiri | Silva et al. 2022 |
| Contoh projek pelajar: LCA berus gigi elektrik | Wurst et al. 2023 |
| Alat LCA berasaskan Excel terbuka untuk pengajaran (software komersial mahal & "kotak hitam") | Shinde et al. 2025 |
| Kajian global keadaan pengajaran LCA | Viere et al. 2024, *Int J LCA* |

**Implikasi untuk mini project:** produk sebenar yang pelajar boleh pegang/ukur + data lapangan (timbang, ukur kuasa, tanya kilang/bengkel) + Excel + cabar andaian + cadangan reka bentuk semula (C6).

## B. Dapatan LCA produk terkini (untuk contoh di slide)

**Fasa guna (use phase) dominan untuk produk elektrik:**
- Mesin basuh 533–1375, dishwasher 317–1330, microwave 84–261 kg CO2e sepanjang hayat (Alejandre 2022).
- Air-cond: fasa guna dominan; tabiat pengguna boleh beza ~2× (Sugiyama 2026).
- Cerek elektrik: fasa guna 48–64%; repair kurangkan sehingga 35% (Sandez 2024).
- Mesin makanan 95% fasa guna (Stefanini 2022); freezer makmal 97% (Cimprich 2026).
- Speaker Bluetooth: PCF 227 kg CO2e, fasa guna 72.8% (SciSpace).

**Bahan/pembuatan dominan untuk produk "pasif" atau kecil:**
- iPhone 17: bahan 53%, elektrik pembuatan 23%, cas 18%, pengangkutan 4%, EoL 1% (Apple PER, kitaran semula pihak ketiga; disahkan ikut ISO 14040/44/14067).
- Pakaian pintar: bahan >85%; elektronik hanya 1.4% jisim tapi punca utama ketoksikan (2026).
- Peralatan dapur PP kitar semula: −53% GWP (Jaramillo 2026).
- Inverter 150 kW: impak utama ialah **kehabisan sumber mineral**, bukan karbon (Baudais 2023). → ajar pelajar jangan tengok CO2 sahaja.
- Inverter EV: guna 56.6%, pembuatan 37.1%; SiC −22% GHG (Koech 2026).

**Footprint selain karbon:**
- Jaket down: fasa bahan mentah impak terbesar; fasa guna = beban air (Zhou 2023).
- T-shirt kapas kitar semula 30% → impak per pemakaian lebih rendah sebab lebih tahan (Marin 2026). → contoh functional unit yang bijak.
- Jubin marmar (kilang kecil, data lapangan): air 3.62 m³/t, GWP 388 kg CO2e/t; elektrik & pengangkutan punca utama; air sisa terus ke sungai (Ahmad 2022). → **contoh terbaik format kajian lapangan kilang kecil**.
- Gipsum: 97% air "maya" datang dari tenaga hulu (Shams 2026). → konsep virtual water.
- Model footprint dinamik EF 3.1: kurang fosil boleh naikkan permintaan mineral (Xu 2026). → trade-off / burden shifting.


**Contoh format kajian lapangan (data primer dari kilang/PKS) — model terbaik untuk mini project:**
- Industri tauhu, Balikpapan: tinjauan lapangan semua 56 pengusaha (temu bual + ukur); hotspot toksik & eutrofikasi; cadangan strategi (Saud 2026).
- Tauhu skala mikro: peringkat memasak (kayu api) hotspot utama; cadang bahan api cekap + kitar air (Mas'idah 2026).
- Kilang tin: LCA + S-LCA, banding 5 lini pengeluaran → satu lini automatik jadi hotspot (Safitri 2026). → idea: banding mesin/lini dalam satu bengkel.
- Rangka casis kenderaan berat: data "shop floor", rangka kerja Green Manufacturing → pengurangan impak sehingga 44% (Domiciano 2026).
- Tayar pepejal Sri Lanka: cradle-to-gate, data kilang + ecoinvent, didorong tekanan EU (Bandara 2026). → kaitan CBAM/eksport.

## C. Apa industri buat sekarang

### Malaysia
- **Top Glove:** LCA sarung tangan nitrile, 0.0277 kg CO2e/helai (biodegradable 0.0254), disahkan SATRA; PCF cradle-to-gate 26.27 kg CO2e/1000 helai disahkan SGS (2026).
- **Hartalega:** pemain glove pertama dedah data jejak karbon (2024), ~0.034 kg CO2e/helai, cradle-to-gate, disemak TÜV SÜD.
  → *Pengajaran: sistem boundary beza = nombor tak boleh banding terus.* Contoh bagus untuk slide.
- **SIRIM Carbon Footprint Labelling Scheme** (dengan Carbon Trust) dan **MyHIJAU Mark** (MGTC); pangkalan data **MyLCID** (SIRIM).
- **MGTC LCOS – SME Carbon Footprint Snapshot** untuk PKS.
- **NSRF (IFRS S1/S2):** Group 1 mula 2025, Group 2 2026, Group 3 2027. Scope 3 = 70–90% jejak syarikat; pembekal PKS akan diminta data karbon. Bursa CSI ada kalkulator Scope 1/2 dan anggaran Scope 3. SC ada *Simplified ESG Disclosure Guide (SEDG)* untuk PKS. (Tarikh Scope 3 berbeza antara sumber — semak teks rasmi SC/Bursa.)
- **CBAM EU** fasa definitif Januari 2026; keluli Malaysia dianggar terkesan RM970.7 juta (MSI). Cukai karbon Malaysia dirancang 2026 (besi, keluli, tenaga).

### Global
- **ISO 14040/44** (LCA), **ISO 14067** (carbon footprint produk), **EU PEF** (Product Environmental Footprint, 16 kategori impak).
- **EU ESPR + Digital Product Passport:** bateri dulu (guna PEF), kemudian tekstil, keluli, aluminium, perabot (2026–2028). Offset karbon tidak dikira.
- **Apple Product Environmental Report:** setiap produk ada pecahan impak per peringkat.
- **EPD (Environmental Product Declaration):** dokumen LCA disahkan pihak ketiga; tiada EPD perkakas buatan Malaysia ditemui dalam carian.

### Alat percuma untuk pelajar
- **openLCA** (percuma, open source) + pangkalan data percuma openLCA Nexus; ecoinvent berbayar.
- **Idemat** dalam openLCA: percuma untuk akademik (versi terkini eco-costs perlu lesen).
- **Excel** + faktor emisi awam (cth. faktor grid Malaysia, faktor bahan) — paling realistik untuk 15 markah.

## D. Idea awal (belum dijana — tunggu soalan & "ok execute")
- Slide 2 jam: konsep → 4 fasa ISO → footprint (karbon, air, bahan) → hotspot per peringkat → kes Malaysia (glove, boundary) → aktiviti kelas → taklimat mini project.
- Mini project: pelajar pilih produk sebenar, kumpul data lapangan, buat streamlined LCA Excel, kenal pasti hotspot & risiko, **cadang** reka bentuk semula + kira % pengurangan (C6).

## E. Gambar
(lihat `images/CREDITS.md` bila siap)

## Sumber utama
- Consensus: teaching LCA PBL; household appliance LCA; water & material footprint (2022+).
- SciSpace: LCA Malaysia; streamlined LCA PKS; product footprints.
- The Star (Hartalega 2024), European Rubber Journal / Top Glove (LCA), NST, eco-business (Scope 3 2027), SC NSRF, Crowe (CBAM), Carbon Trust, MGTC, openLCA.org, ecocostsvalue.com, Apple PER iPhone 17.
