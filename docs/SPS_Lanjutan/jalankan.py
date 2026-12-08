"""Ulangi analisis SPS dari Datasets.zip dengan satu perintah."""

import argparse
import hashlib
import importlib.metadata as meta
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["PYTHONUTF8"] = "1"
os.environ["PYO3_PYTHON"] = sys.executable
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")
from enose_sps import data, modul1, proyek, eksperimen, kalibrasi, klasifikasi, polimer
from enose_sps.tampilan import simpan
from delapan import olah, latex

ROOT = data.ROOT


def hash_file(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def panggil(cmd, log, cwd=ROOT):
    with log.open("w", encoding="utf8") as f:
        status = subprocess.run(
            [str(a) for a in cmd], cwd=cwd, stdout=f, stderr=subprocess.STDOUT
        )
    if status.returncode:
        teks = log.read_text(encoding="utf8", errors="replace")
        raise RuntimeError(teks[-1800:] + "\nLihat " + str(log))


def verifikasi(b, arsip):
    b.mkdir(parents=True, exist_ok=True)
    if not shutil.which("cargo"):
        raise RuntimeError(
            "Pasang Rust beserta Cargo, lalu buka ulang terminal VS Code."
        )
    panggil(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
        b / "pytest.txt",
    )
    panggil(
        ["cargo", "test", "--locked", "--manifest-path", "rust/Cargo.toml", "--lib"],
        b / "cargo.txt",
    )
    versi = {
        n: meta.version(n)
        for n in [
            "numpy",
            "scipy",
            "pandas",
            "matplotlib",
            "openpyxl",
            "scikit-learn",
            "PySide6-Essentials",
            "pytest",
            "python-docx",
            "sps-lanjut",
        ]
    }
    simpan(
        dict(
            python=platform.python_version(),
            sistem=platform.system(),
            arsitektur=platform.machine(),
            rust=subprocess.check_output(["rustc", "--version"], text=True).strip(),
            paket=versi,
            arsip=arsip.name,
            sha256=hash_file(arsip),
            benih_bootstrap=2042251110,
            benih_lipatan=42,
        ),
        b / "lingkungan.json",
    )
    daftar = [
        *ROOT.glob("*.py"),
        *ROOT.glob("enose_sps/*.py"),
        *ROOT.glob("tests/*.py"),
        *ROOT.glob("delapan/*.py"),
        ROOT / "delapan/tampilan.html",
        ROOT / "qml/Main.qml",
        ROOT / "rust/src/lib.rs",
        ROOT / "rust/Cargo.lock",
    ]
    simpan(
        {p.relative_to(ROOT).as_posix(): hash_file(p) for p in sorted(daftar)},
        b / "hash_kode.json",
    )


def pdf(out, b):
    office = shutil.which("soffice")
    if not office and os.name == "nt":
        kandidat = (
            Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
            / "LibreOffice/program/soffice.exe"
        )
        if kandidat.exists():
            office = str(kandidat)
    if office:
        with tempfile.TemporaryDirectory() as tmp:
            profil = Path(tmp).resolve().as_uri()
            panggil(
                [
                    office,
                    "-env:UserInstallation=" + profil,
                    "--headless",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    out,
                    *sorted(out.glob("*.docx")),
                ],
                b / "konversi.txt",
            )
        for p in out.glob("*.docx"):
            if not p.with_suffix(".pdf").exists():
                raise RuntimeError("Ekspor PDF gagal untuk " + str(p))
    else:
        print("Dokumen Word siap. Gunakan Save As PDF di Word jika perlu.")
    tex = out / "LaTeX"
    if shutil.which("tectonic"):
        panggil(["tectonic", "main.tex"], b / "tex.txt", tex)
    elif shutil.which("pdflatex"):
        for i in (1, 2):
            panggil(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                b / f"tex{i}.txt",
                tex,
            )
    else:
        print("Sumber LaTeX siap. Kompilasi main.tex di Overleaf atau dengan pdfLaTeX.")
        return
    shutil.copyfile(tex / "main.pdf", out / "Laporan_8_Dataset.pdf")


def laporan(base):
    from enose_sps import laporan_dasar, laporan_latihan, laporan_proyek

    h = base / "hasil"
    out = base / "laporan"
    for modul in (laporan_dasar, laporan_latihan, laporan_proyek):
        modul.run(h, out)
    latex.run(h / "delapan", out / "LaTeX")
    pdf(out, h / "bukti")


def baru(target):
    if target:
        p = target.resolve()
        if p.exists() and any(p.iterdir()):
            raise FileExistsError("Pilih folder keluaran baru atau kosong.")
        p.mkdir(parents=True, exist_ok=True)
        return p
    i = 1
    while True:
        p = ROOT / ("ulangan" if i == 1 else f"ulangan_{i}")
        try:
            p.mkdir()
            return p
        except FileExistsError:
            i += 1


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--arsip", type=Path, help="Lokasi Datasets.zip")
    a.add_argument(
        "--output",
        type=Path,
        help="Folder baru atau kosong. Bawaan ulangan, ulangan_2, dst.",
    )
    a.add_argument(
        "--peta-uap",
        type=Path,
        help="CSV dengan awal, uap, konsentrasi_persen terverifikasi untuk soal 5.4.",
    )
    args = a.parse_args()
    sumber = data.arsip(args.arsip)
    if args.peta_uap and not args.peta_uap.is_file():
        raise FileNotFoundError(args.peta_uap)
    base = baru(args.output)
    h = base / "hasil"
    b = h / "bukti"
    p = h / "latihan"
    p.mkdir(parents=True)
    print("Folder hasil", base, flush=True)
    print("[1/7] Uji Python dan Rust", flush=True)
    verifikasi(b, sumber)
    with ZipFile(sumber) as z:
        print("[2/7] Praktikum Modul 1", flush=True)
        gas, sapi = data.baca_dasar(z)
        modul1.run(z, gas, sapi, h / "modul1")
        print("[3/7] Latihan Modul 2 dan pengukuran waktu", flush=True)
        simpan(eksperimen.run(gas, p), p / "iir.json")
        simpan(kalibrasi.kalibrasi(z, p), p / "kalibrasi.json")
        klasifikasi.pangan(z, p)
        klasifikasi.ob(z, p)
        simpan(polimer.run(data.polimer(z), p, args.peta_uap), p / "polimer.json")
        if args.peta_uap:
            shutil.copyfile(args.peta_uap, p / "peta_digunakan.csv")
        print(
            "[4/7] P1. Validasi bersarang pada 12 potongan. Tahap ini memerlukan waktu.",
            flush=True,
        )
        proyek.run(sapi, h / "P1")
        print("[5/7] Dashboard dan pembandingan dengan arsip awal", flush=True)
        olah.run(z, h / "delapan")
        olah.halaman(h / "delapan")
    print("[6/7] Verifikasi GUI dan ekspor CSV", flush=True)
    panggil([sys.executable, "demo.py", h], b / "qt.txt")
    print("[7/7] Menulis laporan Word dan LaTeX", flush=True)
    laporan(base)
    print("Selesai. Buka", base / "laporan")
    print("Dashboard", h / "delapan/Dashboard.html")


if __name__ == "__main__":
    main()
