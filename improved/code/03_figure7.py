"""Translation of the numeric part of the authors' program 'Figure 5, 7'."""
import pandas as pd
from common import *

d = pd.read_pickle(OUT / "predictions_within.pkl")
T = ["own", "sup", "cus", "agg", "net"]
IND = {"E": "weight", "H": "weight_h", "HW": "weight_h", "Yn": "weight_VA", "Yr": "weight_VA", "LS": "weight_VA"}
CTY = {"E": "weight_c", "H": "weight_h_c", "HW": "weight_h_c", "Yn": "weight_VA_c", "Yr": "weight_VA_c", "LS": "weight_VA_c"}
cy = [d.country, d.year]
res = {}
for o in IND:
    cw = st(d[CTY[o]].groupby(cy).sum())
    for t in T:
        m = st(st(d[f"D{o}_{t}"] * d[IND[o]]).groupby(cy).sum())
        res[o, t] = st(st(m * cw).groupby("year").sum()).mean()
comp = pd.read_csv(OUT / "composition.csv").value.iloc[0]
name = {"own": "Direct", "sup": "Supplier", "cus": "Customer", "agg": "Final demand", "net": "Net"}
rows = [("F5 employment", name[t], res["E", t]) for t in T] + [("F5 hours", name[t], res["H", t]) for t in T]
rows += [("F7 labor share", name[t], res["LS", t]) for t in T[:4]]
rows += [("F7 labor share", "Composition", comp), ("F7 labor share", "Net", res["LS", "net"] + comp)]
rows += [("T10 totals", "Within", res["LS", "net"]), ("T10 totals", "Between", comp)]
pd.DataFrame(rows, columns=["item", "column", "ours"]).to_csv(OUT / "figure5_7_ours.csv", index=False, float_format="%.6f")
