# Is Automation Labor Share-Displacing? A Python translation of the code behind Figure 7

David Autor and Anna Salomons, "Is Automation Labor Share-Displacing? Productivity Growth, Employment, and the Labor
Share", Brookings Papers on Economic Activity, Spring 2018, pages 1-87. The authors posted processed data and 29 Stata
programs on the Brookings page of the article. This folder translates the chain that produces Table 9, Figure 5 and
Figure 7 into Python, so it runs without Stata. The full account is in [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## Input
Download https://www.brookings.edu/wp-content/uploads/2018/03/AutorSalomons_DataPrograms.zip and unpack the `data.zip` inside
it. Put the .dta files in `inputs/package/data/`, or give their folder as PKG_DATA. Checksums are in `inputs/SOURCES.tsv`.

## Scripts and the authors' programs
| Script | Authors' program | Gives |
|---|---|---|
| `code/01_within.py` | "Table 9.do" and "Table 9 - Store within prediction.do" | Table 9 and the predicted changes by country, industry and year |
| `code/02_between.py` | "Table 9 - Store between prediction.do" | the composition effect |
| `code/03_figure7.py` | "Figure 5, 7.do", without the drawing | the bars of Figures 5 and 7 |
| `code/04_compare.py` | none | our numbers against the printed ones in `code/printed_targets.tsv` |
| `code/common.py` | none | paths, reading, the weighted standard deviation |

A script stops when a count or a check differs from what the authors' files gave on 22 December 2026.

## How to run
    sh run_all.sh
    PKG_DATA="<folder with the .dta files>" PY=python3 sh run_all.sh
    Rscript test/second_route.R <folder with the .dta files> out/table9_ours.csv
    python3 test/test_rule.py
    python3 test/second_check.py <folder with the .dta files>

`PRECISION=single` rounds the new variables to single precision, as Stata does by default, but not the stored estimates or
standard deviations. `test/second_check.py` rounds those too. It is a second version of the whole chain, written by another
agent from the Stata programs, and it adds the industry cells of Table 10.
`out/predictions_within.pkl` holds weights from the authors' data and is not kept in a repository.
