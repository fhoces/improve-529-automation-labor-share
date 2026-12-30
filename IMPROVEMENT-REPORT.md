# Improvement report: Is Automation Labor Share-Displacing?

| | |
|---|---|
| Study | Is Automation Labor Share-Displacing? Productivity Growth, Employment, and the Labor Share |
| Authors | David Autor and Anna Salomons, 2018 |
| Version used | Brookings Papers on Economic Activity, Spring 2018, pages 1-87, https://www.brookings.edu/wp-content/uploads/2018/03/AutorSalomons_Text.pdf |
| Census score before | 3 of 6: licensed software, needs Stata |
| Census score after | 5 of 6: our translation of the authors' code runs from the processed data they posted, and the main number matches; marks "our translation" and "processed data" |
| Date | 22 December 2026 |
| Done by | Fable 5.2 (plan, 21 November 2026) and Claude Opus 5.6 (code, checks, report; a second agent on the same model for the second check), under the census project's improvement protocol |
| Cost | 3.57 dollars at API list prices: 1.87 for the translation and its checks and 1.70 for the second check, both of 22 December |

## 1. Summary
The authors posted their data and code, but the code needs Stata, a paid program. This work adds a Python translation of
the code behind Figure 7, which runs on the authors' processed data without Stata. It gives -0.2714 log points a year for
the net predicted effect of productivity growth on the aggregate labor share, against the published -0.271 (Figure 7,
page 50), which moves the study from 3 to 5 of 6.

## 2. What the authors published
- **The Brookings page of the article**,
  https://www.brookings.edu/articles/is-automation-labor-displacing-productivity-growth-employment-and-the-labor-share/:
  the paper, an online appendix, and one package with 29 Stata programs, six processed data files and a readme. No
  program that builds the processed data from the raw sources is in the package. The readme describes that step in words.
- Other places searched on 18 November 2026: GitHub, Zenodo, Harvard Dataverse, Crossref and one web search. Nothing
  more by the authors was found.
- Two more pages were opened on 22 December 2026. The page of NBER working paper 24871 has no link to code, data or a
  supplement. The "data archive" page of David Autor's MIT site has no entry for this article.
- Not looked at: Anna Salomons's own page.

## 3. What was improved
All code is in `code/`. It covers the chain that ends in Figure 7.

- `01_within.py` estimates the twelve regressions of Table 9. It then multiplies the estimates by productivity growth, to
  get the predicted change of each industry in each country and year. There are four channels: the industry's own growth,
  its suppliers, its customers and final demand.
- `02_between.py` computes the composition effect: how the labor share moves when value added shifts across industries.
- `03_figure7.py` averages the predictions into the bars of Figures 5 and 7.
- `04_compare.py` sets every result beside the printed number.

## 4. How it was checked
One agent wrote the code and ran the first set of checks. A second agent then checked the work on the same day (last part of
this section). The first agent fixed the choices, the match rule and the printed numbers before any regression ran. Two notes
on the data (C15 and C16 in the list of choices) were added later, before the main number was computed. C17 and C18 come from
the second check, after the results.

- **Main number: matches.** The rule was the same sign and a distance of at most 0.001.

| Figure 7, page 50 | Published | This work |
|---|---|---|
| Direct effect | -0.141 | -0.1405 |
| Supplier effect | -0.010 | -0.0099 |
| Customer effect | -0.060 | -0.0602 |
| Final demand effect | -0.015 | -0.0147 |
| Composition effect (no label in print) | -0.046 | -0.0460 |
| **Net effect** | **-0.271** | **-0.2714** |

- **Table 9, pages 38 and 39: 72 of 72 numbers equal at the printed digits.** These are 24 estimates, 24 standard
  errors, 12 values of R2 and 12 counts of 15,520 observations. The counts are a condition of the code, which stops when one
  differs, so they add nothing to the comparison.
- **Figure 5, page 45: 10 of 10 bars equal.** The net effect on employment is 0.482 and on hours 0.537.
- **Totals of Table 10, page 52: 2 of 2 equal** (-0.225 within industries, -0.046 between them). The second is the composition
  bar of Figure 7 again, not a new number.
- **A second route for the regressions agrees.** A separate R script builds the variables again and estimates with the
  package fixest. The 24 estimates differ by less than 0.000000000001.
- **Single precision, which Stata uses by default for new variables, gives the same bars** at six decimals.
- **The comparison can fail.** Three errors were put in on purpose. Two gave -0.225 and -0.224 and failed the rule. The
  third stopped the run.
- **One check fell short.** Predicted changes in value added shares should sum to zero within each country, as a comment
  in the authors' code says. They do in 18 of 19. In Portugal the sum is -0.003 percentage points a year. The refining
  industry there has 5 years of data and the others 36, and the authors' code divides by each industry's own number of
  years. It was kept, and the composition effect still matches.
