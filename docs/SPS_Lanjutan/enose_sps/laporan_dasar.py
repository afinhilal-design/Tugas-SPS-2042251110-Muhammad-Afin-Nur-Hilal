from .dokumen import Laporan, fmt, baca, angka, M1, D2


def run(hasil, out):
    p = hasil / "modul1"
    d = angka(p)
    w = Laporan(
        "Modul 1   /   Praktikum 1–3",
        "Kombinasi sinyal, konvolusi dan DFT pada data instrumentasi",
    )
    w.h("Tujuan dan hasil utama")
    w.p(
        "Tiga praktikum pada slide 149–151 menguji prediksi matematis dengan Python dan Rust. Data campuran gas dipakai untuk memeriksa hubungan antarkanal, daging sapi untuk mengukur dampak filter, serta buah dan sayur untuk menilai kelayakan sumbu frekuensi."
    )
    w.lead(
        "Pada MQ135 potongan pertama, MA21 menyisakan 9,21% kekasaran awal. Jika diterapkan sambil merekam, nilai di pusat jendela baru tersedia sepuluh menit kemudian."
    )
    w.h("Audit sebelum perhitungan")
    w.table(
        ["Sumber", "Struktur yang diperiksa", "Keputusan pengolahan"],
        [
            [
                "D1 · NH₃ dan H₂",
                "52.535 baris, 35 kondisi berurutan, 1.501 titik per kondisi, 10 fitur.",
                "Pertahankan pasangan (180, 2) seperti data sumber. Gunakan siklus/sampel di setiap kondisi.",
            ],
            [
                "D2 · Sapi",
                "12 lembar × 2.220 menit. Sebelas kanal MQ, TVC dan Label. Interval Minute selalu satu menit.",
                "Olah setiap potongan sendiri. Gunakan fs = 1 sampel/menit dan Nyquist 0,5 siklus/menit.",
            ],
            [
                "D3 · Buah dan sayur",
                "40 CSV, 18.174 baris. Ada beberapa ID spesimen dan enam komponen dalam pembacaan NIR.",
                "Kelompokkan menurut berkas dan objek, urutkan waktu UTC, lalu periksa interval per sesi.",
            ],
        ],
        [1.05, 2, 2.25],
        10.1,
        (0, 1, 2),
    )
    w.h("Kriteria verifikasi")
    w.p(
        "Python memakai float64 dan Rust memakai f64. Kedua jalur menerima sampel dengan urutan sama. Uji mencakup nilai analitis, bentuk keluaran, validitas masukan, konvensi batas dan skala spektrum. Kesetaraan dinilai dengan |R − P| ≤ atol + rtol |P|. Toleransi dicantumkan per kasus dalam tests/test_dsp.py."
    )
    w.note(
        "Arsip sumber adalah Datasets.zip. Tabel audit_D1.csv, audit_D2.csv dan audit_D3.csv tersedia di hasil/modul1. Penomoran D1–D3 mengikuti slide, sedangkan nomor arsip delapan dataset untuk data yang sama berturut-turut 06, 02 dan 04."
    )

    w.page(
        "Praktikum 1    /    Slide 44 dan 149",
        "Prediksi frekuensi sebelum operasi titik demi titik",
    )
    w.p(
        "Ambil n dari 0 sampai 199. Kedua masukan beramplitudo satu, dengan frekuensi 0,10 dan 0,20 siklus/sampel serta fase awal nol. Program sinus.py menyediakan parameter frekuensi, fase dalam radian, dan panjang rekaman."
    )
    w.eq("x[n] = cos(2π f₁n + φ₁)          z[n] = cos(2π f₂n + φ₂)")
    w.h("Prediksi")
    w.p(
        "Penjumlahan mempertahankan kedua frekuensi karena transformasi Fourier bersifat linear. Pengurangan x − x memberi nol di setiap indeks. Untuk perkalian, gunakan identitas kosinus jumlah dan selisih sudut."
    )
    w.eq("cos a cos b = ½ cos(a − b) + ½ cos(a + b)")
    w.p(
        "Dengan a = 2πf₁n + φ₁ dan b = 2πf₂n + φ₂, dua suku hasil kali memiliki fase φ₁ − φ₂ dan φ₁ + φ₂. Pada fase nol, kosinus genap memetakan −0,10 ke 0,10. Frekuensi jumlah 0,30 masih di bawah Nyquist."
    )
    w.table(
        [
            "Operasi",
            "Frekuensi positif (siklus/sampel)",
            "Bin untuk N = 200",
            "Amplitudo",
        ],
        [
            ["x + z", "0,10 dan 0,20", "20 dan 40", "1 dan 1"],
            ["x × z", "0,10 dan 0,30", "20 dan 60", "0,5 dan 0,5"],
            ["x − x", "Tidak ada", "Seluruh bin nol", "0"],
        ],
        [1, 2.4, 1.6, 1.25],
        10,
        (0,),
    )
    w.fig(
        p / "kombinasi.png",
        "Spektrum satu sisi dengan jendela persegi. Semua nada tepat pada bin sehingga puncak yang dihitung sesuai prediksi.",
    )
    w.h("Implementasi dan pemeriksaan")
    w.p(
        "Fungsi gabung memeriksa panjang yang sama, masukan berisi dan nilai berhingga. Python menjalankan operasi larik, sedangkan Rust memasangkan nilai pada indeks yang sama. Uji menolak NaN, tak hingga dan panjang berbeda. Hasil kali juga diperiksa terhadap rumus dua kosinus untuk seluruh sampel."
    )
    w.note(
        "Data yang dapat diperiksa berada di sinus.csv dan spektrum_sinus.csv. Contoh perubahan parameter tersedia di petunjuk VS Code."
    )

    w.page("Praktikum 1    /    D1", "Informasi bersama pada fitur 8 dan 9")
    w.p(
        "Pada kondisi (75, 75), setiap fitur distandardisasi sendiri menggunakan rerata dan simpangan baku populasi dari 1.501 titik. Misalkan a dan b adalah hasil standardisasi fitur 8 dan 9. Keduanya memiliki rerata nol dan varians satu."
    )
    w.eq("z = (x − μ) / σ          m = (a + b) / 2          d = a − b")
    w.table(
        ["Fitur", "μ", "σ", "Nilai pertama", "z pertama"],
        [
            ["8", "17,541496", "25,803786", "9,352", "−0,317376"],
            ["9", "16,213750", "22,837033", "8,053", "−0,357347"],
        ],
    )
    w.p(
        "Pada baris pertama, m = −0,337361 dan d = 0,039971. Korelasi Pearson seluruh pasangan mencapai r = 0,998608350695. Karena kedua varians bernilai satu, kovarians a dan b sama dengan r."
    )
    w.eq("Var(m) = [1 + 1 + 2r] / 4 = (1 + r) / 2 = 0,9993041753")
    w.eq("Var(d) = 1 + 1 − 2r = 2(1 − r) = 0,0027832986")
    w.fig(
        p / "pasangan.png",
        "Rerata terstandardisasi mempertahankan pola bersama. Panel bawah memperbesar selisih sehingga penyimpangan lokal terlihat. Kedua panel memakai skala vertikal berbeda.",
    )
    w.h("Makna hasil")
    w.p(
        "Perhitungan varians langsung pada D1_75_75.csv menghasilkan kedua nilai di atas. Korelasi yang mendekati satu menjelaskan kecilnya variasi selisih. Sisa variasi dapat memuat perbedaan sensitivitas, drift dan gangguan pengukuran."
    )
    w.p(
        "Standardisasi menghilangkan satuan asal. Menjumlahkan dua fitur hanya membentuk indeks respons bersama. Estimasi konsentrasi memerlukan kalibrasi dengan campuran acuan, termasuk pengujian sensitivitas silang dan respons nonlinier."
    )

    w.page(
        "Praktikum 2    /    Slide 83 dan 150",
        "Konvolusi linear dan pembuktian sifat dasar",
    )
    w.p(
        "Ambil x = [1, 2, 3] dan h = [1, −1, 2] dengan indeks pertama nol. Nilai di luar dukungan kedua deret diisi nol. Panjang keluaran penuh adalah N + M − 1 = 5."
    )
    w.eq("y[n] = Σₖ x[k] h[n − k]")
    w.table(
        ["n", "Perkalian yang bertumpang tindih", "y[n]"],
        [
            [0, "1 × 1", 1],
            [1, "1 × (−1) + 2 × 1", 1],
            [2, "1 × 2 + 2 × (−1) + 3 × 1", 3],
            [3, "2 × 2 + 3 × (−1)", 1],
            [4, "3 × 2", 6],
        ],
        [1, 5, 1],
        11,
        (0, 1),
    )
    w.lead("Hitungan manual, Python dan Rust menghasilkan [1, 1, 3, 1, 6].")
    w.h("Tiga sifat yang diuji")
    w.p(
        "Identitas impuls. Untuk h[n] = δ[n], hanya suku k = n yang bertahan, sehingga y[n] = x[n]. Uji memasukkan kernel [1] dan memeriksa semua indeks."
    )
    w.p(
        "Komutatif. Substitusi j = n − k memberi Σⱼ h[j]x[n − j] = (h ∗ x)[n]. Uji menukar kedua larik dan membandingkan seluruh hasil."
    )
    w.p(
        "Penguatan DC. Jika x konstan sebesar c dan seluruh kernel bertumpang tindih, y = c Σh. Untuk kernel contoh, Σh = 2. Masukan sembilan angka satu memberi tujuh nilai interior sebesar dua. Tepi berubah karena perpanjangan nol."
    )
    w.h("Latihan filter dua titik")
    w.p(
        "Untuk x = [1, 2, 3, 4] dan h = [½, ½], setiap keluaran merata-ratakan titik sekarang dan sebelumnya. Dengan kondisi awal nol, hasil penuh berturut-turut 0,5, 1,5, 2,5, 3,5 dan 2. Empat nilai pertama adalah keluaran kausal sepanjang masukan. Nilai terakhir berasal dari sampel 4 yang masih berbobot setengah."
    )
    w.eq("H(ω) = (1 + exp(−jω)) / 2 = exp(−jω/2) cos(ω/2)")
    w.p(
        "Penguatan DC sama dengan satu dan kemiringan fase memberi tundaan kelompok setengah sampel pada pita lewat. Indeks komputasi tetap bilangan bulat."
    )
    w.note(
        "Uji dapat dijalankan melalui pytest dan cargo test. Pembandingan memakai mode penuh untuk menjaga kesesuaian indeks."
    )

    w.page("Praktikum 2    /    D2", "Lebar filter dan biaya tundaan pada MQ135")
    w.p(
        "Pada lembar 1.Inside-Outside, ambil M ganjil dan r = (M − 1)/2. Keluaran di menit t adalah rerata x[t − r] sampai x[t + r]. Buang r titik di setiap tepi, kemudian bandingkan keluaran terhadap masukan pada menit yang identik. Setiap M memiliki N valid sendiri."
    )
    w.eq("Q = SD(Δy) / SD(Δx)          E = √(Σ(y − x)² / N valid)")
    w.p(
        "Q menyatakan rasio kekasaran berdasarkan beda pertama. E adalah RMS perubahan dalam satuan MQ135. Tundaan kausal sama dengan r menit karena jarak antarsampel satu menit."
    )
    t = baca(p, "perbandingan_MA").head(5)
    w.table(
        ["M", "N valid", "Tunda (menit)", "Rasio Q", "RMS perubahan"],
        [
            [r.M, r.N_valid, r.delay_menit, fmt(r.rasio_roughness, 6), fmt(r.RMS, 6)]
            for r in t.itertuples()
        ],
        [0.6, 1, 1.45, 1.15, 1.55],
    )
    w.fig(
        p / "ma.png",
        "MQ135 sebelum dan sesudah MA21 serta MA101. Jendela panjang meratakan penurunan singkat dan memperpendek bagian valid.",
    )
    w.h("Pilihan untuk pengamatan ini")
    w.p(
        "MA21 menurunkan kekasaran sekitar 90,79% dengan RMS 0,22993. Memperpanjangnya ke MA101 menurunkan Q lagi menjadi 0,02740, tetapi RMS naik menjadi 0,33947 dan waktu tunggu bertambah 40 menit. Untuk melihat tren dengan batas tunggu sepuluh menit, MA21 memberi Q terkecil di antara pilihan yang memenuhi batas itu."
    )
    w.p(
        "Nilai terpusat pada menit t membutuhkan sampel hingga t + r. Pada tampilan luring kurva dapat disejajarkan kembali. Sistem daring harus menunggu r menit untuk menampilkan estimasi yang sama. Pada 12 potongan, median Q untuk MA21 adalah 0,09052."
    )
    w.note(
        "Perbandingan kelima M tersedia pada perbandingan_MA.csv. Hasil potongan pertama dapat dicocokkan dengan slide 137."
    )

    w.page(
        "Praktikum 3    /    Slide 122 dan 151",
        "DFT empat titik, rekonstruksi dan skala amplitudo",
    )
    w.p(
        "Gunakan eksponen negatif untuk transformasi maju dan positif untuk invers. Untuk x = [1, 0, −1, 0], hanya indeks 0 dan 2 yang memberi kontribusi."
    )
    w.eq("X[k] = Σₙ x[n] exp(−j2πkn/N) = 1 − exp(−jπk) = 1 − (−1)ᵏ")
    w.table(
        ["k atau n", "x[n]", "(−1)ᵏ", "X[k]", "IDFT[n]"],
        [
            [0, 1, 1, 0, 1],
            [1, 0, "−1", 2, 0],
            [2, "−1", 1, 0, "−1"],
            [3, 0, "−1", 2, 0],
        ],
    )
    w.h("Invers dan identitas Parseval")
    w.eq("x[n] = [2 exp(jπn/2) + 2 exp(j3πn/2)] / 4 = cos(πn/2)")
    w.eq("Σₙ |x[n]|² = 1 + 1 = 2          Σₖ |X[k]|² / 4 = (4 + 4) / 4 = 2")
    w.p(
        "Kedua mesin merekonstruksi sinyal semula hingga galat pembulatan. Selisih absolut maksimum IDFT langsung Python pada empat titik berada di bawah 10⁻¹². Berkas DFT_4.csv memuat bagian real, imajiner dan hasil invers."
    )
    w.h("Koreksi satu sisi untuk sinyal real")
    w.p(
        "Dengan N sampel dan panjang transformasi L ≥ N, gunakan fₖ = k fs/L dan amplitudo cₖ |X[k]| / Σw. Jumlah bobot dihitung dari N sampel asli, sebelum penambahan nol. Untuk jendela persegi, Σw = N."
    )
    w.table(
        ["Posisi bin", "Faktor cₖ", "Alasan"],
        [
            ["k = 0", "1", "Komponen DC berdiri sendiri."],
            ["k = L/2, L genap", "1", "Nyquist berimpit dengan pasangannya."],
            ["Bin positif lain", "2", "Menggabungkan pasangan konjugat."],
        ],
        [1.7, 0.9, 3.1],
        10,
        (0, 2),
    )
    w.p(
        "Pada L ganjil, bin terakhir masih berpasangan. Uji untuk panjang 51 dan 52 memasukkan DC sebesar 3, nada tengah sebesar 2 dan nada bin terakhir sebesar 4. Kedua mesin mengembalikan amplitudo tersebut."
    )
    w.h("Latihan pembacaan bin")
    w.p(
        "Untuk N = L = 1.000, fs = 200 Hz dan |X[25]| = 500, jarak bin 0,2 Hz. Bin 25 berada pada 5 Hz dan amplitudonya 2 × 500/1.000 = 1. Jika laju cuplik hilang, posisi yang dapat dilaporkan adalah 25/1.000 = 0,025 siklus/sampel."
    )

    w.page(
        "Praktikum 3    /    Percobaan sintetis",
        "Nada tepat bin dan kebocoran spektrum",
    )
    w.p(
        "Gunakan dua kosinus beramplitudo satu sepanjang 256 sampel, masing-masing memuat 17 dan 17,4 siklus. Jendela persegi memakai bobot satu. Hann periodik memakai w[n] = ½ − ½ cos(2πn/N). L diperbesar dari 256 menjadi 2.048 dengan menambahkan nol."
    )
    w.fig(
        p / "kebocoran.png",
        "Titik menunjukkan sampel DFT 256 bin. Garis menunjukkan evaluasi dengan penambahan nol delapan kali panjang awal. Sumbu horizontal memakai satuan bin asli.",
    )
    z = baca(p, "puncak_DFT")
    w.table(
        ["Siklus asli", "Jendela", "L", "Bin k", "Posisi kN/L", "Amplitudo"],
        [
            [
                fmt(r.nada, 1),
                r.jendela,
                r.L,
                r.bin,
                fmt(r.posisi, 3),
                fmt(r.amplitudo, 6),
            ]
            for r in z.itertuples()
        ],
        [1.2, 1.2, 1, 0.8, 1.4, 1.3],
        10,
        (0, 1),
    )
    w.h("Interpretasi")
    w.p(
        "Nada 17 siklus berulang tepat pada batas rekaman. Puncaknya bernilai satu setelah koreksi gain. Pada 17,4 siklus, pengulangan blok membentuk diskontinuitas. Energi menyebar ke bin sekitar dan amplitudo pada bin terdekat berkurang."
    )
    w.p(
        "Hann menurunkan lobus samping sambil melebarkan lobus utama. Penambahan nol merapatkan kisi evaluasi sehingga puncak dapat dibaca lebih dekat ke 17,4. Durasi pengamatan dan kemampuan memisahkan dua nada berdekatan tetap ditentukan oleh rekaman serta bentuk jendela."
    )
    w.note(
        "Tabel seluruh bin ada di spektrum_DFT.csv. Angka puncak memakai normalisasi jumlah bobot jendela."
    )

    w.page(
        "Praktikum 3    /    Interpretasi dan simpulan",
        "Daya pita MQ135 dan batas penafsiran waktu",
    )
    w.p(
        "MA21 dan masukan dibandingkan pada menit 11–2.210, yaitu 2.200 titik yang sama. Setelah tren linear dihilangkan, periodogram satu sisi memakai Hann periodik dan skala densitas. Jarak bin 1/2.200 siklus/menit. Integral trapesium pada bin 0,10–0,50 memberi daya pita dalam satuan kanal kuadrat."
    )
    w.fig(
        p / "psd.png",
        "PSD MQ135 pada interior selaras. Daerah berarsir adalah pita integrasi. Lekukan sesudah MA21 mengikuti nol respons filter rerata bergerak.",
        tinggi=5.8,
    )
    w.eq(
        "10 log₁₀(P sesudah / P awal) = 10 log₁₀(0,000109629 / 0,032557908) = −24,727 dB"
    )
    w.p(
        "Daya pita tersisa sekitar 0,34% dari semula, sesuai acuan slide 140. Besaran ini mengukur perubahan daya total dalam pita. Penilaian SNR memerlukan informasi tambahan mengenai bagian sinyal yang benar dan bagian gangguan."
    )
    w.h("Mengapa sumbu D1 dan D3 berbeda?")
    w.p(
        "D1 mempertahankan urutan baris di setiap kondisi. Tanpa selang waktu fisik, frekuensinya hanya dapat dibaca dalam siklus/sampel. Pada D3, kanal MQ4 apple1 mempunyai 157 pengamatan. Selang minimumnya 64 detik, median 66,5 detik dan maksimum 258.948 detik. FFT global dalam Hz akan memampatkan jeda dan dapat mencampur objek."
    )
    w.p(
        "Untuk D3, pisahkan sesi dan bentuk kisi waktu seragam atau gunakan analisis yang memasukkan waktu aktual. Grafik interval dan dua strategi rinci tersedia pada latihan 1.2 Modul 2."
    )
    w.h("Kesimpulan dan reproduksi")
    w.p(
        "Prediksi operasi titik demi titik, konvolusi manual dan energi DFT cocok dengan perhitungan. Pilihan MA harus mempertimbangkan batas tundaan dan perubahan bentuk. Gunakan skrip jalankan.py untuk mengulang analisis. Folder bukti memuat catatan uji dan identitas arsip."
    )
    w.note(M1 + " Slide 44, 83, 122, 125–151 dan 153–154.")
    w.note(
        "Sumber primer berupa Datasets.zip dan dokumen pendamping D1–D3 pada slide 158. "
        + D2
    )
    w.save(out / "Modul_1_Praktikum.docx")
