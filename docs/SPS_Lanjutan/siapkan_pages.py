"""Bangun direktori GitHub Pages dari keluaran jalankan.py."""

import argparse
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
BATAS = 8 * 1024 * 1024


def baca_blok(path):
    # Setiap berkas hasil memuat satu panggilan kirimBlok(kode, data_base64).
    # Baca argumennya sebagai JSON agar tidak perlu menjalankan JavaScript.
    baris = path.read_text(encoding="utf8").strip()
    if not baris.startswith("kirimBlok(") or not baris.endswith(");"):
        raise ValueError(f"Format blok tidak dikenali di {path}")
    k, nilai = json.loads("[" + baris[len("kirimBlok(") : -2] + "]")
    if k != path.stem or not re.fullmatch("[A-Za-z0-9+/=]+", nilai):
        raise ValueError(f"Isi blok tidak valid di {path}")
    return nilai


def gabung(sumber, tujuan, daftar):
    peta = {}
    isi = {}
    ukuran = 0

    def simpan():
        nama = f"bagian_{len(set(peta.values())) + 1:02d}"
        payload = json.dumps(isi, separators=(",", ":"))
        (tujuan / (nama + ".js")).write_text(
            "bacaBagian(" + payload + ");", encoding="utf8"
        )
        for kode in isi:
            peta[kode] = nama

    for kode in sorted(daftar):
        if not re.fullmatch(r"d\d+_\d+", kode):
            raise ValueError("Nama blok tidak valid.")
        data = baca_blok(sumber / (kode + ".js"))
        if isi and ukuran + len(data) > BATAS:
            simpan()
            isi = {}
            ukuran = 0
        isi[kode] = data
        ukuran += len(data)
    if isi:
        simpan()
    return peta


def bangun(sumber, tujuan):
    if tujuan.exists():
        raise FileExistsError(
            f"Pilih folder keluaran yang belum ada. Tujuan saat ini {tujuan}"
        )
    katalog = json.loads((sumber / "katalog.json").read_text(encoding="utf8"))
    kode = {r["blok"] for d in katalog for r in d["daftar"]}
    halaman = (sumber / "Dashboard.html").read_text(encoding="utf8")
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=tujuan.parent) as tmp:
        situs = Path(tmp) / "situs"
        blok = situs / "blok"
        blok.mkdir(parents=True)
        peta = gabung(sumber / "blok", blok, kode)
        # Unduh satu kelompok saat dipilih, lalu buka hanya rekaman yang dibutuhkan.
        loader = """
        const lokasiBagian = PETA_BLOK;
        function bacaBagian(isi) {
          const node = document.currentScript;
          const key = node.dataset.key;
          node.receive(key, isi[key]);
        }
        """.replace("PETA_BLOK", json.dumps(peta))
        sumber_lama = 'script.src = "blok/" + key + ".js";'
        sumber_baru = 'script.dataset.key = key;\n            script.src = "blok/" + lokasiBagian[key] + ".js";'
        if (
            halaman.count(sumber_lama) != 1
            or halaman.count("async function fetchBlock(key)") != 1
        ):
            raise ValueError("Tinjau perubahan pemuat blok pada delapan/tampilan.html.")
        halaman = halaman.replace(sumber_lama, sumber_baru)
        halaman = halaman.replace(
            "async function fetchBlock(key)",
            loader + "\nasync function fetchBlock(key)",
        )
        halaman = halaman.replace(
            "di samping Dashboard.html.", "di samping index.html."
        )
        halaman = halaman.replace(
            "Versi lengkap · Data tersimpan lokal.",
            "Dashboard lengkap · Sistem Pengolahan Sinyal",
        )
        (situs / "index.html").write_text(halaman, encoding="utf8")
        situs.rename(tujuan)
    print(f"Dashboard siap di {tujuan / 'index.html'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sumber", type=Path, default=ROOT / "ulangan/hasil/delapan")
    parser.add_argument("--tujuan", type=Path, default=ROOT / "pages_baru")
    arg = parser.parse_args()
    bangun(arg.sumber.resolve(), arg.tujuan.resolve())
