"""Shared pieces of the Python translation: paths, reading, Stata-like helpers."""
import os
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("PKG_DATA", ROOT / "inputs" / "package" / "data"))
OUT = Path(os.environ.get("OUT_DIR", ROOT / "out"))
OUT.mkdir(parents=True, exist_ok=True)
# "double" (default) or "single": single rounds every new variable as Stata's default storage type does
SINGLE = os.environ.get("PRECISION", "double") == "single"

CODES = ["C", "15t16", "17t19", "20", "21t22", "23", "24", "25", "26", "27t28", "29", "30t33", "34t35", "36t37",
         "E", "F", "50", "51", "52", "H", "60t63", "64", "J", "70", "71t74", "M", "N", "O"]
OUTCOMES = {"E": ("D1_lnEMP", "weight_c", "R", "Employment"),
            "H": ("D1_lnH_EMP", "weight_h_c", "R", "Hours"),
            "HW": ("D1_lnLAB", "weight_h_c", "N", "Wage bill"),
            "Yn": ("D1_lnVA", "weight_VA_c", "N", "Nominal value added"),
            "Yr": ("D1_lnVA_QI", "weight_VA_c", "R", "Real value added"),
            "LS": ("D1_lnlaborshare", "weight_VA_c", "N", "Labor share")}
TERMS = {"own": "tfp_own", "sup": "tfp_sup", "cus": "tfp_cus"}


def st(x):
    """Storage type of a generated variable."""
    return x.astype("float32").astype("float64") if SINGLE else x


def read(name):
    d = pd.read_stata(DATA / f"{name}.dta", convert_categoricals=False)
    for c in d.columns:
        if d[c].dtype.kind == "f":
            d[c] = d[c].astype("float64")
    return d


def stop(ok, message):
    if not ok:
        raise SystemExit("STOP: " + message)


def aw_sd(x, w):
    """Standard deviation with analytic weights: weights sum to N, divisor N - 1."""
    k = x.notna() & w.notna() & (w > 0)
    x, w = x[k].to_numpy(), w[k].to_numpy()
    w = w * len(w) / w.sum()
    m = (w * x).sum() / w.sum()
    return float(np.sqrt((w * (x - m) ** 2).sum() / (len(x) - 1)))
