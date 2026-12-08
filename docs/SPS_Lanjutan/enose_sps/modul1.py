"""Praktikum 1–3, slide 149–151. Semua jendela spektral di sini periodik."""

import numpy as np
import pandas as pd
from scipy import signal
import sps_rust as rs
from . import dsp
from .data import buah, MQ
from .tampilan import plt, gambar, csv, simpan, ABU


def sintetis(p, f1=0.10, f2=0.20, phi1=0.0, phi2=0.0, n=200):
    if n < 4 or not (0 <= f1 <= 0.5 and 0 <= f2 <= 0.5):
        raise ValueError(
            "Gunakan N minimal 4 dan frekuensi 0 sampai 0,5 siklus/sampel."
        )
    j = np.arange(n)
    x = np.cos(2 * np.pi * f1 * j + phi1)
    z = np.cos(2 * np.pi * f2 * j + phi2)
    jumlah, selisih, produk = dsp.gabung(x, z)
    prediksi = 0.5 * (
        np.cos(2 * np.pi * (f1 - f2) * j + phi1 - phi2)
        + np.cos(2 * np.pi * (f1 + f2) * j + phi1 + phi2)
    )
    np.testing.assert_allclose(produk, prediksi, atol=1e-11)
    np.testing.assert_allclose(rs.gabung(x, z), [jumlah, selisih, produk], atol=1e-12)
    csv(
        dict(
            n=j,
            x=x,
            z=z,
            jumlah=jumlah,
            selisih=selisih,
            produk=produk,
            prediksi_produk=prediksi,
        ),
        p / "sinus.csv",
    )
    fig, ax = plt.subplots(1, 2, figsize=(9, 3))
    tabel = {}
    for a, v, t in zip(ax, [jumlah, produk], ["Penjumlahan", "Perkalian"]):
        f, A = dsp.amplitudo(v, window="boxcar")
        a.vlines(f, 0, A, lw=1.8)
        a.scatter(f[A > 1e-4], A[A > 1e-4], s=22)
        a.set(
            xlabel="Frekuensi (siklus/sampel)",
            ylabel="Amplitudo",
            title=t,
            xlim=(0, 0.5),
            ylim=(0, 1.15 * max(1, A.max())),
        )
        tabel["frekuensi"] = f
        tabel[t] = A
    gambar(fig, p / "kombinasi.png")
    csv(tabel, p / "spektrum_sinus.csv")


def gas_d1(gas, p):
    blok = gas.groupby(["Gas A", "Gas B"], sort=False)
    csv(blok.size().rename("N").reset_index(), p / "audit_D1.csv")
    d = blok.get_group((75.0, 75.0))
    cols = ["feature 8", "feature 9"]
    x = d[cols].to_numpy()
    z = (x - x.mean(axis=0)) / x.std(axis=0, ddof=0)
    a, b = z.T
    s, diff, _ = dsp.gabung(a, b)
    np.testing.assert_allclose(rs.gabung(a, b), dsp.gabung(a, b), atol=1e-12)
    r = np.corrcoef(a, b)[0, 1]
    np.testing.assert_allclose(
        [np.var(s / 2), np.var(diff)], [(1 + r) / 2, 2 * (1 - r)], atol=1e-12
    )
    csv(
        dict(
            indeks=np.arange(len(a)),
            fitur8=x[:, 0],
            fitur9=x[:, 1],
            z8=a,
            z9=b,
            rerata_z=s / 2,
            selisih_z=diff,
        ),
        p / "D1_75_75.csv",
    )
    fig, ax = plt.subplots(2, 1, figsize=(9, 4.1), sharex=True)
    ax[0].plot(s / 2, lw=1.2)
    ax[0].set_ylabel("Rerata z")
    ax[1].plot(diff, lw=0.75, color="#b94c16")
    ax[1].set(ylabel="z₈ − z₉", xlabel="Indeks dalam kondisi (75, 75)")
    gambar(fig, p / "pasangan.png")
    return dict(
        n=len(a),
        r=r,
        mean=x.mean(axis=0),
        sd=x.std(axis=0),
        var_rerata=np.var(s / 2),
        var_beda=np.var(diff),
        rerata_awal=(s[0] / 2),
        beda_awal=diff[0],
        z_awal=z[0],
        jumlah_baris=len(gas),
        kondisi=blok.ngroups,
    )


