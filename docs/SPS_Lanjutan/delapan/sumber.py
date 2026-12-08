"""Baca rekaman asli di dalam Datasets.zip, tanpa mengekstrak arsip bersarang."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import PurePosixPath
from zipfile import ZipFile

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Dataset:
    folder: str
    nama: str
    folder_zip: str
    kanal: tuple[str, ...]
    sumbu: str
    unit_f: str
    delta: float
    kanal_grafik: str
    kolom_info: tuple[str, ...] = ()


MQ_SAPI = (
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
)
NIR = tuple(f"NIR_{k}" for k in range(1, 7))
IDA = tuple(f"IDA{a:02}_S{s:02}" for a in range(1, 9) for s in range(1, 8))
MQ_DAGING = (
    "MQ2",
    "MQ4",
    "MQ6",
    "MQ9",
    "MQ135",
    "MQ136",
    "MQ137",
    "MQ138",
    "suhu",
    "kelembapan",
)

DATASET = {
    1: Dataset(
        "01_kalibrasi",
        "Kalibrasi e-nose",
        "Calibration chemicals selection for electronic noses based on Silhouette coefficient",
        tuple(f"kolom_{i:02}" for i in range(6, 52)),
        "Waktu dalam segmen (s)",
        "Hz",
        1,
        "kolom_13",
        ("baris_sumber", "waktu_sumber"),
    ),
    2: Dataset(
        "02_potongan_sapi",
        "Potongan daging sapi",
        "Dataset for electronic nose from various beef cuts",
        MQ_SAPI,
        "Waktu (menit)",
        "siklus/menit",
        1,
        "MQ135",
        ("TVC", "Label"),
    ),
    4: Dataset(
        "04_buah_sayur",
        "Buah dan sayur",
        "MOS-Based Gas and NIR Spectral Sensors Data for Quality Analysis of Fruits and Vegetables",
        ("MQ135", "MQ4", "TGS2602") + NIR,
        "Indeks pengamatan",
        "siklus/pengamatan",
        1,
        "MQ135",
        ("baris_sumber", "waktu_utc", "id_sumber", "label_sumber"),
    ),
    5: Dataset(
        "05_respons_uap",
        "Respons sensor uap",
        "Multi-Task Spiking Neural Network for Simultaneous Vapor Recognition and Concentration Estimation",
        IDA,
        "Waktu dalam blok (s)",
        "Hz",
        30,
        "IDA01_S01",
        ("baris_excel",),
    ),
    6: Dataset(
        "06_campuran_nh3_h2",
        "Campuran NH₃ dan H₂",
        "NH3H2 Gas mixture dataset for Electronic Nose system",
        tuple(f"feature_{i}" for i in range(1, 11)),
        "Indeks baris dalam kondisi",
        "siklus/pengamatan",
        1,
        "feature_1",
        ("baris_sumber", "Gas_A", "Gas_B", "Label"),
    ),
    7: Dataset(
        "07_modulasi_termal",
        "Modulasi termal",
        "Staircase thermal modulation artificial OB dataset",
        tuple(f"sensor_{i:02}" for i in range(1, 31)),
        "Tegangan pemanas (V)",
        "siklus/V",
        0.2,
        "sensor_01",
    ),
    8: Dataset(
        "08_campuran_daging",
        "Campuran daging",
        "The dataset for pork adulteration from electronic nose system",
        MQ_DAGING,
        "Indeks pengamatan",
        "siklus/pengamatan",
        1,
        "MQ2",
    ),
}


@dataclass
class Rekaman:
    sumber: str  # Lokasi lengkap di dalam ZIP.
    bagian: str  # Misalnya nama sheet, nomor cuplikan, atau ID buah.
    data: pd.DataFrame  # Satu kolom per kanal, satu baris per posisi.
    posisi: np.ndarray
    info: dict | None = None  # Metadata per baris, disimpan bersama sinyal asli.
    label: str = ""  # Metadata per rekaman.
    duplikat_dari: str = ""  # Sumber lain dengan isi berkas persis sama.


def daftar_berkas(z: ZipFile, spec: Dataset) -> list[str]:
    hasil = []
    for nama in z.namelist():
        p = PurePosixPath(nama)
        if nama.endswith("/") or any(
            s.startswith(".") or s == "__MACOSX" for s in p.parts
        ):
            continue
        if spec.folder_zip in p.parts[:-1]:
            hasil.append(nama)
    if not hasil:
        raise ValueError(f"Folder sumber tidak ditemukan: {spec.folder_zip}")
    return sorted(hasil)


def tunggal(files, akhiran):
    cocok = [x for x in files if x.endswith(akhiran)]
    if len(cocok) != 1:
        raise ValueError(
            f"Diharapkan tepat satu berkas {akhiran!r}, ditemukan {len(cocok)}."
        )
    return cocok[0]


def kalibrasi(z, files, spec):
    pernah = {}
    for file in files:
        if "/data/dataset/" not in file or not file.endswith(".txt"):
            continue
        b = z.read(file)
        sidik = sha256(b).digest()
        duplikat = pernah.get(sidik, "")
        pernah.setdefault(sidik, file)
        # Mengikuti pemilihan kolom df.iloc[:, 5:51] dalam kode pengumpul data.
        d = pd.read_csv(
            BytesIO(b),
            sep=r"\s+",
            header=None,
            usecols=[2, 3, *range(5, 51)],
            encoding_errors="replace",
        )
        teks_waktu = d[2].astype(str) + " " + d[3].astype(str)
        waktu = pd.to_datetime(teks_waktu, format="%Y/%m/%d %H:%M:%S").to_numpy(
            "datetime64[s]"
        )
        batas = np.flatnonzero(np.diff(waktu) != np.timedelta64(1, "s")) + 1
        blok = np.r_[0, batas, len(d)]
        data = d.loc[:, 5:50].set_axis(spec.kanal, axis=1)
        for nomor, (a, b) in enumerate(zip(blok[:-1], blok[1:]), 1):
            bagian = f"{PurePosixPath(file).stem} / segmen {nomor}"
            yield Rekaman(
                file,
                bagian,
                data.iloc[a:b],
                np.arange(b - a),
                {
                    "baris_sumber": np.arange(a + 1, b + 1),
                    "waktu_sumber": teks_waktu.iloc[a:b].to_numpy(),
                },
                duplikat_dari=duplikat,
            )


def sapi(z, files, spec):
    file = tunggal(files, ".xlsx")
    for sheet, d in pd.read_excel(BytesIO(z.read(file)), sheet_name=None).items():
        menit = d["Minute"].to_numpy(dtype=float)
        if not np.all(np.diff(menit) == 1):
            raise ValueError(f"Interval pada sheet {sheet} berbeda dari satu menit.")
        yield Rekaman(
            file, sheet, d[list(spec.kanal)], menit, {k: d[k] for k in spec.kolom_info}
        )


def buah(z, files, spec):
    for file in [x for x in files if x.endswith(".csv")]:
        d = pd.read_csv(z.open(file), keep_default_na=False)
        kode = PurePosixPath(file).stem.split("-")[0].upper()
        nama = NIR if kode == "AS7263" else (kode,)
        if not set(nama).issubset(spec.kanal):
            raise ValueError(f"Kanal belum dikenali pada {file}.")
        kolom = d["value"].str.partition(":")
        if not kolom[1].eq(":").all():
            raise ValueError(f"ID spesimen tidak terbaca pada {file}.")
        nilai = (
            kolom[2].str.split(",", expand=True).astype(float).set_axis(nama, axis=1)
        )
        d = d.assign(
            spesimen=kolom[0],
            waktu=pd.to_datetime(d["created_at"], utc=True),
            baris=d.index + 2,
        )
        for identitas, part in d.groupby("spesimen", sort=False):
            part = part.sort_values("waktu", kind="stable")
            label = (
                part["label"]
                if "label" in part
                else part.get("level", pd.Series("", index=part.index))
            )
            info = {
                "baris_sumber": part["baris"].to_numpy(),
                "waktu_utc": part["created_at"].to_numpy(),
                "id_sumber": part["id"].to_numpy(),
                "label_sumber": label.to_numpy(),
            }
            yield Rekaman(
                file,
                f"{identitas} / {kode}",
                nilai.loc[part.index],
                np.arange(len(part)),
                info,
            )


def uap(z, files, spec, panjang):
    file = tunggal(files, ".xlsx")
    d = pd.read_excel(BytesIO(z.read(file)), sheet_name="Raw Data", header=None)
    grup = d.iloc[0].ffill().astype(str).str.extract(r"(\d+)", expand=False).astype(int)
    sensor = d.iloc[1].astype(str).str.extract(r"(\d+)", expand=False).astype(int)
    kanal = tuple(f"IDA{a:02}_S{s:02}" for a, s in zip(grup, sensor))
    if kanal != spec.kanal:
        raise ValueError(
            "Header IDA/sensor berbeda dari susunan yang didokumentasikan."
        )
    nilai = d.iloc[2:].set_axis(kanal, axis=1)
    for i, a in enumerate(range(0, len(nilai), panjang), 1):
        blok = nilai.iloc[a : a + panjang]
        # Blok analisis dalam urutan sheet. Workbook tidak memberi penanda batas percobaan.
        yield Rekaman(
            file,
            f"Raw Data / blok {i:02}",
            blok,
            np.arange(len(blok)) * spec.delta,
            {"baris_excel": np.arange(a + 3, a + 3 + len(blok))},
        )


def gas(z, files, spec):
    file = tunggal(files, ".csv")
    d = pd.read_csv(z.open(file))
    kondisi = ["Gas A", "Gas B", "Label"]
    nomor = d[kondisi].ne(d[kondisi].shift()).any(axis=1).cumsum()
    for i, bagian in d.groupby(nomor, sort=False):
        data = bagian[[c.replace("_", " ") for c in spec.kanal]].set_axis(
            spec.kanal, axis=1
        )
        label = bagian["Label"].iloc[0]
        yield Rekaman(
            file,
            f"Kondisi {i:02}",
            data,
            np.arange(len(data)),
            {
                "baris_sumber": bagian.index + 2,
                "Gas_A": bagian["Gas A"],
                "Gas_B": bagian["Gas B"],
                "Label": bagian["Label"],
            },
            label=str(label),
        )


def termal(z, files, spec):
    file = tunggal(files, "/data.xlsx")
    matriks = pd.read_excel(BytesIO(z.read(file)), header=None).to_numpy(dtype=float)
    label = pd.read_excel(BytesIO(z.read(tunggal(files, "/label.xlsx"))), header=None)
    if matriks.shape != (len(label), len(spec.kanal) * 15):
        raise ValueError(
            "data.xlsx harus memiliki 15 tingkat tegangan per sensor dan satu label per baris."
        )
    volt = np.round(2.6 + np.arange(15) * spec.delta, 1)
    for i, baris in enumerate(matriks):
        d = pd.DataFrame(baris.reshape(len(spec.kanal), 15).T, columns=spec.kanal)
        yield Rekaman(file, f"Sampel {i + 1:02}", d, volt, label=str(label.iloc[i, 0]))


def daging(z, files, spec):
    for file in [x for x in files if x.endswith(".csv")]:
        d = pd.read_csv(z.open(file), header=None).set_axis(spec.kanal, axis=1)
        nama = PurePosixPath(file).stem
        yield Rekaman(file, nama, d, np.arange(len(d)), label=nama.split("_")[0])


PEMBACA = {1: kalibrasi, 2: sapi, 4: buah, 6: gas, 7: termal, 8: daging}


def baca(z: ZipFile, nomor: int, blok_uap: int):
    spec = DATASET[nomor]
    files = daftar_berkas(z, spec)
    if nomor == 5:
        yield from uap(z, files, spec, blok_uap)
    else:
        yield from PEMBACA[nomor](z, files, spec)
