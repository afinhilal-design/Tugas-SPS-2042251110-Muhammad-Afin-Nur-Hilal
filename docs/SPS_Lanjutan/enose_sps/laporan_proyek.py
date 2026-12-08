from .dokumen import Laporan, fmt, baca, angka, M1, M2, D2


def run(hasil, out):
    p = hasil / "P1"
    m = hasil / "modul1"
    b = hasil / "bukti"
    w = Laporan(
        "Modul 2   /   Proyek P1",
        "Pengaruh filter digital terhadap waktu transisi kelas mutu daging sapi",
    )
    w.h("Abstrak")
    w.p(
        "Penelitian ini menguji apakah perataan respons sebelas sensor gas mempertahankan waktu perubahan kelas mutu daging sapi. Dua belas potongan diuji bergiliran dengan leave-one-cut-out. Tiap rekaman memuat 2.220 menit dan tiga batas kelas. Analisis membandingkan sinyal asli, tiga panjang rerata bergerak dan Savitzky–Golay. Kelas diestimasi dengan analisis diskriminan linear dan pembatasan urutan transisi."
    )
    w.p(
        "Pada 36 transisi, sinyal asli memberikan rerata galat absolut (MAE) terendah di antara model berbasis sensor, sebesar 141,64 menit. MA21 menurunkan daya pita tinggi MQ135 sebesar 24,73 dB pada potongan pertama, tetapi menghasilkan MAE 147,53 menit. Kesalahan terbesar terkonsentrasi pada perpindahan kelas 3 ke 4. Jadwal label yang hampir sama antarpotongan membatasi generalisasi."
    )
    w.note(
        "Kata kunci    e-nose, waktu transisi, konvolusi, spektrum, leave-one-cut-out."
    )
    w.h("1. Tujuan dan ukuran keberhasilan")
    w.p(
        "Proyek P1 pada Bab 7 meminta rantai pengolahan yang mempertahankan waktu transisi terhadap acuan TVC. Tiga peristiwa pada satu potongan adalah menit pertama kelas 2, kelas 3 dan kelas 4. Galat positif berarti terlambat. Galat negatif berarti terlalu awal."
    )
    w.eq("eᵢⱼ = t prediksiᵢⱼ − t acuanᵢⱼ          MAE = Σᵢ Σⱼ |eᵢⱼ| / 36")
    w.p(
        "Setiap potongan dan setiap batas diberi bobot sama. Bias, proporsi dengan |e| ≤ 30 menit, akurasi per menit dan F1 makro melengkapi MAE. Batas 30 menit digunakan sebagai ukuran deskriptif yang dipilih untuk laporan ini."
    )
    w.lead(
        "Untuk rekonstruksi waktu transisi pada data ini, gunakan sinyal asli sebagai acuan utama. MA21 berguna untuk melihat tren, dengan kenaikan MAE rata-rata 5,89 menit."
    )
    w.note(
        "Lingkup pengujian adalah rekonstruksi luring pada catatan lengkap. Kelas yang dievaluasi mengikuti label arsip penelitian."
    )

    w.page("Data dan kendali mutu", "2. Dua belas potongan sebagai unit pengujian")
    w.p(
        "Berkas e-nose_dataset_12_beef_cuts.xlsx memuat satu potongan per lembar. Minute berjalan dari 1 hingga 2.220 dengan interval tetap satu menit. Laju cuplik adalah 1 sampel/menit dan batas Nyquist 0,5 siklus/menit. Sebanyak 26.640 baris menghasilkan 293.040 nilai pada sebelas kanal MQ."
    )
    w.p(
        "Dokumentasi menyebut nilai resistansi pada MQ135, MQ136, MQ137, MQ138, MQ2, MQ3, MQ4, MQ5, MQ6, MQ8 dan MQ9. Angka dipertahankan pada skala berkas karena dokumen pendamping tidak merinci pengali satuan. TVC adalah acuan kontinu total viable count. Label menyatakan kelas diskret."
    )
    kelas = ["Excellent", "Good", "Acceptable", "Spoiled"]
    t = baca(p, "audit_TVC")
    w.table(
        ["Label", "Arti sumber", "TVC minimum", "TVC maksimum", "Baris"],
        [
            [int(a), kelas[int(a) - 1], fmt(l, 5), fmt(h, 5), fmt(n, 0)]
            for a, l, h, n in t.values
        ],
        [0.7, 1.35, 1.4, 1.4, 0.9],
        10,
        (0, 1),
    )
    w.note(
        "Tabel 1. Batas numerik TVC 3, 4 dan 5 mereproduksi seluruh Label. Tepat di batas, nilai masuk kelas yang lebih tinggi. Batas tersebut khusus untuk audit arsip ini."
    )
    w.h("Pemeriksaan gangguan dan kelengkapan")
    w.p(
        "Seluruh 132 deret lengkap. Jumlah waktu ganda, nilai tak berhingga atau kosong, kanal konstan dan rekaman lebih pendek dari 51 titik masing-masing nol. Pemeriksaan kejenuhan menandai nilai minimum atau maksimum lokal rekaman yang bertahan sedikitnya 10 menit berturut-turut."
    )
    w.p(
        "Satu deret memenuhi penanda tersebut. MQ2 pada Striploin bertahan di 4,88 selama 11 titik mulai menit 974. Batas fisik alat belum diketahui. Deret ini dipertahankan dan ditandai di datar_ekstrem.csv. Jumlah potongan yang dikeluarkan adalah nol."
    )
    w.p(
        "Pada MQ135 Inside-Outside, rentang pengamatan 10,95–18,00. Dari 2.219 beda pertama, 469 bernilai nol dan 104 melampaui enam kali 1,4826 MAD dari median beda. MAD sebesar 0,07. Lonjakan dapat memuat respons sebenarnya, sehingga seluruh metode menerima sampel awal yang sama."
    )
    w.note(
        "MAD adalah median simpangan absolut dari median. Pada 10 deret dengan MAD nol, hitungan lonjakan dikosongkan. Rincian per kanal tersedia pada mutu_data.csv."
    )
    w.h("Pemisahan acuan")
    w.p(
        "Label dipakai sebagai target pelatihan dan penilaian. TVC dipakai untuk audit. Waktu hanya mengurutkan sampel, menentukan menit transisi dan membentuk pembanding jadwal tersendiri. Model sensor menerima sebelas respons MQ."
    )

    w.page("Konvolusi dan filter", "3. Rancangan rantai penyaringan")
    w.p(
        "Setiap potongan diolah sendiri. Jalur utama membandingkan masukan asli dengan MA5, MA21, MA51, dan Savitzky–Golay kuadratik sepanjang 21 titik (SG21). Panjang 5, 21 dan 51 menguji perubahan skala waktu. Perbandingan SG21 dengan MA21 mengisolasi pengaruh bentuk bobot pada panjang yang sama."
    )
    w.eq("y[n] = Σⱼ h[j] x[n − j]       untuk j = −r, …, r       dan r = (M − 1)/2")
    w.p(
        "Pada MA, h[j] = 1/M. Pada SG, polinom kuadrat dipasang dengan kuadrat terkecil pada jendela simetris dan dievaluasi di pusat. SG dapat mempertahankan kelengkungan lokal dengan memberi bobot negatif di sebagian tepi. Semua kernel berpenguatan DC satu."
    )
    w.p(
        "Untuk mempertahankan seluruh label per menit, ujung diperpanjang melalui refleksi tanpa menggandakan titik batas. Keluaran ditempatkan di pusat jendela. Implementasi kausal ekuivalen memerlukan r sampel mendatang untuk melaporkan nilai pusat."
    )
    w.fig(
        p / "respons.png",
        "Magnitudo dan fase filter. Fase kausal ditampilkan hingga batas −3 dB pertama. Penempatan terpusat mengompensasi tundaan linear saat analisis luring.",
    )
    t = baca(p, "respons")
    w.table(
        ["Filter", "Tunda kausal (menit)", "f pada −3 dB", "Gain pada 0,10 (dB)"],
        [
            [r.metode, fmt(r.delay, 0), fmt(r.f_3dB, 5), fmt(r.dB_01)]
            for r in t.itertuples()
        ],
        [1, 1.8, 1.5, 1.9],
    )
    w.note(
        "Tabel 2. Frekuensi dalam siklus/menit. Batas −3 dB adalah titik pertama yang mencapai redaman tersebut pada kisi 4.096 frekuensi."
    )
    w.p(
        "Untuk MA, |H(f)| = |sin(πMf)/(M sin(πf))| dengan f dalam siklus/sampel. Nol pertama MA21 berada di 1/21 ≈ 0,04762 siklus/menit. SG21 melewatkan pita yang lebih lebar. Keduanya masih dapat menggeser saat skor antarkelas berpotongan karena bentuk sinyal berubah."
    )

    w.page("Domain frekuensi dan waktu", "4. Apa yang hilang setelah perataan?")
    w.p(
        "Pada MQ135 Inside-Outside, MA21 menurunkan rasio kekasaran menjadi 0,09212 dengan RMS perubahan 0,22993. Untuk menghindari pengaruh refleksi, perbandingan spektrum berikut membuang sepuluh titik pada kedua ujung. Sinyal asli dan terfilter memakai menit 11–2.210 yang sama."
    )
    w.fig(
        m / "psd.png",
        "Periodogram satu sisi dengan penghilangan tren linear dan jendela Hann. Daerah berarsir menunjukkan pita 0,10–0,50 siklus/menit.",
        tinggi=5.3,
    )
    w.p(
        "Jarak bin adalah 1/2.200 = 0,000455 siklus/menit. Integral trapesium PSD dalam pita tersebut turun dari 0,0325579 menjadi 0,000109629 satuan kuadrat. Rasio daya 10 log₁₀(P₂/P₁) menghasilkan −24,73 dB. Besaran ini juga mencakup perubahan cepat yang mungkin membawa informasi kelas."
    )
    w.fig(
        p / "lokal.png",
        "STFT keluaran MA21 pada rekaman lengkap. Warna menunjukkan 20 log₁₀ magnitudo koefisien relatif terhadap satu satuan berkas. Sumbu waktu menunjukkan pusat jendela.",
        tinggi=5,
    )
    w.p(
        "STFT memakai Hann 256 menit, langkah 32 menit, penghilangan tren linear per jendela dan tanpa penambahan nol. Jarak bin 0,00390625 siklus/menit. Dari 62 jendela penuh, jumlah kuadrat magnitudo di atas atau tepat pada 0,10 terbesar di sekitar menit 1.569. Energi frekuensi tinggi masih berubah sepanjang rekaman."
    )
    w.note(
        "Komponen lokal meliputi rentang sekitar 256 menit. Pusat jendela memberi lokasi kasar. Penetapan transisi memakai skor kelas per menit pada bagian berikut."
    )

    w.page("Rancangan validasi", "5. Satu potongan utuh untuk setiap pengujian")
    w.h("Lipatan luar dan pemilihan fitur di dalam data latih")
    w.p(
        "Pada setiap putaran, satu potongan menjadi data uji dan sebelas lainnya menjadi data latih. Seluruh 2.220 menit potongan uji disimpan bersama. Di dalam sebelas potongan latih, validasi kedua menahan satu potongan lagi secara bergilir untuk memilih bentuk fitur berdasarkan MAE transisi MA21."
    )
    w.table(
        ["Kandidat", "Informasi untuk tiap menit"],
        [
            ["Level", "Sebelas nilai sensor pada menit tersebut."],
            [
                "Relatif awal",
                "Nilai dibagi rerata 30 menit pertama, lalu dikurangi satu.",
            ],
            [
                "Level dan beda",
                "Level serta selisih terhadap 60 menit sebelumnya. Menit awal memakai sampel pertama sebagai pembanding.",
            ],
            [
                "z per rekaman",
                "Kurangi rerata tiap kanal dan bagi dengan simpangan baku kanal pada potongan yang sama.",
            ],
        ],
        [1.35, 4.2],
        10,
        (0, 1),
    )
    w.p(
        "Pada semua lipatan luar, z per rekaman menang dalam pengujian internal. Contohnya, saat Inside-Outside ditahan, MAE internal berturut-turut 384,18, 577,94, 317,58 dan 138,00 menit. Bentuk terpilih dipakai pada semua filter agar perbandingan mempertahankan fitur yang sama."
    )
    w.p(
        "Transformasi z memakai seluruh catatan tanpa label dari potongan itu sendiri, termasuk menit mendatang. Karena itu kesimpulan berlaku untuk analisis luring. StandardScaler berikutnya dan parameter diskriminan dipasang ulang hanya dari potongan latih."
    )
    w.h("Skor sensor dan urutan kelas")
    w.p(
        "Analisis diskriminan linear (LDA) memakai solver lsqr, penyusutan kovarians otomatis dan prior ¼ untuk tiap kelas. Misalkan sₜ(c) adalah skor kelas c pada menit t. Pencarian dinamis memaksimalkan jumlah skor dengan tetap di kelas yang sama atau maju satu kelas."
    )
    w.eq("Dₜ(c) = sₜ(c) + maks{Dₜ₋₁(c), Dₜ₋₁(c − 1)}")
    w.p(
        "Lintasan dimulai di kelas 1 dan berakhir di kelas 4. Keadaan mustahil diberi skor −∞. Penelusuran mundur menghasilkan tiga menit perpindahan. Asumsi ini cocok untuk rekaman lengkap pada arsip. Pengujian potongan yang berhenti lebih dini memerlukan pelonggaran syarat kelas akhir."
    )
    w.h("Pembanding dan ketidakpastian")
    w.p(
        "Pembanding Jam memakai median tiap menit transisi pada sebelas potongan latih. MA21 awal memakai fitur relatif 30 menit. Interval persentil 95% diperoleh dengan mengambil ulang 12 potongan dengan pengembalian sebanyak 10.000 kali, benih 2042251110. Tiga transisi pada satu potongan selalu ikut bersama. Selisih metode dihitung berpasangan sebelum pengambilan ulang."
    )

    w.page("Hasil pengujian", "6. Galat waktu dan klasifikasi per menit")
    t = baca(p, "kinerja")
    w.table(
        ["Metode", "MAE", "Interval 95%", "Bias", "±30 mnt", "Akurasi", "F1 makro"],
        [
            [
                r.metode.replace("_", " "),
                fmt(r.MAE),
                fmt(r.CI_low, 1) + "–" + fmt(r.CI_high, 1),
                fmt(r.bias),
                fmt(r.dalam30 * 100, 1) + "%",
                fmt(r.akurasi * 100, 2) + "%",
                fmt(r.F1, 3),
            ]
            for r in t.itertuples()
        ],
        [1.4, 0.94, 1.52, 0.95, 1, 1, 0.95],
        9.3,
    )
    w.note(
        "Tabel 3. MAE, interval dan bias dalam menit. Proporsi ±30 menit dihitung dari 36 kejadian. Akurasi dan F1 makro dirata-ratakan atas 12 lipatan. Jam memakai waktu sebagai satu-satunya masukan."
    )
    w.fig(
        p / "interval.png",
        "MAE dan interval bootstrap per potongan. Letak lebih kiri menunjukkan galat lebih kecil.",
        tinggi=5.6,
    )
    w.h("Dampak filter dibandingkan sinyal asli")
    t = baca(p, "selisih_berpasangan").iloc[1:]
    w.table(
        ["Filter", "Tambahan MAE (menit)", "Interval berpasangan 95%"],
        [
            [r.metode, fmt(r.delta_MAE), fmt(r.bawah) + " sampai " + fmt(r.atas)]
            for r in t.itertuples()
        ],
        [1, 2.2, 2.4],
    )
    w.note("Tabel 4. Nilai positif menunjukkan galat lebih besar setelah penyaringan.")
    w.p(
        "MA5 paling dekat dengan sinyal asli, dengan selisih 2,03 menit. MA21 menambah galat rata-rata 5,89 menit. Kelima metode sensor utama hanya menempatkan 10 dari 36 transisi dalam toleransi ±30 menit. Normalisasi relatif terhadap awal rekaman memberi galat besar pada beberapa potongan."
    )
    w.p(
        "Interval bersifat deskriptif. Hanya ada 12 potongan dan sebagian besar data latih digunakan kembali antarlipatan. Pemilihan bentuk fitur mengacu pada MA21 di dalam lipatan. Peringkat metode pada tabel ini memerlukan pengujian tambahan pada kumpulan independen."
    )

    w.page("Pemeriksaan per potongan", "7. Letak kesalahan MA21 terhadap acuan TVC")
    tr = baca(p, "transisi")
    tr = tr[tr.metode == "MA21"]
    rows = []
    for nama, g in tr.groupby("potongan", sort=False):
        rows.append(
            [
                nama.replace("_", " "),
                *[f"{r.acuan} → {r.prediksi} ({r.galat:+d})" for r in g.itertuples()],
            ]
        )
    w.table(
        ["Potongan uji", "1 → 2", "2 → 3", "3 → 4"],
        rows,
        [1.55, 1.42, 1.42, 1.52],
        9.05,
    )
    w.note(
        "Tabel 5. Setiap sel menyatakan menit acuan → menit prediksi (galat bertanda). Waktu dimulai pada menit 1 seperti di workbook."
    )
    w.fig(
        p / "galat.png",
        "Sebaran galat tiap transisi. Titik di kanan nol menunjukkan keterlambatan.",
        tinggi=7.0,
    )
    w.p(
        "MAE berturut-turut 45,75, 88,33 dan 308,50 menit. Bias berturut-turut −11,58, −25,00 dan +260,83 menit. Galat absolut terbesar 543 menit terjadi pada batas terakhir Flap meat. Prediksi jatuh pada menit 1.444, sedangkan kelas acuan berubah pada menit 901."
    )
    w.p(
        "Pada matriks kebingungan MA21, 3.416 menit kelas 4 diprediksi sebagai kelas 3. Kelas 4 sendiri mencakup 15.840 dari 26.640 menit. Akurasi keseluruhan 80,06% perlu dibaca bersama galat peristiwa tersebut."
    )

    w.page("Interpretasi dan keterbatasan", "8. Mengapa pembanding waktu begitu kuat?")
    w.fig(
        p / "lintasan.png",
        "Contoh Inside-Outside yang ditahan utuh. Garis berimpit jika dua metode memberikan kelas yang sama pada menit tersebut.",
        tinggi=6,
    )
    w.p(
        "Pada potongan ini TVC berubah dari 2,95438 ke 3,16132 saat memasuki menit 301. Peralihan kedua terjadi pada menit 541 dan yang terakhir pada menit 901. MA21 memberi galat −62, +101 dan +330 menit. Tundaan linear sepuluh menit telah dikoreksi oleh penempatan terpusat. Sisa galat mencerminkan ketidaksesuaian waktu perubahan pola sensor dan batas skor terhadap label."
    )
    w.h("Tiga jadwal acuan pada dua belas potongan")
    w.table(
        ["Cakupan", "1 → 2", "2 → 3", "3 → 4"],
        [
            ["10 potongan dengan jadwal tersering", 301, 661, 901],
            ["Inside-Outside", 301, 541, 901],
            ["Fat", 241, 541, 901],
        ],
        [3.4, 1, 1, 1],
    )
    w.p(
        "Median pada sebelas potongan latih selalu memberi 301, 661 dan 901. Dari 36 peristiwa, hanya tiga yang meleset dengan galat absolut 120, 60 dan 120 menit. Jadi MAE Jam = 300/36 = 8,33 menit. Angka ini mengukur keteraturan jadwal label dalam arsip."
    )
    w.h("Kesimpulan proyek P1")
    w.p(
        "Untuk mempertahankan menit transisi, jalur sensor dengan galat terendah adalah respons asli, standardisasi per rekaman, LDA dan pembatasan urutan. MA5 menjadi pilihan dengan tambahan galat terkecil jika diperlukan penghalusan. MA21 paling tepat dipakai sebagai pembanding visual pada percobaan ini."
    )
    w.p(
        "Uji lanjutan yang dapat membedakan informasi sensor dari jadwal memerlukan rekaman independen dengan waktu transisi yang bervariasi. Untuk sistem daring, gunakan normalisasi berbasis riwayat, filter kausal dan keputusan yang hanya bergantung pada sampel yang sudah tersedia. Ukur keterlambatan termasuk waktu tunggu filter."
    )

    w.page("Perangkat lunak dan rujukan", "9. Demonstrasi Qt dan reproduksi")
    w.fig(
        b / "02_rust.png",
        "Antarmuka Qt Quick saat Rust menghitung MA21 pada MQ135. Panel kanan bawah memperlihatkan STFT keluaran.",
        tinggi=8.3,
    )
    w.p(
        "Pilih Inside-Outside dan MQ135, lalu hitung MA21 dengan Python dan Rust. Ekspor kedua CSV. Pilih Bandstop sepanjang 101 titik dengan pita 0,08–0,16 siklus/menit untuk memeriksa respons filter tambahan. Buka tab validasi dan bandingkan MA21 dengan Jam. Tab ini membaca hasil validasi sebelas kanal yang telah dihitung."
    )
    w.p(
        "Implementasi mandiri memakai QML dan PySide6 dengan mesin Rust melalui PyO3. Kedua jalur menghitung kernel, konvolusi dan FFT. Python mengelola STFT, gambar serta pemodelan yang sama. Bahan yang diterima belum menyertakan repositori sps-enose untuk dibuat fork. Jalur Rust memakai antarmuka bersama tersebut."
    )
    w.p(
        "Pada pengujian ini, selisih absolut terbesar keluaran filter kedua mesin sekitar "
        + f"{angka(p)['galat_mesin']:.2e}"
        + ". Seluruh prediksi kelas cocok. Jalankan jalankan.py dari terminal proyek setelah instalasi. Folder bukti menyimpan log pengujian dan dua CSV ekspor. Tabel transisi.csv memuat TVC di kedua sisi tiap batas."
    )
    w.h("Daftar pustaka")
    w.note("1. " + M2 + " Bab 1, 4, 6 dan 7, khususnya P1 dan rubrik pada hlm. 32–33.")
    w.note("2. " + M1 + " Slide 133–140.")
    w.note(
        "3. Dataset for electronic nose from various beef cuts. Documents.pdf dan workbook 12 potongan dalam Datasets.zip. Sumber definisi kolom, urutan menit dan label."
    )
    w.note("4. " + D2)
    w.save(out / "Modul_2_Proyek_P1.docx")
