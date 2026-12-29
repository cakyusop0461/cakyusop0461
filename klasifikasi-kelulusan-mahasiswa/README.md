# Klasifikasi Kelulusan Mahasiswa

Folder ini khusus bagian klasifikasi. Datasetnya dataset kelulusan mahasiswa, labelnya `status_kelulusan`, isinya Lulus atau Tidak Lulus. Label ini memang sudah ada di dataset, bukan dibuat sendiri.

## Isi folder

- `dataset_kelulusan_mahasiswa.csv` — dataset aslinya, 300 baris, 8 fitur dan label `status_kelulusan`. File ini hanya dibaca, isinya tidak diubah.
- `algoritma/knn.py` — algoritma KNN.
- `algoritma/naive_bayes.py` — algoritma Gaussian Naive Bayes.
- `algoritma/perceptron.py` — algoritma Perceptron.
- `klasifikasi_kelulusan_mahasiswa.ipynb` — notebook perhitungannya, terstruktur per bagian seperti di Google Colab dan bisa dibuka di VS Code.
- `hasil_perbandingan_klasifikasi.csv` — tabel hasil perbandingan 3 algoritma, keluar setelah notebook dijalankan.
- `model_klasifikasi_kelulusan.pkl` — model paling optimal hasil training, keluar setelah notebook dijalankan.

Tidak perlu install library tambahan, cukup Python 3 saja.

## Langkah menjalankan

1. Buka folder `klasifikasi-kelulusan-mahasiswa` ini di VS Code.
2. Buka file `klasifikasi_kelulusan_mahasiswa.ipynb`, pilih kernel Python 3 kalau ditanya.
3. Jalankan semua cell dari atas ke bawah, bisa pakai tombol Run All.
4. Cell terakhir memuat model dari pickle dan langsung prediksi, tanpa fit lagi.

Di Google Colab, upload dulu dataset, notebook ini, dan folder `algoritma`, karena notebook-nya mengimpor algoritma dari folder itu.

## Alur perhitungannya

Dataset dibaca, lalu dipisah jadi fitur X (8 kolom data mahasiswa) dan label y (`status_kelulusan`). Tiga algoritma dibandingkan memakai stratified 5-fold cross validation, setelah parameter terbaik tiap algoritma dicari dulu. Penentu paling optimalnya F1 macro, karena labelnya timpang, Lulus 263 data dan Tidak Lulus hanya 37 data.

Hasilnya Naive Bayes yang paling optimal, F1 macro 0,8191, akurasi 89,97%, dan recall Tidak Lulus 86,43%. Model itu yang dilatih ulang memakai semua 300 data lalu disimpan ke `model_klasifikasi_kelulusan.pkl`.

Kalau pickle ini nanti dipakai di tempat lain, folder `algoritma` harus ikut dibawa, karena kelas modelnya ada di sana.
