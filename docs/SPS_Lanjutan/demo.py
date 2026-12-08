"""Ambil bukti langsung dari GUI Qt dan bandingkan dua ekspor CSV."""

import argparse
from pathlib import Path
import os
import numpy as np
import pandas as pd
from PySide6.QtCore import QObject, QUrl, QEventLoop, QTimer
from aplikasi import buka


def run(hasil):
    bukti = hasil / "bukti"
    bukti.mkdir(parents=True, exist_ok=True)
    app, b, e = buka(hasil / "P1")
    if "Rust" not in b.engines:
        raise RuntimeError("Pasang ./rust untuk membandingkan kedua mesin.")
    w = e.rootObjects()[0]

    def pilih(nama, nilai, prop="currentIndex"):
        obj = w.findChild(QObject, nama)
        if obj is None or not obj.setProperty(prop, nilai):
            raise RuntimeError("Kontrol gagal diperbarui " + nama)

    def ambil(nama):
        w.hitung()
        loop = QEventLoop()
        QTimer.singleShot(300, loop.quit)
        loop.exec()
        if not b.plotUrl or not w.grabWindow().save(str(bukti / (nama + ".png"))):
            raise RuntimeError(b.status)

    ambil("01_python")
    assert b.saveCsv(QUrl.fromLocalFile(str((bukti / "python.csv").resolve())))
    pilih("mesin", 1)
    ambil("02_rust")
    assert b.saveCsv(QUrl.fromLocalFile(str((bukti / "rust.csv").resolve())))
    a = pd.read_csv(bukti / "python.csv")
    c = pd.read_csv(bukti / "rust.csv")
    np.testing.assert_allclose(a, c, rtol=1e-10, atol=1e-11)
    print("Dua ekspor MA21 cocok. Selisih terbesar", abs(a - c).to_numpy().max())
    pilih("filter", 3)
    pilih("lebar", 101, "value")
    ambil("03_bandstop")
    pilih("tab", 1)
    ambil("04_validasi")
    pilih("modelP1", 5)
    ambil("05_jam")
    w.close()
    e.deleteLater()
    from PySide6.QtCore import QCoreApplication, QEvent

    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    app.processEvents()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "folder", type=Path, nargs="?", default=Path(__file__).parent / "hasil"
    )
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ.setdefault("QT_QUICK_BACKEND", "software")
    run(p.parse_args().folder.resolve())
