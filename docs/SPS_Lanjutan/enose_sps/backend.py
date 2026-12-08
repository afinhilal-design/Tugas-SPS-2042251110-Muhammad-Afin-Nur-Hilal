"""Backend Qt bersama untuk mesin numerik NumPy dan Rust/PyO3."""

from pathlib import Path
from tempfile import TemporaryDirectory, NamedTemporaryFile
import os
import numpy as np
import pandas as pd
from scipy import signal
from PySide6.QtCore import QObject, Slot, Signal, Property, QUrl
from . import dsp
from .data import MQ
from .dsp import amplitudo, centered, kernel, vektor
from .tampilan import plt, BIRU, JINGGA, ABU


def ekspor(tujuan, t, x, y, mesin):
    target = Path(tujuan)
    if target.suffix.lower() != ".csv":
        target = target.with_name(target.name + ".csv")
    with NamedTemporaryFile(dir=target.parent, suffix=".csv", delete=False) as tmp:
        path = Path(tmp.name)
    try:
        if mesin == "Rust":
            dsp.rust().save_csv(str(path), t, x, y)
        else:
            pd.DataFrame(dict(menit=t, asli=x, filter=y)).to_csv(path, index=False)
        os.replace(path, target)
    finally:
        path.unlink(missing_ok=True)
    return target


