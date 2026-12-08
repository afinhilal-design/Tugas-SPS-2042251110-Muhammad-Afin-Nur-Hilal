"""Audit sensor polimer dan jalur regresi bila pemetaan paparan sudah tersedia."""

import numpy as np
import pandas as pd
from scipy import signal
from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import Ridge
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error
from .dsp import goertzel
from .tampilan import plt, gambar, csv, ABU, JINGGA


def mad(a, axis=None):
    return np.median(abs(a - np.median(a, axis=axis, keepdims=True)), axis=axis)


def deteksi(X, p):
    # Estimasi fase dari kanal lain agar ambang IDA1-S1 tidak menentukan acuan.
    D = signal.savgol_filter(X, 9, 2, deriv=1, delta=30.0, axis=0, mode="mirror")
    v = D[:, 1:] / np.maximum(mad(D[:, 1:], axis=0), 1e-12)
    bukti = np.median(np.clip(v, 0, 10), axis=1)
    fase = int(np.argmax([np.mean(bukti[j::80]) for j in range(80)]))
    grid = np.arange(fase, len(X), 80)
    d = D[:, 0]
    x = X[:, 0]
    hasil = []
    detail = []
    fig, axes = plt.subplots(2, 1, figsize=(9, 4.5), sharex=True)
    waktu = np.arange(len(x)) / 120
    axes[0].plot(waktu, x / 1000, lw=0.8)
    axes[0].set_ylabel("Resistansi (kΩ)")
    axes[1].plot(waktu, d, lw=0.65, color=ABU)
    for faktor, warna in [(3, "#286595"), (4, "#008069"), (6, "#b94c16")]:
        ambang = faktor * mad(d)
        peaks, _ = signal.find_peaks(d, height=ambang, distance=50)
        onset = np.array(
            [max(0, i - 8) + np.argmin(x[max(0, i - 8) : i + 1]) for i in peaks],
            dtype=int,
        )
        tersedia = set(grid.tolist())
        cocok = 0
        for i in onset:
            dekat = min(tersedia, key=lambda j: abs(j - i)) if tersedia else None
            hit = dekat is not None and abs(i - dekat) <= 10
            if hit:
                cocok += 1
                tersedia.remove(dekat)
            detail.append(
                dict(
                    faktor=faktor, onset=i, acuan=dekat if hit else None, cocok_grid=hit
                )
            )
        hasil.append(
            dict(
                faktor=faktor,
                ambang=ambang,
                deteksi=len(onset),
                cocok=cocok,
                di_luar=len(onset) - cocok,
                terlewat=len(tersedia),
            )
        )
        axes[1].axhline(ambang, lw=0.9, color=warna, label=f"{faktor} × MAD")
        if faktor == 4:
            axes[0].scatter(
                waktu[onset],
                x[onset] / 1000,
                s=14,
                c=JINGGA,
                label="Kandidat pada 4 × MAD",
            )
    axes[1].set(xlabel="Waktu (jam)", ylabel="Turunan SG (Ω/s)")
    axes[0].legend(loc="upper left")
    axes[1].legend(ncol=3)
    gambar(fig, p / "paparan.png")
    csv(hasil, p / "ambang.csv")
    csv(detail, p / "kejadian.csv")
    return dict(fase=fase, grid=len(grid), MAD=mad(d))


