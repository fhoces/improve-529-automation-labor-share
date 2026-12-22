#!/bin/sh
# Runs the whole chain. PKG_DATA: folder with the .dta files of the authors' package (default inputs/package/data).
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
rm -f out/table9_ours.csv out/predictions_within.pkl out/composition.csv out/composition_by_country.csv out/figure5_7_ours.csv out/comparison.tsv out/comparison_table9.tsv
"$PY" code/01_within.py
"$PY" code/04_compare.py table9
"$PY" code/02_between.py
"$PY" code/03_figure7.py
"$PY" code/04_compare.py
