"""The comparison must be able to fail. Runs the chain in temporary folders with one deliberate error each time."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
data = os.environ.get("PKG_DATA", str(ROOT / "inputs" / "package" / "data"))
ERR = {"none": None,
       "composition effect left out": ("03_figure7.py", 'res["LS", "net"] + comp)]', 'res["LS", "net"])]'),
       "composition shares over the whole economy": ("02_between.py", 'k.groupby(["country", "year"]).VA.transform("sum")', "k.VA_TOT"),
       "real in place of nominal value added in final demand": ("01_within.py", 'tot["Yr" if agg == "R" else "Yn"]', 'tot["Yr"]')}
for name, e in ERR.items():
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(ROOT / "code", Path(t) / "code", ignore=shutil.ignore_patterns("__pycache__"))
        if e:
            f = Path(t) / "code" / e[0]; s = f.read_text(); assert s.count(e[1]) == 1, name; f.write_text(s.replace(e[1], e[2]))
        env = {**os.environ, "PKG_DATA": data, "OUT_DIR": str(Path(t) / "out")}
        for p in ("01_within.py", "02_between.py", "03_figure7.py", "04_compare.py"):
            r = subprocess.run([sys.executable, str(Path(t) / "code" / p)], env=env, capture_output=True, text=True)
            if r.returncode:
                print(f"{name}: stopped in {p}: {r.stderr.strip().splitlines()[-1]}"); break
        else:
            c = pd.read_csv(Path(t) / "out" / "comparison.tsv", sep="\t")
            v = float(c[(c["item"] == "F7 labor share") & (c["column"] == "Net")].ours.iloc[0])
            print(f"{name}: net {v:.6f}, rule {'passed' if abs(v + 0.271) <= 0.001 else 'failed'}, "
                  f"{(c['equal at the printed digits'] == 'yes').sum()} of {len(c)} equal")