def saring(x, m):
    r = m // 2
    h = np.ones(m) / m
    full = dsp.convolve(x, h)
    np.testing.assert_allclose(
        full, rs.convolve(np.ascontiguousarray(x), h), atol=1e-11
    )
    y = full[m - 1 : len(x)]
    asli = x[r : len(x) - r]
    return (
        asli,
        y,
        np.std(np.diff(y)) / np.std(np.diff(asli)),
        np.sqrt(np.mean((y - asli) ** 2)),
    )


def daging_d2(sapi, p):
    baris = []
    audit = []
    for nama, d in sapi.items():
        x = d.MQ135.to_numpy(float)
        audit.append(
            (
                nama,
                len(d),
                d.Minute.min(),
                d.Minute.max(),
                np.sum(np.diff(d.Minute) != 1),
                int(d[MQ].isna().sum().sum()),
            )
        )
        for m in [5, 11, 21, 51, 101]:
            u, y, kasar, rms = saring(x, m)
            baris.append((nama, m, m // 2, len(y), kasar, rms))
    tabel = pd.DataFrame(
        baris,
        columns=["potongan", "M", "delay_menit", "N_valid", "rasio_roughness", "RMS"],
    )
    csv(tabel, p / "perbandingan_MA.csv")
    csv(
        pd.DataFrame(
            audit,
            columns=["potongan", "N", "awal", "akhir", "interval_salah", "kosong"],
        ),
        p / "audit_D2.csv",
    )
    d = sapi["1.Inside-Outside"]
    x = d.MQ135.to_numpy(float)
    fig, ax = plt.subplots(figsize=(9, 3.35))
    ax.plot(d.Minute, x, lw=0.65, c=ABU, label="Asli")
    for m in [21, 101]:
        a, y, _, _ = saring(x, m)
        r = m // 2
        ax.plot(d.Minute.to_numpy()[r:-r], y, lw=1.65, label=f"MA {m}")
    ax.set(xlabel="Menit", ylabel="MQ135 (satuan berkas)")
    ax.legend(ncol=3)
    gambar(fig, p / "ma.png")
    a, y, _, _ = saring(x, 21)
    csv(
        dict(menit=d.Minute.to_numpy()[10:-10], asli=a, MA21=y), p / "MQ135_selaras.csv"
    )
    fig, ax = plt.subplots(figsize=(9, 3.45))
    spektrum = {}
    daya = []
    for nama, v in [("Asli", a), ("MA21", y)]:
        f, P = signal.periodogram(
            v, fs=1, window="hann", detrend="linear", scaling="density"
        )
        pilih = (f >= 0.1) & (f <= 0.5)
        daya.append(np.trapezoid(P[pilih], f[pilih]))
        ax.semilogy(f, np.maximum(P, 1e-18), lw=0.8, label=nama)
        spektrum["siklus_per_menit"] = f
        spektrum[nama] = P
    ax.axvspan(0.1, 0.5, alpha=0.05, color=ABU)
    ax.set(
        xlim=(0, 0.5),
        xlabel="Frekuensi (siklus/menit)",
        ylabel="PSD (unit² per siklus/menit)",
    )
    ax.legend()
    gambar(fig, p / "psd.png")
    csv(spektrum, p / "PSD_MQ135.csv")
    return dict(
        P_asli=daya[0],
        P_MA21=daya[1],
        beda_db=10 * np.log10(daya[1] / daya[0]),
        median=tabel[tabel.M == 21].rasio_roughness.median(),
    )


def uji_dft(p):
    x = np.array([1.0, 0.0, -1.0, 0.0])
    X = dsp.dft(x)
    x2 = dsp.dft(X, True)
    re, im = rs.transform(x, np.zeros(4), False)
    xr, xi = rs.transform(re, im, True)
    np.testing.assert_allclose(
        [re, im, xr, xi], [X.real, X.imag, x2.real, x2.imag], atol=1e-12
    )
    np.testing.assert_allclose(x2, x, atol=1e-12)
    csv(
        dict(k=np.arange(4), x=x, real=X.real, imag=X.imag, idft=x2.real),
        p / "DFT_4.csv",
    )
    n = 256
    t = np.arange(n)
    baris = []
    semua = []
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.35), sharey=True)
    for ax, q in zip(axes, [17.0, 17.4]):
        x = np.cos(2 * np.pi * q * t / n)
        for jendela, nama in [("boxcar", "Persegi"), ("hann", "Hann")]:
            for L in [n, 8 * n]:
                f, A = dsp.amplitudo(x, window=jendela, panjang=L)
                _, B = dsp.amplitudo(x, window=jendela, panjang=L, mesin="Rust")
                np.testing.assert_allclose(A, B, atol=1e-12)
                k = np.argmax(A)
                baris.append([q, nama, L, k, f[k] * n, A[k]])
                semua.append(
                    pd.DataFrame(
                        dict(
                            nada=q,
                            jendela=nama,
                            L=L,
                            bin=np.arange(len(f)),
                            f=f,
                            amplitudo=A,
                        )
                    )
                )
                if L == 8 * n:
                    ax.plot(f * n, A, label=nama, lw=1.6)
                else:
                    ax.scatter(f * n, A, s=19, zorder=4)
        ax.set(
            xlim=(12, 23),
            xlabel="Frekuensi × 256",
            title=f"{q:g} siklus dalam 256 titik".replace(".", ","),
        )
        ax.legend()
    axes[0].set_ylabel("Amplitudo satu sisi")
    gambar(fig, p / "kebocoran.png")
    csv(
        pd.DataFrame(
            baris, columns=["nada", "jendela", "L", "bin", "posisi", "amplitudo"]
        ),
        p / "puncak_DFT.csv",
    )
    csv(pd.concat(semua), p / "spektrum_DFT.csv")
    return dict(
        energi_waktu=2,
        energi_frekuensi=np.sum(abs(X) ** 2) / 4,
        galat_idft=np.max(abs(x2 - np.array([1, 0, -1, 0]))),
    )


