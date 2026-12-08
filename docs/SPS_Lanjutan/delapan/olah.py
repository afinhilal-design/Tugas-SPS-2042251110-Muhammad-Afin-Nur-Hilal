"""Bangun arsip interaktif dan statistik dengan konvensi MA7 dari tugas awal."""

import base64
import gzip
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d
from .sumber import DATASET, baca
from enose_sps.tampilan import plt, gambar

HERE = Path(__file__).resolve().parent
CATATAN = {
    1: "Batas segmen mengikuti selang satu detik. Salinan identik tetap dihitung sesuai inventaris awal. Kolom 06–51 mengikuti urutan berkas.",
    2: "Satu lembar kerja mewakili satu potongan. Sebelas sensor MQ dicatat setiap menit. TVC dan Label dipakai sebagai acuan pada proyek P1.",
    3: "Cakupan bagian ini berupa inventaris arsip. Jumlah berkas, rekaman, deret dan baris berasal dari ringkasan pengolahan awal.",
    4: "Setiap spesimen diurutkan berdasarkan waktu. Jarak waktu berubah, sehingga sumbu menyatakan urutan pengamatan. Sebagian rekaman hanya memiliki dua titik.",
    5: "Satu sampel setiap 30 detik. Pembagian 80 titik mengikuti posisi pada lembar kerja. Batas paparan dan konsentrasi memerlukan peta eksperimen.",
    6: "Setiap kondisi berada pada blok terpisah. Satuan frekuensi mengikuti indeks pengamatan karena interval waktu fisik belum diketahui.",
    7: "Sumbu mendatar adalah tegangan pemanas dengan langkah 0,2 V. Tujuh titik mencakup bentang 1,2 V pada bagian tengah.",
    8: "Setiap berkas memuat 60 atau 120 pengamatan. Tersedia delapan kanal MQ, suhu dan kelembapan. Baca spektrum menurut urutan pengamatan.",
}


