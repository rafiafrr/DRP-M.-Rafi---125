# Dashboard Analisis Katalog Serial Thriller

Proyek ini dibuat untuk memenuhi Tugas Proyek UAS dengan membangun dashboard interaktif berbasis **Python** dan **Streamlit** menggunakan dataset serial *thriller* yang telah melalui tahap pembersihan data (*data cleaning*).

## Fitur Utama Dashboard
* **KPI (Key Performance Indicator):** Ringkasan metrik utama (Total Serial, Sertifikasi Usia Terbanyak, Variasi Kombinasi Genre, dan Rata-rata Durasi per Episode) yang berubah dinamis mengikuti filter.
* **Filter Interaktif (Sidebar):** Pencarian judul serial, filter `tv_certificate` (sertifikasi usia), dan filter `sub-genre`.
* **Visualisasi Berbasis Pertanyaan (Pivot Table):**
  1. **Distribusi Sertifikasi Usia (`tv_certificate`):** Menjawab klasifikasi usia mana yang paling mendominasi pasar serial *thriller*.
  2. **Kombinasi Sub-Genre Populer (`genre`):** Menjawab sub-genre apa yang paling sering dipadukan dengan *thriller*.
  3. **Aktor/Aktris Paling Produktif (`actor_actress`):** Menjawab siapa pemeran yang paling sering membintangi serial *thriller*.
* **Preview Dataset Bersih:** Menampilkan tabel data hasil filter yang bisa diperiksa langsung di dashboard.

## Struktur Folder
* `app.py` — File utama aplikasi dashboard Streamlit.
* `requirements.txt` — Daftar library Python yang dibutuhkan.
* `AllThrillerSeriesList_Bersih_*.csv` — Dataset hasil *cleaning*.
* `catatan/` — Folder berisi laporan studi kasus dalam format Word (`.docx`) serta dokumentasi tambahan/revisi jika ada.
* File tugas sebelumnya (*preprocessing* & `analisis.py`) tetap disimpan tanpa perubahan agar riwayat *commit* tetap terjaga.

## Cara Menjalankan Dashboard
1. Pastikan Python sudah terinstal di perangkat.
2. Instal semua library yang diperlukan:
   ```bash
   pip install -r requirements.txt