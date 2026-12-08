"""P1. Validasi seluruh potongan secara bergiliran. Analisis luring untuk rekaman lengkap."""

import numpy as np
import pandas as pd
from scipy import signal
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import f1_score, confusion_matrix
from .data import MQ
from .dsp import kernel, centered
from .tampilan import plt, gambar, simpan, csv, BIRU, ABU

FILTER = {
    "Mentah": ("Mentah", 1),
    "MA5": ("MA", 5),
    "MA21": ("MA", 21),
    "MA51": ("MA", 51),
    "SG21": ("SG", 21),
}
TRANSISI = ["1 ke 2", "2 ke 3", "3 ke 4"]


def urutan(skor):
    """Lintasan bernilai terbesar. Keadaan awal 1, akhir 4, tiap langkah tetap atau naik satu."""
    n, k = skor.shape
    if n < k or not np.isfinite(skor).all():
        raise ValueError("Skor tidak valid untuk segmentasi.")
    total = np.full(k, -np.inf)
    total[0] = skor[0, 0]
    naik = np.zeros((n, k), bool)
    for i in range(1, n):
        sebelum = np.r_[-np.inf, total[:-1]]
        naik[i] = sebelum > total
        total = np.maximum(sebelum, total) + skor[i]
    kelas = np.empty(n, dtype=int)
    kelas[-1] = k - 1
    for i in range(n - 1, 0, -1):
        kelas[i - 1] = kelas[i] - int(naik[i, kelas[i]])
    return kelas + 1


def batas(y, menit):
    idx = np.flatnonzero(np.diff(y) != 0) + 1
    if len(idx) != 3 or not np.array_equal(np.asarray(y)[np.r_[0, idx]], [1, 2, 3, 4]):
        raise ValueError("Rancangan P1 mengasumsikan empat kelas berurutan.")
    return np.asarray(menit)[idx]


def saring_kanal(x, jenis, m, mesin):
    h = kernel(jenis, m, mesin=mesin)
    return np.column_stack([centered(c, h, mesin) for c in x.T])


def representasi(a, metode):
    if metode == "level":
        return a
    if metode == "relatif30":
        dasar = a[:30].mean(axis=0)
        if np.any(np.abs(dasar) < 1e-12):
            raise ValueError("Rerata acuan nol.")
        return a / dasar - 1
    if metode == "beda60":
        sebelumnya = np.vstack([np.repeat(a[:1], 60, axis=0), a[:-60]])
        return np.column_stack([a, a - sebelumnya])
    if metode == "z_rekaman":
        # Transformasi bentuk satu rekaman lengkap, hanya untuk analisis luring.
        return (a - a.mean(axis=0)) / np.maximum(a.std(axis=0), 1e-12)
    raise ValueError(metode)


def pilih_fitur(X, Y, waktu, names, folder):
    # Setiap kali satu potongan luar ditahan, pakai hanya sebelas lainnya
    # untuk menilai representasi. Tidak ada batas kelas potongan luar pada pemilihan.
    dasar = [saring_kanal(x, "MA", 21, "Python") for x in X]
    kandidat = ["level", "relatif30", "beda60", "z_rekaman"]
    catat = []
    pilihan = []
    for luar, nama in enumerate(names):
        idx = [j for j in range(len(X)) if j != luar]
        y = [Y[j] for j in idx]
        skor = []
        for metode in kandidat:
            a = [representasi(dasar[j], metode) for j in idx]
            galat = []
            for k, j in enumerate(idx):
                yp = prediksi(a, y, k)
                galat.extend(abs(batas(yp, waktu[j]) - batas(y[k], waktu[j])))
            skor.append(float(np.mean(galat)))
        terbaik = kandidat[int(np.argmin(skor))]
        pilihan.append(terbaik)
        catat.append(dict(uji_luar=nama, pilihan=terbaik, **dict(zip(kandidat, skor))))
    csv(catat, folder / "validasi_dalam.csv")
    return pilihan


def prediksi(X, Y, i):
    latih = [j for j in range(len(X)) if j != i]
    model = make_pipeline(
        StandardScaler(),
        LinearDiscriminantAnalysis(
            solver="lsqr", shrinkage="auto", priors=np.full(4, 0.25)
        ),
    )
    model.fit(np.vstack([X[j] for j in latih]), np.concatenate([Y[j] for j in latih]))
    return urutan(model.decision_function(X[i]))