def spektrum(x, p):
    N = 160
    hop = 20
    fs = 120.0
    k = 2
    w = signal.windows.hann(N, sym=False)
    seg = np.lib.stride_tricks.sliding_window_view(x, N)[::hop]
    z = (seg - seg.mean(axis=1, keepdims=True)) * w
    a = np.array([2 * abs(goertzel(r, k)) / w.sum() for r in z])
    f, t, S = signal.stft(
        x,
        fs=fs,
        window=w,
        nperseg=N,
        noverlap=N - hop,
        detrend="constant",
        padded=False,
        boundary=None,
    )
    b = 2 * abs(S[k])
    np.testing.assert_allclose(a, b, atol=1e-8, rtol=1e-9)
    csv(dict(jam=t, Goertzel=a, STFT=b), p / "Goertzel_STFT.csv")
    fig, ax = plt.subplots(2, 1, figsize=(9, 4.5), sharex=True)
    ax[0].plot(t, a, lw=1.75, label="Goertzel")
    ax[0].scatter(
        t[::4],
        b[::4],
        facecolors="none",
        edgecolors=JINGGA,
        s=22,
        label="STFT, tiap 4 bingkai",
    )
    ax[0].set_ylabel("Amplitudo (Ω)")
    ax[0].legend()
    im = ax[1].pcolormesh(
        t,
        f[:13],
        20 * np.log10(np.maximum(2 * abs(S[:13]), 1e-10)),
        shading="auto",
        cmap="viridis",
    )
    ax[1].set(xlabel="Waktu tengah (jam)", ylabel="Siklus/jam")
    ax[1].grid(False)
    ax[1].axhline(1.5, color="white", ls=":", lw=1)
    fig.colorbar(im, ax=ax[1], label="dB re 1 Ω")
    gambar(fig, p / "stft.png")
    return dict(
        bingkai=len(a), galat=np.max(abs(a - b)), puncak=a.max(), f=f[k], df=f[1] - f[0]
    )


def puncak(blok):
    dasar = np.mean(blok[:5], axis=0)
    if np.any(abs(dasar) < 1e-12):
        raise ValueError("Acuan nol pada kanal polimer.")
    return np.max((blok - dasar) / dasar, axis=0)


def regresi(X, label, p):
    d = pd.read_csv(label)
    d = d.dropna(subset=["uap", "konsentrasi_persen"], how="all").copy()
    if d[["awal", "uap", "konsentrasi_persen"]].isna().any().any():
        raise ValueError(
            "Lengkapi awal, jenis uap, dan konsentrasi pada setiap baris yang dipakai."
        )
    d["uap"] = d.uap.astype(str).str.strip()
    if d.uap.eq("").any():
        raise ValueError("Nama uap harus terisi.")
    semua = d.awal.to_numpy(float)
    if not np.isfinite(semua).all() or np.any(np.diff(np.sort(semua)) < 80):
        raise ValueError("Jendela paparan harus terpisah, termasuk antarjenis uap.")
    hasil = []
    for nama, g in d.groupby("uap"):
        idx = g.awal.to_numpy(float)
        if (
            np.any(idx != idx.astype(int))
            or np.min(idx) < 0
            or np.max(idx) + 80 > len(X)
            or np.any(np.diff(np.sort(idx)) < 80)
        ):
            raise ValueError(
                "Periksa indeks nol awal paparan. Setiap interval harus utuh dan terpisah."
            )
        v = g.konsentrasi_persen.to_numpy(float)
        if len(np.unique(v)) < 4 or not np.isfinite(v).all() or np.any(v <= 0):
            raise ValueError("Perlu minimal empat konsentrasi positif per uap.")
        a = np.vstack([puncak(X[i : i + 80]) for i in idx.astype(int)])
        y = np.log10(v)
        model = make_pipeline(
            SelectKBest(f_regression, k=5), StandardScaler(), Ridge(alpha=1.0)
        )
        pred = cross_val_predict(model, a, y, groups=v, cv=LeaveOneGroupOut())
        hasil.append(
            g.assign(
                log10_asli=y,
                log10_pred=pred,
                prediksi_persen=10**pred,
                R2=r2_score(y, pred),
                RMSE=np.sqrt(mean_squared_error(y, pred)),
            )
        )
    if not hasil:
        raise ValueError("Peta paparan belum terisi.")
    csv(pd.concat(hasil), p / "regresi_uap.csv")


def run(d, p, label=None):
    X = d.to_numpy()
    hasil = deteksi(X, p)
    hasil.update(spektrum(X[:, 0], p))
    blok = np.arange(0, len(X) - 79, 80)
    f = pd.DataFrame([puncak(X[i : i + 80]) for i in blok], columns=d.columns)
    csv(f.assign(awal=blok), p / "puncak_47_blok.csv")
    csv(
        dict(awal=blok, uap=[""] * len(blok), konsentrasi_persen=[""] * len(blok)),
        p / "format_peta_paparan.csv",
    )
    if label:
        regresi(X, label, p)
    return hasil
