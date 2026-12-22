"""Translation of the authors' program 'Table 9 - Store between prediction': the composition effect."""
import numpy as np
import pandas as pd
from common import *

k = read("KLEMS_b2008_clean")
k = k[k.code != "TOT"].copy()
k["VAshare"] = st(k.VA / st(k.groupby(["country", "year"]).VA.transform("sum")))
k["lnls"] = st(np.log(st(k.laborshare / 100)))
g = ["country", "code"]
means = k.groupby(g)[["VAshare", "lnls"]].mean()

p = pd.read_pickle(OUT / "predictions_within.pkl")
c = p.groupby(g).agg(DYn_net=("DYn_net", "sum"), nryrs=("DYn_net", "size"))
stop(set(c.index) == set(means.index), "country-industry cells do not match one to one")
stop(len(c) == 531, f"{len(c)} cells in place of 531 (19 countries by 28 industries, less Luxembourg refining, absent from the file)")
c = c.join(means)
c["hat"] = st(c.VAshare * st(np.exp(c.DYn_net / 100)))
c["Domega"] = st(c.hat / st(c.groupby("country").hat.transform("sum")) - c.VAshare)
c["Domega"] = st(c.Domega / c.nryrs * 100)
s = c.groupby("country").Domega.sum().abs()
# Portugal: refining has 5 years of data and the other industries 36, and the program divides by each cell's own
# number of years, so the changes there cannot sum to exactly zero. Kept as the authors wrote it.
stop(s.drop("PRT").max() < 1e-5, f"share changes do not sum to zero within countries: {s.drop('PRT').max()}")
c["DLS_ind"] = st(c.Domega * c.lnls)
tot = c.groupby("country").DLS_ind.sum()

w = read("country_weights").set_index("country").weight_ls
stop(set(w.index) == set(tot.index), "country weights do not match")
value = float((tot * w.reindex(tot.index)).sum() / w.sum())
tot.rename("composition").to_csv(OUT / "composition_by_country.csv")
pd.Series({"composition": value}).to_csv(OUT / "composition.csv", header=["value"])
print(f"cells {len(c)} | largest sum of share changes within a country: {s.drop('PRT').max():.1e}, Portugal {s['PRT']:.4f}")
