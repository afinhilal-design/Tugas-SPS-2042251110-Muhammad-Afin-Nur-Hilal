"""Pembaca arsip sumber. Arsip bersarang dan salinan metadata macOS dilewati."""

from pathlib import Path, PurePosixPath
from io import BytesIO
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MQ = [
    "MQ135",
    "MQ136",
    "MQ137",
    "MQ138",
    "MQ2",
    "MQ3",
    "MQ4",
    "MQ5",
    "MQ6",
    "MQ8",
    "MQ9",
]


def arsip(lokasi=None):
    calon = (
        [Path(lokasi)]
        if lokasi
        else [
            ROOT / "Datasets.zip",
            ROOT.parent / "Datasets.zip",
            Path.cwd() / "Datasets.zip",
        ]
    )
    for p in calon:
        if p.is_file():
            return p.resolve()
    raise FileNotFoundError(
        "Letakkan Datasets.zip di folder ini atau satu tingkat di atasnya, atau gunakan --arsip."
    )


def berkas(z, kata, akhir):
    return sorted(
        x
        for x in z.namelist()
        if kata in x
        and x.endswith(akhir)
        and not any(
            k.startswith(".") or k == "__MACOSX" for k in PurePosixPath(x).parts
        )
    )


def satu(z, kata, akhir):
    pilihan = berkas(z, kata, akhir)
    if len(pilihan) != 1:
        raise ValueError(
            f"Diharapkan satu sumber {kata} {akhir}, ditemukan {len(pilihan)}."
        )
    return pilihan[0]


def baca_dasar(z):
    gas = pd.read_csv(z.open(satu(z, "NH3H2 Gas", ".csv")))
    sapi = pd.read_excel(
        BytesIO(z.read(satu(z, "12_beef_cuts", ".xlsx"))), sheet_name=None
    )
    if len(sapi) != 12:
        raise ValueError("Periksa jumlah potongan daging.")
    for nama, d in sapi.items():
        if (
            not np.all(np.diff(d.Minute) == 1)
            or not np.isfinite(d[MQ + ["TVC", "Label"]].to_numpy()).all()
        ):
            raise ValueError(f"Interval atau isi tidak valid di {nama}.")
    return gas, sapi


def buah(z):
    for file in berkas(z, "NIR Spectral", ".csv"):
        d = pd.read_csv(z.open(file))
        v = d.value.str.partition(":")
        d["id_buah"] = v[0]
        d["waktu"] = pd.to_datetime(d.created_at, utc=True)
        yield Path(file).name, d, v[2].str.split(",", expand=True).astype(float)


def polimer(z):
    d = pd.read_excel(BytesIO(z.read(satu(z, "Estimation.xlsx", ".xlsx"))), header=None)
    a = d.iloc[0].ffill().str.extract(r"(\d+)", expand=False)
    b = d.iloc[1].str.extract(r"(\d+)", expand=False)
    nilai = d.iloc[2:].astype(float).copy()
    nilai.columns = [f"IDA{g}_S{k}" for g, k in zip(a, b)]
    return nilai.reset_index(drop=True)
