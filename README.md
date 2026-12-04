# Sistem Pakar Diagnosa Kerusakan Motor

## 1. Judul, Deskripsi, dan Identitas

Aplikasi sistem pakar berbasis CLI (Python) untuk mendiagnosa kerusakan motor dari gejala yang dipilih pengguna. Pengguna memilih **jenis motor** lebih dulu, lalu gejala, dan sistem menampilkan kemungkinan kerusakan beserta tingkat keyakinan, alasan (aturan aktif), urgensi, estimasi biaya, dan solusi.

| | |
|---|---|
| Domain | Diagnosa kerusakan motor: matic karburator, matic injeksi, bebek tanpa kopling, kopling manual |
| Metode | Forward Chaining + Certainty Factor (CF) |
| Pembuat | **[Isi nama lengkap]** / **[Isi NIM]** |
| Mata kuliah | Sistem Pakar |

> **Disclaimer:** aplikasi ini bersifat edukatif dan hanya memberi perkiraan awal berdasarkan gejala. Bukan pengganti pemeriksaan mekanik, terutama untuk kerusakan yang menyangkut rem, kelistrikan, atau kebocoran bahan bakar.

## 2. Teknologi dan Cara Menjalankan

- Python 3.8 atau lebih baru. **Tidak ada dependensi pihak ketiga** (`requirements.txt` hanya berisi catatan).
- Basis pengetahuan disimpan sebagai JSON, mesin inferensi dan antarmuka berupa modul Python terpisah.

```bash
# 1. Masuk ke folder proyek
cd sistem-pakar-diagnosa-motor

# 2a. Mode interaktif (menu jenis motor, lalu pilih gejala)
python -m app.main

# 2b. Mode langsung (cocok untuk demo dan uji)
python -m app.main --jenis injeksi --gejala G08,G11

# 3. Jalankan seluruh skenario uji
python tests/run_tests.py
```

Id jenis motor: `karburator`, `injeksi`, `bebek_tanpa_kopling`, `kopling_manual`. Pada mode interaktif, gejala dipilih dengan nomor urut atau kode, dipisah koma (contoh: `1, 3, G05`).

### Struktur direktori

```text
sistem-pakar-diagnosa-motor/
├── README.md
├── requirements.txt
├── knowledge_base/                  # basis pengetahuan (gejala, kerusakan, aturan, bobot)
│   ├── karburator.json
│   ├── injeksi.json
│   ├── bebek_tanpa_kopling.json
│   └── kopling_manual.json
├── engine/
│   ├── knowledge_loader.py          # memuat dan memvalidasi KB
│   ├── inference_engine.py          # forward chaining + certainty factor
│   └── explanation.py               # fitur penjelasan
├── app/
│   └── main.py                      # antarmuka CLI
└── tests/
    ├── test_cases.json              # 33 skenario uji
    └── run_tests.py                 # penjalan uji, keluaran tabel Markdown
```

Pemisahan tanggung jawab: **data** di `knowledge_base/`, **penalaran** di `engine/`, **antarmuka** di `app/`. Menambah jenis motor baru cukup dengan menambah satu berkas JSON.

## 3. Basis Pengetahuan (Knowledge Base)

**Sumber rujukan:** pengetahuan disusun dalam tabel pakar (gejala, kerusakan, aturan, nilai MB/MD) lalu dipindahkan ke JSON. Rujukan: **[isi rujukan, misalnya buku manual servis pabrikan, wawancara mekanik, atau jurnal]**.

Setiap berkas KB berisi `meta`, `gejala` (kode, deskripsi, kategori, **CF user**), `kerusakan` (kode, nama, subsistem, ciri umum, solusi, biaya, urgensi), dan `aturan` (id, gejala, kerusakan, **MB**, **MD**). Teks solusi lengkap ada di berkas JSON.

**Validasi konsistensi** (`validasi()` di `knowledge_loader.py`, otomatis saat KB dimuat): kode gejala/kerusakan/aturan unik; aturan hanya merujuk kode yang ada; berlaku 0 ≤ MD ≤ MB ≤ 1 dan CF user dalam (0, 1]; tidak ada pasangan (gejala, kerusakan) ganda; setiap kerusakan punya minimal satu aturan. KB yang melanggar akan ditolak dengan pesan galat, sehingga basis pengetahuan bebas konflik dan duplikasi.

### 3.1 Motor matic karburator

Berkas: `knowledge_base/karburator.json` · 18 gejala · 10 kerusakan · 37 aturan

**Gejala**

| Kode | Gejala | Kategori | CF user |
|---|---|---|---|
| G01 | Mesin susah hidup saat pagi hari / kondisi mesin dingin | Starter & Idle | 0,80 |
| G02 | Mesin susah hidup saat kondisi panas / setelah dipakai jalan | Starter & Idle | 0,70 |
| G03 | Putaran mesin (RPM) tidak stabil / naik-turun saat langsam (idle) | Starter & Idle | 0,80 |
| G04 | Mesin sering mati mendadak saat gas dilepas / berhenti di lampu merah | Starter & Idle | 0,80 |
| G05 | Mesin brebet / tersendat-sendat saat putaran bawah hingga menengah | Performa Mesin | 0,80 |
| G06 | Tarikan atas ngempos / tertahan saat gas dibuka penuh | Performa Mesin | 0,90 |
| G07 | Konsumsi bahan bakar (bensin) terasa sangat boros dari biasanya | Bahan Bakar | 0,70 |
| G08 | Bensin menetes / banjir dari selang pembuangan bawah karburator | Bahan Bakar | 0,95 |
| G09 | Tercium bau bensin menyengat di sekitar area mesin / karburator | Bahan Bakar | 0,80 |
| G10 | Knalpot mengeluarkan letupan / suara “nembak-nembak” saat gas ditutup | Pengapian & Gas Buang | 0,80 |
| G11 | Terasa getaran hebat (gredek) di area CVT saat tarikan awal | Transmisi CVT | 0,90 |
| G12 | Muncul suara berdecit nyaring dari dalam bak CVT saat mulai jalan | Transmisi CVT | 0,85 |
| G13 | Terdengar suara kasar / klotok-klotok dari bak CVT saat langsam | Transmisi CVT | 0,85 |
| G14 | Tarikan awal terasa berat / selip (RPM tinggi tapi motor lambat jalan) | Transmisi CVT | 0,90 |
| G15 | Motor tidak mau berjalan sama sekali meski mesin menyala & digas | Transmisi CVT | 0,95 |
| G16 | Terdapat rembesan oli atau gemuk di bagian bawah cover CVT | Transmisi CVT | 0,90 |
| G17 | Terdengar suara desisan udara halus di sekitar karet intake karburator | Bahan Bakar | 0,85 |
| G18 | Busi cepat menghitam / basah atau percikan api busi kecil/merah | Pengapian & Gas Buang | 0,90 |

**Kerusakan (hipotesis)**

