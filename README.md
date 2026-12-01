# Pipeline Data Gempa BMKG

Pipeline data yang narik data gempa dari BMKG tiap jam, nyimpen historinya di PostgreSQL, ngecek kualitasnya, dan nyiapin tabel final yang siap dianalisis.

## Masalah

BMKG cuma nampilin **15 gempa terakhir** (M 5.0+). Begitu ada gempa baru, gempa paling lama hilang dari daftar. Jadi nggak ada histori, dan pertanyaan kayak "provinsi mana yang paling sering gempa?" nggak bisa dijawab langsung dari sumbernya.

Proyek ini bikin **histori gempa sendiri**: data diambil rutin, disimpan terus, dibersihin, lalu bisa ditanya pakai SQL.

## Pertanyaan yang dijawab

| # | Pertanyaan | Query |
|---|---|---|
| 1 | Provinsi mana yang paling sering gempa? | `sql/analysis/q1_most_frequent_province.sql` |
| 2 | Berapa jumlah gempa per minggu / per bulan? | `sql/analysis/q2_count_per_week.sql`, `q2_count_per_month.sql` |
| 3 | Rata-rata magnitudo per provinsi? | `sql/analysis/q3_avg_magnitude_per_province.sql` |
| 4 | Gempa terbesar bulan ini di mana? | `sql/analysis/q4_biggest_this_month.sql` |
| 5 | Berapa gempa yang berpotensi tsunami? | `sql/analysis/q5_tsunami_potential.sql` |

## Alur pipeline

```
BMKG (JSON)
   │  etl_to_staging    Python: extract → transform → load
   ▼
staging.gempa           semua hasil tarikan, boleh dobel
   │  check_staging     data staging masih segar? (ditarik < 2 jam lalu)
   ▼
   │  staging_to_mart   SQL: pindahin gempa baru, buang yang dobel
   ▼
mart.gempa              satu baris per gempa unik, siap dianalisis
   │  check_mart        ada NULL? ada dobel? magnitudo masuk akal?
   ▼
query analisis (manual)
```

Keempat langkah di atas dijalanin oleh satu DAG Airflow (`dags/gempa_bmkg_pipeline.py`) **tiap jam**. Kalau satu langkah gagal, langkah berikutnya nggak jalan.

## Keputusan desain

- **Business key `(datetime, coordinates)`.** Satu gempa dianggap unik kalau waktu dan titik koordinatnya sama. Dipasang sebagai `UNIQUE` di `mart.gempa`.
- **Staging boleh dobel, mart nggak.** BMKG ngirim 15 gempa yang sama berulang-ulang, jadi staging nyimpen semua tarikan apa adanya (jejak buat debug). Dobelnya dibuang pas masuk mart pakai `INSERT ... ON CONFLICT DO NOTHING`.
- **Idempotent.** Pipeline dijalanin berkali-kali pun mart nggak dobel. Udah dites: jalanin ulang hasilnya `INSERT 0 0`.
- **Provinsi diambil dari kolom `wilayah`.** Contoh: `"56 km TimurLaut PULAUPUAH-SULTENG"` → `SULTENG`. Kalau `wilayah` nggak punya tanda `-`, provinsi diisi `NULL`, tapi barisnya tetap disimpan (nggak dibuang). Singkatan dari BMKG dipertahankan apa adanya.
- **Data quality: 0 = sehat.** Tiap cek ngitung jumlah baris yang bermasalah. Kalau hasilnya lebih dari 0, task di Airflow dibikin gagal (merah), jadi masalahnya langsung kelihatan.
- **Cek staging sebelum isi mart.** Biar data yang bermasalah nggak sempat masuk ke tabel final.

## Struktur folder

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
├── dags/                 DAG Airflow
├── PRD.md                rencana proyek
├── requirements.txt
└── .env.example          contoh setting koneksi database
```

**Aturan penamaan file SQL:** file bernomor (`001_`, `002_`) dijalanin **sekali**, urut. File tanpa nomor dijalanin **berulang** tiap pipeline jalan.

## Cara menjalankan

Dikerjain di Windows + WSL Ubuntu. PostgreSQL jalan di Windows, Airflow jalan di Ubuntu.

1. **Database.** Bikin database di PostgreSQL, lalu jalanin file bernomor secara urut:
   - `sql/staging/001_create_table.sql`
   - `sql/mart/001_create_table.sql`
   - `sql/mart/002_add_column_provinsi.sql`
2. **Setting koneksi.** Copy `.env.example` jadi `.env`, isi user, password, host, port, dan nama database.
3. **Airflow (di WSL Ubuntu).**
   ```bash
   python3 -m venv ~/venv-airflow
   source ~/venv-airflow/bin/activate
   pip install "apache-airflow==3.4.0" --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.4.0/constraints-3.12.txt"
   pip install -r requirements.txt --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.4.0/constraints-3.12.txt"
   export AIRFLOW_HOME=~/airflow
   export AIRFLOW__CORE__LOAD_EXAMPLES=False
   export AIRFLOW__CORE__DAGS_FOLDER=<lokasi folder proyek>/dags
   airflow standalone
   ```
   Supaya Ubuntu bisa nyambung ke PostgreSQL di Windows lewat `localhost`, isi `%USERPROFILE%\.wslconfig` dengan `networkingMode=mirrored` di bagian `[wsl2]`.
4. Buka `http://localhost:8080`, nyalain DAG `gempa_bmkg_pipeline`.

## Teknologi

Python (requests, pandas, SQLAlchemy, psycopg) · PostgreSQL · Apache Airflow 3 · WSL Ubuntu

## Sumber data

Data gempa dari **BMKG** (Badan Meteorologi, Klimatologi, dan Geofisika): https://data.bmkg.go.id/