def buah_d3(z, p):
    rows = []
    apple = {}
    for nama, d, v in buah(z):
        dt = d.waktu.diff().dt.total_seconds().dropna()
        rows.append(
            (
                nama,
                len(d),
                d.id_buah.nunique(),
                v.shape[1],
                dt.min(),
                dt.median(),
                dt.max(),
                int((dt <= 0).sum()),
            )
        )
        if nama == "mq4-gas-apple.csv":
            a = d[d.id_buah == "apple1"].sort_values("waktu")
            delta = a.waktu.diff().dt.total_seconds().dropna().to_numpy()
            csv(
                dict(akhir_utc=a.created_at.iloc[1:], delta_s=delta),
                p / "MQ4_apple1.csv",
            )
            fig, ax = plt.subplots(figsize=(9, 3.2))
            ax.semilogy(np.arange(1, len(delta) + 1), delta, "o-", ms=3, lw=0.65)
            ax.set(
                xlabel="Pasangan pengamatan berurutan pada apple1",
                ylabel="Selang waktu (s, skala log)",
            )
            gambar(fig, p / "selang_buah.png")
            apple = dict(
                n=len(a),
                minimum=delta.min(),
                median=np.median(delta),
                maksimum=delta.max(),
            )
    tabel = pd.DataFrame(
        rows,
        columns=[
            "file",
            "baris",
            "objek",
            "komponen",
            "dt_min",
            "dt_median",
            "dt_maks",
            "dt_nonpositif",
        ],
    )
    csv(tabel, p / "audit_D3.csv")
    return dict(file=len(tabel), baris=tabel.baris.sum(), mq4=apple)


def run(z, gas, sapi, p):
    p.mkdir(parents=True, exist_ok=True)
    sintetis(p)
    ringkas = {
        "D1": gas_d1(gas, p),
        "D2": daging_d2(sapi, p),
        "DFT": uji_dft(p),
        "D3": buah_d3(z, p),
    }
    simpan(ringkas, p / "angka.json")
