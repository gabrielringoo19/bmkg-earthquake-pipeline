# PRD · Pipeline Data Gempa BMKG

**Fase:** 1 (Junior) dari 3 · **Status:** draft planning · **Dibuat:** 25 Nov 2026
**Acuan skill:** checklist Junior Data Engineer (`JDE_High_Priority_Materials.docx`, materi pribadi, nggak ikut di repo)

---

## 1. Masalahnya apa?

BMKG cuma ngasih **15 gempa terakhir**. Begitu ada gempa baru, gempa lama hilang dari daftar. **Nggak ada histori.**

Proyek ini bikin **histori gempa sendiri**: ambil data rutin, simpan terus, rapiin, biar bisa ditanya.

## 2. Pertanyaan yang mau dijawab

Pipeline ini ada buat ngejawab pertanyaan kayak gini:

1. Provinsi mana yang paling sering gempa?
2. Berapa jumlah gempa per minggu / per bulan?
3. Rata-rata magnitudo per provinsi?
4. Gempa terbesar bulan ini di mana?
5. Berapa gempa yang berpotensi tsunami?

## 3. Sumber data

| | |
|---|---|
| Penyedia | BMKG, data terbuka (gratis, tanpa API key) |
| Endpoint utama | `https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json` (15 gempa M 5.0+) |
| Endpoint tambahan (opsional) | `gempadirasakan.json` (15 gempa dirasakan) |
| Batas akses | 60 request / menit / IP |
| Update | Setiap ada gempa |
| Kewajiban | Cantumkan **BMKG** sebagai sumber data |

### Bentuk raw data (dicek 25 Nov 2026)

```
Infogempa
└── gempa  (list, isi 15)
    ├── Tanggal      "25 Nov 2026"
    ├── Jam          "19:08:11 WIB"
    ├── DateTime     "2026-11-25T12:08:11+00:00"
    ├── Coordinates  "-0.43,123.08"
    ├── Lintang      "0.43 LS"
    ├── Bujur        "123.08 BT"
    ├── Magnitude    "5.5"
    ├── Kedalaman    "56 km"
    ├── Wilayah      "56 km TimurLaut PULAUPUAH-SULTENG"
    └── Potensi      "Tidak berpotensi tsunami"
```

Catatan: **semua nilainya teks (string)**, termasuk angka. Ini kerjaan transform.

## 4. Perputaran data (alur)

```
BMKG (JSON)
   │  1. EXTRACT  · Python ambil JSON tiap jam
   ▼
raw                  · simpan apa adanya + waktu ambil (buat jejak & debug)
   │  2. TRANSFORM ringan · Python: ubah tipe data, pecah kolom
   ▼
staging              · data udah rapi, tapi masih bisa dobel
   │  3. TRANSFORM berat · SQL di PostgreSQL: buang dobel, upsert
   ▼
mart (fact + dim)    · tabel final, siap ditanya
   │  4. DATA QUALITY  · cek dobel, cek kosong, cek nilai masuk akal
   ▼
Jawaban pertanyaan bagian 2 (query SQL; dashboard = bonus)

Semua langkah dijadwalin oleh 1 DAG Airflow, jalan tiap jam.
```

## 5. Rancangan tabel (draft, dimatangin bareng)

| Layer | Tabel | Isi |
|---|---|---|
| raw | `raw.gempa_json` | JSON mentah + `diambil_pada` |
| staging | `staging.gempa` | Satu baris per gempa per pengambilan, tipe data udah bener |
| mart | `mart.fact_gempa` | Satu baris **per gempa unik** (grain), angka: magnitudo, kedalaman |
| mart | `mart.dim_wilayah` | Provinsi / kota dari kolom `Wilayah` |
| mart | `mart.dim_tanggal` | Tanggal, minggu, bulan, tahun |

### Aturan transform (dari bentuk raw data)

- `Magnitude` "5.5" → angka desimal
- `Kedalaman` "56 km" → angka (buang " km")
- `DateTime` → TIMESTAMPTZ (pakai ini, bukan `Tanggal` + `Jam`)
- `Coordinates` "-0.43,123.08" → `lintang` dan `bujur` (angka)
- `Wilayah` "56 km TimurLaut PULAUPUAH-SULTENG" → jarak, arah, lokasi, provinsi
- `Potensi` → boolean `berpotensi_tsunami`

### ❓ Keputusan terbuka (dijawab murid)

- **Business key:** kolom apa yang bikin satu gempa itu unik? Ini nentuin deduplication dan upsert.

## 6. Kebutuhan non-fungsional

- **Idempotent:** dijalanin ulang berkali-kali, hasilnya nggak dobel.
- **Incremental:** cuma nambah gempa baru, bukan nimpa semua.
- **Retry:** kalau BMKG nggak bisa diakses, coba lagi (pakai timeout).
- **Logging:** tiap langkah nyatet berhasil/gagal dan jumlah baris.
- **Rahasia:** password database di `.env`, bukan di kode, dan `.env` nggak masuk Git.

## 7. Teknologi Fase 1

Python (requests, pandas, psycopg) · PostgreSQL · Airflow · Git · Linux CLI
**Belum:** dbt, Docker, cloud (masuk Fase 2).

## 8. Struktur folder

```
career/
├── etl/                  Python: BMKG → staging
│   ├── extract.py
│   ├── transform.py
│   └── load.py
├── sql/
│   ├── staging/          struktur tabel staging
│   ├── mart/             struktur tabel mart + isi mart dari staging
│   ├── data_quality/     cek kesehatan data staging & mart
│   └── analysis/         satu file per pertanyaan bisnis (q1–q5)
├── dags/                 DAG Airflow (belum dibuat)
├── PRD.md
├── README.md             (belum dibuat)
├── requirements.txt
└── .env.example
```

### Aturan penamaan file SQL

- **Ada nomor di depan** (`001_`, `002_`) = jalan **sekali**, urut dari kecil ke besar. Isinya bikin atau ubah struktur tabel.
- **Tanpa nomor** = jalan **berulang** tiap pipeline jalan (contoh: `insert_from_staging.sql`).
- Perubahan struktur ditaruh di folder layer-nya sendiri (contoh: `mart/002_add_column_provinsi.sql`).
- Nama file ngejelasin isinya, jadi komentar di dalam file seminimal mungkin.
- Bahasa Inggris, `snake_case`.

## 9. Urutan kerja

1. Bedah raw data + jawab keputusan terbuka
2. Finalisasi desain tabel
3. Siapin proyek: folder, Git, venv, PostgreSQL
4. Extract
5. Transform ringan (Python)
6. Load ke raw + staging
7. Transform SQL ke mart (dedup + upsert)
8. Data quality checks
9. DAG Airflow
10. Query jawaban pertanyaan + README

## 10. Selesai kalau...

- [ ] DAG jalan otomatis tiap jam minimal 7 hari tanpa dobel
- [ ] Semua pertanyaan di bagian 2 bisa dijawab pakai query
- [ ] Data quality check jalan dan nyatet hasilnya
- [ ] README jelasin alur, cara jalanin, dan sumber data (BMKG)
- [ ] Semua kode di Git, `.env` nggak ikut ke-commit

## Fase berikutnya (gambaran)

- **Fase 2:** SQL transform pindah ke **dbt**, semua dibungkus **Docker Compose**, tambah **pytest**, coba cloud warehouse.
- **Fase 3:** coba **streaming** (Kafka) atau **lakehouse** (Parquet/Iceberg).