| Kode | Kerusakan | Subsistem | Urgensi | Estimasi biaya |
|---|---|---|---|---|
| K01 | Karburator Kotor / Tersumbat (Pilot/Main Jet) | Sistem Bahan Bakar (Karburator) | Sedang | Rp 50.000 - Rp 100.000 |
| K02 | Karet Vakum (Diafragma) Karburator Robek / Melar | Sistem Bahan Bakar (Karburator) | Sedang | Rp 65.000 - Rp 180.000 |
| K03 | Jarum Pelampung / Pelampung Karburator Rusak | Sistem Bahan Bakar (Karburator) | Sedang | Rp 45.000 - Rp 120.000 |
| K04 | Auto Choke (Cuk Otomatis) Rusak | Sistem Bahan Bakar (Karburator) | Sedang | Rp 85.000 - Rp 220.000 |
| K05 | Intake Manifold / Insulator Bocor (Retak) | Sistem Bahan Bakar & Udara | Tinggi | Rp 50.000 - Rp 130.000 |
| K06 | V-Belt Aus / Retak / Putus | Transmisi CVT | Tinggi | Rp 120.000 - Rp 250.000 |
| K07 | Roller CVT Peyang / Aus | Transmisi CVT | Sedang | Rp 55.000 - Rp 120.000 |
| K08 | Kampas Ganda (Clutch Shoe) Aus / Kotor | Transmisi CVT | Sedang | Rp 150.000 - Rp 350.000 |
| K09 | Seal Kruk As / Seal Pulley CVT Bocor | Transmisi CVT & Mesin | Tinggi | Rp 75.000 - Rp 160.000 |
| K10 | Busi Mati / Kotor / Pengapian Lemah (Koil/CDI) | Sistem Pengapian | Tinggi | Rp 25.000 - Rp 250.000 |

**Aturan IF–THEN**

| Aturan | IF (gejala) | THEN (kerusakan) | MB | MD | CF pakar |
|---|---|---|---|---|---|
| R01 | G03 Putaran mesin (RPM) tidak stabil / naik-turun saat langsam (idle) | K01 Karburator Kotor / Tersumbat (Pilot/Main Jet) | 0,75 | 0,05 | 0,70 |
| R02 | G04 Mesin sering mati mendadak saat gas dilepas / berhenti di lampu merah | K01 Karburator Kotor / Tersumbat (Pilot/Main Jet) | 0,85 | 0,05 | 0,80 |
| R03 | G05 Mesin brebet / tersendat-sendat saat putaran bawah hingga menengah | K01 Karburator Kotor / Tersumbat (Pilot/Main Jet) | 0,90 | 0,05 | 0,85 |
| R04 | G10 Knalpot mengeluarkan letupan / suara “nembak-nembak” saat gas ditutup | K01 Karburator Kotor / Tersumbat (Pilot/Main Jet) | 0,65 | 0,10 | 0,55 |
| R05 | G05 Mesin brebet / tersendat-sendat saat putaran bawah hingga menengah | K02 Karet Vakum (Diafragma) Karburator Robek / Melar | 0,70 | 0,10 | 0,60 |
| R06 | G06 Tarikan atas ngempos / tertahan saat gas dibuka penuh | K02 Karet Vakum (Diafragma) Karburator Robek / Melar | 0,95 | 0,05 | 0,90 |
| R07 | G07 Konsumsi bahan bakar (bensin) terasa sangat boros dari biasanya | K02 Karet Vakum (Diafragma) Karburator Robek / Melar | 0,65 | 0,10 | 0,55 |
| R08 | G02 Mesin susah hidup saat kondisi panas / setelah dipakai jalan | K03 Jarum Pelampung / Pelampung Karburator Rusak | 0,75 | 0,05 | 0,70 |
| R09 | G07 Konsumsi bahan bakar (bensin) terasa sangat boros dari biasanya | K03 Jarum Pelampung / Pelampung Karburator Rusak | 0,85 | 0,05 | 0,80 |
| R10 | G08 Bensin menetes / banjir dari selang pembuangan bawah karburator | K03 Jarum Pelampung / Pelampung Karburator Rusak | 0,98 | 0,02 | 0,96 |
| R11 | G09 Tercium bau bensin menyengat di sekitar area mesin / karburator | K03 Jarum Pelampung / Pelampung Karburator Rusak | 0,90 | 0,05 | 0,85 |
| R12 | G01 Mesin susah hidup saat pagi hari / kondisi mesin dingin | K04 Auto Choke (Cuk Otomatis) Rusak | 0,90 | 0,05 | 0,85 |
| R13 | G03 Putaran mesin (RPM) tidak stabil / naik-turun saat langsam (idle) | K04 Auto Choke (Cuk Otomatis) Rusak | 0,70 | 0,10 | 0,60 |
| R14 | G07 Konsumsi bahan bakar (bensin) terasa sangat boros dari biasanya | K04 Auto Choke (Cuk Otomatis) Rusak | 0,80 | 0,05 | 0,75 |
| R15 | G01 Mesin susah hidup saat pagi hari / kondisi mesin dingin | K05 Intake Manifold / Insulator Bocor (Retak) | 0,70 | 0,10 | 0,60 |
| R16 | G03 Putaran mesin (RPM) tidak stabil / naik-turun saat langsam (idle) | K05 Intake Manifold / Insulator Bocor (Retak) | 0,90 | 0,05 | 0,85 |
| R17 | G04 Mesin sering mati mendadak saat gas dilepas / berhenti di lampu merah | K05 Intake Manifold / Insulator Bocor (Retak) | 0,80 | 0,05 | 0,75 |
| R18 | G10 Knalpot mengeluarkan letupan / suara “nembak-nembak” saat gas ditutup | K05 Intake Manifold / Insulator Bocor (Retak) | 0,75 | 0,05 | 0,70 |
| R19 | G17 Terdengar suara desisan udara halus di sekitar karet intake karburator | K05 Intake Manifold / Insulator Bocor (Retak) | 0,95 | 0,02 | 0,93 |
| R20 | G06 Tarikan atas ngempos / tertahan saat gas dibuka penuh | K06 V-Belt Aus / Retak / Putus | 0,75 | 0,10 | 0,65 |
| R21 | G12 Muncul suara berdecit nyaring dari dalam bak CVT saat mulai jalan | K06 V-Belt Aus / Retak / Putus | 0,85 | 0,05 | 0,80 |
| R22 | G14 Tarikan awal terasa berat / selip (RPM tinggi tapi motor lambat jalan) | K06 V-Belt Aus / Retak / Putus | 0,85 | 0,05 | 0,80 |
| R23 | G15 Motor tidak mau berjalan sama sekali meski mesin menyala & digas | K06 V-Belt Aus / Retak / Putus | 0,98 | 0,02 | 0,96 |
| R24 | G06 Tarikan atas ngempos / tertahan saat gas dibuka penuh | K07 Roller CVT Peyang / Aus | 0,70 | 0,10 | 0,60 |
| R25 | G13 Terdengar suara kasar / klotok-klotok dari bak CVT saat langsam | K07 Roller CVT Peyang / Aus | 0,95 | 0,05 | 0,90 |
| R26 | G14 Tarikan awal terasa berat / selip (RPM tinggi tapi motor lambat jalan) | K07 Roller CVT Peyang / Aus | 0,75 | 0,10 | 0,65 |
| R27 | G11 Terasa getaran hebat (gredek) di area CVT saat tarikan awal | K08 Kampas Ganda (Clutch Shoe) Aus / Kotor | 0,95 | 0,05 | 0,90 |
| R28 | G12 Muncul suara berdecit nyaring dari dalam bak CVT saat mulai jalan | K08 Kampas Ganda (Clutch Shoe) Aus / Kotor | 0,80 | 0,05 | 0,75 |
| R29 | G14 Tarikan awal terasa berat / selip (RPM tinggi tapi motor lambat jalan) | K08 Kampas Ganda (Clutch Shoe) Aus / Kotor | 0,85 | 0,05 | 0,80 |
| R30 | G11 Terasa getaran hebat (gredek) di area CVT saat tarikan awal | K09 Seal Kruk As / Seal Pulley CVT Bocor | 0,75 | 0,10 | 0,65 |
| R31 | G14 Tarikan awal terasa berat / selip (RPM tinggi tapi motor lambat jalan) | K09 Seal Kruk As / Seal Pulley CVT Bocor | 0,90 | 0,05 | 0,85 |
| R32 | G16 Terdapat rembesan oli atau gemuk di bagian bawah cover CVT | K09 Seal Kruk As / Seal Pulley CVT Bocor | 0,98 | 0,02 | 0,96 |
| R33 | G01 Mesin susah hidup saat pagi hari / kondisi mesin dingin | K10 Busi Mati / Kotor / Pengapian Lemah (Koil/CDI) | 0,80 | 0,05 | 0,75 |
| R34 | G02 Mesin susah hidup saat kondisi panas / setelah dipakai jalan | K10 Busi Mati / Kotor / Pengapian Lemah (Koil/CDI) | 0,75 | 0,05 | 0,70 |
| R35 | G05 Mesin brebet / tersendat-sendat saat putaran bawah hingga menengah | K10 Busi Mati / Kotor / Pengapian Lemah (Koil/CDI) | 0,85 | 0,05 | 0,80 |
| R36 | G10 Knalpot mengeluarkan letupan / suara “nembak-nembak” saat gas ditutup | K10 Busi Mati / Kotor / Pengapian Lemah (Koil/CDI) | 0,85 | 0,05 | 0,80 |
| R37 | G18 Busi cepat menghitam / basah atau percikan api busi kecil/merah | K10 Busi Mati / Kotor / Pengapian Lemah (Koil/CDI) | 0,98 | 0,02 | 0,96 |

