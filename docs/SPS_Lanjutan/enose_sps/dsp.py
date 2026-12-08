"""Perhitungan Python dan pemilihan mesin Python/Rust."""

import numpy as np
from scipy import signal

try:
    import sps_rust as rs
except ModuleNotFoundError as exc:
    if exc.name != "sps_rust":
        raise
    rs = None


def rust():
    if rs is None:
        raise RuntimeError(
            "Pasang modul Rust dari folder proyek dengan python -m pip install ./rust."
        )
    return rs


def vektor(x):
    a = np.ascontiguousarray(x, dtype=np.float64)
    if a.ndim != 1 or not len(a) or not np.isfinite(a).all():
        raise ValueError("Masukan harus satu dimensi, berisi, dan berhingga.")
    return a


def gabung(x, z):
    x, z = vektor(x), vektor(z)
    if len(x) != len(z):
        raise ValueError("Panjang sinyal harus sama.")
    return x + z, x - z, x * z


def convolve(x, h):
    x, h = vektor(x), vektor(h)
    y = np.zeros(len(x) + len(h) - 1)
    # Geser dan jumlahkan. Setiap suku x[n] menyumbang satu salinan h.
    for j, w in enumerate(h):
        y[j : j + len(x)] += w * x
    return y


def konvolusi_fft(x, h, panjang=None):
    x, h = vektor(x), vektor(h)
    n = len(x) + len(h) - 1
    L = (1 << (n - 1).bit_length()) if panjang is None else panjang
    if L < n:
        raise ValueError("Panjang FFT kurang dari N+M-1.")
    return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(h, L), L)[:n]


def dft(x, inverse=False):
    x = np.asarray(x, complex)
    if x.ndim != 1 or not len(x) or not np.isfinite(x).all():
        raise ValueError("Masukan DFT tidak valid.")
    n = np.arange(len(x))
    tanda = 1 if inverse else -1
    basis = np.exp(tanda * 2j * np.pi * np.outer(n, n) / len(x))
    return (basis @ x) / (len(x) if inverse else 1)


def satu_sisi(spektrum, nfft, gain):
    amp = np.abs(spektrum[: nfft // 2 + 1]) / gain
    amp[1 : (nfft + 1) // 2] *= 2
    return amp


def amplitudo(x, fs=1.0, window="hann", panjang=None, mesin="Python", pusat=False):
    x = vektor(x)
    nfft = len(x) if panjang is None else panjang
    if nfft < len(x) or fs <= 0:
        raise ValueError("Periksa laju cuplik dan ukuran FFT.")
    w = signal.get_window(window, len(x), fftbins=True)
    v = np.pad((x - np.mean(x) if pusat else x) * w, (0, nfft - len(x)))
    if mesin == "Rust":
        re, im = rust().fft(vektor(v))
        X = np.asarray(re) + 1j * np.asarray(im)
    else:
        X = np.fft.rfft(v)
    return np.fft.rfftfreq(nfft, 1 / fs), satu_sisi(X, nfft, w.sum())


def kernel(jenis, m, fs=1.0, lo=0.08, hi=0.16, mesin="Python"):
    if jenis == "Mentah":
        return np.ones(1)
    if m < 3 or m % 2 == 0:
        raise ValueError("Panjang harus ganjil dan minimal 3.")
    if jenis == "Bandstop" and not 0 < lo < hi < fs / 2:
        raise ValueError("Batas harus memenuhi 0 < bawah < atas < Nyquist.")
    if mesin == "Rust":
        return np.asarray(rust().kernel(jenis, m, fs, lo, hi))
    if jenis == "MA":
        return np.ones(m) / m
    if jenis == "SG":
        return signal.savgol_coeffs(m, 2)
    if jenis == "Bandstop":
        return signal.firwin(m, [lo, hi], window="hamming", pass_zero="bandstop", fs=fs)
    raise ValueError("Jenis filter tidak dikenal.")


def centered(x, h, mesin="Python"):
    x, h = vektor(x), vektor(h)
    if len(h) % 2 == 0 or len(h) > len(x):
        raise ValueError("Butuh kernel ganjil yang muat pada sinyal.")
    if mesin == "Rust":
        return np.asarray(rust().centered(x, h))
    return np.convolve(np.pad(x, len(h) // 2, mode="reflect"), h, "valid")


def butter1(fc, fs):
    if not 0 < fc < fs / 2:
        raise ValueError("Batas di luar interval Nyquist.")
    k = np.tan(np.pi * fc / fs)
    return np.array([k, k]) / (1 + k), np.array([1.0, (k - 1) / (1 + k)])


def goertzel(x, k):
    x = vektor(x)
    omega = 2 * np.pi * k / len(x)
    a = 2 * np.cos(omega)
    prev = prev2 = 0.0
    for u in x:
        s = u + a * prev - prev2
        prev2, prev = prev, s
    return (prev - np.exp(-1j * omega) * prev2) * np.exp(-1j * omega * (len(x) - 1))


def hampel(x, k=9, beda=False, nsigma=3.0):
    x = vektor(x)
    if k < 3 or k % 2 == 0:
        raise ValueError("Lebar Hampel harus ganjil dan minimal tiga.")
    v = np.lib.stride_tricks.sliding_window_view(np.pad(x, k // 2, mode="reflect"), k)
    pusat = np.median(v, axis=1)
    basis = np.diff(v, axis=1) if beda else v
    mad = np.median(np.abs(basis - np.median(basis, axis=1)[:, None]), axis=1)
    batas = nsigma * 1.4826 * mad / (np.sqrt(2) if beda else 1.0)
    ganti = np.abs(x - pusat) > batas
    return np.where(ganti, pusat, x), ganti
