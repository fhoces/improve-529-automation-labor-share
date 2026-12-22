"""Translation of the authors' program 'Table 9 - Store within prediction', with the estimates of 'Table 9'."""
import numpy as np
import pandas as pd
from common import *

# ---- 1. data (first block of the program) ----
raw = read("KLEMS_b2008_clean")
stop(raw.shape == (19260, 74), f"KLEMS file has shape {raw.shape}")
stop(raw.country.nunique() == 19 and raw.code.nunique() == 29 and (raw.year.min(), raw.year.max()) == (1970, 2007),
     "countries, codes or years differ from the authors' file as read on 22 December 2026")
stop(not raw.duplicated(["country", "code", "year"]).any(), "duplicates of country, code, year")
stop((raw.laborshare > 0).all(), "labor share at or below zero")
d = raw[raw.code != "TOT"].copy()
d["industry"] = d.code.map({c: i + 1 for i, c in enumerate(CODES)})
stop(d.industry.notna().all(), "industry code without a number")
stop(int(d.D1_lnTFPva_oth.notna().sum()) == 18175, "rows with productivity growth differ from 18,175")

wide = d.pivot(index=["country", "year"], columns="industry", values="D1_lnTFPva_oth")
io = read("IO_weights")
stop((io.groupby("country").size() == 28).all() and io.country.nunique() == 41, "input-output file differs")
n0 = len(d)
d = d.merge(io, on=["country", "industry"], how="inner", validate="m:1")
stop(len(d) == n0, "a row has no input-output weights")
d = d.sort_values(["cross", "year"]).reset_index(drop=True)
W = wide.reindex(pd.MultiIndex.from_frame(d[["country", "year"]])).to_numpy()
for new, stub in (("tfp_sup", "w_up_"), ("tfp_cus", "w_down_")):
    prod = pd.DataFrame(W * d[[f"{stub}{i}" for i in range(1, 29)]].to_numpy())
    d[new] = st(st(prod).sum(axis=1, min_count=1))      # missing only when every term is missing
d["tfp_own"] = d.D1_lnTFPva_oth
d = d[d.tfp_own.notna()].copy()
stop(len(d) == 18175, "rows after the drop")

sds = {}
for t in TERMS.values():
    sds[t] = aw_sd(d[t], d.weight_VA_c)
    d[t] = st(d[t] / sds[t])

# ---- 2. regressions ----
key = pd.MultiIndex.from_frame(d[["cross", "year"]])
def lags(v):
    s = pd.Series(d[v].to_numpy(), index=key)
    return np.column_stack([s.reindex(pd.MultiIndex.from_arrays([d.cross, d.year - k])).to_numpy() for k in range(6)])

L = {t: lags(v) for t, v in TERMS.items()}
L["R"], L["N"] = lags("D1_lnVA_QI_LO"), lags("D1_lnVA_LO")
dum = lambda s: pd.get_dummies(s, drop_first=True).to_numpy(float)
cty = pd.get_dummies(d.country).to_numpy(float)
sec, yr, bc = dum(d.sectorgroup), dum(d.year), dum(d.bcycle)
trend = (d.year.to_numpy(float) - 1988) / 20           # same span as year, better scaled
inter = np.column_stack([cty[:, 1:] * b[:, None] for b in bc.T])
FE = np.column_stack([np.ones(len(d)), sec, cty[:, 1:], bc, inter, trend, cty[:, 1:] * trend[:, None], yr])
FE_AGG = np.column_stack([np.ones(len(d)), sec])


def wls(y, X, w, cl):
    k = np.isfinite(y) & np.isfinite(X).all(axis=1) & np.isfinite(w) & (w > 0)
    y, X, w, cl = y[k], X[k], w[k] * k.sum() / w[k].sum(), cl[k]
    r = np.sqrt(w)[:, None]
    b, _, rank, _ = np.linalg.lstsq(X * r, y * r[:, 0], rcond=1e-10)
    e = y - X @ b
    ybar = (w * y).sum() / w.sum()
    r2 = 1 - (w * e ** 2).sum() / (w * (y - ybar) ** 2).sum()
    g = pd.DataFrame(X * (w * e)[:, None]).groupby(cl).sum().to_numpy()
    bread = np.linalg.pinv((X * r).T @ (X * r), rcond=1e-12, hermitian=True)
    n, G = len(y), len(g)
    V = bread @ (g.T @ g) @ bread * (G / (G - 1)) * ((n - 1) / (n - rank))
    return b, V, r2, n, rank, G


