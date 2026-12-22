# Second route for the twelve regressions: data read and lagged again in R, estimated with fixest.
# Usage: Rscript test/second_route.R <data folder of the package> <out/table9_ours.csv>
suppressMessages({library(haven); library(data.table); library(fixest)})
a <- commandArgs(TRUE)
k <- as.data.table(zap_labels(read_dta(file.path(a[1], "KLEMS_b2008_clean.dta"))))[code != "TOT"]
io <- as.data.table(zap_labels(read_dta(file.path(a[1], "IO_weights.dta"))))
codes <- c("C","15t16","17t19","20","21t22","23","24","25","26","27t28","29","30t33","34t35","36t37","E","F","50","51",
           "52","H","60t63","64","J","70","71t74","M","N","O")
k[, industry := match(code, codes)]
long <- melt(io, id.vars = c("country", "industry"), measure.vars = patterns(up = "^w_up_", down = "^w_down_"), variable.name = "j")
long[, j := as.integer(j)]
x <- merge(long, k[!is.na(D1_lnTFPva_oth), .(country, j = industry, year, tfp = D1_lnTFPva_oth)], by = c("country", "j"), allow.cartesian = TRUE)
x <- x[, .(sup = sum(tfp * up), cus = sum(tfp * down)), by = .(country, industry, year)]
k <- merge(k[!is.na(D1_lnTFPva_oth)], x, by = c("country", "industry", "year"))
k[, own := D1_lnTFPva_oth]
s <- function(v, w) {w <- w / sum(w) * length(w); m <- weighted.mean(v, w); sqrt(sum(w * (v - m)^2) / (length(v) - 1))}
for (v in c("own", "sup", "cus")) k[[v]] <- k[[v]] / s(k[[v]], k$weight_VA_c)
setnames(k, c("D1_lnVA_QI_LO", "D1_lnVA_LO"), c("aggR", "aggN"))
k[, trend := (year - 1988) / 20]
p <- panel(k, ~cross + year)
ours <- fread(a[2])
Y <- list(c("D1_lnEMP","weight_c","aggR","Employment"), c("D1_lnH_EMP","weight_h_c","aggR","Hours"), c("D1_lnLAB","weight_h_c","aggN","Wage bill"),
          c("D1_lnVA","weight_VA_c","aggN","Nominal value added"), c("D1_lnVA_QI","weight_VA_c","aggR","Real value added"),
          c("D1_lnlaborshare","weight_VA_c","aggN","Labor share"))
worst <- 0
for (y in Y) {
  f <- feols(as.formula(sprintf("%s ~ l(own,0:5) + l(sup,0:5) + l(cus,0:5) + i(country, trend, ref = \"AUS\") + trend | sectorgroup + country^bcycle + year", y[1])),
             p, weights = as.formula(paste0("~", y[2])), notes = FALSE)
  g <- feols(as.formula(sprintf("%s ~ l(%s,0:5) | sectorgroup", y[1], y[3])), p, weights = as.formula(paste0("~", y[2])), notes = FALSE)
  stopifnot(nobs(f) == 15520, nobs(g) == 15520)
  b <- coef(f); r <- c(own = sum(b[grepl("own", names(b))]), sup = sum(b[grepl("sup", names(b))]), cus = sum(b[grepl("cus", names(b))]), agg = sum(coef(g)))
  for (t in names(r)) worst <- max(worst, abs(r[[t]] - ours[outcome == y[4] & term == t & what == "coefficient", value]))
}
cat(sprintf("24 coefficient sums, largest difference between the two routes: %.1e\n", worst))
stopifnot(worst < 1e-5)
