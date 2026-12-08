# Sistem Pengolahan Sinyal

**Muhammad Afin Nur Hilal · 2042251110**  
Departemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember

Tugas individu ini mencakup kombinasi sinyal, konvolusi, analisis spektrum, dan pengujian filter pada data electronic nose. Proyek P1 mengukur ketepatan waktu transisi kelas mutu daging sapi pada 12 potongan.

## Laporan dan demonstrasi

[Buka dashboard delapan dataset](https://afinhilal-design.github.io/Tugas-SPS-2042251110-Muhammad-Afin-Nur-Hilal/) setelah GitHub Pages aktif. Versi lokal tersedia di `docs/index.html`.

| Bagian | Dokumen | Isi |
|---|---|---|
| Modul 1 | [Praktikum 1–3](laporan/Modul_1_Praktikum.pdf) | Prediksi, perhitungan manual, Python dan Rust |
| Modul 2 | [Latihan Bab 1–6](laporan/Modul_2_Latihan.pdf) | Analisis data, filter, spektrum, klasifikasi dan perangkat lunak |
| Proyek P1 | [Laporan teknis](laporan/Modul_2_Proyek_P1.pdf) · [Video demo Qt](hasil/Demo_P1.mp4) | Validasi leave-one-cut-out dan perbandingan waktu transisi |
| Delapan dataset | [Laporan PDF](laporan/Laporan_8_Dataset.pdf) · [Sumber LaTeX](laporan/LaTeX/main.tex) | Inventaris, rerata bergerak tujuh titik dan spektrum |
| Hasil numerik | [Galat tiap transisi](SPS_Lanjutan/hasil/P1/transisi.csv) · [Kinerja](SPS_Lanjutan/hasil/P1/kinerja.csv) · [Tabel, grafik dan bukti uji](hasil/Hasil_Analisis.zip) | Hasil pengolahan dan pengujian |

Versi Word tersedia di folder [laporan](laporan). Untuk menyunting laporan delapan dataset, buka `main.tex` dengan folder `gambar` di direktori yang sama.

## Membuka dashboard

Untuk membuka dashboard di laptop, pilih **Code → Download ZIP**, ekstrak seluruh isinya, lalu klik dua kali `docs/index.html`. Simpan folder `blok` di samping `index.html` agar grafik bisa membaca data rekaman.

Untuk menerbitkan dashboard, letakkan folder `docs` di tingkat teratas repositori. Buka **Settings → Pages**, pilih **Deploy from a branch**, cabang `main` dan folder `/docs`, lalu klik **Save**. Gunakan alamat yang muncul setelah proses selesai.

Menu **Ikhtisar 8 dataset** membandingkan jumlah berkas, rekaman, baris dan nilai sensor. Tujuh dataset menyediakan 1.678 rekaman atau blok dengan 47.209 deret kanal. Entri 03 menampilkan inventaris. Pada grafik, pilih kanal, ubah jendela rerata bergerak, lalu unduh PNG atau CSV. MA7 merupakan pengaturan awal untuk mencocokkan laporan.

## Hasil proyek P1

Setiap lipatan menahan satu potongan utuh untuk pengujian. Tiga transisi pada setiap potongan menghasilkan 36 peristiwa. MAE waktu transisi mencapai 141,64 menit pada data asli dan 147,53 menit setelah MA21. Semua potongan memasuki kelas 4 pada menit 901. Kesamaan jadwal ini menjelaskan MAE 8,33 menit pada pembanding berbasis waktu. Analisis berlaku untuk rekaman lengkap secara luring.

## Menjalankan program di Windows

Di VS Code pilih **File → Open Folder**, buka folder `docs`, lalu pilih **Terminal → New Terminal**. Jalankan perintah PowerShell berikut dari dalam `docs` untuk membuat lingkungan Python 3.11. Jika memakai lingkungan virtual yang sudah tersedia, sesuaikan jalur ke `python.exe`.

```powershell
py -3.11 -m venv .venv
cd SPS_Lanjutan
..\.venv\Scripts\python.exe -m pip install -r requirements_gui.txt
..\.venv\Scripts\python.exe aplikasi.py
```

Aplikasi Qt membaca hasil P1 yang sudah disertakan. Pada tab **Sinyal dan spektrum**, pilih potongan, kanal dan filter lalu klik **Hitung dan tampilkan**. Tab **Validasi P1 per potongan** menampilkan galat dari pengujian sebelas kanal.

### Mengaktifkan Rust dan menghitung ulang

Pasang Rust stabil, Cargo dan alat kompilasi C++ MSVC pada Windows. Letakkan arsip asli `Datasets.zip` dari bahan praktikum di folder `docs` pada salinan lokal, sejajar dengan `README.md`. Jalankan perintah berikut dari `SPS_Lanjutan`.

```powershell
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe jalankan.py --arsip ..\Datasets.zip
```

Program membuat folder `ulangan` atau folder bernomor berikutnya. Tahapan meliputi pengujian, praktikum, latihan, validasi P1, pembuatan grafik, dashboard, ekspor Qt dan laporan. LibreOffice dan Tectonic atau pdfLaTeX dapat digunakan untuk ekspor PDF. Identitas arsip dan versi paket eksekusi acuan ada di [lingkungan.json](SPS_Lanjutan/hasil/bukti/lingkungan.json).

Untuk menyegarkan halaman situs dari hasil baru, jalankan perintah berikut. Sesuaikan nama folder ulangan. Periksa `pages_baru/index.html`, lalu salin berkas `index.html` dan folder `blok` dari `pages_baru` ke dalam `docs` di repositori.

```powershell
..\.venv\Scripts\python.exe siapkan_pages.py --sumber .\ulangan\hasil\delapan --tujuan .\pages_baru
```

### Verifikasi dan kode sumber

Eksekusi acuan di Linux meluluskan [36 uji pytest](SPS_Lanjutan/hasil/bukti/pytest.txt) dan [6 uji Rust](SPS_Lanjutan/hasil/bukti/cargo.txt). Untuk mengulang pengujian setelah memasang dependensi lengkap, gunakan perintah berikut dari `SPS_Lanjutan`.

```powershell
..\.venv\Scripts\python.exe -m pytest -q tests
$env:PYO3_PYTHON = (Resolve-Path ..\.venv\Scripts\python.exe).Path
cargo test --locked --manifest-path rust/Cargo.toml --lib
```

- [Pengolahan Python](SPS_Lanjutan/enose_sps/dsp.py) dan [mesin Rust](SPS_Lanjutan/rust/src/lib.rs)
- [Praktikum Modul 1](SPS_Lanjutan/enose_sps/modul1.py) dan [validasi P1](SPS_Lanjutan/enose_sps/proyek.py)
- [Antarmuka Qt](SPS_Lanjutan/qml/Main.qml) dan [pengolah GUI](SPS_Lanjutan/enose_sps/backend.py)
- [Pembaca data dan sumber dashboard](SPS_Lanjutan/delapan)

## Cakupan latihan

Implementasi mandiri ini menggunakan PySide6 dan memanggil Rust melalui PyO3. Latihan 2.3 dan 3.4 menggunakan contoh suhu sintetis dan komposisi pangan. Untuk latihan 5.4, ekstraksi fitur tersedia bagi 47 blok penuh. Regresi memerlukan peta eksperimen yang memasangkan indeks awal berbasis nol, jenis uap dan konsentrasi. Berikan CSV terverifikasi lewat opsi `--peta-uap` pada `jalankan.py`. Sumber teori dan data tercantum di setiap laporan.

