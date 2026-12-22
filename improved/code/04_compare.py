"""Compare with the printed numbers. '04_compare.py table9' runs the Table 9 gate only."""
import sys
import pandas as pd
from common import *

gate = len(sys.argv) > 1 and sys.argv[1] == "table9"
t = pd.read_csv(ROOT / "code" / "printed_targets.tsv", sep="\t", dtype=str)
o = pd.read_csv(OUT / "table9_ours.csv")
get = {}
lab = {"own": "T9 own", "sup": "T9 supplier", "cus": "T9 customer", "agg": "T9 aggregate"}
for r in o.itertuples():
    if r.what in ("coefficient", "se"):
        get[lab[r.term] + (" se" if r.what == "se" else ""), r.outcome] = r.value
    elif r.what in ("R2", "N"):
        get[f"T9 {r.term} {r.what}", r.outcome] = r.value
if not gate:
    for r in pd.read_csv(OUT / "figure5_7_ours.csv").itertuples():
        get[r.item, r.column] = r.ours
rows = []
for r in t.itertuples():
    if gate and not r.item.startswith("T9"):
        continue
    v, p = get[r.item, r.column], float(r.printed)
    dec = len(r.printed.split(".")[1]) if "." in r.printed else 0
    rows.append((r.item, r.column, f"{v:.6f}" if dec else f"{v:.0f}", r.printed, f"{v - p:+.6f}",
                 "yes" if round(v, dec) == p else "no", r.page))
c = pd.DataFrame(rows, columns=["item", "column", "ours", "printed", "difference", "equal at the printed digits", "page"])
c.to_csv(OUT / ("comparison_table9.tsv" if gate else "comparison.tsv"), sep="\t", index=False)
eq = c.iloc[:, 5] == "yes"
print(f"{eq.sum()} of {len(c)} equal at the printed digits")
print(c[~eq].to_string(index=False) if (~eq).any() else "")
if not gate:
    v = get["F7 labor share", "Net"]
    print(f"main number {v:.6f} against -0.271: within 0.001: {abs(v + 0.271) <= 0.001}; within 4 percent: {abs(v / -0.271 - 1) <= 0.04}")
