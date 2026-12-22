"""Second check, by another agent: the whole chain written again from the authors' Stata programs, without the code in
code/. Every generated variable, the stored estimates included, is kept in single precision, as Stata's 'gen' and 'egen'
do ('double' as second argument switches that off). It also computes the 56 industry cells of Table 10 (page 52), which
code/ does not compute.
Usage: python3 test/second_check.py <folder with the .dta files> [double]"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.linalg import qr, solve_triangular

D = Path(sys.argv[1]); F = np.float64 if "double" in sys.argv[2:] else np.float32
g32 = lambda x: np.asarray(x, dtype=np.float64).astype(F).astype(np.float64)
CODES = "C 15t16 17t19 20 21t22 23 24 25 26 27t28 29 30t33 34t35 36t37 E F 50 51 52 H 60t63 64 J 70 71t74 M N O".split()
k = pd.read_stata(D / "KLEMS_b2008_clean.dta", convert_categoricals=False)
k = k[k.code != "TOT"].reset_index(drop=True)
for c in k.select_dtypes("float"): k[c] = k[c].astype("float64")
k["j"] = [CODES.index(c) for c in k.code]
io = pd.read_stata(D / "IO_weights.dta", convert_categoricals=False).set_index(["country", "industry"])
cw = pd.read_stata(D / "country_weights.dta").set_index("country").weight_ls.astype(float)

# supplier and customer productivity growth, one country and year at a time
sup, cus = np.full(len(k), np.nan), np.full(len(k), np.nan)
for (c, y), i in k.groupby(["country", "year"]).groups.items():
    t = np.full(28, np.nan); t[k.j[i]] = k.D1_lnTFPva_oth[i]
    if np.isnan(t).all(): continue
    for out, s in ((sup, "w_up_"), (cus, "w_down_")):
        W = np.array([[io.at[(c, j + 1), f"{s}{m}"] for m in range(1, 29)] for j in k.j[i]], float)
        out[i] = g32(np.nansum(g32(W * t), axis=1))
k["own"], k["sup"], k["cus"] = k.D1_lnTFPva_oth, sup, cus
d = k[k.own.notna()].reset_index(drop=True)
w = d.weight_VA_c.to_numpy()
for v in ("own", "sup", "cus"):
    x = d[v].to_numpy(); m = np.average(x, weights=w)
    d[v] = g32(x / g32(np.sqrt(np.average((x - m) ** 2, weights=w) * len(x) / (len(x) - 1))))

# lags through a dictionary of (panel, calendar year); a year that is absent gives a missing value
def lagset(v):
    look = dict(zip(zip(d.cross, d.year), d[v]))
    return np.array([[look.get((c, y - l), np.nan) for l in range(6)] for c, y in zip(d.cross, d.year)])
X = {v: lagset(v) for v in ("own", "sup", "cus", "D1_lnVA_QI_LO", "D1_lnVA_LO")}
one = lambda s: np.column_stack([(s == u).to_numpy(float) for u in sorted(s.unique())[1:]])      # xi: lowest level left out
C, B, S, Y = one(d.country), one(d.bcycle), one(d.sectorgroup), one(d.year)
yr = (d.year - 1970).to_numpy(float)[:, None]
FE = np.column_stack([S, C, B] + [C * B[:, [m]] for m in range(B.shape[1])] + [yr, C * yr, Y, np.ones(len(d))])

def reg(y, main, fe, wt):
    """Weighted least squares by QR with pivoting; redundant columns are dropped, as Stata drops them."""
    M = np.column_stack([main, fe]); ok = ~np.isnan(np.column_stack([M, y])).any(axis=1)
    M, y, r = M[ok], y[ok], np.sqrt(wt[ok]); scale = np.abs(M).max(axis=0); scale[scale == 0] = 1
    Q, R, piv = qr(M / scale * r[:, None], mode="economic", pivoting=True)
    rank = int((np.abs(np.diag(R)) > 1e-9 * abs(R[0, 0])).sum())
    assert set(range(main.shape[1])) <= set(piv[:rank]), "a productivity term was dropped as redundant"
    b = np.zeros(M.shape[1]); b[piv[:rank]] = solve_triangular(R[:rank, :rank], (Q.T @ (y * r))[:rank]); b = b / scale
    return [float(g32(b[a:a + 6].sum())) for a in range(0, main.shape[1], 6)], int(ok.sum())

OUT = {"E": ("D1_lnEMP", "weight_c", "D1_lnVA_QI_LO"), "H": ("D1_lnH_EMP", "weight_h_c", "D1_lnVA_QI_LO"),
       "HW": ("D1_lnLAB", "weight_h_c", "D1_lnVA_LO"), "Yn": ("D1_lnVA", "weight_VA_c", "D1_lnVA_LO"),
       "Yr": ("D1_lnVA_QI", "weight_VA_c", "D1_lnVA_QI_LO"), "LS": ("D1_lnlaborshare", "weight_VA_c", "D1_lnVA_LO")}
b, n = {}, set()
for o, (y, wt, a) in OUT.items():
    (b[o, "own"], b[o, "sup"], b[o, "cus"]), n1 = reg(d[y].to_numpy(), np.column_stack([X["own"], X["sup"], X["cus"]]), FE, d[wt].to_numpy())
    (b[o, "agg"],), n2 = reg(d[y].to_numpy(), X[a], np.column_stack([S, np.ones(len(d))]), d[wt].to_numpy()); n |= {n1, n2}

# predictions
d["phi"] = g32(d.VA / d.VA_TOT); d["phi"] = g32(d.groupby("cross").phi.transform("mean"))
cy = [d.country, d.year]
for o in OUT:
    for t in ("own", "sup", "cus"): d[f"{o}_{t}"] = g32(b[o, t] * d[t])
for o, (_, _, a) in OUT.items():
    src = "Yr" if a == "D1_lnVA_QI_LO" else "Yn"
    fd = {t: g32(g32(pd.Series(g32(d[f"{src}_{t}"] * d.phi)).groupby(cy).transform("sum")) * b[o, "agg"]) for t in ("own", "sup", "cus")}
    d[f"{o}_agg"] = g32(fd["own"] + fd["cus"] + fd["sup"])
    d[f"{o}_net"] = g32(d[f"{o}_own"] + d[f"{o}_cus"] + d[f"{o}_sup"] + d[f"{o}_agg"])

def bar(o, t):
    wi, wc = {"E": ("weight", "weight_c"), "H": ("weight_h", "weight_h_c")}.get(o, ("weight_VA", "weight_VA_c"))
    part = pd.Series(d[f"{o}_{t}"] * d[wi] * d.groupby(["country", "year"])[wc].transform("sum"))
    return part.groupby(d.year).sum().mean(), part.groupby([d.code, d.year]).sum().groupby("code").mean()

# composition
k["om"] = g32(k.VA / g32(k.groupby(["country", "year"]).VA.transform("sum"))); k["l"] = g32(np.log(g32(k.laborshare / 100)))
c = pd.concat([k.groupby(["country", "code"])[["om", "l"]].mean(), d.groupby(["country", "code"]).Yn_net.agg(["sum", "size"])], axis=1)
assert c.notna().all().all()
c["hat"] = g32(c.om * g32(np.exp(c["sum"] / 100)))
c["dom"] = g32(g32(c.hat / g32(c.groupby("country").hat.transform("sum")) - c.om) / c["size"] * 100)
c["part"] = g32(c.dom * c.l)
wt = c.index.get_level_values("country").map(cw).to_numpy()
comp = float((c.groupby("country").part.sum() * cw).sum() / cw.sum())
between = (c.part * wt).groupby("code").sum() / pd.Series(wt, index=c.index).groupby("code").sum()

# printed numbers, read on page 52: within industry, between industry
T10 = dict(zip(CODES, [("-0.003", "0.001"), ("-0.006", "-0.005"), ("-0.009", "0.001"), ("-0.004", "0.001"), ("-0.009", "0.001"),
    ("0.000", "0.000"), ("-0.019", "0.010"), ("-0.008", "0.002"), ("-0.005", "0.001"), ("-0.021", "0.008"), ("-0.013", "0.000"),
    ("-0.038", "0.009"), ("-0.016", "0.000"), ("-0.003", "0.000"), ("-0.010", "0.009"), ("-0.006", "-0.008"), ("-0.002", "0.000"),
    ("-0.023", "0.008"), ("-0.018", "0.002"), ("0.003", "-0.003"), ("-0.018", "0.005"), ("-0.018", "0.012"), ("-0.017", "0.009"),
    ("0.013", "-0.086"), ("0.017", "-0.008"), ("0.001", "-0.002"), ("0.001", "-0.005"), ("0.006", "-0.004")]))
net, within = bar("LS", "net")
print("rows used in the twelve regressions:", n)
print("Figure 7:", *(f"{t} {bar('LS', t)[0]:.6f}" for t in ("own", "sup", "cus", "agg")), f"composition {comp:.6f} net {net + comp:.6f}")
print("Figure 5, employment:", *(f"{t} {bar('E', t)[0]:.6f}" for t in ("own", "sup", "cus", "agg", "net")))
print("Figure 5, hours:", *(f"{t} {bar('H', t)[0]:.6f}" for t in ("own", "sup", "cus", "agg", "net")))
bad = []
for q, (p1, p2) in T10.items():
    for col, v, p in (("within", within[q], p1), ("between", between[q], p2)):
        if round(v, 3) != float(p): bad.append(f"{q} {col}: {v:.6f}, printed {p}")
print(f"Table 10, industry cells equal at the printed digits: {56 - len(bad)} of 56", *bad, sep="\n  " if bad else "")
