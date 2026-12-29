# Website Prediksi Kelulusan Mahasiswa

Aplikasi web untuk memprediksi status kelulusan mahasiswa (**Lulus** / **Tidak Lulus**) beserta perkiraan persentase peluang menggunakan model **Gaussian Naive Bayes** dari folder `klasifikasi-kelulusan-mahasiswa`.

> **Catatan Penting:** Hasil prediksi hanya berupa **perkiraan statistik**, bukan keputusan resmi akademik maupun institusi. Riwayat prediksi disimpan tanpa nama dan tanpa NIM.

## Arsitektur

- **Frontend:** HTML, CSS, dan JavaScript biasa (`public/`) — tampilan responsif desktop & mobile.
- **Backend:** Python Flask (`api/index.py`) — memuat `model_klasifikasi_kelulusan.pkl` langsung tanpa melatih ulang, dengan folder `algoritma/` tetap utuh.
- **Database:** Supabase (`riwayat_prediksi`) dengan **Row Level Security (RLS)** aktif tanpa akses publik. Hanya diakses dari backend Flask.
- **Hosting:** GitHub → Deploy otomatis ke Vercel.

## Struktur Folder

```text
.
├── api/
│   └── index.py                       # Backend Flask (entrypoint Vercel & lokal)
├── public/
│   ├── index.html                     # Halaman utama
│   ├── style.css                      # Desain responsif
│   └── app.js                         # Validasi form, panggil API, riwayat
├── klasifikasi-kelulusan-mahasiswa/   # Tidak diubah (ikut di-deploy)
│   ├── algoritma/
│   ├── dataset_kelulusan_mahasiswa.csv
│   ├── hasil_perbandingan_klasifikasi.csv
│   ├── klasifikasi_kelulusan_mahasiswa.ipynb
│   ├── model_klasifikasi_kelulusan.pkl
│   └── README.md
├── supabase/
│   └── schema.sql                     # SQL tabel riwayat_prediksi + RLS
├── requirements.txt
├── vercel.json
├── .env.example
└── .gitignore
```

## 8 Input Prediksi (Urutan Wajib)

1. `jam_belajar_per_hari` (`0`–`24`)
2. `kehadiran_persen` (`0`–`100`)
3. `nilai_tugas` (`0`–`100`)
4. `nilai_kuis` (`0`–`100`)
5. `nilai_uts` (`0`–`100`)
6. `nilai_uas` (`0`–`100`)
7. `aktivitas_organisasi` (bilangan bulat `0`–`5`)
8. `waktu_tidur_jam` (`0`–`24`)

Contoh uji: `[3, 80, 70, 65, 68, 72, 2, 6.5]` → hasil **`Lulus`**, peluang sekitar **`93,29%`**.

---

## Langkah 1: Setup Database Supabase

1. Buka [supabase.com](https://supabase.com), login, lalu buat **New Project**.
2. Setelah project siap, buka menu **SQL Editor** → **New query**.
3. Salin seluruh isi file `supabase/schema.sql`, tempel ke editor, lalu klik **Run**.
4. Pastikan tabel `riwayat_prediksi` sudah muncul di menu **Table Editor** dengan status **RLS Enabled**.
5. Buka **Project Settings** → **API Keys** (atau **Data API**), lalu salin dua nilai berikut:
   - `SUPABASE_URL` (contoh: `https://xxxxxxxxxxxx.supabase.co`)
   - **`SUPABASE_SECRET_KEY`** — gunakan **Secret key** (format baru `sb_secret_...`, atau pada dashboard lama bernama `service_role` key).

> **Penting:** Jangan gunakan `anon` / `publishable` key (`sb_publishable_...`) untuk backend ini, karena tabel memakai RLS tanpa akses publik sehingga `anon` key akan ditolak oleh Supabase. Dan **jangan pernah** menaruh Secret Key di frontend maupun di GitHub.

---

## Langkah 2: Menjalankan Secara Lokal

1. Pastikan Python 3 sudah terpasang. Jika perintah `python` tidak dikenali di Windows, Anda bisa memakai path lengkap Python Anda (contoh: `"C:\Users\Vivobook\AppData\Local\Programs\Python\Python313\python.exe"`).
2. Buat virtual environment (opsional tapi disarankan) dan pasang dependensi:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Salin `.env.example` menjadi `.env`, lalu isi `SUPABASE_URL` dan `SUPABASE_SECRET_KEY`:
   ```powershell
   Copy-Item .env.example .env
   ```
   *(Jika `.env` belum diisi pun, aplikasi tetap bisa melakukan prediksi — hanya riwayat yang belum bisa disimpan.)*
4. Jalankan server Flask:
   ```powershell
   python api/index.py
   ```
5. Buka browser ke `http://127.0.0.1:5000`.

---

## Langkah 3: Push Proyek ke GitHub

1. Pastikan file `.env` **tidak** ikut ter-commit (sudah dicegah oleh `.gitignore`).
2. Buat repository baru di GitHub (tanpa README/gitignore tambahan).
3. Di terminal folder proyek ini, jalankan:
   ```powershell
   git init
   git add .
   git status
   ```
   Periksa hasil `git status`: pastikan **tidak ada file `.env`**.
4. Commit dan push ke GitHub:
   ```powershell
   git commit -m "Deploy website prediksi kelulusan mahasiswa"
   git branch -M main
   git remote add origin https://github.com/USERNAME/NAMA-REPO.git
   git push -u origin main
   ```

---

## Langkah 4: Deploy Otomatis ke Vercel

1. Buka [vercel.com](https://vercel.com) dan login dengan akun GitHub Anda.
2. Klik **Add New...** → **Project**, lalu pilih repository GitHub yang baru dibuat dan klik **Import**.
3. Di bagian **Environment Variables**, tambahkan dua variabel berikut:
   - `SUPABASE_URL` = URL project Supabase Anda
   - `SUPABASE_SECRET_KEY` = Secret key Supabase Anda (`sb_secret_...`)
4. Klik **Deploy**. Vercel akan membaca `vercel.json` dan `requirements.txt`, menyertakan folder `klasifikasi-kelulusan-mahasiswa/` (beserta `algoritma/` dan `.pkl`), lalu menerbitkan URL website Anda.
5. Setelah selesai, buka URL Vercel tersebut dan uji tombol **Isi Contoh** → **Prediksi**:
   - Harus menghasilkan **Lulus** dengan peluang sekitar **93,29%**.
   - Baris baru akan muncul di bagian **Riwayat 10 Prediksi Terakhir** dan di **Supabase Table Editor**.
6. Setiap kali Anda `git push` ke branch `main`, Vercel akan otomatis melakukan deploy ulang.

---

## Troubleshooting Singkat

- **Prediksi tetap keluar, tetapi muncul peringatan riwayat gagal disimpan:**
  - Pastikan `SUPABASE_URL` dan `SUPABASE_SECRET_KEY` sudah benar di `.env` (lokal) atau di **Vercel → Project Settings → Environment Variables** (lalu lakukan **Redeploy**).
  - Pastikan SQL `supabase/schema.sql` sudah dijalankan di Supabase.
  - Pastikan yang dimasukkan adalah **Secret key** (`sb_secret_...`), bukan `anon`/`publishable` key.
- **Error `No module named 'algoritma'`:**
  - Pastikan folder `klasifikasi-kelulusan-mahasiswa/algoritma/` ikut ter-push ke GitHub dan namanya tidak diubah.