def interval(v):
    # Satu unit resampling adalah satu potongan, termasuk ketiga batasnya.
    v = np.asarray(v, float)
    rng = np.random.default_rng(2042251110)
    sampel = rng.choice(v, size=(10000, len(v)), replace=True)
    return np.percentile(sampel.mean(axis=1), [2.5, 97.5])


def respons(p):
    fig, ax = plt.subplots(1, 2, figsize=(9.3, 3.2))
    rows = []
    for name, (kind, m) in FILTER.items():
        if m == 1:
            continue
        h = kernel(kind, m)
        f, H = signal.freqz(h, worN=4096, fs=1)
        gain = 20 * np.log10(np.maximum(abs(H), 1e-10))
        stop = np.flatnonzero(gain <= -3)[0]
        fase = np.unwrap(np.angle(H))
        mask = np.arange(stop + 1)
        ax[0].plot(f, np.maximum(gain, -60), label=name, lw=1.3)
        ax[1].plot(f[mask], fase[mask], label=name, lw=1.6)
        rows.append(
            (
                name,
                h.sum(),
                (m - 1) / 2,
                f[stop],
                20
                * np.log10(
                    max(abs(np.dot(h, np.exp(-2j * np.pi * 0.1 * np.arange(m)))), 1e-10)
                ),
            )
        )
    ax[0].set(
        xlim=(0, 0.15),
        ylim=(-60, 3),
        xlabel="Frekuensi (siklus/menit)",
        ylabel="Magnitudo (dB)",
        title="Redaman FIR",
    )
    ax[0].axhline(-3, ls=":", color=ABU)
    ax[0].legend(ncol=2)
    ax[1].set(
        xlabel="Frekuensi (siklus/menit)",
        ylabel="Fase (rad)",
        title="Fase kausal hingga −3 dB",
    )
    ax[1].legend()
    gambar(fig, p / "respons.png")
    csv(
        pd.DataFrame(rows, columns=["metode", "gain_DC", "delay", "f_3dB", "dB_01"]),
        p / "respons.csv",
    )


def cek_tepi(data, p):
    catat = []
    for nama, x in data.groupby("potongan", sort=False):
        for kanal in MQ:
            a = x[kanal].to_numpy()
            awal = np.r_[0, np.flatnonzero(np.diff(a) != 0) + 1]
            panjang = np.diff(np.r_[awal, len(a)])
            ekstrem = np.isin(a[awal], [a.min(), a.max()])
            j = np.argmax(panjang * ekstrem)
            catat.append(
                dict(
                    potongan=nama,
                    kanal=kanal,
                    menit=int(x.Minute.iloc[awal[j]]),
                    nilai=a[awal[j]],
                    beruntun=panjang[j],
                    tinjau=panjang[j] >= 10,
                )
            )
    csv(catat, p / "datar_ekstrem.csv")
    x = data[data.potongan == "1.Inside-Outside"]
    y = centered(x.MQ135, kernel("MA", 21))
    f, t, S = signal.stft(
        y,
        fs=1.0,
        window="hann",
        nperseg=256,
        noverlap=224,
        detrend="linear",
        padded=False,
        boundary=None,
    )
    daya = np.sum(abs(S[f >= 0.1]) ** 2, axis=0)
    csv(dict(menit_tengah=t + 1, indeks_pita_atas=daya), p / "lokal_MQ135.csv")
    fig, ax = plt.subplots(figsize=(9, 2.95))
    ax.grid(False)
    im = ax.pcolormesh(
        t + 1,
        f,
        20 * np.log10(np.maximum(abs(S), 1e-7)),
        shading="auto",
        vmin=-100,
        vmax=0,
        cmap="viridis",
    )
    ax.set(xlabel="Menit tengah jendela", ylabel="Siklus/menit")
    fig.colorbar(im, ax=ax, label="dB re 1 unit")
    gambar(fig, p / "lokal.png")


