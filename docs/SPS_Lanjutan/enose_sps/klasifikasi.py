"""Latihan Bab 5 untuk data pangan dan modulasi tegangan."""

from pathlib import Path
from io import BytesIO
import numpy as np
import pandas as pd
from scipy import signal
from sklearn.model_selection import StratifiedKFold, GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.neighbors import KNeighborsClassifier
from .data import berkas, satu
from .tampilan import plt, gambar, csv


def evaluasi(X, y, folds, nama, skema, jenis):
    rows = []
    for i, (latih, uji) in enumerate(folds, 1):
        if jenis == "LDA":
            estimator = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
        else:
            estimator = KNeighborsClassifier(n_neighbors=5, algorithm="brute")
        model = make_pipeline(StandardScaler(), estimator)
        model.fit(X[latih], y[latih])
        pred = model.predict(X[uji])
        rows.append(
            dict(
                fitur=nama,
                skema=skema,
                model=jenis,
                fold=i,
                n=len(uji),
                akurasi=np.mean(pred == y[uji]),
            )
        )
    return rows


def fitur_waktu(x):
    v = x - x[:, :5].mean(axis=1, keepdims=True)
    return np.column_stack(
        [
            x.mean(axis=1),
            v.max(axis=1),
            v.min(axis=1),
            np.trapezoid(v, axis=1),
            np.gradient(v, axis=1).max(axis=1),
        ]
    )


def pangan(z, p):
    labels = []
    ulangan = []
    a = []
    panjang = []
    for file in berkas(z, "Data_Pork_Adulteration/", ".csv"):
        kelas, idr = Path(file).stem.split("_")
        d = pd.read_csv(z.open(file), header=None).to_numpy(float)
        # Hanya delapan kanal MQ. Gunakan 60 baris awal per file agar panjang seragam.
        if len(d) < 60 or not np.isfinite(d).all():
            raise ValueError(f"Periksa rekaman {file}.")
        panjang.append(len(d))
        a.append(d[:60, :8])
        labels.append(kelas)
        ulangan.append(int(idr))
    X = np.stack(a)
    y = np.array(labels)
    gr = np.array(ulangan)
    acak = list(StratifiedKFold(5, shuffle=True, random_state=42).split(X, y))
    grup = list(GroupKFold(5).split(X, y, gr))
    assert all(not set(gr[latih]) & set(gr[uji]) for latih, uji in grup)
    csv(dict(kode=y, ulangan=gr, panjang_asli=panjang), p / "audit_pangan.csv")
    out = []
    for nama, data in [
        ("Mentah", X),
        ("SG11", signal.savgol_filter(X, 11, 2, axis=1, mode="mirror")),
    ]:
        for skema, lipat in [("Acak", acak), ("Ulangan", grup)]:
            for model in ["kNN", "LDA"]:
                out += evaluasi(fitur_waktu(data), y, lipat, nama, skema, model)
    csv(out, p / "klasifikasi_pangan.csv")
    # Kajian jendela pada komposisi pangan dengan panjang aktual 60 pengamatan.
    window = []
    for nama, w in [
        ("Persegi", np.ones(60)),
        ("Hann", signal.windows.hann(60, sym=False)),
    ]:
        v = X - X.mean(axis=1, keepdims=True)
        a = abs(np.fft.rfft(v * w[None, :, None], axis=1)) / w.sum()
        a[:, 1:-1] *= 2
        for k in [2, 4, 8, 16, 30]:
            fitur = a[:, 1 : k + 1].reshape(len(y), -1)
            window += evaluasi(fitur, y, grup, str(k), nama, "kNN")
    tab = pd.DataFrame(window)
    csv(tab, p / "jendela_pangan.csv")
    fig, ax = plt.subplots(figsize=(8.4, 3))
    for w in ["Persegi", "Hann"]:
        s = (
            tab[tab.skema == w]
            .assign(K=lambda d: d.fitur.astype(int))
            .groupby("K")
            .akurasi
        )
        ax.errorbar(
            s.mean().index,
            s.mean() * 100,
            yerr=s.std() * 100,
            capsize=3,
            marker="o",
            label=w,
        )
    ax.set(xlabel="Jumlah bin positif per kanal", ylabel="Akurasi (%)")
    ax.legend()
    gambar(fig, p / "jendela_pangan.png")


def ob(z, p):
    x = pd.read_excel(
        BytesIO(z.read(satu(z, "Staircase thermal", "/data.xlsx"))), header=None
    ).to_numpy(float)
    y = (
        pd.read_excel(
            BytesIO(z.read(satu(z, "Staircase thermal", "/label.xlsx"))), header=None
        )
        .to_numpy()
        .ravel()
    )
    kurva = x.reshape(len(x), 30, 15)
    turunan = signal.savgol_filter(
        kurva, 5, 2, deriv=1, delta=0.2, axis=2, mode="interp"
    ).reshape(len(x), -1)
    cv = list(StratifiedKFold(9, shuffle=True, random_state=42).split(x, y))
    out = []
    for nama, v in [("Mentah", x), ("Turunan_SG", turunan)]:
        out += evaluasi(v, y, cv, nama, "9 lipatan", "LDA")
    csv(out, p / "OB_LDA.csv")
    csv(pd.DataFrame(turunan).assign(label=y), p / "turunan_OB.csv")
