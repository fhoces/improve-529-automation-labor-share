# Improvement of "Is Automation Labor Share-Displacing? Productivity Growth, Employment, and the Labor Share" (Autor and Salomons)

Brookings Papers on Economic Activity, Spring 2018, pages 1-87.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors
posted processed data and 29 Stata programs, and Stata is paid software. The improvement is a Python translation, written by
the census project, of the chain that ends in Figure 7 (Table 9, Figure 5, Figure 7 and the industry cells of Table 10). It
runs without Stata, and its net effect of -0.2714 log points a year matches the printed -0.271. Everything is in `improved/`. It
holds none of the authors' materials and no input data. The only numbers of the paper it holds are the printed ones used as
targets in `improved/code/printed_targets.tsv` and in `improved/test/second_check.py`.

## Where to get the original materials

- **The paper**: https://www.brookings.edu/wp-content/uploads/2018/03/AutorSalomons_Text.pdf. The article page is
  https://www.brookings.edu/articles/is-automation-labor-displacing-productivity-growth-employment-and-the-labor-share/.
  A working paper version is NBER Working Paper 24871.
- **The authors' package** (29 Stata programs, six processed data files, a readme; public, no sign-in, no license stated):
  https://www.brookings.edu/wp-content/uploads/2018/03/AutorSalomons_DataPrograms.zip. Unpack it and the `data.zip` inside it.
  Three data files are used: `KLEMS_b2008_clean.dta`, `IO_weights.dta` and `country_weights.dta`. Their checksums are in
  `improved/inputs/SOURCES.tsv`. Put them in `improved/inputs/package/data/`, or give their folder as `PKG_DATA`.
- No data or code by the authors was found elsewhere (section 2 of the report lists the places searched).

## Running

Python 3 with pandas and numpy (scipy for the second check; R with haven, data.table and fixest for the second route). From
`improved/`, with the three .dta files in `inputs/package/data/`:

    sh run_all.sh                                                      # Table 9, Figure 5, Figure 7, with the comparison
    Rscript test/second_route.R inputs/package/data out/table9_ours.csv  # the regressions again, in R
    python3 test/test_rule.py                                          # the comparison fails when it should
    python3 test/second_check.py inputs/package/data                   # a second version of the whole chain

Stata is not needed. About a minute in all.