beta, rows = {}, []
def keep(o, name, b, V, at):
    s = slice(at, at + 6)
    beta[o, name] = float(b[s].sum())
    rows.append((OUTCOMES[o][3], name, "coefficient", beta[o, name]))
    rows.append((OUTCOMES[o][3], name, "se", float(np.sqrt(V[s, s].sum()))))

for o, (y, w, agg, label) in OUTCOMES.items():
    yy, ww = d[y].to_numpy(), d[w].to_numpy()
    b, V, r2, n, rank, G = wls(yy, np.column_stack([L["own"], L["sup"], L["cus"], FE]), ww, d.cross.to_numpy())
    for j, t in enumerate(TERMS):
        keep(o, t, b, V, 6 * j)
    rows += [(label, "industry", "R2", r2), (label, "industry", "N", n), (label, "industry", "rank", rank),
             (label, "industry", "clusters", G)]
    b, V, r2, n, rank, G = wls(yy, np.column_stack([L[agg], FE_AGG]), ww, d.cross.to_numpy())
    keep(o, "agg", b, V, 0)
    rows += [(label, "aggregate", "R2", r2), (label, "aggregate", "N", n), (label, "aggregate", "rank", rank),
             (label, "aggregate", "clusters", G)]
rows += [("all", t, "sd before standardizing", v) for t, v in sds.items()]
pd.DataFrame(rows, columns=["outcome", "term", "what", "value"]).to_csv(OUT / "table9_ours.csv", index=False)
bad = [r for r in rows if r[2] == "N" and r[3] != 15520]
stop(not bad, f"rows used differ from 15,520: {bad}")

# ---- 3. predictions ----
d["temp"] = st(d.VA / d.VA_TOT)
d["VAshare"] = st(d.groupby(["country", "industry"]).temp.transform("mean"))
for o in OUTCOMES:
    for t, v in TERMS.items():
        d[f"D{o}_{t}"] = st(beta[o, t] * d[v])
tot = {}
for o in ("Yr", "Yn"):                                   # aggregate value added change implied by each channel
    f = pd.DataFrame({"country": d.country, "year": d.year})
    for t in TERMS:
        x = st(d[f"D{o}_{t}"] * d.VAshare)
        f[t] = st(x.groupby([d.country, d.year]).transform("sum")).where(x.notna())
    f = f[f["cus"].notna()]
    stop(f.groupby(["country", "year"])[list(TERMS)].nunique(dropna=False).le(1).all().all(),
         "channel totals are not constant within country and year")
    tot[o] = f.drop_duplicates(["country", "year"]).set_index(["country", "year"])
idx = pd.MultiIndex.from_frame(d[["country", "year"]])
for o, (_, _, agg, _) in OUTCOMES.items():
    m = tot["Yr" if agg == "R" else "Yn"].reindex(idx)
    stop(m.notna().all().all(), "a country and year without channel totals")
    p = {t: st(pd.Series(m[t].to_numpy() * beta[o, "agg"], index=d.index)) for t in TERMS}
    d[f"D{o}_agg"] = st(p["own"] + p["cus"] + p["sup"])
    d[f"D{o}_net"] = st(d[f"D{o}_own"] + d[f"D{o}_cus"] + d[f"D{o}_sup"] + d[f"D{o}_agg"])
cols = [f"D{o}_{t}" for o in OUTCOMES for t in ("own", "sup", "cus", "agg", "net")]
stop(d[cols].notna().all().all(), "a prediction is missing")
wcols = ["weight", "weight_h", "weight_VA", "weight_c", "weight_h_c", "weight_VA_c"]
d[["country", "code", "sectorgroup", "year"] + cols + wcols].to_pickle(OUT / "predictions_within.pkl")
print("rows kept", len(d), "| rows per regression 15,520 in all twelve | industries per country and year:",
      sorted(d.groupby(["country", "year"]).size().unique()))
