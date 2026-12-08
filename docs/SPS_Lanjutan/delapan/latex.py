"""Bangun proyek LaTeX mandiri. Edit main.tex langsung atau ubah teks di sini."""

import json, shutil
import pandas as pd
from enose_sps.tampilan import plt, gambar


def fmt(v, k=3):
    return f"{v:,.{k}f}".translate(str.maketrans(",.", ".,"))


def tex(t):
    return (
        str(t)
        .replace("_", r"\_")
        .replace("₃", "$_3$")
        .replace("₂", "$_2$")
        .replace("%", r"\%")
        .replace("–", "--")
        .replace("·", r"$\cdot$")
    )


BAHAS = {
    1: r"""Segmen pertama memuat 483 pengamatan. Lonjakan besar membuat RMS perubahan mencapai 38,08 satuan kolom. Rerata bergerak menyebarkan nilai ekstrem ke titik tetangga. Karena itu pemeriksaan batas alat dan salinan berkas perlu mendahului perbandingan antarpercobaan. Audit lanjutan menemukan 69 salinan identik dengan membandingkan isi berkas. Di sini salinan tetap dihitung agar jumlahnya dapat dicocokkan dengan tugas awal.

Puncak berada pada bin positif pertama. Hanya satu panjang gelombang dengan frekuensi itu yang muat dalam rekaman. Tren sepanjang segmen juga dapat menghasilkan pola tersebut.""",
    2: r"""Pada potongan pertama, rasio kekasaran MQ135 sebesar 0,207. Artinya, simpangan baku perubahan antarmenit tinggal sekitar seperlima nilai awal. Sinyal masih memperlihatkan penurunan besar pada awal pencatatan dan fluktuasi yang lebih singkat di bagian tengah.

Puncak pertama mewakili skala sepanjang 2.220 menit. Penurunan awal dapat menyumbang energi pada frekuensi itu. Pengujian waktu perubahan kelas memerlukan semua potongan dan label yang sesuai. Laporan proyek P1 menguji pertanyaan ini dengan menahan satu potongan utuh pada setiap lipatan.""",
    4: r"""Pada contoh apel, jarak bin sebesar $1/156$ siklus per pengamatan. Puncak terletak pada bin keempat, setara dengan pola sepanjang sekitar 39 pengamatan. Durasi 39 pengamatan dapat berubah antarsesi.

Sebagai pemeriksaan terpisah, kanal MQ4 pada objek apple1 memiliki selang 64 sampai 258.948 detik. Untuk menaksir frekuensi dalam Hz, pisahkan sesi pada jeda panjang, lalu bentuk kisi waktu teratur di dalam setiap sesi. Berkas NIR memuat enam komponen. Masing-masing dianalisis sebagai kanal tersendiri.""",
    5: r"""Sebanyak 3.800 baris terbagi menjadi 47 blok penuh dan satu sisa 40 titik. Pada blok penuh, durasi nominal $N\Delta=2.400$ detik sehingga jarak bin setara dengan 1,5 siklus per jam. Puncak contoh persis berada pada bin tersebut. Pilihan panjang blok ikut menentukan posisi frekuensi yang tersedia.

Analisis lanjutan pada rekaman kontinu memakai jendela 160 titik agar komponen yang sama dapat diperiksa pada bin kedua. Pemetaan jenis uap dan konsentrasi memerlukan indeks awal paparan yang terverifikasi.""",
    6: r"""Setiap kondisi memiliki 1.501 pengamatan. Contoh pada kondisi pertama menunjukkan perubahan kecil dalam satuan asli fitur pertama. Median rasio kekasaran seluruh kanal mencapai 0,944. Banyak deret berubah cukup lambat sehingga rerata tujuh titik hanya sedikit mengubah variasi antartitik.

Perbedaan rasio contoh terhadap median menjelaskan perlunya melihat seluruh deret. Untuk membandingkan kondisi, pertahankan urutan internal tiap blok dan nyatakan frekuensi per pengamatan. Penggabungan dua kondisi akan menambah lompatan buatan pada batasnya.""",
    7: r"""Setiap sampel memuat 30 kurva, masing-masing sepanjang 15 tingkat tegangan. MA7 memakai hampir separuh titik pada satu kurva. Perataan ini dapat mengecilkan perubahan lokal terhadap tegangan, terutama di dekat ujung rentang tempat jendela menjadi asimetris.

Jarak bin $1/(15\times0{,}2)=0{,}3333$ siklus/V. Spektrum satu sisi hanya mempunyai delapan bin termasuk DC. Dengan jumlah titik sekecil ini, kemiringan lokal terhadap tegangan juga layak diperiksa melalui turunan Savitzky--Golay seperti pada latihan Modul 2.""",
    8: r"""Kanal MQ2 contoh hanya bergerak dari 193 hingga 197 satuan berkas. MA7 menghasilkan angka pecahan di antara tingkat diskret itu. Pecahan tersebut berasal dari perataan. Resolusi instrumen tetap mengikuti pengukuran awal.

Modul 2 mencantumkan interval nominal 2 detik. Agar konsisten dengan tugas awal, grafik memakai urutan pengamatan. Arsip berisi 300 berkas sepanjang 60 titik dan 120 berkas sepanjang 120 titik. Jarak bin masing-masing $1/60$ dan $1/120$ siklus per pengamatan. Untuk membandingkan fitur klasifikasi, latihan Modul 2 mengambil 60 pengamatan pertama dari setiap berkas dan memisahkan nomor ulangan antarlipatan.""",
}
AWAL = r"""\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern,amsmath,booktabs,graphicx,xcolor,fancyhdr}
\usepackage[left=23mm,right=23mm,top=23mm,bottom=23mm,headheight=15pt]{geometry}
\definecolor{laut}{HTML}{07665F}
\definecolor{tinta}{HTML}{173448}
\definecolor{abu}{HTML}{486071}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\sffamily\color{laut}SISTEM PENGOLAHAN SINYAL}
\fancyhead[R]{\small\sffamily Teknik Instrumentasi \enspace / \enspace ITS}
\fancyfoot[L]{\small\sffamily Muhammad Afin Nur Hilal \enspace / \enspace 2042251110}
\fancyfoot[R]{\sffamily\thepage}
\setlength{\parindent}{0pt}\setlength{\parskip}{6pt}
\renewcommand{\arraystretch}{1.22}\linespread{1.10}
\setlength{\emergencystretch}{2em}
\newcommand{\judul}[2]{{\sffamily\bfseries\color{laut}\small #1\par}
{\sffamily\bfseries\color{tinta}\LARGE #2\par}}
\newcommand{\sub}[1]{\par\medskip{\sffamily\bfseries\large\color{tinta}#1\par}}
\newcommand{\ket}[1]{{\small\color{abu}#1\par}}
\newcommand{\grafik}[2]{\par\begin{center}\includegraphics[width=0.94\linewidth]{gambar/#1.png}\end{center}\vspace{-1ex}\ket{#2}}
\begin{document}
\judul{LAPORAN INDIVIDU \enspace / \enspace 2026}{Penyaringan dan analisis spektrum\\pada delapan dataset sensor}
\textbf{Muhammad Afin Nur Hilal} \enspace / \enspace NRP 2042251110\\
Departemen Teknik Instrumentasi, Fakultas Vokasi\\
Institut Teknologi Sepuluh Nopember, Surabaya\\
Mata kuliah Sistem Pengolahan Sinyal \enspace / \enspace Ahmad Radhy, S.Si., M.Si.
\sub{Ringkasan}
Pengolahan ini menguji seberapa jauh rerata bergerak tujuh titik (MA7) mengubah variasi antarpengamatan. Spektrum amplitudo menunjukkan komponen yang masih terlihat sesudah perataan. Sumbu pengamatan berbeda antarberkas, sehingga satuan frekuensi mengikuti waktu, urutan pengamatan, atau tegangan pemanas.

Inventaris awal mencakup delapan dataset. Analisis numerik mencakup tujuh dataset dengan 47.209 deret kanal. Untuk dataset 03, laporan menyajikan inventaris. Pada deret yang dapat dinilai, median rasio kekasaran antar-dataset berkisar dari 0,174 pada buah dan sayur hingga 0,944 pada campuran gas. Pengaruh MA7 bergantung pada pola sinyal dan jarak antartitik.
\sub{Cakupan berkas sumber}
\begin{center}\small
\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrrrr@{}}
\toprule No. & Dataset & Berkas & Blok & Baris & Nilai sensor\\\midrule
@@INVENTARIS@@
\midrule & \textbf{Jumlah} & 884 & 2.098 & 870.408 & 30.336.283\\\bottomrule
\end{tabular*}\end{center}
\ket{Tabel 1. Inventaris mengikuti ringkasan tugas awal. Satu baris dapat memuat beberapa kanal. Satu blok dapat berupa segmen, lembar kerja, spesimen, atau satu rekaman utuh.}
\sub{Pertanyaan analisis}
Bagaimana MA7 memengaruhi kekasaran sinyal, berapa frekuensi bin terkuat pada contoh tiap dataset, dan sejauh mana satuannya mendukung penafsiran fisik? Grafik memakai rekaman yang sama dengan tugas awal agar hasil dapat diperiksa kembali.
\newpage
\judul{METODE}{Dari rekaman ke spektrum satu sisi}
\sub{Pemisahan data dan rerata bergerak}
Setiap kanal diproses dalam rekamannya sendiri. Untuk $x[0],\ldots,x[N-1]$, tentukan $a=\max(0,n-3)$ dan $b=\min(N-1,n+3)$. Nilai keluaran adalah
\[
 y[n]=\frac{1}{b-a+1}\sum_{j=a}^{b} x[j].
\]
Pada indeks pertama dengan $N\ge4$, keluaran memakai empat titik. Di tengah, MA7 memerlukan tiga titik mendatang. Implementasi daring yang mempertahankan penempatan terpusat harus menunggu tiga interval. Prosedur ini menjaga panjang keluaran. Praktikum Modul 1 memakai interior valid, sedangkan proyek P1 memakai refleksi tepi.
\sub{Ukuran perubahan}
\[
 E=\sqrt{\frac{1}{N}\sum_{n=0}^{N-1}(y[n]-x[n])^2},\qquad
 Q=\frac{\operatorname{SD}(\Delta y)}{\operatorname{SD}(\Delta x)},\quad
 \Delta x[n]=x[n]-x[n-1].
\]
$E$ adalah RMS perubahan dalam satuan kanal. $Q$ tidak berdimensi. Jika $Q=0{,}2$, simpangan baku beda pertama turun 80\%. Perubahan dapat mencakup derau dan bagian respons yang memang berubah cepat. Median hanya memakai $N\ge3$ dan penyebut di atas $10^{-12}$ dalam satuan berkas.
\sub{Pemusatan, Hann simetris, dan FFT}
Dengan langkah sumbu $\Delta$, rerata $\bar y$ dan bobot $w[n]$, gunakan
\begin{align*}
 w[n]&=\tfrac12-\tfrac12\cos(2\pi n/(N-1)),\\
 X[k]&=\sum_{n=0}^{N-1}(y[n]-\bar y)w[n]\,e^{-2\pi i kn/N},\\
 f_k&=\frac{k}{N\Delta},\qquad A_k=c_k\frac{|X[k]|}{\sum_n w[n]},\quad 0\le k\le\lfloor N/2\rfloor .
\end{align*}
Faktor $c_k=1$ untuk DC dan Nyquist pada panjang genap. Bin lain memakai $c_k=2$. Pengurangan rerata mendahului pembobotan, sehingga DC sesudah jendela dapat tersisa. Puncak adalah bin positif dengan amplitudo terbesar. Pada kurva konstan, puncak dibiarkan kosong.
\sub{Rekaman pendek}
Sebanyak 25 segmen kalibrasi berisi satu titik dan 10 kelompok NIR berisi dua titik. MA tetap tersedia. FFT menggunakan minimal tiga titik agar jumlah bobot Hann positif. Rekaman sangat pendek memerlukan kehati-hatian karena hanya sedikit bin yang tersedia.
"""
ARSIP = r"""\newpage
\judul{DATASET 03 \enspace / \enspace INVENTARIS}{Rekaman sensor MOX}
Bagian ini mendokumentasikan ukuran data yang tercatat dalam ringkasan tugas awal. Angka pada tabel dipakai untuk memeriksa konsistensi jumlah berkas dan baris dalam arsip delapan dataset.
\begin{center}
\begin{tabular*}{0.8\linewidth}{@{\extracolsep{\fill}}lr@{}}
\toprule Besaran inventaris & Jumlah\\\midrule
Berkas pengukuran & 1\\Rekaman & 420\\Deret kanal & 2.940\\Baris sinyal & 126.000\\Nilai sensor & 882.000\\\bottomrule
\end{tabular*}\end{center}
\ket{Tabel 2. Cakupan entri 03 menurut ringkasan arsip terdahulu.}
\sub{Rekonsiliasi cakupan}
\begin{center}
\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lrrr@{}}
\toprule Cakupan & Rekaman & Deret & Nilai\\\midrule
Tujuh dataset dengan grafik & 1.678 & 47.209 & 29.454.283\\
Entri inventaris 03 & 420 & 2.940 & 882.000\\
Seluruh arsip & 2.098 & 50.149 & 30.336.283\\\bottomrule
\end{tabular*}\end{center}
Jumlah deret menyatakan banyaknya pasangan rekaman dan kanal. Angka ini membedakan satu rekaman multikanal dari sejumlah pengukuran yang benar-benar berdiri sendiri. Statistik per deret pada halaman perbandingan menggunakan tujuh dataset yang memiliki grafik.
\sub{Cara menelusuri tabel}
Buka menu \textit{Ikhtisar 8 dataset} di dashboard untuk melihat inventaris dan mengunduh CSV. Nomor rekaman dimulai lagi dari R0001 pada setiap dataset. Gunakan gabungan nomor dataset, nomor rekaman dan nama kanal untuk menelusuri setiap grafik ke tabel statistik.
"""
AKHIR = r"""\newpage
\judul{PERBANDINGAN}{Pengaruh MA7 pada seluruh deret yang dapat dinilai}
\grafik{rasio}{Gambar 8. Titik menunjukkan median rasio kekasaran. Garis menunjukkan kuartil pertama hingga ketiga. Garis putus-putus menandai rasio satu. Rentang ini menggambarkan variasi antarderet.}
\begin{center}\small\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lrrrr@{}}
\toprule Dataset & Deret terukur & Kuartil 1 & Median & Kuartil 3\\\midrule
@@HASIL@@
\bottomrule\end{tabular*}\end{center}
\ket{Tabel 3. Setiap deret mempunyai bobot yang sama. Salinan yang tercatat pada inventaris kalibrasi ikut masuk.}
\sub{Mengapa hasilnya berbeda?}
Pada buah dan sayur, median 0,174 menunjukkan penurunan besar pada variasi antarindeks. Pada campuran gas, median 0,944 berarti banyak deret mempertahankan sebagian besar variasi beda pertama. Satu nilai MA7 di tengah rekaman mencakup tujuh pengamatan berjarak satu menit pada daging sapi, tetapi tujuh posisi tegangan pada modulasi termal. Karena itu lebar jendela yang sama memiliki arti fisik berbeda.

Pada beberapa contoh puncak jatuh pada bin pertama. Tren atau respons lambat sepanjang rekaman dapat menghasilkan puncak serupa. Untuk menyimpulkan periodisitas diperlukan beberapa pengulangan pola serta sumbu yang terkalibrasi.
\newpage
\judul{PENUTUP}{Kesimpulan dan pemeriksaan hasil}
\sub{Kesimpulan}
MA7 menurunkan median kekasaran pada ketujuh dataset yang dianalisis. Penurunan paling kecil terjadi pada campuran gas. Bila tujuan utamanya mempertahankan perubahan kelas, mutu filter perlu diuji terhadap waktu transisi. Pada kasus sapi, proyek P1 memperoleh MAE 141,64 menit untuk sinyal asli dan 147,53 menit untuk MA21 pada 12 potongan uji. Kurva yang lebih halus masih dapat memberi galat waktu lebih besar.

Frekuensi dinyatakan dalam Hz hanya jika selang detik diketahui dan seragam. Data sapi menggunakan siklus per menit, data modulasi termal menggunakan siklus per volt, dan data berindeks pengamatan menggunakan siklus per pengamatan. Konversi antarunit memerlukan informasi sumbu yang sesuai.
\sub{Pemeriksaan terhadap tugas sebelumnya}
Tujuh pasang tabel contoh pada proyek Rust--Python terdahulu menjadi acuan. Program memeriksa posisi, sinyal asli, keluaran MA7, indeks bin, frekuensi, dan amplitudo. Seluruh 14 tabel memenuhi toleransi absolut $10^{-8}$ ditambah toleransi relatif $2\times10^{-9}$ kali besar nilai acuan. Pembulatan CSV turut memengaruhi selisih.

Buka \texttt{Dashboard.html} untuk memilih rekaman dan kanal. Gunakan MA7 untuk mencocokkan angka laporan. Mengubah lebar jendela menghitung ulang kurva dan spektrumnya. Tabel \texttt{statistik\_per\_deret.csv} memuat hasil MA7. Berkas \texttt{uji\_acuan.csv} mencatat galat terhadap tabel contoh.
\sub{Sumber data dan pustaka}
\small
[1] Radhy, A. (2026). \textit{Sistem Pengolahan Sinyal: Kombinasi sinyal, konvolusi, dan DFT}. Teknik Instrumentasi, ITS. Slide 127--154.

[2] Radhy, A. \textit{Pengolahan Sinyal Electronic Nose}. Modul ajar lanjutan SPS, Teknik Instrumentasi, ITS. Bab 1--5 dan 7.

[3] Arsip praktikum \texttt{Datasets.zip} beserta dokumentasi tiap kelompok data. Penomoran mengikuti ringkasan dalam proyek awal \texttt{Proyek\_Sensor\_Rust\_Python.zip}.

[4] Harris, F. J. (1978). On the use of windows for harmonic analysis with the discrete Fourier transform. \textit{Proceedings of the IEEE}, 66(1), 51--83. DOI 10.1109/PROC.1978.10837.

[5] Wijaya, D. R., Sarno, R., Zulaika, E., dan Afianti, F. (2022). Electronic nose homogeneous data sets for beef quality classification and microbial population prediction. \textit{BMC Research Notes}, 15, 237. DOI 10.1186/s13104-022-06126-9.
\end{document}
"""


