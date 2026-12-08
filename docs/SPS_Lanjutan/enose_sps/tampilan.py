import json
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cycler import cycler

BIRU = "#204f79"
JINGGA = "#b94c16"
HIJAU = "#00766e"
UNGU = "#764b92"
ABU = "#647789"
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.edgecolor": "#9cabb6",
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.alpha": 0.24,
        "axes.prop_cycle": cycler(color=[BIRU, JINGGA, HIJAU, UNGU, ABU, "#a97504"]),
        "legend.frameon": False,
        "legend.fontsize": 9,
        "axes.titleweight": "bold",
        "figure.facecolor": "white",
        "axes.labelcolor": "#182f40",
        "text.color": "#162d42",
    }
)


def gambar(fig, p):
    fig.tight_layout(pad=1.05)
    fig.savefig(p, dpi=180, bbox_inches="tight", pad_inches=0.09)
    plt.close(fig)


def csv(t, p):
    pd.DataFrame(t).to_csv(p, index=False, float_format="%.14g")


def simpan(obj, p):
    def konversi(x):
        if isinstance(x, np.ndarray):
            return x.tolist()
        if isinstance(x, np.generic):
            return x.item()
        raise TypeError(type(x).__name__)

    p.write_text(
        json.dumps(
            obj, indent=2, ensure_ascii=False, default=konversi, allow_nan=False
        ),
        encoding="utf-8",
    )
