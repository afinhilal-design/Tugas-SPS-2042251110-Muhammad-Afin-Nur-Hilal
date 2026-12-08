"""Latihan 1.1, 4.3, dan 5.2. Pertahankan jejak tiap berkas dan duplikat."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import signal
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from .data import berkas
from .dsp import hampel
from .tampilan import plt, gambar, csv


def panjang_saturasi(a):
    # Deret panjang di rel bawah adalah kriteria operasional eksklusi.
    panjang = 0
    for m in (a <= -4999).T:
        batas = np.diff(np.r_[0, m.astype(int), 0])
        runs = np.flatnonzero(batas == -1) - np.flatnonzero(batas == 1)
        if len(runs):
            panjang = max(panjang, int(max(runs)))
    return panjang


def uji_hampel(x, p):
    biasa, g1 = hampel(x)
    beda, g2 = hampel(x, beda=True)
    csv(
        dict(
            n=np.arange(len(x)),
            asli=x,
            Hampel=biasa,
            Hampel_beda=beda,
            ganti_lama=g1,
            ganti_baru=g2,
        ),
        p / "Hampel_G31.csv",
    )
    fig, ax = plt.subplots(figsize=(8.9, 3.1))
    for a, s in [(x, "Asli"), (biasa, "MAD sinyal"), (beda, "MAD beda")]:
        ax.plot(np.arange(110, 141), a[110:141], marker=".", lw=1.45, label=s)
    ax.set(xlabel="Indeks pencatatan G31", ylabel="Nilai kanal")
    ax.legend()
    gambar(fig, p / "hampel.png")
    return dict(
        asli=x[123],
        lama=biasa[123],
        baru=beda[123],
        ganti_lama=g1[3:243].sum(),
        ganti_baru=g2[3:243].sum(),
    )


def kalibrasi(z, p):
    audit = []
    fitur = []
    seen = {}
    kanal = []
    spike = None
    for file in berkas(z, "/data/dataset/", ".txt"):
        raw = z.read(file)
        sidik = sha256(raw).hexdigest()
        nama = Path(file).stem
        tgl, gas, dosis, ulang = nama.split("-")[:4]
        batch = 1 if tgl < "20220401" else 2
        dosis = int(dosis.replace("ppm", ""))
        dup = seen.get(sidik, "")
        seen.setdefault(sidik, nama)
        # Kolom fisik 6–12 lingkungan, 13–51 gas (G1 sampai G39).
        semua = pd.read_csv(
            BytesIO(raw),
            sep=r"\s+",
            header=None,
            usecols=range(5, 51),
            encoding_errors="replace",
        ).to_numpy(float)
        a = semua[:, 7:]
        rendah = a < -1000
        saturasi = panjang_saturasi(a)
        valid = (
            not dup
            and rendah.mean() <= 0.01
            and saturasi < 10
            and len(a) >= 540
            and np.isfinite(a).all()
        )
        audit.append(
            dict(
                berkas=nama,
                batch=batch,
                gas=gas,
                dosis=dosis,
                N=len(a),
                fraksi_sel_gas=rendah.mean(),
                fraksi_sel_46=(semua < -1000).mean(),
                fraksi_baris_gas=rendah.any(axis=1).mean(),
                run_saturasi=saturasi,
                duplikat_dari=dup,
                pakai_model=valid,
                sha256=sidik,
            )
        )
        kanal.append(
            dict(
                berkas=nama,
                **{f"G{j + 1}": v for j, v in enumerate(rendah.mean(axis=0))},
            )
        )
        if nama == "20220419-siqingfunan-100ppm-1":
            spike = uji_hampel(a[:, 30], p)
        if not valid:
            continue
        # Median lokal menekan impuls singkat. Fitur positif memudahkan rasio gain.
        halus = signal.savgol_filter(
            signal.medfilt(a, kernel_size=(5, 1)), 11, 2, axis=0, mode="mirror"
        )
        dasar = np.median(halus[5:120], axis=0)
        fitur.append(np.mean(abs(halus[120:540] - dasar), axis=0))
    tab = pd.DataFrame(audit)
    csv(tab, p / "audit_kalibrasi.csv")
    csv(kanal, p / "fraksi_per_kanal.csv")
    sub = tab[tab.pakai_model].reset_index(drop=True)
    X = np.asarray(fitur)
    y = sub.gas.to_numpy()
    train = sub.batch.to_numpy() == 1
    ref = y == "siqingfunan"
    test = (~train) & (~ref)

    # Bandingkan rerata per konsentrasi terlebih dahulu, agar bobot dosis sama.
    def nilai_acuan(mask):
        return np.mean(
            [X[mask & (sub.dosis.to_numpy() == d)].mean(axis=0) for d in [30, 50, 100]],
            axis=0,
        )

    satu = nilai_acuan(train & ref)
    dua = nilai_acuan((~train) & ref)
    if not np.isfinite(dua).all() or not np.isfinite(satu).all():
        raise ValueError("Salah satu tingkat referensi hilang.")
    seimbang = np.divide(satu, dua, out=np.ones_like(satu), where=abs(dua) > 1e-10)
    satu = X[train & ref].mean(axis=0)
    dua = X[(~train) & ref].mean(axis=0)
    skala = np.divide(satu, dua, out=np.ones_like(satu), where=abs(dua) > 1e-10)
    csv(
        dict(
            kanal=[f"G{i + 1}" for i in range(39)],
            acuan1=satu,
            acuan2=dua,
            faktor=skala,
            faktor_seimbang=seimbang,
        ),
        p / "gain_THF.csv",
    )
    model = make_pipeline(
        StandardScaler(), LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
    )
    model.fit(X[train], y[train])
    awal = model.predict(X[test])
    akhir = model.predict(X[test] * skala)
    dosis_setara = model.predict(X[test] * seimbang)
    csv(
        sub.loc[test, ["berkas", "gas"]].assign(
            tanpa_koreksi=awal, dengan_koreksi=akhir, dosis_setara=dosis_setara
        ),
        p / "prediksi_batch2.csv",
    )
    return dict(
        file=len(tab),
        sel=int((tab.fraksi_sel_gas > 0.01).sum()),
        semua46=int((tab.fraksi_sel_46 > 0.01).sum()),
        baris=int((tab.fraksi_baris_gas > 0.01).sum()),
        duplikat=int((tab.duplikat_dari != "").sum()),
        saturasi=int((tab.run_saturasi >= 10).sum()),
        dipakai=len(sub),
        latih=train.sum(),
        acuan_baru=((~train) & ref).sum(),
        uji=test.sum(),
        benar_awal=(awal == y[test]).sum(),
        benar_akhir=(akhir == y[test]).sum(),
        benar_seimbang=(dosis_setara == y[test]).sum(),
        kelas_latih=len(set(y[train])),
        kelas_uji=len(set(y[test])),
        spike=spike,
    )