### 3.2 Motor matic injeksi (EFI)

Berkas: `knowledge_base/injeksi.json` · 14 gejala · 10 kerusakan · 30 aturan

**Gejala**

| Kode | Gejala | Kategori | CF user |
|---|---|---|---|
| G01 | Lampu indikator MIL (Check Engine) di speedometer menyala terus atau berkedip | Indikator ECU | 0,95 |
| G02 | Mesin susah hidup saat pagi hari / suhu dingin | Starter & Idle | 0,80 |
| G03 | Mesin mati mendadak saat jalan dan starter elektrik (ACG) tidak merespons | Pengapian & Sensor | 0,90 |
| G04 | Putaran langsam (RPM) terlalu tinggi atau naik-turun sendiri (hunting) | Udara & Idle | 0,85 |
| G05 | Mesin sering mati saat gas dilepas atau berhenti di kemacetan | Udara & Idle | 0,85 |
| G06 | Mesin brebet / tersendat-sendat pada bukaan gas tertentu (1/4 - 1/2 gas) | Sensor & Bahan Bakar | 0,90 |
| G07 | Tarikan atas ngempos / hilang tenaga saat gas dibuka penuh atau menanjak | Bahan Bakar (FI) | 0,90 |
| G08 | Suara dengungan fuel pump saat kontak ON terdengar lemah atau tidak ada | Bahan Bakar (FI) | 0,95 |
| G09 | Konsumsi bensin menjadi sangat boros dan knalpot pedih di mata | Sensor & Emisi | 0,85 |
| G10 | Suhu mesin cepat panas (overheat) / indikator suhu menyala / kipas error | Sensor Suhu | 0,85 |
| G11 | Tegangan aki lemah (< 12V), klakson pelan, dan speedometer sempat meredup | Kelistrikan ECU | 0,90 |
| G12 | Performa motor terasa berat/tertahan setelah bongkar throttle body atau ganti part | Setting ECU | 0,85 |
| G13 | Terasa getaran kasar (gredek) atau suara berdecit dari bak CVT saat tarikan awal | Transmisi CVT | 0,90 |
| G14 | Muncul suara klotok-klotok dari area CVT saat mesin langsam | Transmisi CVT | 0,85 |

**Kerusakan (hipotesis)**

| Kode | Kerusakan | Subsistem | Urgensi | Estimasi biaya |
|---|---|---|---|---|
| K01 | Fuel Pump Lemah / Filter Bensin (Rotak) Tersumbat | Sistem Bahan Bakar (FI) | Tinggi | Rp 150.000 - Rp 380.000 |
| K02 | Injektor Kotor / Tersumbat / Bocor | Sistem Bahan Bakar (FI) | Sedang | Rp 85.000 - Rp 350.000 |
| K03 | Throttle Body Kotor & Sensor TPS Error / Aus | Sistem Udara & Sensor ECU | Tinggi | Rp 120.000 - Rp 320.000 |
| K04 | Sensor CKP (Crankshaft Position) Bermasalah / Kotor | Sistem Pengapian & Sensor ECU | Tinggi | Rp 180.000 - Rp 450.000 |
| K05 | Sensor EOT / ECT (Suhu Mesin) Rusak | Sensor Manajemen Mesin (ECU) | Sedang | Rp 110.000 - Rp 260.000 |
| K06 | Sensor O2 (Oxygen Sensor) Kotor / Rusak | Sistem Emisi & Koreksi AFR | Sedang | Rp 220.000 - Rp 480.000 |
| K07 | Aktuator IACV / ISC (Idle Speed Control) Macet | Sistem Udara & Langsam (ECU) | Sedang | Rp 140.000 - Rp 320.000 |
| K08 | Tegangan Aki Drop / Sistem Pengisian (Kiprok/Spul) Lemah | Sistem Kelistrikan Utama ECU | Tinggi | Rp 180.000 - Rp 420.000 |
| K09 | V-Belt Aus / Roller Peyang / Kampas Ganda Gredek | Transmisi CVT | Sedang | Rp 150.000 - Rp 450.000 |
| K10 | ECU (Engine Control Unit) Error / Parameter AFR Melenceng | Otak Manajemen Mesin (ECU) | Tinggi | Rp 50.000 - Rp 150.000 (Jasa Reset) |

**Aturan IF–THEN**

