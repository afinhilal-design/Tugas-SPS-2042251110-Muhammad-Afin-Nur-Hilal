from .dokumen import Laporan, fmt, baca, angka, M2


def run(hasil, out):
    p = hasil / "latihan"
    w = Laporan(
        "Modul 2   /   Latihan Bab 1–6", "Latihan pengolahan sinyal electronic nose"
    )
    w.doc.styles["Normal"].paragraph_format.line_spacing = 1.05
    w.note(
        "Nomor soal mengikuti akhir setiap bab Modul 2. Soal 2.3 dan 3.4 memakai studi pengganti. Soal 5.4 menyertakan ekstraksi fitur dan program regresi yang memerlukan peta paparan."
    )
    w.h("1.1   Berkas kalibrasi dengan nilai di bawah −1.000")
    w.p(
        "Fraksi adalah jumlah nilai G1–G39 di bawah −1.000 dibagi (jumlah baris × 39). Enam dari 419 TXT pada data/dataset melampaui 1%. Hasilnya juga enam jika seluruh 46 kanal dihitung. Tabel 1.1 modul mencatat 418 rekaman."
    )
    a = baca(p, "audit_kalibrasi")
    w.table(
        ["Nama berkas tanpa ekstensi", "Fraksi sel gas"],
        [
            [r.berkas, fmt(100 * r.fraksi_sel_gas, 2) + "%"]
            for r in a[a.fraksi_sel_gas > 0.01].itertuples()
        ],
        [3, 1.4],
    )
    w.p(
        "Jika satu baris dihitung saat minimal satu kanal di bawah batas, hasilnya 84 berkas. Nilai ekstrem menggeser rerata, luas dan puncak. Model berisiko mempelajari gangguan alat. Daftar berkas yang ditandai tersedia di audit_kalibrasi.csv."
    )
    w.h("1.2   Interval MQ4 pada satu buah")
    w.fig(
        hasil / "modul1/selang_buah.png",
        "Sebanyak 156 selang dari 157 pembacaan apple1. Sumbu vertikal logaritmik memperlihatkan jeda hingga 258.948 detik.",
        tinggi=4.15,
    )
    w.p(
        "Median selang 66,5 detik dan minimum 64 detik. Cara pertama memisahkan sesi pada jeda panjang dan menginterpolasi tiap sesi ke kisi waktu seragam sebelum DFT biasa. Cara kedua menghitung DFT tak seragam memakai cap waktu aktual dan memeriksa pengaruh pola pencuplikan pada spektrum."
    )
    w.h("1.3   Tanda respons sensor tipe-p")
    w.p(
        "Jika R = R₀ + ΔR, R₀ > 0 dan ΔR > 0, maka yrel = (R − R₀)/R₀ = ΔR/R₀ > 0. Tanda berbalik dibanding respons resistansi yang turun. Gunakan maksimum untuk respons naik dan minimum untuk respons turun. Untuk membandingkan besar respons, ambil puncak absolut dan simpan tandanya."
    )

    w.page(
        "Bab 2    /    Soal 2.1–2.3",
        "Rerata bergerak, konvolusi FFT dan respons termal",
    )
    w.h("2.1   Mengapa SG derajat nol dan satu identik di pusat?")
    w.p(
        "Pasang yⱼ ≈ a + bj pada indeks simetris j = −r, …, r dengan bobot sama. Kuadrat galat S = Σ(yⱼ − a − bj)². Untuk p = 0, b = 0 sehingga ∂S/∂a = 0 memberi a = Σyⱼ/M. Untuk p = 1, persamaan normal pertama adalah Ma + bΣj = Σyⱼ. Simetri memberi Σj = 0."
    )
    w.eq("ŷ(0) = a = Σyⱼ/M          h[j] = 1/M")
    w.p(
        "Kemiringan b memengaruhi prediksi di luar pusat atau turunannya. Persamaan di atas memakai jendela simetris dan bobot seragam. Di tepi dengan evaluasi polinom satu sisi, kesetaraannya perlu diperiksa lagi."
    )
    w.h("2.2   Konvolusi linear melalui FFT")
    w.p(
        "Panjangkan x dan h dengan nol sampai L ≥ N + M − 1. Pilih pangkat dua terdekat yang memenuhi syarat. Kalikan rFFT kedua masukan per bin, lakukan irFFT dengan panjang L dan potong N + M − 1 nilai pertama. Batas L mencegah ekor berputar ke awal."
    )
    t = baca(p, "waktu_konvolusi")
    w.table(
        ["M", "Langsung (ms)", "FFT (ms)", "Galat maksimum"],
        [
            [int(r.M), fmt(r.langsung_ms, 4), fmt(r.FFT_ms, 4), f"{r.galat:.2e}"]
            for r in t.itertuples()
            if r.M in [5, 21, 31, 41, 51, 61, 101, 501]
        ],
        [0.55, 1.4, 1.3, 1.65],
    )
    menang = t[t.FFT_ms < t.langsung_ms]
    pesan = (
        "Pada kisi yang diuji, FFT pertama kali lebih cepat pada M = "
        + str(int(menang.M.iloc[0]))
        + "."
        if len(menang)
        else "Versi langsung lebih cepat di seluruh kisi uji."
    )
    w.p(
        "Masukan acak tetap sepanjang 4.096 titik. Waktu adalah median tujuh pengulangan, masing-masing delapan panggilan sesudah pemanasan. "
        + pesan
        + " Titik impas bergantung pada komputer dan implementasi langsung. Tabel lengkap tersedia di waktu_konvolusi.csv."
    )
    w.h("2.3   Studi pengganti dengan dua benda termal sintetis")
    w.p(
        "Untuk 50 pengamatan suhu, gunakan T(t) = 20 + 10[1 − exp(−t/τ)] °C. Pada t = τ, suhu mencapai 26,321 °C. Kurva pertama mencapai nilai itu pada detik ke-6 dan kurva kedua pada detik ke-18. Benda kedua memanas lebih lambat. Kedua konstanta ditetapkan dalam simulasi. Berkas contoh_termal_sintetis.csv memuat kedua kurva. Contoh ini terbatas pada ilustrasi respons termal."
    )

    w.page(
        "Bab 2 dan 3    /    Rekaman polimer",
        "Ambang perubahan dan komponen 1,5 siklus/jam",
    )
    w.h("2.4   Perbandingan ambang terhadap pola 80 titik")
    w.p(
        "Sinyal IDA1-S1 diturunkan dengan SG 9 titik, derajat 2, selang 30 detik. MAD turunan bernilai 0,325976 Ω/s. Puncak harus terpisah minimal 50 titik. Awal didekati dengan minimum lokal hingga delapan titik sebelum puncak."
    )
    w.p(
        "Sebagai acuan perkiraan, fase ditaksir dari 55 kanal lainnya. Turunannya dibagi MAD, dibatasi ke 0–10 dan diringkas dengan median antarkanal. Rerata terbesar menurut indeks modulo 80 jatuh pada fase 44, dengan indeks awal nol. Terbentuk 47 titik acuan. Pemasangan satu lawan satu memakai toleransi ±10 sampel atau ±5 menit."
    )
    t = baca(p, "ambang")
    w.table(
        ["Faktor", "Ambang (Ω/s)", "Deteksi", "Cocok", "Di luar", "Terlewat"],
        [
            [
                str(r.faktor) + " × MAD",
                fmt(r.ambang, 4),
                r.deteksi,
                r.cocok,
                r.di_luar,
                r.terlewat,
            ]
            for r in t.itertuples()
        ],
        [1.1, 1.25, 1, 1, 1, 1],
    )
    w.fig(
        p / "paparan.png",
        "Sinyal polimer dan turunan SG. Penanda pada sinyal menunjukkan kandidat untuk ambang 4 × MAD.",
        tinggi=7.5,
    )
    w.p(
        "Pada 3 × MAD, 30 kandidat cocok dan 17 acuan terlewat. Pada 6 × MAD, hanya 23 cocok dan 24 terlewat. Tidak ada kandidat di luar toleransi pada tiga ambang. Angka benar dan palsu di sini bersifat relatif terhadap kisi periodik yang ditaksir dari rekaman yang sama. Penilaian absolut memerlukan catatan waktu eksperimen."
    )
    w.h("3.2   Hubungan periode dan bin")
    w.eq("fs = 3.600/30 = 120 sampel/jam          Δf = 120/160 = 0,75 siklus/jam")
    w.p(
        "Satu siklus nominal berlangsung 80 × 30 detik atau 40 menit. Frekuensinya 1,5 siklus/jam, tepat pada bin k = 2 untuk panjang 160. Halaman berikut membandingkan perhitungan bin ini melalui Goertzel dan STFT."
    )

    w.page("Bab 3    /    Soal 3.1 dan 3.2", "Biaya DFT dan verifikasi Goertzel")
    w.h("3.1   Jumlah perkalian kompleks")
    w.p(
        "DFT langsung menghitung N hasil, tiap hasil memakai N suku. FFT radix-2 memakai log₂N tahap dengan N/2 operasi kupu-kupu per tahap. Hitungan berikut membebankan satu perkalian per operasi, termasuk faktor satu."
    )
    w.table(
        ["N", "DFT langsung N²", "FFT (N/2) log₂N", "Rasio DFT/FFT"],
        [
            ["512", "262.144", "2.304", "113,78"],
            ["4.096", "16.777.216", "24.576", "682,67"],
        ],
    )
    w.p(
        "Tabel 6.3 modul memberi 10,2 dan 6,5 ms untuk DFT 512 titik pada Python dan Rust. Untuk FFT 4.096 titik waktunya 0,49 dan 0,56 ms. Pembagian lintas baris memberi 20,82 dan 11,61 kali dengan panjang berbeda. Rasio teoretis pada tabel di atas mengasumsikan N sama. Biaya akses memori, perencanaan FFT dan pertukaran larik juga masuk waktu nyata."
    )
    w.h("3.2   Perbandingan amplitudo pada 183 jendela")
    w.p(
        "Kedua jalur memakai IDA1-S1, jendela Hann periodik sepanjang 160, langkah 20 titik dan pengurangan rerata per jendela. Hanya jendela lengkap dipakai. Jumlahnya 1 + (3.800 − 160)/20 = 183. Setiap pusat bergeser sepuluh menit."
    )
    w.eq("A₂ = 2 |X[2]| / Σw          sₙ = vₙ + 2 cos(2πk/N) sₙ₋₁ − sₙ₋₂")
    w.fig(
        p / "stft.png",
        "Goertzel dan baris STFT pada 1,5 siklus/jam bertumpuk. Garis putus-putus pada peta waktu–frekuensi menandai bin yang sama.",
        tinggi=7.8,
    )
    q = angka(p, "polimer")
    w.p(
        "Amplitudo tertinggi "
        + fmt(q["puncak"], 3)
        + " Ω. Selisih maksimum kedua jalur "
        + f"{q['galat']:.3e}"
        + " Ω. Goertzel sesuai untuk memantau satu bin. STFT memudahkan pembacaan frekuensi lain pada waktu yang sama. Nilai tiap jendela tersedia pada Goertzel_STFT.csv."
    )

    w.page(
        "Bab 3    /    Soal 3.3 dan 3.4", "Lebar pita campuran gas dan pengaruh jendela"
    )
    w.h("3.3   PSD Welch pada dua konsentrasi total ekstrem")
    w.p(
        "Jumlah Gas A dan Gas B terendah 75 dan tertinggi 350 pada skala data. Setiap total memuat tujuh komposisi × sepuluh kanal. Welch dihitung terpisah untuk tiap deret dengan Hann 512 titik, tumpang tindih 256 dan pengurangan rerata per segmen. Jarak bin 1/512 siklus/sampel."
    )
    w.fig(
        p / "welch.png",
        "Median dan rentang kuartil PSD dari 70 deret per total. Hasil individual ada di Welch_per_kanal.csv.",
        tinggi=5.3,
    )
    w.p(
        "B₉₅ adalah bin pertama yang mencakup 95% akumulasi daya positif sesudah DC dikeluarkan. Median B₉₅ naik dari 0,003906 ke 0,005859 siklus/sampel, tepat satu bin. Rentang berturut-turut 0,003906–0,007813 dan 0,003906–0,009766."
    )
    w.p(
        "Perubahan konsentrasi dapat mengubah kecepatan respons dan pemulihan sensor. Namun rentang bertumpang tindih, proporsi gas juga berubah, dan interval fisik belum diketahui. Data ini memberi indikasi deskriptif terbatas tentang ketergantungan lebar pita."
    )
    w.h("3.4   Studi pengganti pada tujuh komposisi pangan")
    w.p(
        "Percobaan memakai 420 rekaman pangan, delapan kanal MQ dan 60 titik pertama. Setelah pemusatan, saya membandingkan jendela persegi dengan Hann periodik. Fitur berupa amplitudo K bin positif pertama per kanal. Model k-NN dengan k = 5 memakai lima lipatan yang dipisah menurut nomor ulangan."
    )
    w.fig(
        p / "jendela_pangan.png",
        "Rerata akurasi dan satu simpangan baku antarlipatan pada data pangan.",
        tinggi=5.1,
    )
    w.p(
        "Pada K = 2, akurasi turun dari 60,95% menjadi 55,24% dengan Hann. Pada K = 30, nilainya 55,48% dan 46,90%. Hann menekan kontribusi ujung rekaman dan memperlebar lobus utama. Pada sinyal pendek, perubahan itu dapat mengurangi informasi pembeda. Kesimpulan ini hanya berlaku pada percobaan pangan."
    )

    w.page(
        "Bab 4    /    Soal 4.1 dan 4.2", "Perancangan Butterworth dan FIR lolos-pita"
    )
    w.h("4.1   Transformasi bilinear orde satu")
    w.p(
        "Mulai dari Hₐ(s) = Ωc/(s + Ωc), dengan T = 1/fs. Agar frekuensi digital tepat di fc, lakukan prewarping Ωc = (2/T) tan(πfc/fs). Substitusikan s = (2/T)(1 − z⁻¹)/(1 + z⁻¹), lalu kalikan pembilang dan penyebut dengan (1 + z⁻¹)T/2."
    )
    w.eq("K = tan(πfc/fs)          H(z) = K(1 + z⁻¹) / [(1 + K) + (K − 1)z⁻¹]")
    w.eq("b = [K, K] / (1 + K)          a = [1, (K − 1)/(1 + K)]")
    w.p(
        "Untuk fs = 100 Hz dan fc = 5 Hz, b = [0,136728736, 0,136728736] dan a = [1, −0,726542528]. Implementasi butter1 dibandingkan dengan scipy.signal.butter orde satu. Selisih maksimum pada pengujian berada di bawah 10⁻¹⁴. Gain DC satu dan pole 0,72654 berada di dalam lingkaran satuan."
    )
    w.h("4.2   Berapa jumlah tap minimum?")
    w.p(
        "Selang 30 detik memberi fs = 120 sampel/jam. Saya memilih FIR simetris berjendela Hamming, jumlah tap ganjil, dan normalisasi pada tengah pita. Program memeriksa M = 3, 5, … berurutan, menghitung respons tepat di 0,5 siklus/jam dan mensyaratkan |H| ≤ 0,01."
    )
    t = baca(p, "FIR_minimum")
    w.table(
        ["Desain", "Tap", "Redaman di 0,5", "Gain minimum 1–2", "Tunda"],
        [
            [
                r.desain,
                r.M,
                fmt(r.redaman) + " dB",
                fmt(r.min_dB, 3) + " dB",
                fmt(r.delay_menit, 1) + " mnt",
            ]
            for r in t.itertuples()
        ],
        [1, 0.7, 1.35, 1.5, 1],
    )
    w.fig(
        p / "fir_pita.png",
        "Titik hitam menandai syarat −40 dB. Arsiran menunjukkan pita 1–2 siklus/jam.",
        tinggi=5.8,
    )
    w.p(
        "Dengan batas nominal 1 dan 2, minimum keluarga ini 361 tap, tetapi tepi pita turut teredam. Jika seluruh pita harus datar dalam ±1 dB, saya memakai batas rancangan 0,75 dan 2,25 dan memperoleh 707 tap. Nilai minimum bergantung pada jendela, batas dan toleransi. Jendela sepanjang ini memerlukan rekaman kontinu karena melebihi satu blok 80 titik."
    )

    w.page(
        "Bab 4    /    Soal 4.3 dan 4.4", "Pencilan dan kondisi awal filter dua arah"
    )
    w.h("4.3   Hampel dengan skala dari beda pertama")
    w.p(
        "Gunakan G31 pada 20220419-siqingfunan-100ppm-1. Di setiap jendela sembilan titik, pusat pengganti tetap median sampel. Skala baru memakai delapan beda pertama lokal. Untuk gangguan bebas dengan varians σ², varians beda menjadi 2σ². Faktor √2 mengembalikan skala ke satuan simpangan baku asal."
    )
    w.eq("σ baru = 1,4826 MAD(Δx) / √2          ganti jika |xᵢ − median(x)| > 3σ baru")
    w.fig(
        p / "hampel.png",
        "Perbandingan pada sekitar indeks 123, dihitung mulai nol. Perubahan cepat di sekitar lembah memengaruhi ambang awal.",
        tinggi=4.7,
    )
    w.table(
        ["Pemeriksaan", "MAD sinyal", "MAD beda pertama"],
        [
            ["Keluaran indeks 123", "68,817", "675,354"],
            ["Jumlah penggantian, indeks 3–242", "18", "39"],
        ],
        [2.65, 1.2, 1.6],
    )
    w.p(
        "Pencilan sasaran terhapus karena nilai 68,817 diganti median 675,354. Metode baru mengganti 21 titik lebih banyak. Periksa perubahan di sekitar tepi nyata pada Hampel_G31.csv."
    )
    w.h("4.4   Uji maju dan mundur dengan masukan konstan")
    w.p(
        "Gunakan 120 sampel bernilai 5 dan Butterworth soal 4.1. Terapkan lfilter ke depan lalu ke belakang tanpa padding. Jalur pertama memakai keadaan nol pada kedua arah. Jalur kedua mengalikan lfilter_zi dengan nilai pertama masukan pada masing-masing arah."
    )
    t = baca(p, "kondisi_awal").iloc[[0, 1, 10, 60, 119]]
    w.table(
        ["Indeks", "Masukan", "Keadaan nol", "Keadaan tunak"],
        [[int(r.n), 5, fmt(r.zi_nol, 6), fmt(r.zi_tunak, 6)] for r in t.itertuples()],
    )
    w.p(
        "Keadaan nol mengasumsikan riwayat awal yang tidak cocok dengan sinyal konstan. Keadaan tunak sudah sesuai dengan gain DC satu, sehingga keluaran tetap lima hingga presisi numerik. Jalur tunak juga cocok dengan filtfilt tanpa padding. Perbandingan mengisolasi pengaruh inisialisasi."
    )

    w.page(
        "Bab 5    /    Soal 5.1 dan 5.2", "Pemisahan ulangan dan koreksi antarperiode"
    )
    w.h("5.1   Klasifikasi campuran daging")
    w.p(
        "Terdapat tujuh komposisi dengan 60 ulangan per kelas. Dari 420 berkas, 300 memuat 60 titik dan 120 memuat 120 titik. Agar durasinya sebanding menurut indeks, percobaan memakai 60 pengamatan pertama dan delapan kanal MQ. Modul mencantumkan selang nominal 2 detik. Luas dan kemiringan di sini memakai indeks sampel."
    )
    w.p(
        "Setiap kanal menyumbang rerata, perubahan maksimum dan minimum terhadap rerata lima titik awal, luas perubahan dengan aturan trapesium dan gradien maksimum. Totalnya 40 fitur. SG11 memakai orde dua. Standardisasi dipasang di setiap data latih. Modelnya k-NN dengan k = 5 dan LDA dengan penyusutan otomatis."
    )
    t = baca(p, "klasifikasi_pangan")
    rows = []
    for (fitur, model), g in t.groupby(["fitur", "model"]):
        row = [fitur, model]
        for sk in ["Acak", "Ulangan"]:
            v = 100 * g[g.skema == sk].akurasi
            row.append(fmt(v.mean()) + " ± " + fmt(v.std()))
        rows.append(row)
    w.table(
        ["Masukan", "Model", "Acak berstrata (%)", "Kelompok ulangan (%)"],
        rows,
        [1, 1, 1.65, 1.9],
        10,
        (0, 1),
    )
    w.note(
        "Rerata ± simpangan baku sampel untuk lima lipatan. Dalam GroupKFold, semua kelas dengan nomor ulangan yang sama berpindah bersama. Setiap lipatan menguji 84 berkas."
    )
    w.p(
        "Pada data asli, pemisahan ulangan menaikkan akurasi LDA sebesar 1,67 poin persentase. Arah perubahan dipengaruhi pembagian data. Nomor ulangan hanya proksi keterkaitan eksperimen. Untuk menaksir generalisasi antarhari, simpan identitas hari dan batch saat pengukuran."
    )
    w.h("5.2   Koreksi drift memakai tetrahidrofuran (THF)")
    q = angka(p, "kalibrasi")
    w.p(
        "Audit menandai 69 salinan identik dan empat berkas dengan sedikitnya sepuluh nilai beruntun ≤ −4.999 pada satu kanal. Setelah penyaringan gabungan termasuk kriteria 1.1, panjang dan nilai berhingga, tersisa 344 berkas. Kategori tersebut dapat bertumpang tindih."
    )
    w.p(
        "Filter median 5 dan SG11 mendahului fitur rerata simpangan absolut pada indeks 120–539 terhadap median indeks 5–119. LDA dilatih pada 138 berkas Desember–Januari. Empat belas acuan THF April–Mei mengalibrasi pengali tiap kanal g = rerata THF awal / rerata THF baru. Pengujian memakai 192 berkas periode baru di luar acuan."
    )
    w.table(
        ["Perlakuan pada periode baru", "Benar / 192", "Akurasi"],
        [
            [nama, str(v) + " / 192", fmt(100 * v / 192) + "%"]
            for nama, v in [
                ("Tanpa koreksi", q["benar_awal"]),
                ("Rasio rerata seluruh acuan", q["benar_akhir"]),
                ("Rasio dengan bobot dosis sama", q["benar_seimbang"]),
            ]
        ],
        [3, 1.2, 1],
    )
    w.p(
        "Koreksi mengurangi sebagian pergeseran. Perbedaan offset atau respons yang bergantung pada jenis bahan masih dapat tersisa. Acuan berlabel pada periode baru merupakan kebutuhan kalibrasi metode ini."
    )

    w.page(
        "Bab 5    /    Soal 5.3 dan 5.4",
        "Turunan terhadap tegangan dan regresi konsentrasi",
    )
    w.h("5.3   Modulasi termal bertingkat")
    w.p(
        "Sebanyak 99 sampel mewakili 11 kelas dengan sembilan ulangan per kelas. Setiap baris diubah menjadi 30 kurva × 15 tegangan, dari 2,6 sampai 5,4 V dengan langkah 0,2 V. Turunan dihitung sepanjang tegangan di masing-masing sensor menggunakan SG lima titik, polinom derajat dua dan turunan orde satu. Tepi dievaluasi dari polinom lokal."
    )
    w.eq("Pada interior, dR/dV ≈ [−2R₋₂ − R₋₁ + R₊₁ + 2R₊₂] / (10 ΔV)")
    t = baca(p, "OB_LDA")
    w.table(
        ["Fitur", "Dimensi", "Lipatan", "Akurasi ± SD (%)"],
        [
            [
                nama.replace("_", " "),
                450,
                9,
                fmt(100 * g.akurasi.mean()) + " ± " + fmt(100 * g.akurasi.std()),
            ]
            for nama, g in t.groupby("fitur")
        ],
        [1.4, 1, 1, 1.5],
    )
    w.p(
        "Validasi berstrata sembilan lipatan menguji satu sampel setiap kelas per putaran. Standardisasi dan LDA dengan penyusutan hanya menggunakan data latih. Kedua representasi mengklasifikasikan semua 99 sampel dengan benar. Turunan mengurangi pengaruh offset konstan, tetapi juga dapat memperbesar gangguan. Pada pembagian ini akurasi sudah mencapai batas atas."
    )
    w.h("5.4   Fitur puncak dan rancangan regresi logaritmik")
    w.p(
        "Arsip polimer memuat 3.800 baris dan 56 kanal. Dengan titik awal indeks nol, terdapat 47 blok penuh sepanjang 80 dan sisa 40 titik. Untuk tiap kanal, pendekatan awal R₀ adalah rerata lima titik pertama blok. Hitung puncak maksimum (R − R₀)/R₀. Hasilnya tersedia pada puncak_47_blok.csv. Blok sisa dikeluarkan dari tabel fitur penuh."
    )
    if not (p / "regresi_uap.csv").exists():
        w.p(
            "Indeks awal blok mengikuti posisi baris. Fase 44 pada soal 2.4 juga hanya perkiraan. Lembar data yang tersedia belum memetakan setiap awal paparan ke jenis uap dan konsentrasinya. Karena itu nilai target, RMSE dan R² empiris masih menunggu peta eksperimen."
        )
    w.p(
        "Kolom yang dibutuhkan adalah awal (indeks mulai nol), uap dan konsentrasi_persen. Gunakan format_peta_paparan.csv dan koreksi awal agar lima sampel pertama benar-benar mewakili dasar. Saat peta tersedia, jalankan ulang dengan opsi --peta-uap. Program mengambil ulang jendela dari indeks yang diberikan."
    )
    w.eq(
        "ŷ = β₀ + Σⱼ βⱼ pⱼ          y = log₁₀(c dalam persen)          ĉ = 10 pangkat ŷ"
    )
    w.p(
        "Untuk setiap jenis uap, tahan satu tingkat konsentrasi beserta seluruh ulangannya. Di dalam lipatan latih, pilih lima kanal dengan skor F regresi tertinggi, standardisasi dan latih ridge dengan α = 1. Hitung RMSE dan R² gabungan prediksi di luar data latih pada skala log."
    )
    if (p / "regresi_uap.csv").exists():
        t = baca(p, "regresi_uap").drop_duplicates("uap")
        w.table(
            ["Uap", "RMSE log", "R²"],
            [[r.uap, fmt(r.RMSE, 4), fmt(r.R2, 4)] for r in t.itertuples()],
        )
        w.note("Prediksi per paparan tersedia pada regresi_uap.csv.")

    w.page("Bab 6    /    Soal 6.1–6.4", "Implementasi Python, Rust dan Qt Quick")
    w.h("6.1   Filter bandstop FIR")
    w.p(
        "Untuk panjang ganjil, bentuk kernel lolos-pita dari selisih dua sinc lolos-rendah berjendela Hamming. Kurangkan dari impuls pusat, lalu normalisasi jumlah koefisien ke satu. Python menggunakan firwin dan Rust menghitung koefisien secara langsung. Opsi Bandstop terdaftar di Main.qml. Uji membandingkan koefisien dan keluaran terpusat pada 5, 21 dan 101 tap, serta redaman di tengah pita untuk 101 tap."
    )
    w.h("6.2   Biaya konversi PyO3")
    t = baca(p, "waktu_PyO3")
    w.table(
        ["Operasi", "Python¹", "NumPy", "Rust Vec", "Rust array"],
        [
            [
                r.operasi,
                *[fmt(v, 4) for v in [r.Python_ms, r.NumPy_ms, r.Vec_ms, r.array_ms]],
            ]
            for r in t.itertuples()
        ],
        [1.25, 1, 1, 1, 1],
    )
    w.note(
        "Milidetik per panggilan untuk N = 4.096 dan M = 101. ¹Konvolusi Python memakai pergeseran tervektor. FFT Python memanggil NumPy. Waktu dapat berubah menurut komputer."
    )
    for r in t.itertuples():
        w.p(
            r.operasi
            + " memberi rasio waktu Vec/array "
            + fmt(r.Vec_ms / r.array_ms)
            + " dan NumPy/array "
            + fmt(r.NumPy_ms / r.array_ms)
            + ". Pada pengukuran ini jalur array Rust "
            + ("lebih cepat" if r.array_ms < r.NumPy_ms else "lebih lambat")
            + " daripada fungsi NumPy untuk operasi tersebut."
        )
    w.p(
        "PyReadonlyArray1 meminjam masukan float64 kontigu. Jalur Vec dipertahankan sebagai pembanding. Persiapan FFT, alokasi dan pengembalian vektor ke Python tetap memerlukan waktu."
    )
    w.h("6.3   Ekspor sinyal dan 6.4   Spektrogram")
    w.p(
        "Tombol Ekspor CSV memanggil saveCsv(path) untuk menulis menit, asli dan filter melalui mesin aktif. Program menulis ke berkas sementara sebelum mengganti tujuan. Uji GUI membandingkan seluruh 2.220 baris hasil ekspor Python dan Rust untuk MQ135 MA21."
    )
    w.p(
        "Panel keempat menampilkan STFT dari backend Python untuk kedua pilihan mesin. Hann 256, langkah 32, penghilangan tren dan skala dB diterapkan bersama. QML menangani pilihan dan gambar. Pembagian ini menjaga parameter konsisten dan membuat perhitungan dapat diuji tanpa antarmuka."
    )
    w.note(
        "Kode merupakan implementasi mandiri dengan antarmuka bersama PySide6 dan PyO3. Repositori pendamping untuk fork resmi belum tersedia. Tampilan dan validasi lengkap ada pada laporan P1. Log uji tersedia di hasil/bukti."
    )
    w.h("Rujukan")
    w.note(
        M2
        + " Soal pada hlm. cetak 4, 10, 15, 20–21, 25 dan 31. Data diperoleh dari Datasets.zip beserta dokumentasinya."
    )
    w.note(
        "Savitzky, A., dan Golay, M. J. E. (1964). Analytical Chemistry, 36, 1627–1639. DOI 10.1021/ac60214a047. Welch, P. D. (1967). IEEE Transactions on Audio and Electroacoustics, 15, 70–73. DOI 10.1109/TAU.1967.1161901."
    )
    w.save(out / "Modul_2_Latihan.docx")
