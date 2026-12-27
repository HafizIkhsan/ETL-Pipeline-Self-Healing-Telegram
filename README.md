# Self-Healing ETL Pipeline with Telegram Alerting

Proyek otomatisasi **ETL (Extract, Transform, Load)** yang dilengkapi mekanisme **self-healing (retry dengan exponential backoff)**, validasi skema data menggunakan **Pydantic**, karantina data rusak (*dead-letter queue*), **idempotent UPSERT** ke PostgreSQL, serta **notifikasi real-time via Telegram Bot**.

Dirancang untuk mendemonstrasikan prinsip *fault tolerance*, *observability*, dan otomatisasi operasional (BAU) pada sistem data dan infrastruktur.

---

## Arsitektur & Alur Kerja

1. **Extract (`scripts/etl/extract.py`)**
   - Mengambil data kurs mata uang berbasis USD secara berkala dari [Frankfurter API](https://api.frankfurter.dev/v2/rates?base=usd).
   - Dilengkapi `timeout` dan pencatatan log untuk mencegah proses menggantung saat API lambat.
   - Menyimpan salinan data mentah ke `data/raw/data.csv`.

2. **Transform & Validate (`scripts/etl/transform.py`)**
   - Memvalidasi setiap baris data menggunakan model **Pydantic** (`CurrencyRate`), termasuk aturan `rate > 0`.
   - **Data Quarantine (Self-Healing):** Baris yang valid disimpan ke `data/processed/clean_rates.csv`, sedangkan baris yang gagal validasi dipisahkan ke `data/processed/quarantine_rates.csv` tanpa menghentikan seluruh pipeline.

3. **Load (`scripts/etl/load.py`)**
   - Membuat tabel `currency_rates` secara otomatis jika belum tersedia dengan constraint `UNIQUE (base, date, quote)`.
   - Menggunakan query **UPSERT (`INSERT ... ON CONFLICT DO UPDATE`)** sehingga data tidak pernah terduplikasi meskipun pipeline dijalankan ulang.
   - Mengimplementasikan `conn.rollback()` saat terjadi kegagalan transaksi agar koneksi tetap aman.

4. **Self-Healing & Orchestration (`scripts/main.py`)**
   - Menjalankan seluruh alur ETL dalam mekanisme **retry** (`MAX_RETRIES = 3`) dengan **exponential backoff** (`2s → 4s`).
   - Mengirim notifikasi berjenjang ke Telegram:
     - **Warning / Retrying:** Saat percobaan gagal dan sedang dijadwalkan ulang.
     - **Self-Healed / Recovered:** Saat pipeline berhasil pulih pada percobaan berikutnya.
     - **Quarantine Info:** Saat terdapat baris data tidak valid yang dipisahkan.
     - **Critical Failed:** Saat seluruh percobaan gagal.
   - **Resilient Alerting:** Kegagalan pengiriman pesan ke Telegram (misalnya akibat gangguan jaringan) ditangkap secara terpisah sehingga tidak ikut menghentikan proses retry pipeline utama.

5. **Scheduling (Linux Cron)**
   - Dijadwalkan berjalan otomatis menggunakan `cron` dengan memanggil binary Python langsung dari dalam virtual environment (`.venv`).

---

## Struktur Proyek

```text
etl-pipeline-selfhealing-telegram/
├── data/
│   ├── raw/                     # Data mentah hasil extract (CSV)
│   └── processed/               # Data bersih & data karantina (CSV)
├── docker/
│   └── docker-compose.yaml      # Konfigurasi container PostgreSQL
├── logs/                        # File log eksekusi pipeline & cron.log
├── scripts/
│   ├── etl/
│   │   ├── extract.py           # Tarik data dari Frankfurter API
│   │   ├── transform.py         # Validasi Pydantic & karantina data
│   │   └── load.py              # UPSERT ke PostgreSQL
│   ├── utils/
│   │   ├── connection.py        # Koneksi database via psycopg2
│   │   └── telegram_alerts.py   # Modul pengirim alert Telegram
│   └── main.py                  # Orkestrator utama + retry/self-healing
├── .env.example                 # Template environment variables
├── .gitignore                   # Mengecualikan .env, logs, data, dan .venv
├── requirements.txt             # Daftar dependency Python
└── README.md
```

## Prasyarat
- Python 3.12+
- Docker & Docker Compose
- Linux / WSL (dengan service cron)
- Bot Telegram (token dari @BotFather dan CHAT_ID dari @userinfobot)

## Cara Menjalankan
### 1. Clone & Siapkan Virtual Environment
``` Bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
### 2. Konfigurasi Environment Variables
Salin .env.example menjadi .env, lalu isi kredensial PostgreSQL dan Telegram Anda:
``` Bash
Cuplikan kode
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=transactions
POSTGRES_USER=your_user
POSTGRES_PASSWORD=your_password

TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```
### 3. Jalankan Container PostgreSQL
``` Bash
docker compose -f docker/docker-compose.yaml up -d
```
### 4. Jalankan Pipeline Secara Manual
``` Bash
python3 scripts/main.py
```
### 5. Jadwalkan Otomatis dengan Cron
Pastikan service cron aktif (sudo service cron status), lalu buka crontab -e dan tambahkan baris berikut (contoh berjalan setiap 1 jam):

Cuplikan kode
``` Bash 
0 * * * * cd /path/ke/etl-pipeline-selfhealing-telegram/scripts && ../.venv/bin/python main.py >> ../logs/cron.log 2>&1
```
# Bukti Simulasi Self-Healing & Alerting
![Telegram Alert Screenshot](docs/telegram-alert-demo.png)

## Catatan Keamanan
- Tidak ada kredensial database maupun TELEGRAM_BOT_TOKEN yang di-hardcode di dalam repository.
- Seluruh file sensitif (.env), log eksekusi (logs/*.log), dan data lokal dikecualikan melalui .gitignore.

## Disclaimer
wProyek ini dibuat semata-mata untuk tujuan pembelajaran, eksperimen pribadi, dan portofolio (proof of concept). Data yang digunakan bersumber dari API publik gratis untuk simulasi lokal dan tidak terhubung dengan sistem produksi mana pun.