| Aturan | IF (gejala) | THEN (kerusakan) | MB | MD | CF pakar |
|---|---|---|---|---|---|
| R01 | G02 Mesin susah hidup saat pagi hari / suhu dingin | K01 Fuel Pump Lemah / Filter Bensin (Rotak) Tersumbat | 0,70 | 0,10 | 0,60 |
| R02 | G07 Tarikan atas ngempos / hilang tenaga saat gas dibuka penuh atau menanjak | K01 Fuel Pump Lemah / Filter Bensin (Rotak) Tersumbat | 0,95 | 0,05 | 0,90 |
| R03 | G08 Suara dengungan fuel pump saat kontak ON terdengar lemah atau tidak ada | K01 Fuel Pump Lemah / Filter Bensin (Rotak) Tersumbat | 0,98 | 0,02 | 0,96 |
| R04 | G02 Mesin susah hidup saat pagi hari / suhu dingin | K02 Injektor Kotor / Tersumbat / Bocor | 0,75 | 0,05 | 0,70 |
| R05 | G05 Mesin sering mati saat gas dilepas atau berhenti di kemacetan | K02 Injektor Kotor / Tersumbat / Bocor | 0,80 | 0,05 | 0,75 |
| R06 | G06 Mesin brebet / tersendat-sendat pada bukaan gas tertentu (1/4 - 1/2 gas) | K02 Injektor Kotor / Tersumbat / Bocor | 0,85 | 0,05 | 0,80 |
| R07 | G09 Konsumsi bensin menjadi sangat boros dan knalpot pedih di mata | K02 Injektor Kotor / Tersumbat / Bocor | 0,75 | 0,10 | 0,65 |
| R08 | G01 Lampu indikator MIL (Check Engine) di speedometer menyala terus atau berkedip | K03 Throttle Body Kotor & Sensor TPS Error / Aus | 0,85 | 0,05 | 0,80 |
| R09 | G04 Putaran langsam (RPM) terlalu tinggi atau naik-turun sendiri (hunting) | K03 Throttle Body Kotor & Sensor TPS Error / Aus | 0,80 | 0,05 | 0,75 |
| R10 | G06 Mesin brebet / tersendat-sendat pada bukaan gas tertentu (1/4 - 1/2 gas) | K03 Throttle Body Kotor & Sensor TPS Error / Aus | 0,95 | 0,02 | 0,93 |
| R11 | G12 Performa motor terasa berat/tertahan setelah bongkar throttle body atau ganti part | K03 Throttle Body Kotor & Sensor TPS Error / Aus | 0,80 | 0,05 | 0,75 |
| R12 | G01 Lampu indikator MIL (Check Engine) di speedometer menyala terus atau berkedip | K04 Sensor CKP (Crankshaft Position) Bermasalah / Kotor | 0,90 | 0,05 | 0,85 |
| R13 | G03 Mesin mati mendadak saat jalan dan starter elektrik (ACG) tidak merespons | K04 Sensor CKP (Crankshaft Position) Bermasalah / Kotor | 0,98 | 0,02 | 0,96 |
| R14 | G01 Lampu indikator MIL (Check Engine) di speedometer menyala terus atau berkedip | K05 Sensor EOT / ECT (Suhu Mesin) Rusak | 0,85 | 0,05 | 0,80 |
| R15 | G02 Mesin susah hidup saat pagi hari / suhu dingin | K05 Sensor EOT / ECT (Suhu Mesin) Rusak | 0,75 | 0,10 | 0,65 |
| R16 | G09 Konsumsi bensin menjadi sangat boros dan knalpot pedih di mata | K05 Sensor EOT / ECT (Suhu Mesin) Rusak | 0,70 | 0,10 | 0,60 |
| R17 | G10 Suhu mesin cepat panas (overheat) / indikator suhu menyala / kipas error | K05 Sensor EOT / ECT (Suhu Mesin) Rusak | 0,95 | 0,02 | 0,93 |
| R18 | G01 Lampu indikator MIL (Check Engine) di speedometer menyala terus atau berkedip | K06 Sensor O2 (Oxygen Sensor) Kotor / Rusak | 0,85 | 0,05 | 0,80 |
| R19 | G09 Konsumsi bensin menjadi sangat boros dan knalpot pedih di mata | K06 Sensor O2 (Oxygen Sensor) Kotor / Rusak | 0,95 | 0,02 | 0,93 |
| R20 | G01 Lampu indikator MIL (Check Engine) di speedometer menyala terus atau berkedip | K07 Aktuator IACV / ISC (Idle Speed Control) Macet | 0,80 | 0,05 | 0,75 |
| R21 | G04 Putaran langsam (RPM) terlalu tinggi atau naik-turun sendiri (hunting) | K07 Aktuator IACV / ISC (Idle Speed Control) Macet | 0,95 | 0,02 | 0,93 |
| R22 | G05 Mesin sering mati saat gas dilepas atau berhenti di kemacetan | K07 Aktuator IACV / ISC (Idle Speed Control) Macet | 0,90 | 0,05 | 0,85 |
| R23 | G01 Lampu indikator MIL (Check Engine) di speedometer menyala terus atau berkedip | K08 Tegangan Aki Drop / Sistem Pengisian (Kiprok/Spul) Lemah | 0,70 | 0,10 | 0,60 |
| R24 | G03 Mesin mati mendadak saat jalan dan starter elektrik (ACG) tidak merespons | K08 Tegangan Aki Drop / Sistem Pengisian (Kiprok/Spul) Lemah | 0,80 | 0,05 | 0,75 |
| R25 | G11 Tegangan aki lemah (< 12V), klakson pelan, dan speedometer sempat meredup | K08 Tegangan Aki Drop / Sistem Pengisian (Kiprok/Spul) Lemah | 0,98 | 0,02 | 0,96 |
| R26 | G13 Terasa getaran kasar (gredek) atau suara berdecit dari bak CVT saat tarikan awal | K09 V-Belt Aus / Roller Peyang / Kampas Ganda Gredek | 0,95 | 0,02 | 0,93 |
| R27 | G14 Muncul suara klotok-klotok dari area CVT saat mesin langsam | K09 V-Belt Aus / Roller Peyang / Kampas Ganda Gredek | 0,90 | 0,05 | 0,85 |
| R28 | G01 Lampu indikator MIL (Check Engine) di speedometer menyala terus atau berkedip | K10 ECU (Engine Control Unit) Error / Parameter AFR Melenceng | 0,85 | 0,05 | 0,80 |
| R29 | G06 Mesin brebet / tersendat-sendat pada bukaan gas tertentu (1/4 - 1/2 gas) | K10 ECU (Engine Control Unit) Error / Parameter AFR Melenceng | 0,75 | 0,10 | 0,65 |
| R30 | G12 Performa motor terasa berat/tertahan setelah bongkar throttle body atau ganti part | K10 ECU (Engine Control Unit) Error / Parameter AFR Melenceng | 0,95 | 0,02 | 0,93 |

Data pendukung di berkas JSON (tidak dipakai inferensi, hanya referensi): tabel kode kedipan MIL (`kode_kedipan_mil`) dan “Panduan setting dan reset ECU” (`panduan`).

### 3.3 Motor bebek (tanpa kopling)

Berkas: `knowledge_base/bebek_tanpa_kopling.json` · 14 gejala · 10 kerusakan · 23 aturan

**Gejala**

