"""Uji rumus, batas masukan, dan kesetaraan Python–Rust."""

from itertools import combinations
import numpy as np
import pandas as pd
import pytest
from scipy import signal
from numpy.testing import assert_allclose as dekat
import sps_rust as rs
from enose_sps import dsp
from enose_sps.backend import ekspor
from enose_sps.proyek import batas, urutan
from delapan.olah import analisis


def test_titik():
    x = np.arange(7.0)
    dekat(dsp.gabung(x, x), rs.gabung(x, x))
    dekat(dsp.gabung(x, x)[1], 0)


@pytest.mark.parametrize("f", [dsp.gabung, rs.gabung, dsp.convolve, rs.convolve])
def test_buruk(f):
    for x in [np.array([], float), np.array([np.nan]), np.array([np.inf])]:
        with pytest.raises(ValueError):
            f(x, x)
    if f in (dsp.gabung, rs.gabung):
        with pytest.raises(ValueError):
            f([1], [1, 2])


@pytest.mark.parametrize("f", [dsp.convolve, rs.convolve, dsp.konvolusi_fft])
def test_konvolusi(f):
    x = np.array([1.0, 2.0, 3.0])
    h = np.array([1.0, -1.0, 2.0])
    dekat(f(x, h), [1, 1, 3, 1, 6], atol=1e-12)
    dekat(f(x, h), f(h, x), atol=1e-12)
    dekat(f(x, np.ones(1)), x, atol=1e-12)
    dekat(f(np.ones(9), h)[2:9], h.sum(), atol=1e-12)
    dekat(f(np.arange(1.0, 5.0), np.full(2, 0.5)), [0.5, 1.5, 2.5, 3.5, 2], atol=1e-12)


def test_panjang_fft():
    with pytest.raises(ValueError):
        dsp.konvolusi_fft([1, 2], [1, 2], 2)
    dekat(dsp.konvolusi_fft([1, 2], [1, 2], 3), [1, 4, 4])


@pytest.mark.parametrize("n", [4, 11, 64, 75])
def test_transform(n):
    rng = np.random.default_rng(n)
    x = rng.normal(size=n) + 1j * rng.normal(size=n)
    X = dsp.dft(x)
    re, im = rs.transform(x.real, x.imag, False)
    dekat(X, np.fft.fft(x), atol=1e-11)
    dekat(X, np.array(re) + 1j * np.array(im), atol=1e-11)
    dekat(rs.transform(re, im, True), [x.real, x.imag], atol=1e-11)
    dekat(dsp.dft(X, True), x, atol=1e-11)
    dekat(np.sum(abs(x) ** 2), np.sum(abs(X) ** 2) / n)
    dekat(dsp.goertzel(x.real, 2), np.fft.fft(x.real)[2], atol=1e-11)


@pytest.mark.parametrize("n", [51, 52])
@pytest.mark.parametrize("mesin", ["Python", "Rust"])
def test_amplitudo(n, mesin):
    j = np.arange(n)
    x = 3 + 2 * np.cos(2 * np.pi * 5 * j / n) + 4 * np.cos(2 * np.pi * (n // 2) * j / n)
    f, a = dsp.amplitudo(x, fs=100, window="boxcar", mesin=mesin)
    dekat(a[[0, 5, -1]], [3, 2, 4], atol=1e-11)
    dekat(f[-1], 100 * (n // 2) / n)


@pytest.mark.parametrize("kind", ["MA", "SG", "Bandstop"])
@pytest.mark.parametrize("m", [5, 21, 101])
def test_python_rust(kind, m):
    h = dsp.kernel(kind, m)
    hr = dsp.kernel(kind, m, mesin="Rust")
    dekat(hr, h, rtol=1e-10, atol=1e-12)
    dekat(hr, hr[::-1], atol=1e-12)
    dekat(hr.sum(), 1.0)
    x = np.random.default_rng(42).normal(size=121)
    dekat(dsp.centered(x, h), dsp.centered(x, hr, "Rust"), rtol=1e-10, atol=1e-12)
    if kind == "Bandstop" and m == 101:
        _, H = signal.freqz(hr, worN=[0.12], fs=1)
        assert abs(H[0]) < 0.01


def test_filter_invalid():
    for mesin in ["Python", "Rust"]:
        with pytest.raises(ValueError):
            dsp.kernel("Bandstop", 11, 1, 0.3, 0.2, mesin)
        with pytest.raises(ValueError):
            dsp.kernel("SG", 4, mesin=mesin)
        with pytest.raises(ValueError):
            dsp.centered([1], [1, 1, 1], mesin)
    with pytest.raises(ValueError):
        rs.kernel("Bandstop", 21, 1.0, 0.1, 0.55)


def test_iir_sg():
    dekat(dsp.butter1(5, 100), signal.butter(1, 5, fs=100))
    for p in [0, 1]:
        dekat(signal.savgol_coeffs(9, p), np.ones(9) / 9)


def test_ekspor(tmp_path):
    x = np.arange(15, dtype=float)
    for mesin in ["Python", "Rust"]:
        p = ekspor(tmp_path / ("uji spasi " + mesin), x, x, x + 1, mesin)
        dekat(pd.read_csv(p).to_numpy(), np.column_stack([x, x, x + 1]))


def test_urutan():
    skor = np.random.default_rng(80).normal(size=(10, 4))
    t = np.arange(10)
    y = urutan(skor)
    idx = batas(y, t)
    assert np.all(np.diff(idx) > 0)
    optimum = max(
        skor[t, np.searchsorted(k, t, side="right")].sum()
        for k in combinations(t[1:], 3)
    )
    dekat(skor[t, y - 1].sum(), optimum)


@pytest.mark.parametrize("n", [1, 2, 3, 15, 256])
def test_arsip(n):
    x = np.arange(n, dtype=float)[:, None]
    y, f, a = analisis(x, 1)
    dekat(y[:, 0], [x[max(0, j - 3) : j + 4].mean() for j in range(n)])
    assert len(f) == (n // 2 + 1 if n >= 3 else 0)
    if n >= 3:
        w = np.hanning(n)
        v = np.abs(np.fft.rfft((y[:, 0] - y.mean()) * w)) / w.sum()
        v[1:] *= 2
        if n % 2 == 0:
            v[-1] /= 2
        dekat(a[:, 0], v, atol=1e-11)


def test_regresi_dengan_peta_sintetis(tmp_path):
    from enose_sps.polimer import regresi

    rng = np.random.default_rng(30)
    x = 20 + rng.random((640, 8))
    peta = pd.DataFrame(
        dict(
            awal=np.arange(0, 640, 80),
            uap=["contoh"] * 8,
            konsentrasi_persen=[1, 2, 3, 4] * 2,
        )
    )
    lokasi = tmp_path / "peta.csv"
    peta.to_csv(lokasi, index=False)
    regresi(x, lokasi, tmp_path)
    d = pd.read_csv(tmp_path / "regresi_uap.csv")
    assert len(d) == 8
    dekat(d.prediksi_persen, 10**d.log10_pred)
    peta.loc[1, "awal"] = 7
    peta.to_csv(lokasi, index=False)
    with pytest.raises(ValueError):
        regresi(x, lokasi, tmp_path)
