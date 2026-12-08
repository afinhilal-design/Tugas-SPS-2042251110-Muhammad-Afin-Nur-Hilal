"""Jalankan GUI Qt. Pilih Python atau Rust di panel kiri."""

import argparse
from pathlib import Path
import sys
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle
from enose_sps.backend import Backend
from enose_sps.data import ROOT


def buka(folder):
    QQuickStyle.setStyle("Fusion")
    app = QGuiApplication.instance() or QGuiApplication([])
    backend = Backend(folder)
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("backend", backend)
    engine.load(QUrl.fromLocalFile(str(ROOT / "qml/Main.qml")))
    if not engine.rootObjects():
        raise RuntimeError("Qt gagal memuat Main.qml.")
    return app, backend, engine


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--folder", type=Path, default=ROOT / "hasil/P1")
    args = p.parse_args()
    app, backend, engine = buka(args.folder)
    sys.exit(app.exec())