| Kode | Gejala | Kategori | CF user |
|---|---|---|---|
| G01 | Mesin menggerung (RPM tinggi) namun motor lambat melaju saat tarikan awal | Kopling Otomatis | 0,90 |
| G02 | Kick starter (engkolan kaki) terasa ngelos / ringan saat diinjak | Kopling Otomatis | 0,95 |
| G03 | Motor terasa selip saat masuk gigi 2, 3, atau 4 ketika digas penuh | Kopling Otomatis | 0,90 |
| G04 | Motor langsung loncat atau mesin mati saat masuk gigi 1 tanpa digas | Setelan Kopling | 0,90 |
| G05 | Tuas persneling terasa keras diinjak atau tidak mau membalik ke posisi netral | Pemindah Gigi | 0,95 |
| G06 | Gigi persneling sering lompat sendiri ke netral saat motor berjalan | Pemindah Gigi | 0,85 |
| G07 | Terasa hentakan kasar (“jedug”) di roda belakang saat oper gigi atau buka gas | Penggerak Akhir | 0,85 |
| G08 | Muncul suara berisik kemlotok dari area rantai dan gir belakang | Penggerak Akhir | 0,90 |
| G09 | Mesin susah hidup saat pagi hari / kondisi mesin masih dingin | Bahan Bakar & Pengapian | 0,80 |
| G10 | Mesin brebet / tersendat-sendat saat putaran bawah maupun putaran atas | Bahan Bakar & Pengapian | 0,85 |
| G11 | Putaran langsam (idle) tidak stabil dan mesin sering mati saat berhenti | Bahan Bakar | 0,80 |
| G12 | Knalpot mengeluarkan letupan (“nembak-nembak”) saat tutup gas | Pengapian & Bahan Bakar | 0,80 |
| G13 | Knalpot mengeluarkan asap putih tebal dan volume oli mesin cepat menyusut | Kompresi Mesin | 0,95 |
| G14 | Terdengar suara berisik gemericik kasar dari blok mesin bagian kiri | Mekanisme Katup | 0,90 |

**Kerusakan (hipotesis)**

| Kode | Kerusakan | Subsistem | Urgensi | Estimasi biaya |
|---|---|---|---|---|
| K01 | Kampas Kopling Ganda (Sentrifugal) Aus / Mangkok Tergores | Transmisi Kopling Otomatis | Tinggi | Rp 160.000 - Rp 340.000 |
| K02 | Kampas Kopling Sekunder (Kopling Pelat/Gigi) Aus / Gosong | Transmisi Kopling Otomatis | Tinggi | Rp 130.000 - Rp 260.000 |
| K03 | Setelan Kopling Terlalu Rapat / Mur Penyetel Bergeser | Transmisi Kopling Otomatis | Sedang | Rp 20.000 - Rp 50.000 (Jasa Setel) |
| K04 | As Operan Gigi (Shift Shaft) Bengkok / Per Pembalik Patah | Mekanisme Pemindah Gigi | Tinggi | Rp 75.000 - Rp 185.000 |
| K05 | Rantai Roda & Gir Set Aus / Kendor / Tidak Sejajar | Penggerak Akhir (Final Drive) | Sedang | Rp 140.000 - Rp 280.000 |
| K06 | Karet Tromol (Damper Gir Belakang) Aus / Hancur | Penggerak Akhir (Final Drive) | Sedang | Rp 35.000 - Rp 75.000 |
| K07 | Karburator / Sistem Injeksi (Throttle Body & Injektor) Kotor | Sistem Bahan Bakar | Sedang | Rp 60.000 - Rp 150.000 |
| K08 | Busi Mati / Pengapian Lemah (Koil / CDI / Kiprok) | Sistem Pengapian & Kelistrikan | Tinggi | Rp 25.000 - Rp 240.000 |
| K09 | Ring Piston Aus / Silinder Baret / Seal Klep Bocor | Kompresi & Ruang Bakar | Tinggi | Rp 350.000 - Rp 750.000 |
| K10 | Rantai Keteng (Cam Chain) Kendor / Tensioner Lemah | Mekanisme Katup (Head Silinder) | Sedang | Rp 140.000 - Rp 300.000 |

**Aturan IF–THEN**

| Aturan | IF (gejala) | THEN (kerusakan) | MB | MD | CF pakar |
|---|---|---|---|---|---|
| R01 | G01 Mesin menggerung (RPM tinggi) namun motor lambat melaju saat tarikan awal | K01 Kampas Kopling Ganda (Sentrifugal) Aus / Mangkok Tergores | 0,95 | 0,02 | 0,93 |
| R02 | G02 Kick starter (engkolan kaki) terasa ngelos / ringan saat diinjak | K01 Kampas Kopling Ganda (Sentrifugal) Aus / Mangkok Tergores | 0,90 | 0,05 | 0,85 |
| R03 | G01 Mesin menggerung (RPM tinggi) namun motor lambat melaju saat tarikan awal | K02 Kampas Kopling Sekunder (Kopling Pelat/Gigi) Aus / Gosong | 0,70 | 0,10 | 0,60 |
| R04 | G02 Kick starter (engkolan kaki) terasa ngelos / ringan saat diinjak | K02 Kampas Kopling Sekunder (Kopling Pelat/Gigi) Aus / Gosong | 0,80 | 0,05 | 0,75 |
| R05 | G03 Motor terasa selip saat masuk gigi 2, 3, atau 4 ketika digas penuh | K02 Kampas Kopling Sekunder (Kopling Pelat/Gigi) Aus / Gosong | 0,95 | 0,02 | 0,93 |
| R06 | G03 Motor terasa selip saat masuk gigi 2, 3, atau 4 ketika digas penuh | K03 Setelan Kopling Terlalu Rapat / Mur Penyetel Bergeser | 0,75 | 0,10 | 0,65 |
| R07 | G04 Motor langsung loncat atau mesin mati saat masuk gigi 1 tanpa digas | K03 Setelan Kopling Terlalu Rapat / Mur Penyetel Bergeser | 0,95 | 0,02 | 0,93 |
| R08 | G05 Tuas persneling terasa keras diinjak atau tidak mau membalik ke posisi netral | K03 Setelan Kopling Terlalu Rapat / Mur Penyetel Bergeser | 0,80 | 0,05 | 0,75 |
| R09 | G05 Tuas persneling terasa keras diinjak atau tidak mau membalik ke posisi netral | K04 As Operan Gigi (Shift Shaft) Bengkok / Per Pembalik Patah | 0,95 | 0,02 | 0,93 |
| R10 | G06 Gigi persneling sering lompat sendiri ke netral saat motor berjalan | K04 As Operan Gigi (Shift Shaft) Bengkok / Per Pembalik Patah | 0,90 | 0,05 | 0,85 |
| R11 | G07 Terasa hentakan kasar (“jedug”) di roda belakang saat oper gigi atau buka gas | K05 Rantai Roda & Gir Set Aus / Kendor / Tidak Sejajar | 0,75 | 0,10 | 0,65 |
| R12 | G08 Muncul suara berisik kemlotok dari area rantai dan gir belakang | K05 Rantai Roda & Gir Set Aus / Kendor / Tidak Sejajar | 0,95 | 0,02 | 0,93 |
| R13 | G07 Terasa hentakan kasar (“jedug”) di roda belakang saat oper gigi atau buka gas | K06 Karet Tromol (Damper Gir Belakang) Aus / Hancur | 0,95 | 0,02 | 0,93 |
| R14 | G08 Muncul suara berisik kemlotok dari area rantai dan gir belakang | K06 Karet Tromol (Damper Gir Belakang) Aus / Hancur | 0,70 | 0,10 | 0,60 |
| R15 | G09 Mesin susah hidup saat pagi hari / kondisi mesin masih dingin | K07 Karburator / Sistem Injeksi (Throttle Body & Injektor) Kotor | 0,75 | 0,05 | 0,70 |
| R16 | G10 Mesin brebet / tersendat-sendat saat putaran bawah maupun putaran atas | K07 Karburator / Sistem Injeksi (Throttle Body & Injektor) Kotor | 0,90 | 0,05 | 0,85 |
| R17 | G11 Putaran langsam (idle) tidak stabil dan mesin sering mati saat berhenti | K07 Karburator / Sistem Injeksi (Throttle Body & Injektor) Kotor | 0,90 | 0,05 | 0,85 |
| R18 | G09 Mesin susah hidup saat pagi hari / kondisi mesin masih dingin | K08 Busi Mati / Pengapian Lemah (Koil / CDI / Kiprok) | 0,85 | 0,05 | 0,80 |
| R19 | G10 Mesin brebet / tersendat-sendat saat putaran bawah maupun putaran atas | K08 Busi Mati / Pengapian Lemah (Koil / CDI / Kiprok) | 0,85 | 0,05 | 0,80 |
| R20 | G12 Knalpot mengeluarkan letupan (“nembak-nembak”) saat tutup gas | K08 Busi Mati / Pengapian Lemah (Koil / CDI / Kiprok) | 0,90 | 0,05 | 0,85 |
| R21 | G09 Mesin susah hidup saat pagi hari / kondisi mesin masih dingin | K09 Ring Piston Aus / Silinder Baret / Seal Klep Bocor | 0,75 | 0,10 | 0,65 |
| R22 | G13 Knalpot mengeluarkan asap putih tebal dan volume oli mesin cepat menyusut | K09 Ring Piston Aus / Silinder Baret / Seal Klep Bocor | 0,98 | 0,02 | 0,96 |
| R23 | G14 Terdengar suara berisik gemericik kasar dari blok mesin bagian kiri | K10 Rantai Keteng (Cam Chain) Kendor / Tensioner Lemah | 0,98 | 0,02 | 0,96 |

