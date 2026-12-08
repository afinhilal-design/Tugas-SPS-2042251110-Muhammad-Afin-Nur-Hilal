"""Eksperimen numerik untuk latihan Bab 2–4 dan 6."""

from timeit import repeat
import numpy as np
import pandas as pd
from scipy import signal
import sps_rust as rs
from . import dsp
from .tampilan import plt, gambar, csv


def ukur(f, ulang=7, kali=8):
    f()
    return 1e3 * np.median(repeat(f, number=kali, repeat=ulang)) / kali


def benchmark(p):
    rng = np.random.default_rng(2042251110)
    x = rng.normal(size=4096)
    rows = []
    for m in [5, 51, 501, 11, 21, 31, 41, 61, 81, 101, 151, 251]:
        h = np.ones(m) / m
        a = lambda: dsp.convolve(x, h)
        b = lambda: dsp.konvolusi_fft(x, h)
        galat = np.max(abs(a() - b()))
        rows.append(dict(M=m, langsung_ms=ukur(a), FFT_ms=ukur(b), galat=galat))
    csv(pd.DataFrame(rows).sort_values("M"), p / "waktu_konvolusi.csv")
    h = np.ones(101) / 101
    metode = [
        (
            "Konvolusi",
            lambda: dsp.convolve(x, h),
            lambda: rs.conv_vec(x, h),
            lambda: rs.convolve(x, h),
        ),
        ("FFT", lambda: np.fft.fft(x), lambda: rs.fft_vec(x), lambda: rs.fft(x)),
    ]
    out = []
    for nama, pyt, vec, arr in metode:
        np.testing.assert_allclose(vec(), arr(), atol=1e-12)
        t = ukur(pyt)
        out.append(
            dict(
                operasi=nama,
                Python_ms=t,
                NumPy_ms=ukur(lambda: np.convolve(x, h)) if nama == "Konvolusi" else t,
                Vec_ms=ukur(vec),
                array_ms=ukur(arr),
            )
        )
    csv(out, p / "waktu_PyO3.csv")


def welch(gas, p):
    total = gas["Gas A"] + gas["Gas B"]
    rows = []
    semua = []
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.2))
    for a, k in zip(ax, [total.min(), total.max()]):
        blok = gas[total == k]
        ps = []
        for (ga, gb), d in blok.groupby(["Gas A", "Gas B"]):
            for j in range(1, 11):
                x = d[f"feature {j}"].to_numpy()
                f, P = signal.welch(
                    x,
                    fs=1.0,
                    window="hann",
                    nperseg=512,
                    noverlap=256,
                    detrend="constant",
                )
                # 95% daya non-DC dalam urutan tersimpan.
                daya = np.cumsum(P[1:])
                bw = (
                    f[1 + np.searchsorted(daya, 0.95 * daya[-1])]
                    if daya[-1] > 0
                    else np.nan
                )
                rows.append(dict(total=k, A=ga, B=gb, kanal=j, B95=bw))
                semua.append(
                    pd.DataFrame(dict(total=k, A=ga, B=gb, kanal=j, f=f, PSD=P))
                )
                ps.append(P)
        q = np.percentile(ps, [25, 50, 75], axis=0)
        a.fill_between(f[1:], q[0, 1:], q[2, 1:], alpha=0.18, label="Kuartil 1–3")
        a.loglog(f[1:], q[1, 1:], label="Median")
        a.set(
            title=f"Total {k:g}", xlabel="Siklus/sampel", ylabel="PSD per siklus/sampel"
        )
        a.legend()
    gambar(fig, p / "welch.png")
    csv(rows, p / "lebar_pita.csv")
    csv(pd.concat(semua), p / "Welch_per_kanal.csv")


def fir_minimum(p):
    # Definisi A memakai batas nominal tepat di 1 dan 2. Definisi B
    # memberi pita transisi agar seluruh interval 1–2 berada dalam ±1 dB.
    rows = []
    fig, ax = plt.subplots(figsize=(8.8, 3.2))
    for nama, batas in [("Nominal", [1, 2]), ("Datar", [0.75, 2.25])]:
        for m in range(3, 4002, 2):
            h = signal.firwin(m, batas, pass_zero=False, window="hamming", fs=120)
            redam = -20 * np.log10(
                max(
                    abs(np.dot(h, np.exp(-2j * np.pi * 0.5 * np.arange(m) / 120))),
                    1e-15,
                )
            )
            if redam < 40:
                continue
            f, H = signal.freqz(h, worN=24001, fs=120)
            db = 20 * np.log10(np.maximum(abs(H), 1e-12))
            pas = db[(f >= 1) & (f <= 2)]
            if nama == "Datar" and max(abs(pas)) > 1:
                continue
            rows.append(
                dict(
                    desain=nama,
                    M=m,
                    redaman=redam,
                    min_dB=pas.min(),
                    maks_dB=pas.max(),
                    delay_menit=(m - 1) / 4,
                )
            )
            ax.plot(f, db, label=f"{nama}, {m} tap")
            break
        else:
            raise RuntimeError("Batas pencarian FIR terlampaui.")
    ax.axvspan(1, 2, alpha=0.1)
    ax.scatter([0.5], [-40], c="black", s=24)
    ax.set(
        xlim=(0, 3.4),
        ylim=(-82, 3),
        xlabel="Frekuensi (siklus/jam)",
        ylabel="Magnitudo (dB)",
    )
    ax.legend()
    gambar(fig, p / "fir_pita.png")
    csv(rows, p / "FIR_minimum.csv")


def filter_iir(p):
    b, a = dsp.butter1(5, 100)
    ref = signal.butter(1, 5, fs=100)
    np.testing.assert_allclose([b, a], ref, atol=1e-14)
    x = np.full(120, 5.0)

    def dua_arah(zi):
        maju, _ = signal.lfilter(b, a, x, zi=zi * x[0])
        balik, _ = signal.lfilter(b, a, maju[::-1], zi=zi * maju[-1])
        return balik[::-1]

    nol = dua_arah(np.zeros(1))
    tunak = dua_arah(signal.lfilter_zi(b, a))
    np.testing.assert_allclose(
        tunak, signal.filtfilt(b, a, x, padtype=None), atol=1e-12
    )
    csv(
        dict(n=np.arange(len(x)), masukan=x, zi_nol=nol, zi_tunak=tunak),
        p / "kondisi_awal.csv",
    )
    return dict(
        b=b,
        a=a,
        selisih=np.max(abs(np.array([b, a]) - np.array(ref))),
        nol=nol[0],
        tunak=tunak[0],
        akhir=nol[-1],
    )


def ilustrasi_termal(p):
    # Respons pemanasan benda uji sintetis. Kedua nilai acuan diketahui.
    t = np.arange(50, dtype=float)
    data = {"detik": t}
    for tau in [6.0, 18.0]:
        suhu = 20 + 10 * (1 - np.exp(-t / tau))
        data[f"suhu_tau_{int(tau)}"] = suhu
    csv(data, p / "contoh_termal_sintetis.csv")


def run(gas, p):
    benchmark(p)
    welch(gas, p)
    fir_minimum(p)
    ilustrasi_termal(p)
    return filter_iir(p)