class Backend(QObject):
    berubah = Signal()

    def __init__(self, folder):
        super().__init__()
        self.folder = Path(folder)
        self.data = pd.read_csv(self.folder / "sensor_gui.csv")
        self.tr = pd.read_csv(self.folder / "transisi.csv")
        self.temp = TemporaryDirectory(prefix="sps_qt_")
        self.serial = 0
        self.gambar = ""
        self.pesan = ""
        self.keterangan = ""
        self.terakhir = None

    @Property("QStringList", constant=True)
    def engines(self):
        return ["Python", "Rust"] if dsp.rs is not None else ["Python"]

    @Property("QStringList", constant=True)
    def cuts(self):
        return self.data.potongan.drop_duplicates().tolist()

    @Property("QStringList", constant=True)
    def channels(self):
        return MQ

    @Property(str, notify=berubah)
    def plotUrl(self):
        return self.gambar

    @Property(str, notify=berubah)
    def status(self):
        return self.pesan

    @Property(str, notify=berubah)
    def timing(self):
        return self.keterangan

    @Property(bool, notify=berubah)
    def ready(self):
        return self.terakhir is not None

    def set_plot(self, fig):
        self.serial += 1
        nama = Path(self.temp.name) / f"plot_{self.serial}.png"
        fig.savefig(nama, dpi=140, facecolor="white")
        plt.close(fig)
        self.gambar = QUrl.fromLocalFile(str(nama)).toString()
        (nama.parent / f"plot_{self.serial - 2}.png").unlink(missing_ok=True)

    @Slot(str, str, str, str, int, float, float)
    def process(self, potongan, kanal, mesin, jenis, m, lo, hi):
        try:
            d = self.data[self.data.potongan == potongan]
            t = d.Minute.to_numpy(float)
            x = vektor(d[kanal])
            h = kernel(jenis, m, 1.0, lo, hi, mesin)
            y = centered(x, h, mesin)
            fig, ax = plt.subplots(2, 2, figsize=(10.5, 6.3))
            fig.subplots_adjust(
                left=0.09, right=0.97, top=0.925, bottom=0.095, hspace=0.55, wspace=0.32
            )
            a, b, c, e = ax.flat
            a.plot(t, x, lw=0.7, c=ABU, label="Asli")
            a.plot(t, y, lw=1.2, c=JINGGA, label="Keluaran")
            a.set(xlabel="Menit", ylabel=kanal, xlim=(t[0], t[-1]))
            a.legend(ncol=2, loc="best", fontsize=8)
            for v, nama, warna in [(x, "Asli", ABU), (y, "Keluaran", JINGGA)]:
                f, A = amplitudo(v, mesin=mesin, pusat=True)
                b.semilogy(f[1:], np.maximum(A[1:], 1e-9), lw=0.75, c=warna, label=nama)
            b.set(xlabel="Siklus/menit", ylabel="Amplitudo", xlim=(0, 0.5))
            f, H = signal.freqz(h, worN=2048, fs=1)
            c.plot(f, 20 * np.log10(np.maximum(abs(H), 1e-5)), lw=1.1, c=BIRU)
            if jenis == "Bandstop":
                c.axvspan(lo, hi, alpha=0.12, color=JINGGA)
            c.set(
                xlim=(0, 0.5),
                ylim=(-90, 6),
                xlabel="Siklus/menit",
                ylabel="Magnitudo (dB)",
            )
            f, tt, S = signal.stft(
                y,
                fs=1.0,
                window="hann",
                nperseg=256,
                noverlap=224,
                detrend="linear",
                padded=False,
                boundary=None,
            )
            db = 20 * np.log10(np.maximum(abs(S), 1e-7))
            im = e.pcolormesh(
                tt + t[0], f, db, shading="auto", cmap="viridis", vmin=-100, vmax=0
            )
            e.grid(False)
            e.set(xlabel="Menit tengah", ylabel="Siklus/menit")
            fig.colorbar(im, ax=e, pad=0.025, label="dB re 1 unit")
            for pane, judul in zip(
                ax.flat,
                [
                    "Respons sensor",
                    "FFT satu sisi dengan Hann",
                    "Respons frekuensi filter",
                    "STFT keluaran, 256 titik",
                ],
            ):
                pane.set_title(judul, loc="left", fontsize=12, pad=9)
            self.set_plot(fig)
            self.terakhir = (t, x, y, mesin)
            self.pesan = f"{mesin} menghitung {len(t)} titik untuk {kanal}."
            metode = "Mentah" if jenis == "Mentah" else jenis + str(m)
            subset = self.tr[
                (self.tr.potongan == potongan) & (self.tr.metode == metode)
            ]
            if len(subset):
                self.keterangan = (
                    "P1 memakai 11 kanal. Galat waktu untuk tiga transisi berturut-turut (menit)   "
                    + "   /   ".join(f"{j:+d}" for j in subset.galat)
                )
            else:
                self.keterangan = "Tampilan satu kanal. Hasil validasi P1 tersedia untuk Mentah, MA5, MA21, MA51 dan SG21."
        except Exception as exc:
            self.terakhir = None
            self.pesan = str(exc)
            self.keterangan = "Periksa parameter lalu hitung ulang."
            self.gambar = ""
            plt.close("all")
        self.berubah.emit()

    @Slot(str, str)
    def validation(self, potongan, metode):
        a = self.tr[(self.tr.potongan == potongan) & (self.tr.metode == metode)]
        if len(a) != 3:
            self.pesan = "Pilih salah satu metode P1."
            self.berubah.emit()
            return
        fig, ax = plt.subplots(
            2, 1, figsize=(10.5, 6.3), gridspec_kw={"height_ratios": [1, 1.3]}
        )
        fig.subplots_adjust(left=0.11, right=0.96, top=0.92, bottom=0.11, hspace=0.55)
        for col, label, color in [
            ("acuan", "Label TVC", BIRU),
            ("prediksi", metode, JINGGA),
        ]:
            ax[0].step(
                [1, *a[col], 2220],
                [1, 2, 3, 4, 4],
                where="post",
                label=label,
                color=color,
                lw=2,
            )
        ax[0].set(
            yticks=[1, 2, 3, 4],
            ylabel="Kelas mutu",
            xlabel="Menit",
            xlim=(1, 2220),
            ylim=(0.8, 4.3),
        )
        ax[0].set_title("Potongan uji  /  " + potongan, loc="left")
        ax[0].legend(loc="lower right")
        vals = self.tr[self.tr.metode == metode]
        for j, (k, g) in enumerate(vals.groupby("transisi", sort=False)):
            ax[1].scatter(np.arange(1, 13) + 0.13 * (j - 1), g.galat, s=32, label=k)
        ax[1].axhline(0, lw=0.9, c=ABU)
        ax[1].set(
            xticks=range(1, 13),
            ylabel="Galat (menit)",
            xlabel="Nomor potongan yang ditahan",
        )
        ax[1].set_title("Galat positif berarti prediksi terlambat", loc="left")
        ax[1].legend(ncol=3, loc="lower right", bbox_to_anchor=(1, 1), borderaxespad=0)
        self.set_plot(fig)
        self.terakhir = None
        mae = f"{vals.absolut.mean():.2f}".replace(".", ",")
        self.pesan = f"Validasi 12 lipatan. MAE keseluruhan {mae} menit."
        self.keterangan = "Menit acuan → prediksi      " + "      /      ".join(
            f"{r.acuan} → {r.prediksi}" for r in a.itertuples()
        )
        self.berubah.emit()

    @Slot(QUrl, result=bool)
    def saveCsv(self, url):
        if self.terakhir is None or not url.isLocalFile():
            return False
        try:
            target = ekspor(url.toLocalFile(), *self.terakhir)
            self.pesan = "CSV tersimpan di " + str(target)
            ok = True
        except OSError as exc:
            self.pesan = str(exc)
            ok = False
        self.berubah.emit()
        return ok