Data pendukung di berkas JSON (tidak dipakai inferensi, hanya referensi): “Panduan penyetelan teknis” (`panduan`).

### 3.4 Motor kopling manual (sport dan bebek kopling)

Berkas: `knowledge_base/kopling_manual.json` · 14 gejala · 10 kerusakan · 24 aturan

**Gejala**

| Kode | Gejala | Kategori | CF user |
|---|---|---|---|
| G01 | Putaran mesin (RPM) naik tinggi saat digas, tetapi laju motor lambat (kopling selip) | Kopling Manual | 0,95 |
| G02 | Tenaga motor terasa sangat loyo saat menanjak atau berboncengan di gigi tinggi | Kopling Manual | 0,90 |
| G03 | Gigi persneling terasa keras dioper dan berbunyi “jedug” kasar saat masuk gigi 1 | Setelan & Kopling | 0,90 |
| G04 | Motor tetap merayap maju meski tuas kopling sudah ditarik penuh | Setelan & Kopling | 0,95 |
| G05 | Tuas kopling terasa sangat berat/seret saat ditarik dan lambat kembali saat dilepas | Kabel Kopling | 0,95 |
| G06 | Terdengar suara kasar “klotok-klotok” di bak kopling saat netral yang hilang jika kopling ditarik | Rumah Kopling | 0,90 |
| G07 | Terasa getaran hebat (gredek) saat melepas tuas kopling di gigi 1 | Rumah & Kampas Kopling | 0,85 |
| G08 | Sangat sulit mencari posisi gigi Netral saat mesin menyala dalam kondisi berhenti | Transmisi & Kopling | 0,85 |
| G09 | Gigi persneling sering lompat sendiri ke netral atau turun gigi saat akselerasi | Gearbox / Rasio | 0,90 |
| G10 | Terdengar suara berisik kemlotok dari rantai dan tarikan menyentak saat buka-tutup gas | Penggerak Akhir | 0,90 |
| G11 | Mesin sering mati mendadak saat tuas kopling ditarik penuh menjelang berhenti | Bahan Bakar & Langsam | 0,85 |
| G12 | Mesin brebet / tersendat-sendat pada putaran menengah hingga RPM tinggi | Bahan Bakar & Pengapian | 0,85 |
| G13 | Knalpot mengeluarkan letupan (“nembak”) saat melakukan engine brake (turun gigi) | Pengapian & Gas Buang | 0,80 |
| G14 | Knalpot mengeluarkan asap putih pekat dan volume oli mesin cepat habis | Kompresi Mesin | 0,95 |

**Kerusakan (hipotesis)**

| Kode | Kerusakan | Subsistem | Urgensi | Estimasi biaya |
|---|---|---|---|---|
| K01 | Kampas Kopling Manual Aus / Gosong | Sistem Kopling Manual | Tinggi | Rp 160.000 - Rp 380.000 |
| K02 | Per Kopling Lemah / Patah & Pelat Gesek Melengkung | Sistem Kopling Manual | Sedang | Rp 110.000 - Rp 260.000 |
| K03 | Setelan Jarak Main Bebas (Free Play) Kopling Tidak Tepat | Sistem Kopling Manual | Sedang | Rp 15.000 - Rp 35.000 (Jasa Setel) |
| K04 | Kabel Kopling Seret / Karatan / Putus Serabut | Kontrol Kopling | Tinggi | Rp 45.000 - Rp 110.000 |
| K05 | Rumah Kopling (Clutch Housing) Aus / Berlekuk | Sistem Kopling Manual | Sedang | Rp 180.000 - Rp 450.000 |
| K06 | As Operan Gigi / Shift Fork / Bintang Shift Drum Aus | Transmisi Rasio (Gearbox) | Tinggi | Rp 250.000 - Rp 650.000 |
| K07 | Rantai Roda & Gir Set Aus / Kendor / Tidak Sejajar | Penggerak Akhir (Final Drive) | Sedang | Rp 180.000 - Rp 420.000 |
| K08 | Sistem Bahan Bakar (Throttle Body / Karburator & Injektor) Kotor | Sistem Bahan Bakar | Sedang | Rp 75.000 - Rp 180.000 |
| K09 | Pengapian Lemah (Busi / Koil / Kiprok / Aki Drop) | Sistem Pengapian & Kelistrikan | Tinggi | Rp 35.000 - Rp 300.000 |
| K10 | Kompresi Bocor (Ring Piston Aus / Celah Klep Rapat / Seal Klep) | Mesin & Kepala Silinder | Tinggi | Rp 350.000 - Rp 850.000 |

**Aturan IF–THEN**