def run(p, tujuan):
    g = tujuan / "gambar"
    g.mkdir(parents=True, exist_ok=True)
    katalog = json.loads((p / "katalog.json").read_text(encoding="utf8"))
    s = pd.read_csv(p / "statistik_per_deret.csv")
    inv = []
    hasil = []
    bab = []
    nomor = 0
    fig, ax = plt.subplots(figsize=(8.7, 3.4))
    nama = []
    for d in katalog:
        i = d["id"]
        judul = tex(d["nama"])
        inv.append(
            f"{i:02} & {judul} & "
            + " & ".join(fmt(d[k], 0) for k in ["berkas", "rekaman", "baris", "nilai"])
            + r"\\"
        )
        if i == 3:
            bab.append(ARSIP)
            continue
        q = s[s.dataset == i]
        a = q[(q.id == d["pilih"]) & (q.kanal == d["kanal"])].iloc[0]
        l, m, h = q.rasio.quantile([0.25, 0.5, 0.75])
        ax.plot([l, h], [nomor] * 2, color="#62aaa1", lw=4)
        ax.scatter([m], [nomor], s=48, c="#18384c", zorder=3)
        nama.append(d["nama"])
        nomor += 1
        hasil.append(
            judul
            + " & "
            + fmt(q.rasio.count(), 0)
            + " & "
            + " & ".join(fmt(v) for v in (l, m, h))
            + r"\\"
        )
        shutil.copyfile(p / f"data_{i}.png", g / f"data_{i}.png")
        bab.append(
            r"\newpage"
            + "\n"
            + r"\judul{DATASET "
            + f"{i:02}"
            + "}{"
            + judul
            + "}\n"
            + tex(d["catatan"])
            + "\n\n"
            + r"\textbf{Rekaman contoh} \enspace "
            + tex(a.id + " / " + a.bagian + " / " + a.kanal)
            + "\n"
            + r"\grafik{data_"
            + str(i)
            + "}{Gambar "
            + str(nomor)
            + ". Sinyal asli dan MA7 pada "
            + fmt(a.n, 0)
            + " titik, diikuti spektrum amplitudo keluaran hingga bin terakhir.}\n"
            + r"\begin{center}\small\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}rrrrr@{}}\toprule RMS perubahan & Rasio $Q$ & Jarak bin & Puncak non-DC & Amplitudo\\\midrule "
            + " & ".join(
                fmt(v, k)
                for v, k in [
                    (a.rms, 6),
                    (a.rasio, 4),
                    (a.df, 8),
                    (a.f_puncak, 8),
                    (a.amplitudo, 6),
                ]
            )
            + r"\\\bottomrule\end{tabular*}\end{center}\ket{Frekuensi dalam "
            + d["unit"]
            + r". RMS dan amplitudo mengikuti satuan kanal.}"
            + "\n"
            + r"\sub{Pembahasan}"
            + "\n"
            + BAHAS[i]
        )
    ax.axvline(1, ls="--", color="#6b7880")
    ax.set_yticks(range(len(nama)), nama)
    ax.invert_yaxis()
    ax.set(xlabel="Rasio kekasaran MA7", xlim=(0, 1.05))
    gambar(fig, g / "rasio.png")
    teks = (
        AWAL.replace("@@INVENTARIS@@", "\n".join(inv))
        + "\n"
        + "\n".join(bab)
        + "\n"
        + AKHIR.replace("@@HASIL@@", "\n".join(hasil))
    )
    (tujuan / "main.tex").write_text(teks, encoding="utf8")