def run(sapi, p):
    p.mkdir(parents=True, exist_ok=True)
    names = list(sapi)
    data = list(sapi.values())
    Y = [d.Label.to_numpy(int) for d in data]
    X = [d[MQ].to_numpy(float) for d in data]
    waktu = [d.Minute.to_numpy(int) for d in data]
    ref = np.vstack([batas(y, t) for y, t in zip(Y, waktu)])
    # Pemeriksaan kesesuaian Label–TVC untuk audit saja. Kolom itu dikeluarkan dari prediktor.
    beda = sum(
        np.sum(1 + np.searchsorted([3.0, 4.0, 5.0], d.TVC, side="right") != d.Label)
        for d in data
    )
    semua = pd.concat(data, ignore_index=True)
    csv(
        semua.groupby("Label").TVC.agg(["min", "max", "size"]).reset_index(),
        p / "audit_TVC.csv",
    )
    valid = []
    contoh = []
    for nama, d, x in zip(names, data, X):
        for j, c in enumerate(MQ):
            dx = np.diff(x[:, j])
            mad = np.median(np.abs(dx - np.median(dx)))
            pencilan = (
                int(np.sum(np.abs(dx - np.median(dx)) > 6 * 1.4826 * mad))
                if mad > 0
                else None
            )
            valid.append(
                (
                    nama,
                    c,
                    len(x),
                    int((~np.isfinite(x[:, j])).sum()),
                    x[:, j].min(),
                    x[:, j].max(),
                    int((dx == 0).sum()),
                    mad,
                    pencilan,
                )
            )
        contoh.append(d.assign(potongan=nama)[["potongan", "Minute", *MQ]])
    csv(pd.concat(contoh), p / "sensor_gui.csv")
    cek_tepi(pd.concat(contoh), p)
    audit = pd.DataFrame(
        valid,
        columns=[
            "potongan",
            "kanal",
            "N",
            "nonfinite",
            "minimum",
            "maksimum",
            "beda_nol",
            "MAD_beda",
            "lonjakan_6sigma",
        ],
    )
    csv(audit, p / "mutu_data.csv")
    trans = []
    akurasi = []
    hasil = []
    galat_angka = 0.0
    pilihan = pilih_fitur(X, Y, waktu, names, p)
    for metode in [*FILTER, "MA21_awal", "Jam"]:
        if metode != "Jam":
            kind, m = FILTER["MA21" if metode == "MA21_awal" else metode]
            xp = [saring_kanal(x, kind, m, "Python") for x in X]
            xr = [saring_kanal(x, kind, m, "Rust") for x in X]
            for a, b in zip(xp, xr):
                galat_angka = max(galat_angka, float(np.max(abs(a - b))))
                np.testing.assert_allclose(a, b, rtol=1e-10, atol=1e-11)
        for i, nama in enumerate(names):
            t = waktu[i]
            if metode == "Jam":
                median = np.median(np.delete(ref, i, axis=0), axis=0)
                y = 1 + np.searchsorted(median, t, side="right")
            else:
                rep = "relatif30" if metode == "MA21_awal" else pilihan[i]
                y = prediksi([representasi(a, rep) for a in xp], Y, i)
                yr = prediksi([representasi(a, rep) for a in xr], Y, i)
                np.testing.assert_array_equal(y, yr)
            pred = batas(y, t)
            for j, jenis in enumerate(TRANSISI):
                pos = np.searchsorted(t, ref[i, j])
                trans.append(
                    (
                        nama,
                        metode,
                        jenis,
                        ref[i, j],
                        pred[j],
                        pred[j] - ref[i, j],
                        abs(pred[j] - ref[i, j]),
                        data[i].TVC.iloc[pos - 1],
                        data[i].TVC.iloc[pos],
                    )
                )
            akurasi.append(
                (
                    nama,
                    metode,
                    np.mean(Y[i] == y),
                    f1_score(Y[i], y, average="macro"),
                    np.mean(abs(pred - ref[i])),
                )
            )
            hasil.append(
                pd.DataFrame(
                    dict(potongan=nama, metode=metode, menit=t, acuan=Y[i], prediksi=y)
                )
            )
    tr = pd.DataFrame(
        trans,
        columns=[
            "potongan",
            "metode",
            "transisi",
            "acuan",
            "prediksi",
            "galat",
            "absolut",
            "TVC_sebelum",
            "TVC_sesudah",
        ],
    )
    ar = pd.DataFrame(
        akurasi, columns=["potongan", "metode", "akurasi", "F1_makro", "MAE"]
    )
    hp = pd.concat(hasil, ignore_index=True)
    csv(tr, p / "transisi.csv")
    csv(ar, p / "per_lipatan.csv")
    csv(hp, p / "kelas_per_menit.csv")
    rangkum = []
    for metode, d in ar.groupby("metode", sort=False):
        v = tr[tr.metode == metode]
        ci = interval(d.MAE)
        rangkum.append(
            (
                metode,
                d.MAE.mean(),
                d.MAE.std(),
                *ci,
                v.galat.mean(),
                (v.absolut <= 30).mean(),
                d.akurasi.mean(),
                d.F1_makro.mean(),
            )
        )
    tabel = pd.DataFrame(
        rangkum,
        columns=[
            "metode",
            "MAE",
            "SD",
            "CI_low",
            "CI_high",
            "bias",
            "dalam30",
            "akurasi",
            "F1",
        ],
    )
    csv(tabel, p / "kinerja.csv")
    by = (
        tr.groupby(["metode", "transisi"], sort=False)
        .agg(MAE=("absolut", "mean"), bias=("galat", "mean"), maks=("absolut", "max"))
        .reset_index()
    )
    csv(by, p / "per_transisi.csv")
    selisih = ar.pivot(index="potongan", columns="metode", values="MAE")
    selisih = selisih.sub(selisih["Mentah"], axis=0)
    csv(
        pd.DataFrame(
            [(c, selisih[c].mean(), *interval(selisih[c])) for c in FILTER],
            columns=["metode", "delta_MAE", "bawah", "atas"],
        ),
        p / "selisih_berpasangan.csv",
    )
    ref_ma = "MA21"
    pilih = hp[hp.metode == ref_ma]
    cm = confusion_matrix(pilih.acuan, pilih.prediksi, labels=[1, 2, 3, 4])
    csv(
        pd.DataFrame(
            cm, index=range(1, 5), columns=["pred_1", "pred_2", "pred_3", "pred_4"]
        )
        .rename_axis("acuan")
        .reset_index(),
        p / "confusion_MA21.csv",
    )
    simpan(
        dict(
            n_baris=len(semua),
            n_kanal=len(MQ),
            beda_TVC=beda,
            galat_mesin=galat_angka,
            nonfinite=int(audit.nonfinite.sum()),
            terlalu_pendek=sum(len(d) < 51 for d in data),
            kanal_konstan=int((audit.minimum == audit.maksimum).sum()),
            duplikasi_waktu=sum(int(d.Minute.duplicated().sum()) for d in data),
            kelompok_jadwal=int(np.unique(ref, axis=0).shape[0]),
        ),
        p / "angka.json",
    )
    respons(p)
    fig, ax = plt.subplots(figsize=(8.8, 3.4))
    for metode in ["Acuan", "Mentah", "MA21", "SG21"]:
        sub = hp[
            (hp.potongan == names[0])
            & (hp.metode == ("MA21" if metode == "Acuan" else metode))
        ]
        ax.step(
            sub.menit,
            sub.acuan if metode == "Acuan" else sub.prediksi,
            where="post",
            label=metode,
            lw=2 if metode == "Acuan" else 1.6,
            ls={"Acuan": "-", "Mentah": ":", "MA21": "--", "SG21": "-."}[metode],
        )
    ax.set(
        xlabel="Menit",
        ylabel="Kelas mutu",
        yticks=[1, 2, 3, 4],
        xlim=(1, 2220),
        ylim=(0.65, 4.5),
    )
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.18))
    gambar(fig, p / "lintasan.png")
    fig, ax = plt.subplots(figsize=(8.6, 4.1))
    v = tr[tr.metode == ref_ma]
    for j, k in enumerate(TRANSISI):
        s = v[v.transisi == k]
        ax.scatter(
            s.galat,
            np.arange(12) + 0.18 * (j - 1),
            s=36,
            label=k,
            marker=["o", "s", "^"][j],
        )
    ax.axvline(0, ls=":", c=ABU)
    ax.set_yticks(np.arange(12), names)
    ax.invert_yaxis()
    ax.set_xlabel("Galat waktu MA21 (menit)     lebih awal  ←  0  →  lebih lambat")
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.01))
    gambar(fig, p / "galat.png")
    fig, ax = plt.subplots(figsize=(8.8, 3.1))
    ax.errorbar(
        tabel.MAE,
        tabel.metode,
        xerr=[tabel.MAE - tabel.CI_low, tabel.CI_high - tabel.MAE],
        fmt="o",
        capsize=4,
        color=BIRU,
    )
    ax.set(xlabel="Rerata galat absolut waktu transisi (menit)", xlim=(0, None))
    ax.invert_yaxis()
    gambar(fig, p / "interval.png")
    print("P1 selesai. Seluruh prediksi kelas Python dan Rust cocok.")