| Aturan | IF (gejala) | THEN (kerusakan) | MB | MD | CF pakar |
|---|---|---|---|---|---|
| R01 | G01 Putaran mesin (RPM) naik tinggi saat digas, tetapi laju motor lambat (kopling selip) | K01 Kampas Kopling Manual Aus / Gosong | 0,95 | 0,02 | 0,93 |
| R02 | G02 Tenaga motor terasa sangat loyo saat menanjak atau berboncengan di gigi tinggi | K01 Kampas Kopling Manual Aus / Gosong | 0,90 | 0,05 | 0,85 |
| R03 | G07 Terasa getaran hebat (gredek) saat melepas tuas kopling di gigi 1 | K01 Kampas Kopling Manual Aus / Gosong | 0,70 | 0,10 | 0,60 |
| R04 | G01 Putaran mesin (RPM) naik tinggi saat digas, tetapi laju motor lambat (kopling selip) | K02 Per Kopling Lemah / Patah & Pelat Gesek Melengkung | 0,85 | 0,05 | 0,80 |
| R05 | G04 Motor tetap merayap maju meski tuas kopling sudah ditarik penuh | K02 Per Kopling Lemah / Patah & Pelat Gesek Melengkung | 0,80 | 0,05 | 0,75 |
| R06 | G08 Sangat sulit mencari posisi gigi Netral saat mesin menyala dalam kondisi berhenti | K02 Per Kopling Lemah / Patah & Pelat Gesek Melengkung | 0,75 | 0,10 | 0,65 |
| R07 | G01 Putaran mesin (RPM) naik tinggi saat digas, tetapi laju motor lambat (kopling selip) | K03 Setelan Jarak Main Bebas (Free Play) Kopling Tidak Tepat | 0,75 | 0,10 | 0,65 |
| R08 | G03 Gigi persneling terasa keras dioper dan berbunyi “jedug” kasar saat masuk gigi 1 | K03 Setelan Jarak Main Bebas (Free Play) Kopling Tidak Tepat | 0,95 | 0,02 | 0,93 |
| R09 | G04 Motor tetap merayap maju meski tuas kopling sudah ditarik penuh | K03 Setelan Jarak Main Bebas (Free Play) Kopling Tidak Tepat | 0,90 | 0,05 | 0,85 |
| R10 | G08 Sangat sulit mencari posisi gigi Netral saat mesin menyala dalam kondisi berhenti | K03 Setelan Jarak Main Bebas (Free Play) Kopling Tidak Tepat | 0,85 | 0,05 | 0,80 |
| R11 | G03 Gigi persneling terasa keras dioper dan berbunyi “jedug” kasar saat masuk gigi 1 | K04 Kabel Kopling Seret / Karatan / Putus Serabut | 0,75 | 0,10 | 0,65 |
| R12 | G05 Tuas kopling terasa sangat berat/seret saat ditarik dan lambat kembali saat dilepas | K04 Kabel Kopling Seret / Karatan / Putus Serabut | 0,98 | 0,02 | 0,96 |
| R13 | G06 Terdengar suara kasar “klotok-klotok” di bak kopling saat netral yang hilang jika kopling ditarik | K05 Rumah Kopling (Clutch Housing) Aus / Berlekuk | 0,95 | 0,02 | 0,93 |
| R14 | G07 Terasa getaran hebat (gredek) saat melepas tuas kopling di gigi 1 | K05 Rumah Kopling (Clutch Housing) Aus / Berlekuk | 0,90 | 0,05 | 0,85 |
| R15 | G03 Gigi persneling terasa keras dioper dan berbunyi “jedug” kasar saat masuk gigi 1 | K06 As Operan Gigi / Shift Fork / Bintang Shift Drum Aus | 0,75 | 0,10 | 0,65 |
| R16 | G08 Sangat sulit mencari posisi gigi Netral saat mesin menyala dalam kondisi berhenti | K06 As Operan Gigi / Shift Fork / Bintang Shift Drum Aus | 0,80 | 0,05 | 0,75 |
| R17 | G09 Gigi persneling sering lompat sendiri ke netral atau turun gigi saat akselerasi | K06 As Operan Gigi / Shift Fork / Bintang Shift Drum Aus | 0,95 | 0,02 | 0,93 |
| R18 | G10 Terdengar suara berisik kemlotok dari rantai dan tarikan menyentak saat buka-tutup gas | K07 Rantai Roda & Gir Set Aus / Kendor / Tidak Sejajar | 0,98 | 0,02 | 0,96 |
| R19 | G11 Mesin sering mati mendadak saat tuas kopling ditarik penuh menjelang berhenti | K08 Sistem Bahan Bakar (Throttle Body / Karburator & Injektor) Kotor | 0,95 | 0,02 | 0,93 |
| R20 | G12 Mesin brebet / tersendat-sendat pada putaran menengah hingga RPM tinggi | K08 Sistem Bahan Bakar (Throttle Body / Karburator & Injektor) Kotor | 0,85 | 0,05 | 0,80 |
| R21 | G12 Mesin brebet / tersendat-sendat pada putaran menengah hingga RPM tinggi | K09 Pengapian Lemah (Busi / Koil / Kiprok / Aki Drop) | 0,85 | 0,05 | 0,80 |
| R22 | G13 Knalpot mengeluarkan letupan (“nembak”) saat melakukan engine brake (turun gigi) | K09 Pengapian Lemah (Busi / Koil / Kiprok / Aki Drop) | 0,95 | 0,02 | 0,93 |
| R23 | G02 Tenaga motor terasa sangat loyo saat menanjak atau berboncengan di gigi tinggi | K10 Kompresi Bocor (Ring Piston Aus / Celah Klep Rapat / Seal Klep) | 0,75 | 0,10 | 0,65 |
| R24 | G14 Knalpot mengeluarkan asap putih pekat dan volume oli mesin cepat habis | K10 Kompresi Bocor (Ring Piston Aus / Celah Klep Rapat / Seal Klep) | 0,98 | 0,02 | 0,96 |

Data pendukung di berkas JSON (tidak dipakai inferensi, hanya referensi): “Panduan setting dan penyetelan kopling” (`panduan`).

## 4. Metode Inferensi dan Contoh Perhitungan

**Forward Chaining** dimulai dari fakta (gejala yang dipilih), menembakkan semua aturan yang premisnya terpenuhi, lalu menyimpulkan kerusakan. **Certainty Factor** dipakai untuk mengukur keyakinan:

| Langkah | Rumus |
|---|---|
| CF pakar | `CF pakar = MB − MD` |
| CF tunggal | `CF tunggal = CF pakar × CF user` |
| CF kombinasi | `CF baru = CF lama + CF tunggal × (1 − CF lama)` (untuk kerusakan yang sama, urut aturan) |
| Tingkat keyakinan | ≥ 0,75 sangat mungkin · 0,40–0,74 sedang · < 0,40 rendah |

Kode: `forward_chaining()` dan `diagnosa()` di `engine/inference_engine.py`.

### Contoh perhitungan langkah demi langkah

Kasus: motor matic karburator dengan gejala **G08** dan **G09**. Hipotesis yang terpicu: **K03 Jarum Pelampung / Pelampung Karburator Rusak**.

