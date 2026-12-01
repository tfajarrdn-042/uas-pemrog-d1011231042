[README.md](https://github.com/user-attachments/files/35689224/README.md)
# Analisis Tiang Kelompok B2

**Nama:** Tengku Fajar Ramadhan  
**NIM:** D1011231042  
**Tema:** B – Rekayasa Geoteknik  
**Kasus:** B2 – Fondasi Tiang Kelompok

Program ini membandingkan kapasitas kelompok tiang 2 x 2 dan 2 x 3 dari data sondir yang disimpan secara lokal.

## Isi folder
- `analisis_tiang.py` : program utama Python.
- `data/baseline_tema_2_sub_B2.csv` : data sondir acuan.
- `notebooks/UAS_PEMROG_D1011231042_Tengku_Fajar_Ramadhan.ipynb` : notebook untuk menjalankan program.
- `output/` : tempat hasil tabel dan grafik.

## Cara menjalankan
1. Pastikan Python sudah terpasang.
2. Pasang Matplotlib: `pip install matplotlib`
3. Buka terminal di folder proyek.
4. Jalankan: `python analisis_tiang.py`

Program membaca CSV dari folder `data`, jadi tidak membutuhkan tautan baseline atau internet saat dihitung.

## Parameter NIM
NIM D1011231042 menghasilkan:
- N1 = 2
- N2 = 4
- N12 = 42
- Diameter tiang D = 34 cm
- Spasi s = 93 cm

## Catatan perhitungan
Rumus Converse–Labarre dan pembatasan kapasitas kelompok mengikuti arahan kasus B2. Untuk membuat estimasi yang bisa dijalankan dari kolom data CSV yang tersedia, program memakai pendekatan sederhana: Qp dari qt di ujung tiang, Qs dari alpha_s x qc rata-rata x luas selimut interval, cu = qc rata-rata/Nk, dan kapasitas blok dari geser sisi serta tahanan ujung blok.

Nilai `ALPHA_S = 0.01`, `NK = 15`, `NC = 9`, dan faktor izin 3 adalah asumsi pendekatan yang ditulis terbuka di kode, bukan nilai yang dinyatakan langsung pada file soal. Periksa kembali asumsi dan metode yang diminta dosen sebelum menjadikan hasil sebagai desain lapangan. Hasil ini merupakan latihan pemrograman, bukan rekomendasi konstruksi.

## File hasil
Setelah program dijalankan, hasilnya muncul di folder `output/`:
- `hasil_perhitungan.csv`
- `grafik_kapasitas_tiang.png`