- **Two assertions of this work were wrong and were corrected** before the composition effect or the net effect had been
  computed: the one on Portugal, and one that expected 532 country-industry pairs. The authors' file has 531, because it
  holds no refining industry for Luxembourg.

**The second check (another agent, 22 December 2026).**

- Everything was run again in a separate copy, from a fresh unpacking of `data.zip`. The six result files are identical.
- The code was read line by line against the four Stata programs. **No error was found, and no result changed.** Places where
  Stata and Python can differ without a message were tested on the data. No variable of the regressions or weights is missing
  except the outcomes in the first year of a series, no weight is zero, and the cluster variable is one to one with country and
  industry.
- **A second version of the whole chain**, written from the Stata programs and not from this code (`test/second_check.py`),
  gives the same bars of Figures 5 and 7 at six decimals. It keeps the stored estimates in single precision too, as the
  authors' programs do.
- **Table 10, page 52: 56 of 56 industry cells equal** at the printed digits. They had not been compared before.
- No compared number is read from a file of the authors that already holds it. The three data files hold no estimate and no
  prediction, and the package has no log or result file. The printed numbers are used only in the comparison.
- **Nine changes were tried one at a time** (`out/second_check_changes.txt`). Seven make printed numbers miss. Two do not, so
  the match says nothing about them: lags by row in place of lags by calendar year, and one common number of years for Portugal.
  The 0.001 rule matters. Leaving out the country by business cycle terms gives -0.280, which fails it and would have passed a
  rule of 4 percent.

## 5. What it does not do
- **What the match shows:** the authors' programs, as translated here and run on the posted files, give the printed numbers.
  Stata itself was not run. **What it does not show:** that the processed files were built correctly, that the estimates are
  causal, or that the net effect is precise. The paper prints no standard error for the bars of Figure 7, and this work
  computes none. In Table 9 the supplier and customer estimates for the labor share are smaller than their standard errors.
- It does not go behind the processed data. Productivity growth in other countries, the industry and country weights, the
  input-output weights and the business cycle indicator arrive ready-made. No posted code builds them, which is why 6 of 6
  is not reached.
- It does not translate the other tables and figures. Tables 7 and 8 use patent data the authors could not release.
- It does not reproduce two numbers of the text on pages 50 and 51: "about 10 percent" and "6 percentage points" over the
  period. They are the authors' arithmetic on -0.27, and the program that makes Figure 7 does not compute them.
- It says nothing about artificial intelligence in particular. The paper studies productivity growth in general.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **Which number is the main number.** The net effect in Figure 7. Table 9 and the net employment effect in Figure 5 were
  the other candidates, and both match too. The project lead has not confirmed this choice or the match rule.
- **Python in place of R**, which the plan named. It is one language for the whole chain.
- **Two different value added shares.** The authors' code measures an industry against the whole economy for final demand,
  and against the 28 industries for the composition effect. Both are kept.
- **Years.** The regressions lose the first five years of each series to the lags. The predictions use those years too, as
  in the authors' code.
- **The net effect** adds the unrounded composition effect to the net effect within industries. It is not a sum of
  rounded bars.

## 7. How to get the data
The package is public and needs no sign-in:
https://www.brookings.edu/wp-content/uploads/2018/03/AutorSalomons_DataPrograms.zip. Unpack it and the `data.zip` inside, and
put the .dta files in `improved/inputs/package/data/`. Three of them are used: `KLEMS_b2008_clean.dta`, `IO_weights.dta` and
`country_weights.dta`. The checksums are in `inputs/SOURCES.tsv`. The authors' package states no license. This repository holds none of its files.

## 8. How to run it
Run the commands below from the folder `improved/`. They need Python 3 with pandas and numpy. Run with Python 3.11.11, pandas 2.2.3 and numpy 1.26.4. The second check also needs scipy (run
with 1.13.1). The second route also needs R with
haven, data.table and fixest (run with R 4.4.0, haven 2.5.4, data.table 1.16.4 and fixest 0.14.0).

```
sh run_all.sh
Rscript test/second_route.R inputs/package/data out/table9_ours.csv
python3 test/test_rule.py
python3 test/second_check.py inputs/package/data
```

## 9. Files
- improved/ (the files of this work): `README.md`; `run_all.sh`; `code/`, the scripts and the printed numbers; `out/`, the
  choices, the results and the comparisons; `test/`, the second route, the test of the comparison and the second check;
  `inputs/SOURCES.tsv`, the list of files to download. The authors' package is at the address in section 7.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 5 of 6, does not change.