1. Fakta awal: {G08, G09}.
2. Forward chaining menembakkan dua aturan untuk K03:
   - **R10** (JIKA G08 “Bensin menetes / banjir dari selang pembuangan bawah karburator”): MB = 0,98, MD = 0,02 → CF pakar = 0,98 − 0,02 = **0,960**; CF user = 0,95 → CF tunggal = 0,960 × 0,95 = **0,9120**
   - **R11** (JIKA G09 “Tercium bau bensin menyengat di sekitar area mesin / karburator”): MB = 0,90, MD = 0,05 → CF pakar = 0,90 − 0,05 = **0,850**; CF user = 0,80 → CF tunggal = 0,850 × 0,80 = **0,6800**
3. Kombinasi CF (aturan pertama menjadi CF awal):
   - CF kombinasi setelah R10 = 0,9120
   - CF kombinasi setelah R11 = 0,9120 + 0,6800 × (1 − 0,9120) = **0,9718**
4. CF akhir K03 = **0,9718** (≈ 0,97), masuk kategori **Sangat mungkin (tinggi)** karena ≥ 0,75.
5. Kerusakan lain yang punya aturan aktif dihitung dengan cara yang sama, lalu semua diurutkan dari CF terbesar.

## 5. Fitur Penjelasan (Explanation Facility)

`engine/explanation.py` menyusun penjelasan dari jejak yang dicatat mesin inferensi (`AturanAktif`). Penjelasan memuat: **fakta** yang dipakai, **diagnosa utama** dengan CF dan tingkatnya, **aturan aktif (fired rules)** beserta CF pakar, CF user, CF tunggal, dan CF kombinasi tiap langkah, serta **kemungkinan lain** dengan jumlah aturan aktif dibanding total aturannya.

Keluaran nyata untuk `python -m app.main --jenis karburator --gejala G08,G09`:

```text
======================================================================
Jenis motor : Motor matic karburator

Fakta (gejala dipilih):
  - G08: Bensin menetes / banjir dari selang pembuangan bawah karburator
  - G09: Tercium bau bensin menyengat di sekitar area mesin / karburator

DIAGNOSA UTAMA : Jarum Pelampung / Pelampung Karburator Rusak (K03)
Keyakinan      : 0,97 - Sangat mungkin (tinggi)
Sistem terkait : Sistem Bahan Bakar (Karburator)
Urgensi        : Sedang
Estimasi biaya : Rp 45.000 - Rp 120.000
Ciri umum      : Bensin banjir/menetes dari selang pembuangan karburator, bau bensin menyengat, mesin susah hidup saat panas.
Solusi atau tindakan : Bersihkan dudukan jarum pelampung, ganti jarum pelampung (float valve) jika ujung karet aus, atau atur tinggi pelampung.

Aturan aktif (fired rules) untuk K03:
  R10: JIKA G08 MAKA K03 | CF pakar 0,96 x CF user 0,95 = 0,912 -> CF kombinasi 0,912
  R11: JIKA G09 MAKA K03 | CF pakar 0,85 x CF user 0,80 = 0,680 -> CF kombinasi 0,972

Catatan: hasil hanya perkiraan awal (edukatif). Pemeriksaan akhir tetap oleh mekanik.
======================================================================
```

## 6. Skenario Pengujian

Tabel berikut adalah 10 dari 33 kasus di `tests/test_cases.json` (4 jenis motor, kasus tanpa gejala, dan input tidak valid). Kolom “Hasil aplikasi” adalah keluaran nyata dari `python tests/run_tests.py`. Semua 33 kasus berstatus **Sesuai**.

| ID | Jenis motor | Gejala (input) | Hasil diharapkan | Hasil aplikasi | Status |
|---|---|---|---|---|---|
| T01 | Motor matic karburator | G08, G09 | K03 Jarum Pelampung / Pelampung Karburator Rusak | K03 Jarum Pelampung / Pelampung Karburator Rusak (CF 0,97) | Sesuai |
| T04 | Motor matic karburator | G11, G12 | K08 Kampas Ganda (Clutch Shoe) Aus / Kotor | K08 Kampas Ganda (Clutch Shoe) Aus / Kotor (CF 0,93) | Sesuai |
| T08 | Motor matic karburator | (kosong) | Tidak ada diagnosa | Tidak ada diagnosa | Sesuai |
| T09 | Motor matic injeksi (EFI) | G08 | K01 Fuel Pump Lemah / Filter Bensin (Rotak) Tersumbat | K01 Fuel Pump Lemah / Filter Bensin (Rotak) Tersumbat (CF 0,91) | Sesuai |
| T12 | Motor matic injeksi (EFI) | G13, G14 | K09 V-Belt Aus / Roller Peyang / Kampas Ganda Gredek | K09 V-Belt Aus / Roller Peyang / Kampas Ganda Gredek (CF 0,95) | Sesuai |
| T17 | Motor bebek (tanpa kopling) | G01, G02 | K01 Kampas Kopling Ganda (Sentrifugal) Aus / Mangkok Tergores | K01 Kampas Kopling Ganda (Sentrifugal) Aus / Mangkok Tergores (CF 0,97) | Sesuai |
| T20 | Motor bebek (tanpa kopling) | G07 | K06 Karet Tromol (Damper Gir Belakang) Aus / Hancur | K06 Karet Tromol (Damper Gir Belakang) Aus / Hancur (CF 0,79) | Sesuai |
| T25 | Motor kopling manual (sport dan bebek kopling) | G01, G02 | K01 Kampas Kopling Manual Aus / Gosong | K01 Kampas Kopling Manual Aus / Gosong (CF 0,97) | Sesuai |
| T28 | Motor kopling manual (sport dan bebek kopling) | G06 | K05 Rumah Kopling (Clutch Housing) Aus / Berlekuk | K05 Rumah Kopling (Clutch Housing) Aus / Berlekuk (CF 0,84) | Sesuai |
| T33 | Motor matic karburator | G99 | Input ditolak | Input ditolak (kode gejala tidak dikenal) | Sesuai |

## 7. Penanganan Input dan Error

| Situasi | Perilaku |
|---|---|
| Pilihan jenis motor di luar menu | Pesan kesalahan, pilihan diminta ulang |
| Nomor gejala di luar daftar atau kode tidak dikenal | `ValueError` ditangkap, pesan jelas, input diminta ulang |
| Tidak ada gejala dipilih | Diagnosa dibatalkan / “Tidak ada aturan yang cocok” tanpa crash |
| Gejala ganda | Digabung otomatis (duplikat dibuang) |
| Berkas KB rusak atau tidak konsisten | `KnowledgeBaseError` dengan pesan rinci, kode keluar 2 |
| Ctrl+C / EOF | Keluar dengan pesan “Dibatalkan.” |
#   S I S T E M - P A K A R - K E N D A R A A N - R O D A - 2  
 #   S I S T E M - P A K A R - K E N D A R A A N - R O D A - 2  
 #   S I S T E M - P A K A R - K E N D A R A A N - R O D A - 2  
 #   S I S T E M - P A K A R - K E N D A R A A N - R O D A - 2  
 #   S I S T E M - P A K A R - K E N D A R A A N - R O D A - 2  
 