def analisis(x, dt):
    n = len(x)
    y = uniform_filter1d(x, size=7, axis=0, mode="constant") / uniform_filter1d(
        np.ones((n, 1)), 7, axis=0, mode="constant"
    )
    if n < 3:
        return y, np.empty(0), np.empty((0, x.shape[1]))
    w = np.hanning(n)[:, None]
    amp = abs(np.fft.rfft((y - y.mean(axis=0)) * w, axis=0)) / w.sum()
    amp[1 : (n + 1) // 2] *= 2
    return y, np.fft.rfftfreq(n, dt), amp


def grafik(p, i, t, x, y, f, a, d, kanal):
    fig, ax = plt.subplots(2, 1, figsize=(9, 5.5))
    ax[0].plot(t, x, color="#9228be", lw=1, label="Asli")
    ax[0].plot(t, y, color="#008374", lw=1.6, label="MA7")
    ax[0].set(xlabel=d.sumbu, ylabel=kanal, xlim=(t[0], t[-1]))
    ax[0].legend(ncol=2, loc="best")
    ax[1].vlines(f, 0, a, color="#9228be", lw=1)
    ax[1].set(
        xlabel="Frekuensi (" + d.unit_f + ")",
        ylabel="Amplitudo MA7",
        xlim=(0, f[-1] * 1.01),
        ylim=(0, None),
    )
    gambar(fig, p / f"data_{i}.png")


def tulis_blok(folder, kode, isi):
    b = json.dumps(
        isi, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode()
    data = base64.b64encode(gzip.compress(b, compresslevel=4, mtime=0)).decode()
    (folder / f"{kode}.js").write_text(
        f'kirimBlok("{kode}","{data}");', encoding="utf8"
    )


def run(z, p):
    p.mkdir(parents=True, exist_ok=True)
    folder = p / "blok"
    folder.mkdir(exist_ok=True)
    inventaris = pd.read_csv(HERE / "inventaris.csv").fillna("")
    inventaris.to_csv(p / "inventaris.csv", index=False)
    katalog = []
    ringkasan = []
    uji = []
    for row in inventaris.itertuples(index=False):
        i = row.nomor
        print("Arsip delapan dataset —", row.dataset, flush=True)
        entri = dict(
            id=i,
            nama=row.dataset,
            berkas=row.file_sinyal,
            rekaman=row.rekaman_atau_blok,
            deret=row.deret_kanal,
            baris=row.baris_sinyal,
            nilai=row.nilai_sensor_diolah,
            catatan=CATATAN[i],
            unit=row.satuan_frekuensi,
            daftar=[],
            kanal=row.contoh_kanal,
        )
        katalog.append(entri)
        if i == 3:
            continue
        d = DATASET[i]
        entri.update(sumbu=d.sumbu, dt=d.delta)
        blok = {}
        volume = 0
        seri = 0
        stat = []
        hitung = [0, 0, 0]
        for j, rec in enumerate(baca(z, i, 80), 1):
            rid = f"R{j:04d}"
            kode = f"d{i}_{seri:03d}"
            x = rec.data.to_numpy(float)
            n, c = x.shape
            if not np.isfinite(x).all():
                raise ValueError(rec.bagian)
            y, f, a = analisis(x, d.delta)
            kolom = list(rec.data.columns)
            nama = rec.bagian
            if i == 6:
                nama += f"  ({rec.info['Gas_A'].iloc[0]}, {rec.info['Gas_B'].iloc[0]})"
            if rec.duplikat_dari:
                nama += "  ·  salinan"
            obj = dict(
                kolom=kolom,
                awal=float(rec.posisi[0]),
                x=x.T.tolist(),
                file=Path(rec.sumber).name,
            )
            entri["daftar"].append(dict(id=rid, nama=nama, n=n, blok=kode))
            blok[rid] = obj
            volume += n * c
            if volume > 320000:
                tulis_blok(folder, kode, blok)
                blok = {}
                volume = 0
                seri += 1
            hitung = np.add(hitung, [n, n * c, c])
            rms = np.sqrt(np.mean((x - y) ** 2, axis=0))
            den = np.std(np.diff(x, axis=0), axis=0) if n > 2 else np.zeros(c)
            rasio = np.full(c, np.nan)
            if n > 2:
                np.divide(
                    np.std(np.diff(y, axis=0), axis=0),
                    den,
                    out=rasio,
                    where=den > 1e-12,
                )
            for k, kanal in enumerate(kolom):
                valid = len(f) > 1 and np.ptp(y[:, k]) > 1e-12
                b = np.argmax(a[1:, k]) + 1 if valid else 0
                stat.append(
                    dict(
                        dataset=i,
                        id=rid,
                        bagian=nama,
                        kanal=kanal,
                        n=n,
                        rms=rms[k],
                        rasio=rasio[k],
                        f_puncak=f[b] if valid else None,
                        amplitudo=a[b, k] if valid else None,
                        rata=x[:, k].mean(),
                        minimum=x[:, k].min(),
                        maksimum=x[:, k].max(),
                        df=1 / (n * d.delta) if n >= 3 else None,
                    )
                )
            if rid == row.contoh_rekaman:
                entri.update(pilih=rid, contoh=obj)
                k = kolom.index(row.contoh_kanal)
                grafik(p, i, rec.posisi, x[:, k], y[:, k], f, a[:, k], d, kolom[k])
                ac = pd.read_csv(HERE / f"acuan_{i}_sinyal_filtered.csv")
                af = pd.read_csv(HERE / f"acuan_{i}_fft_spectrum.csv")
                got = np.column_stack([rec.posisi, x[:, k], y[:, k]])
                fft = np.column_stack([np.arange(len(f)), f, a[:, k]])
                for label, v, ref in [("sinyal", got, ac), ("spektrum", fft, af)]:
                    np.testing.assert_allclose(v, ref.to_numpy(), atol=1e-8, rtol=2e-9)
                    uji.append(
                        dict(
                            dataset=i,
                            tabel=label,
                            selisih_maks=abs(v - ref.to_numpy()).max(),
                        )
                    )
        if blok:
            tulis_blok(folder, kode, blok)
        assert len(entri["daftar"]) == row.rekaman_atau_blok and list(hitung) == [
            row.baris_sinyal,
            row.nilai_sensor_diolah,
            row.deret_kanal,
        ]
        s = pd.DataFrame(stat)
        entri.update(median=float(s.rasio.median()), jumlah=int(s.rasio.count()))
        ringkasan.append(s)
    pd.concat(ringkasan).to_csv(
        p / "statistik_per_deret.csv", index=False, float_format="%.12g"
    )
    pd.DataFrame(uji).to_csv(p / "uji_acuan.csv", index=False)
    (p / "katalog.json").write_text(
        json.dumps(katalog, ensure_ascii=False), encoding="utf8"
    )


def halaman(p):
    template = (HERE / "tampilan.html").read_text(encoding="utf8")
    katalog = json.loads((p / "katalog.json").read_text(encoding="utf8"))
    for penuh, nama in [(True, "Dashboard.html"), (False, "Dashboard_Ringkas.html")]:
        if not penuh:
            for d in katalog:
                if d["daftar"]:
                    d["daftar"] = [r for r in d["daftar"] if r["id"] == d["pilih"]]
        isi = json.dumps(katalog, ensure_ascii=False).replace("</", "<\\/")
        (p / nama).write_text(
            template.replace("KATALOG_DATA", isi).replace(
                "VERSI_PENUH", str(penuh).lower()
            ),
            encoding="utf8",
        )
