"""Ubah frekuensi dalam siklus/sampel dan fase dalam radian."""

import argparse
from pathlib import Path
from enose_sps.modul1 import sintetis

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k, v in [("f1", 0.1), ("f2", 0.2), ("phi1", 0.0), ("phi2", 0.0)]:
        p.add_argument("--" + k, type=float, default=v)
    p.add_argument("--n", type=int, default=200)
    out = Path("uji_sinus")
    out.mkdir(exist_ok=True)
    sintetis(out, **vars(p.parse_args()))
    print(out.resolve())
