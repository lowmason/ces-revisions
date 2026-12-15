# Stage 6 findings: sample coverage, RSE and revision size by supersector

Outcome O14 of the [ces-revision-drivers roadmap](../ces-revision-drivers-roadmap.md), Stage 6, implemented by [plan 19](../plans/completed/19-ces-revision-drivers-stage-6.md). `uv run python scripts/sample_coverage.py report` writes the seven tables below from the built `data/panel/` and `data/annual/panel/`. Do not edit them by hand.

## Question

Is the absolute revision of CES employment, in percent of the sector's first-print level, larger in the supersectors and benchmark years where the sample is thinner? Sample coverage and the relative standard error (RSE) of Table 1 of BLS's annual benchmark article measure how thin the sample is.

The answer has two readings, and the findings report both:

1. **Within a sector (primary).** When a supersector's coverage falls below its own usual level, do its revisions grow?
2. **Across sectors (secondary).** Do supersectors with thinner samples revise more?

## Answer

No detectable link within a sector. When a supersector's coverage moves away from its own usual level, its revisions do not move with it in a way that the data can detect. All eight within intervals for coverage contain zero. The data rule out only associations that are large beside the revisions themselves. Higher RSE goes with larger revisions in some fits, but those fits have only 7 benchmark years, and part of that link is built in. No association in these findings is causal.

Revisions and contrasts are in percentage points of the sector's first-print level. A coverage contrast is the change in the revision for 10 points more coverage. So a thinner sample with larger revisions shows as a negative coverage contrast, or as a positive RSE contrast. The table gives the within coverage fits: each form's contrast and 95% interval, then the span of the two intervals, which is the range that the data do not rule out (D3).

| Series | Trend: contrast | Trend: 95% CI | Year effects: contrast | Year effects: 95% CI | Span |
|---|---:|---:|---:|---:|---:|
| NSA F→S | −0.011 | −0.034 to 0.012 | 0.010 | −0.012 to 0.032 | −0.034 to 0.032 |
| NSA F→T | −0.014 | −0.035 to 0.008 | 0.010 | −0.013 to 0.034 | −0.035 to 0.034 |
| SA F→S | −0.008 | −0.026 to 0.009 | 0.005 | −0.009 to 0.019 | −0.026 to 0.019 |
| SA F→T | −0.024 | −0.051 to 0.004 | 0.000 | −0.022 to 0.022 | −0.051 to 0.022 |

- **Coverage within a sector.** Every interval contains zero, and the sign depends on the form. The four trend contrasts are negative (−0.024 to −0.008). The four year-effects contrasts are 0.000 to 0.010. The data rule out that 10 points less coverage went with a revision more than 0.034 points larger for NSA F→S, 0.035 for NSA F→T, 0.026 for SA F→S and 0.051 for SA F→T. These are the lowest bounds of the spans, with the sign changed. In the same way, the data rule out that 10 points more coverage went with a revision more than 0.032, 0.034, 0.019 and 0.022 points larger.
- **Scale of those bounds.** The bounds are not small. Manufacturing's SA F→S means in the first table run from 0.016 (2015) to 0.080 (2008). And 10 points is more than coverage moves in some supersectors over the whole span: other services runs from 6 to 8 percent, and construction from 8 to 13. So the within fits cannot find a small effect (Limits).
- **The optimistic interval.** For SA F→T with a trend, the sector-year interval (−0.043 to −0.004) excludes zero. That interval treats the supersectors and months of a year as independent, so it is optimistic. The interval clustered by benchmark year contains zero, and it carries the finding.
- **Change RSE, 2018–2025 (few clusters, partly built in).** The contrasts are 0.003 to 0.007 for 0.1 point more RSE. The intervals contain zero for NSA F→S, NSA F→T and SA F→S in both forms. For SA F→T the contrast is 0.007 in both forms, with intervals of 0.001 to 0.013 (trend) and 0.002 to 0.013 (year effects). Without the benchmark-affected months, the SA F→T intervals contain zero (−0.002 to 0.013 in both forms).
- **Level RSE, 2003–2009 (few clusters, partly built in).** The contrasts are 0.005 to 0.011 for 0.1 point more RSE. The intervals exclude zero for NSA F→S, SA F→S and SA F→T in both forms. For NSA F→T they contain zero (−0.003 to 0.013). The link rests on one supersector. Without mining and logging, the contrast moves to −0.001 for NSA F→S and NSA F→T, 0.001 for SA F→S and 0.003 for SA F→T, in both forms. Mining and logging has the widest level-RSE range of any supersector, 1.3 to 3.1 percent.
- **Why RSE is labeled so.** Each RSE fit has 7 benchmark years as clusters, so its interval uses t on 6 degrees of freedom. RSE is BLS's own estimate of sampling error, so some link to revision size is expected by construction. F→S revisions come mostly from late reporters, which RSE does not measure. The two regimes measure different things and are never spliced.
- **Across sectors (secondary, confounded by sector traits).** For NSA, the coverage contrast is 0.004 in all four fits, and every interval excludes zero (lowest bound 0.001). So supersectors with more coverage had slightly larger NSA revisions, which is the opposite of the thin-sample question. For SA, the coverage contrasts are −0.003 to −0.001, and their upper bounds reach zero at three decimals. Every across RSE contrast is positive (0.007 to 0.010), and every interval excludes zero. Sector traits confound all of these fits. They describe the supersectors and do not measure an effect of coverage or RSE.
- **Fragility: leave one out.** Every refit of a coverage trend fit stays negative, from −0.029 to −0.003. The refits of the coverage year-effects fits run from −0.006 to 0.016. Of the benchmark years, 2003 moves each coverage year-effects contrast most. Without it, the four contrasts fall to 0.002, 0.003, 0.000 and −0.005. For change RSE, 2023 moves 6 of the 8 benchmark-year refits most, and its removal raises the contrast (for NSA F→T with a trend, from 0.006 to 0.011). Without 2022, the NSA F→T year-effects contrast falls to 0.000. This table measures how fragile a fit is. It does not bound the statement above.
- **Fragility: benchmark months.** A refit without the benchmark-affected months moves a coverage contrast by at most 0.007 (NSA F→T with a trend, from −0.014 to −0.007). It moves an RSE contrast by at most 0.002. Every coverage refit interval still contains zero. Like the leave-one-out table, this check shows fragility and is not a bound.

The association is not causal, in either reading. The fits hold constant only the supersector, the calendar month, the 5-week indicator and a trend or year effects. Sector traits confound the across reading (Limits).

## Data and sources

- **Revisions.** The absolute F→S and F→T revision of each of the 11 supersectors and of total nonfarm, NSA and SA, in percent of the sector's first-print employment level: `revision = 100 * abs(later_change - first_change) / first_level`, in thousands over thousands, for the same sector and seasonal status. The changes come from `stage_changes.parquet` and the F levels from `panel.parquet`, both of the built `data/panel/`, and only from `cesvinall`. The month's own level is the denominator, not the benchmark employment of Table 1.
- **Lapse-delayed months.** `collection_days.parquet` of the built `data/panel/` flags each lapse-delayed month.
- **Coverage and RSE.** `sample_panel.parquet` of the built `data/annual/panel/`: one row for each sector and benchmark year. Coverage is an active-report proxy. RSE has two regimes, the level (2003 to 2009) and the one-month change (2018 on). The two are never spliced. The 2016 and 2017 tables give the change RSE for total nonfarm and government only, so the private supersectors have no RSE in those years, and the change fits start in 2018.
- **Benchmark year.** A reference month takes the table of benchmark year b when it falls from April of b to March of b + 1. The 2012 table is missing, so those months have no coverage, and no month gets a carried-forward value.
- **Samples.** The main sample leaves out the pandemic months (2020-03 to 2021-12) and the lapse-delayed months. The last table reports those months apart. Total nonfarm appears in the tables only, never in a fit. `DROPPED_MONTHS` (2025-09 and 2025-10) leave before any check runs.
- **Benchmark years in each fit.** Coverage: 2003–2025 less 2012 (no table) and 2020 (no months in the main sample), 21 years, with n 2563 for F→S and 2552 for F→T. Level RSE: 2003–2009, 7 years. Government has no level RSE, so these fits hold 10 supersectors (n 830). Change RSE: 2018–2025 less 2020, 7 years, with all 11 supersectors (n 748 for F→S and 737 for F→T).
- **Benchmark-affected months.** A month is benchmark-affected when the release of its later estimate falls in a later calendar year than the release of its first print (open item 1). This rule picks out December for F→S, and November and December for F→T. These months stay in the main fits. The benchmark-month check refits each within fit without them.
- **Checks.** Five checks run before any table is written. The report stops and names the failure if one fails.
- **Contrasts.** Coverage: the change in the revision, in percentage points, for 10 points more coverage. RSE: the same for 0.1 percentage point more RSE, the rounding unit of the published value. G is the number of benchmark years, which are the clusters.
- **Fit.** Each fit regresses the revision `r` on the covariate `x` with month dummies and a 5-week indicator, by ordinary least squares with CR1 errors clustered by benchmark year. 95% intervals use t on G − 1 degrees of freedom.

In the formula under the within-sector fits, `m(t)` is the calendar month and `w_t` is the 5-week indicator. `τ(b)` is a linear trend in the benchmark year (the trend form) or benchmark-year effects (the year form). The within reading has supersector effects `α_s`. The across reading has one intercept in its place and is secondary.

## Results

### By supersector and benchmark year

The mean scaled absolute revision, the month count, coverage, RSE and its regime for each sector and benchmark year. A mark names a year with no table, an RSE definition break or a year with no RSE.

<!-- BEGIN GENERATED o14-by-sector-year -->

| Sector | Benchmark year | n F→S | n F→T | NSA F→S | NSA F→T | SA F→S | SA F→T | Coverage (%) | RSE (%) | RSE regime | Marks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 00 Total nonfarm | 2003 | 11 | 11 | 0.030 | 0.031 | 0.023 | 0.036 | 32 | 0.2 | level | – |
| 00 Total nonfarm | 2004 | 12 | 12 | 0.031 | 0.027 | 0.023 | 0.022 | 33 | 0.1 | level | – |
| 00 Total nonfarm | 2005 | 12 | 12 | 0.029 | 0.034 | 0.021 | 0.035 | 31 | 0.2 | level | – |
| 00 Total nonfarm | 2006 | 12 | 12 | 0.031 | 0.044 | 0.020 | 0.032 | 30 | 0.1 | level | – |
| 00 Total nonfarm | 2007 | 12 | 12 | 0.037 | 0.041 | 0.017 | 0.027 | 29 | 0.1 | level | – |
| 00 Total nonfarm | 2008 | 12 | 12 | 0.030 | 0.028 | 0.028 | 0.060 | 28 | 0.1 | level | – |
| 00 Total nonfarm | 2009 | 12 | 12 | 0.041 | 0.041 | 0.027 | 0.040 | 29 | 0.1 | level | – |
| 00 Total nonfarm | 2010 | 12 | 12 | 0.031 | 0.034 | 0.022 | 0.033 | 31 | – | – | no RSE |
| 00 Total nonfarm | 2011 | 12 | 12 | 0.040 | 0.043 | 0.022 | 0.027 | 30 | – | – | no RSE |
| 00 Total nonfarm | 2012 | 12 | 12 | 0.045 | 0.044 | 0.023 | 0.037 | – | – | – | no table, no RSE |
| 00 Total nonfarm | 2013 | 10 | 10 | 0.021 | 0.028 | 0.016 | 0.027 | 32 | – | – | no RSE |
| 00 Total nonfarm | 2014 | 12 | 12 | 0.024 | 0.022 | 0.018 | 0.029 | 33 | – | – | no RSE |
| 00 Total nonfarm | 2015 | 12 | 12 | 0.025 | 0.025 | 0.014 | 0.017 | 32 | – | – | no RSE |
| 00 Total nonfarm | 2016 | 12 | 12 | 0.022 | 0.026 | 0.013 | 0.013 | 31 | 0.2 | one-month change | RSE break |
| 00 Total nonfarm | 2017 | 12 | 12 | 0.022 | 0.030 | 0.016 | 0.022 | 31 | 0.2 | one-month change | – |
| 00 Total nonfarm | 2018 | 12 | 12 | 0.031 | 0.032 | 0.017 | 0.023 | 31 | 0.2 | one-month change | – |
| 00 Total nonfarm | 2019 | 11 | 11 | 0.024 | 0.028 | 0.015 | 0.021 | 31 | 0.1 | one-month change | – |
| 00 Total nonfarm | 2020 | 0 | 0 | – | – | – | – | 30 | 0.2 | one-month change | – |
| 00 Total nonfarm | 2021 | 3 | 3 | 0.050 | 0.053 | 0.020 | 0.024 | 30 | 0.2 | one-month change | – |
| 00 Total nonfarm | 2022 | 12 | 12 | 0.027 | 0.030 | 0.014 | 0.019 | 28 | 0.2 | one-month change | – |
| 00 Total nonfarm | 2023 | 12 | 12 | 0.037 | 0.038 | 0.026 | 0.033 | 27 | 0.2 | one-month change | – |
| 00 Total nonfarm | 2024 | 12 | 12 | 0.029 | 0.029 | 0.018 | 0.033 | 26 | 0.1 | one-month change | – |
| 00 Total nonfarm | 2025 | 6 | 5 | 0.028 | 0.042 | 0.021 | 0.044 | 26 | 0.1 | one-month change | – |
| 10 Mining and logging | 2003 | 11 | 11 | 0.356 | 0.340 | 0.290 | 0.322 | 29 | 2.1 | level | – |
| 10 Mining and logging | 2004 | 12 | 12 | 0.097 | 0.112 | 0.098 | 0.168 | 28 | 1.3 | level | – |
| 10 Mining and logging | 2005 | 12 | 12 | 0.170 | 0.195 | 0.169 | 0.130 | 27 | 1.4 | level | – |
| 10 Mining and logging | 2006 | 12 | 12 | 0.242 | 0.325 | 0.170 | 0.218 | 24 | 1.5 | level | – |
| 10 Mining and logging | 2007 | 12 | 12 | 0.182 | 0.261 | 0.137 | 0.217 | 22 | 2.3 | level | – |
| 10 Mining and logging | 2008 | 12 | 12 | 0.342 | 0.408 | 0.299 | 0.469 | 20 | 3.1 | level | – |
| 10 Mining and logging | 2009 | 12 | 12 | 0.363 | 0.268 | 0.270 | 0.390 | 21 | 3.1 | level | – |
| 10 Mining and logging | 2010 | 12 | 12 | 0.276 | 0.254 | 0.266 | 0.234 | 22 | – | – | no RSE |
| 10 Mining and logging | 2011 | 12 | 12 | 0.165 | 0.197 | 0.157 | 0.177 | 21 | – | – | no RSE |
| 10 Mining and logging | 2012 | 12 | 12 | 0.219 | 0.288 | 0.139 | 0.258 | – | – | – | no table, no RSE |
| 10 Mining and logging | 2013 | 10 | 10 | 0.204 | 0.262 | 0.181 | 0.204 | 24 | – | – | no RSE |
| 10 Mining and logging | 2014 | 12 | 12 | 0.148 | 0.157 | 0.119 | 0.229 | 25 | – | – | no RSE |
| 10 Mining and logging | 2015 | 12 | 12 | 0.135 | 0.181 | 0.105 | 0.295 | 25 | – | – | no RSE |
| 10 Mining and logging | 2016 | 12 | 12 | 0.256 | 0.292 | 0.230 | 0.339 | 24 | – | one-month change | RSE break, no RSE |
| 10 Mining and logging | 2017 | 12 | 12 | 0.162 | 0.173 | 0.151 | 0.128 | 24 | – | one-month change | no RSE |
| 10 Mining and logging | 2018 | 12 | 12 | 0.179 | 0.167 | 0.190 | 0.157 | 23 | 2.2 | one-month change | – |
| 10 Mining and logging | 2019 | 11 | 11 | 0.283 | 0.234 | 0.208 | 0.197 | 28 | 2.3 | one-month change | – |
| 10 Mining and logging | 2020 | 0 | 0 | – | – | – | – | 22 | 2.3 | one-month change | – |
| 10 Mining and logging | 2021 | 3 | 3 | 0.690 | 0.575 | 0.453 | 0.396 | 24 | 3.1 | one-month change | – |
| 10 Mining and logging | 2022 | 12 | 12 | 0.379 | 0.445 | 0.275 | 0.355 | 22 | 3.4 | one-month change | – |
| 10 Mining and logging | 2023 | 12 | 12 | 0.155 | 0.194 | 0.169 | 0.247 | 21 | 3.3 | one-month change | – |
| 10 Mining and logging | 2024 | 12 | 12 | 0.223 | 0.289 | 0.185 | 0.199 | 19 | 2.1 | one-month change | – |
| 10 Mining and logging | 2025 | 6 | 5 | 0.296 | 0.322 | 0.271 | 0.259 | 22 | 1.6 | one-month change | – |
| 20 Construction | 2003 | 11 | 11 | 0.049 | 0.061 | 0.047 | 0.072 | 12 | 0.8 | level | – |
| 20 Construction | 2004 | 12 | 12 | 0.076 | 0.078 | 0.054 | 0.106 | 12 | 0.5 | level | – |
| 20 Construction | 2005 | 12 | 12 | 0.079 | 0.100 | 0.068 | 0.119 | 10 | 0.6 | level | – |
| 20 Construction | 2006 | 12 | 12 | 0.086 | 0.076 | 0.056 | 0.076 | 9 | 0.6 | level | – |
| 20 Construction | 2007 | 12 | 12 | 0.081 | 0.064 | 0.058 | 0.147 | 8 | 0.6 | level | – |
| 20 Construction | 2008 | 12 | 12 | 0.106 | 0.140 | 0.092 | 0.191 | 8 | 0.7 | level | – |
| 20 Construction | 2009 | 12 | 12 | 0.114 | 0.093 | 0.108 | 0.147 | 9 | 0.8 | level | – |
| 20 Construction | 2010 | 12 | 12 | 0.087 | 0.090 | 0.091 | 0.148 | 10 | – | – | no RSE |
| 20 Construction | 2011 | 12 | 12 | 0.107 | 0.136 | 0.066 | 0.111 | 10 | – | – | no RSE |
| 20 Construction | 2012 | 12 | 12 | 0.058 | 0.119 | 0.055 | 0.134 | – | – | – | no table, no RSE |
| 20 Construction | 2013 | 10 | 10 | 0.074 | 0.064 | 0.050 | 0.101 | 13 | – | – | no RSE |
| 20 Construction | 2014 | 12 | 12 | 0.088 | 0.081 | 0.070 | 0.075 | 11 | – | – | no RSE |
| 20 Construction | 2015 | 12 | 12 | 0.051 | 0.061 | 0.045 | 0.091 | 12 | – | – | no RSE |
| 20 Construction | 2016 | 12 | 12 | 0.051 | 0.042 | 0.042 | 0.074 | 11 | – | one-month change | RSE break, no RSE |
| 20 Construction | 2017 | 12 | 12 | 0.077 | 0.065 | 0.060 | 0.112 | 11 | – | one-month change | no RSE |
| 20 Construction | 2018 | 12 | 12 | 0.049 | 0.061 | 0.053 | 0.072 | 11 | 0.8 | one-month change | – |
| 20 Construction | 2019 | 11 | 11 | 0.080 | 0.075 | 0.057 | 0.052 | 11 | 0.7 | one-month change | – |
| 20 Construction | 2020 | 0 | 0 | – | – | – | – | 11 | 0.7 | one-month change | – |
| 20 Construction | 2021 | 3 | 3 | 0.078 | 0.069 | 0.071 | 0.088 | 9 | 0.7 | one-month change | – |
| 20 Construction | 2022 | 12 | 12 | 0.070 | 0.087 | 0.066 | 0.064 | 9 | 0.7 | one-month change | – |
| 20 Construction | 2023 | 12 | 12 | 0.076 | 0.084 | 0.053 | 0.065 | 9 | 0.8 | one-month change | – |
| 20 Construction | 2024 | 12 | 12 | 0.094 | 0.110 | 0.064 | 0.092 | 9 | 0.7 | one-month change | – |
| 20 Construction | 2025 | 6 | 5 | 0.085 | 0.107 | 0.070 | 0.115 | 9 | 0.7 | one-month change | – |
| 30 Manufacturing | 2003 | 11 | 11 | 0.049 | 0.054 | 0.039 | 0.055 | 34 | 0.4 | level | – |
| 30 Manufacturing | 2004 | 12 | 12 | 0.045 | 0.049 | 0.046 | 0.033 | 35 | 0.3 | level | – |
| 30 Manufacturing | 2005 | 12 | 12 | 0.044 | 0.037 | 0.032 | 0.034 | 30 | 0.2 | level | – |
| 30 Manufacturing | 2006 | 12 | 12 | 0.049 | 0.051 | 0.039 | 0.043 | 27 | 0.2 | level | – |
| 30 Manufacturing | 2007 | 12 | 12 | 0.039 | 0.050 | 0.029 | 0.034 | 25 | 0.2 | level | – |
| 30 Manufacturing | 2008 | 12 | 12 | 0.087 | 0.094 | 0.080 | 0.137 | 24 | 0.3 | level | – |
| 30 Manufacturing | 2009 | 12 | 12 | 0.041 | 0.037 | 0.046 | 0.085 | 24 | 0.3 | level | – |
| 30 Manufacturing | 2010 | 12 | 12 | 0.039 | 0.039 | 0.029 | 0.049 | 25 | – | – | no RSE |
| 30 Manufacturing | 2011 | 12 | 12 | 0.033 | 0.050 | 0.038 | 0.045 | 25 | – | – | no RSE |
| 30 Manufacturing | 2012 | 12 | 12 | 0.053 | 0.047 | 0.050 | 0.050 | – | – | – | no table, no RSE |
| 30 Manufacturing | 2013 | 10 | 10 | 0.088 | 0.083 | 0.064 | 0.064 | 26 | – | – | no RSE |
| 30 Manufacturing | 2014 | 12 | 12 | 0.041 | 0.040 | 0.033 | 0.050 | 27 | – | – | no RSE |
| 30 Manufacturing | 2015 | 12 | 12 | 0.024 | 0.033 | 0.016 | 0.022 | 26 | – | – | no RSE |
| 30 Manufacturing | 2016 | 12 | 12 | 0.030 | 0.032 | 0.028 | 0.036 | 25 | – | one-month change | RSE break, no RSE |
| 30 Manufacturing | 2017 | 12 | 12 | 0.050 | 0.052 | 0.037 | 0.061 | 23 | – | one-month change | no RSE |
| 30 Manufacturing | 2018 | 12 | 12 | 0.057 | 0.057 | 0.044 | 0.052 | 22 | 0.3 | one-month change | – |
| 30 Manufacturing | 2019 | 11 | 11 | 0.039 | 0.040 | 0.035 | 0.047 | 22 | 0.3 | one-month change | – |
| 30 Manufacturing | 2020 | 0 | 0 | – | – | – | – | 21 | 0.3 | one-month change | – |
| 30 Manufacturing | 2021 | 3 | 3 | 0.029 | 0.071 | 0.026 | 0.124 | 22 | 0.4 | one-month change | – |
| 30 Manufacturing | 2022 | 12 | 12 | 0.040 | 0.056 | 0.032 | 0.043 | 18 | 0.4 | one-month change | – |
| 30 Manufacturing | 2023 | 12 | 12 | 0.036 | 0.052 | 0.027 | 0.046 | 18 | 0.5 | one-month change | – |
| 30 Manufacturing | 2024 | 12 | 12 | 0.041 | 0.039 | 0.025 | 0.030 | 17 | 0.3 | one-month change | – |
| 30 Manufacturing | 2025 | 6 | 5 | 0.044 | 0.042 | 0.035 | 0.027 | 17 | 0.3 | one-month change | – |
| 40 Trade, transportation and utilities | 2003 | 11 | 11 | 0.032 | 0.037 | 0.034 | 0.050 | 25 | 0.3 | level | – |
| 40 Trade, transportation and utilities | 2004 | 12 | 12 | 0.076 | 0.073 | 0.046 | 0.059 | 26 | 0.3 | level | – |
| 40 Trade, transportation and utilities | 2005 | 12 | 12 | 0.060 | 0.065 | 0.047 | 0.070 | 27 | 0.2 | level | – |
| 40 Trade, transportation and utilities | 2006 | 12 | 12 | 0.041 | 0.058 | 0.031 | 0.044 | 27 | 0.3 | level | – |
| 40 Trade, transportation and utilities | 2007 | 12 | 12 | 0.057 | 0.066 | 0.030 | 0.039 | 26 | 0.2 | level | – |
| 40 Trade, transportation and utilities | 2008 | 12 | 12 | 0.061 | 0.075 | 0.047 | 0.072 | 27 | 0.2 | level | – |
| 40 Trade, transportation and utilities | 2009 | 12 | 12 | 0.056 | 0.042 | 0.035 | 0.043 | 26 | 0.2 | level | – |
| 40 Trade, transportation and utilities | 2010 | 12 | 12 | 0.056 | 0.059 | 0.042 | 0.056 | 27 | – | – | no RSE |
| 40 Trade, transportation and utilities | 2011 | 12 | 12 | 0.067 | 0.084 | 0.059 | 0.067 | 26 | – | – | no RSE |
| 40 Trade, transportation and utilities | 2012 | 12 | 12 | 0.085 | 0.077 | 0.053 | 0.062 | – | – | – | no table, no RSE |
| 40 Trade, transportation and utilities | 2013 | 10 | 10 | 0.043 | 0.056 | 0.030 | 0.031 | 24 | – | – | no RSE |
| 40 Trade, transportation and utilities | 2014 | 12 | 12 | 0.051 | 0.049 | 0.032 | 0.051 | 27 | – | – | no RSE |
| 40 Trade, transportation and utilities | 2015 | 12 | 12 | 0.049 | 0.056 | 0.027 | 0.037 | 26 | – | – | no RSE |
| 40 Trade, transportation and utilities | 2016 | 12 | 12 | 0.050 | 0.036 | 0.034 | 0.026 | 27 | – | one-month change | RSE break, no RSE |
| 40 Trade, transportation and utilities | 2017 | 12 | 12 | 0.043 | 0.050 | 0.029 | 0.030 | 32 | – | one-month change | no RSE |
| 40 Trade, transportation and utilities | 2018 | 12 | 12 | 0.077 | 0.077 | 0.048 | 0.037 | 31 | 0.2 | one-month change | – |
| 40 Trade, transportation and utilities | 2019 | 11 | 11 | 0.058 | 0.059 | 0.029 | 0.028 | 33 | 0.2 | one-month change | – |
| 40 Trade, transportation and utilities | 2020 | 0 | 0 | – | – | – | – | 32 | 0.2 | one-month change | – |
| 40 Trade, transportation and utilities | 2021 | 3 | 3 | 0.242 | 0.234 | 0.120 | 0.247 | 32 | 0.3 | one-month change | – |
| 40 Trade, transportation and utilities | 2022 | 12 | 12 | 0.061 | 0.061 | 0.044 | 0.057 | 33 | 0.3 | one-month change | – |
| 40 Trade, transportation and utilities | 2023 | 12 | 12 | 0.082 | 0.081 | 0.053 | 0.060 | 31 | 0.4 | one-month change | – |
| 40 Trade, transportation and utilities | 2024 | 12 | 12 | 0.082 | 0.082 | 0.031 | 0.062 | 29 | 0.3 | one-month change | – |
| 40 Trade, transportation and utilities | 2025 | 6 | 5 | 0.079 | 0.085 | 0.048 | 0.055 | 31 | 0.2 | one-month change | – |
| 50 Information | 2003 | 11 | 11 | 0.093 | 0.112 | 0.070 | 0.098 | 28 | 1.0 | level | – |
| 50 Information | 2004 | 12 | 12 | 0.154 | 0.159 | 0.082 | 0.103 | 30 | 0.9 | level | – |
| 50 Information | 2005 | 12 | 12 | 0.117 | 0.093 | 0.080 | 0.082 | 28 | 1.0 | level | – |
| 50 Information | 2006 | 12 | 12 | 0.060 | 0.103 | 0.043 | 0.087 | 27 | 0.9 | level | – |
| 50 Information | 2007 | 12 | 12 | 0.109 | 0.117 | 0.079 | 0.122 | 25 | 0.8 | level | – |
| 50 Information | 2008 | 12 | 12 | 0.148 | 0.167 | 0.102 | 0.127 | 23 | 0.8 | level | – |
| 50 Information | 2009 | 12 | 12 | 0.153 | 0.183 | 0.105 | 0.164 | 24 | 0.8 | level | – |
| 50 Information | 2010 | 12 | 12 | 0.185 | 0.219 | 0.111 | 0.129 | 24 | – | – | no RSE |
| 50 Information | 2011 | 12 | 12 | 0.218 | 0.171 | 0.151 | 0.129 | 25 | – | – | no RSE |
| 50 Information | 2012 | 12 | 12 | 0.195 | 0.164 | 0.148 | 0.120 | – | – | – | no table, no RSE |
| 50 Information | 2013 | 10 | 10 | 0.173 | 0.172 | 0.123 | 0.090 | 28 | – | – | no RSE |
| 50 Information | 2014 | 12 | 12 | 0.158 | 0.220 | 0.103 | 0.168 | 28 | – | – | no RSE |
| 50 Information | 2015 | 12 | 12 | 0.146 | 0.182 | 0.110 | 0.143 | 32 | – | – | no RSE |
| 50 Information | 2016 | 12 | 12 | 0.226 | 0.262 | 0.138 | 0.163 | 31 | – | one-month change | RSE break, no RSE |
| 50 Information | 2017 | 12 | 12 | 0.324 | 0.305 | 0.244 | 0.198 | 29 | – | one-month change | no RSE |
| 50 Information | 2018 | 12 | 12 | 0.195 | 0.222 | 0.120 | 0.137 | 29 | 1.2 | one-month change | – |
| 50 Information | 2019 | 11 | 11 | 0.277 | 0.325 | 0.199 | 0.222 | 26 | 1.5 | one-month change | – |
| 50 Information | 2020 | 0 | 0 | – | – | – | – | 29 | 1.8 | one-month change | – |
| 50 Information | 2021 | 3 | 3 | 0.229 | 0.264 | 0.205 | 0.170 | 30 | 2.2 | one-month change | – |
| 50 Information | 2022 | 12 | 12 | 0.244 | 0.250 | 0.164 | 0.208 | 24 | 2.3 | one-month change | – |
| 50 Information | 2023 | 12 | 12 | 0.203 | 0.202 | 0.167 | 0.155 | 24 | 2.1 | one-month change | – |
| 50 Information | 2024 | 12 | 12 | 0.144 | 0.148 | 0.120 | 0.134 | 24 | 1.4 | one-month change | – |
| 50 Information | 2025 | 6 | 5 | 0.187 | 0.129 | 0.085 | 0.075 | 20 | 0.9 | one-month change | – |
| 55 Financial activities | 2003 | 11 | 11 | 0.040 | 0.036 | 0.036 | 0.048 | 23 | 0.5 | level | – |
| 55 Financial activities | 2004 | 12 | 12 | 0.051 | 0.079 | 0.039 | 0.065 | 24 | 0.4 | level | – |
| 55 Financial activities | 2005 | 12 | 12 | 0.053 | 0.063 | 0.033 | 0.037 | 20 | 0.3 | level | – |
| 55 Financial activities | 2006 | 12 | 12 | 0.062 | 0.059 | 0.037 | 0.039 | 19 | 0.3 | level | – |
| 55 Financial activities | 2007 | 12 | 12 | 0.074 | 0.081 | 0.057 | 0.089 | 20 | 0.4 | level | – |
| 55 Financial activities | 2008 | 12 | 12 | 0.052 | 0.054 | 0.048 | 0.096 | 21 | 0.5 | level | – |
| 55 Financial activities | 2009 | 12 | 12 | 0.048 | 0.067 | 0.044 | 0.065 | 21 | 0.5 | level | – |
| 55 Financial activities | 2010 | 12 | 12 | 0.043 | 0.043 | 0.034 | 0.045 | 23 | – | – | no RSE |
| 55 Financial activities | 2011 | 12 | 12 | 0.057 | 0.046 | 0.049 | 0.046 | 23 | – | – | no RSE |
| 55 Financial activities | 2012 | 12 | 12 | 0.035 | 0.059 | 0.027 | 0.044 | – | – | – | no table, no RSE |
| 55 Financial activities | 2013 | 10 | 10 | 0.035 | 0.032 | 0.020 | 0.032 | 23 | – | – | no RSE |
| 55 Financial activities | 2014 | 12 | 12 | 0.029 | 0.047 | 0.027 | 0.052 | 26 | – | – | no RSE |
| 55 Financial activities | 2015 | 12 | 12 | 0.046 | 0.047 | 0.030 | 0.035 | 25 | – | – | no RSE |
| 55 Financial activities | 2016 | 12 | 12 | 0.034 | 0.041 | 0.037 | 0.048 | 25 | – | one-month change | RSE break, no RSE |
| 55 Financial activities | 2017 | 12 | 12 | 0.035 | 0.043 | 0.028 | 0.028 | 24 | – | one-month change | no RSE |
| 55 Financial activities | 2018 | 12 | 12 | 0.047 | 0.055 | 0.039 | 0.041 | 25 | 0.4 | one-month change | – |
| 55 Financial activities | 2019 | 11 | 11 | 0.049 | 0.046 | 0.028 | 0.032 | 26 | 0.4 | one-month change | – |
| 55 Financial activities | 2020 | 0 | 0 | – | – | – | – | 25 | 0.4 | one-month change | – |
| 55 Financial activities | 2021 | 3 | 3 | 0.091 | 0.102 | 0.056 | 0.067 | 22 | 0.5 | one-month change | – |
| 55 Financial activities | 2022 | 12 | 12 | 0.065 | 0.056 | 0.046 | 0.055 | 20 | 0.5 | one-month change | – |
| 55 Financial activities | 2023 | 12 | 12 | 0.074 | 0.079 | 0.041 | 0.051 | 19 | 0.6 | one-month change | – |
| 55 Financial activities | 2024 | 12 | 12 | 0.060 | 0.057 | 0.044 | 0.041 | 19 | 0.4 | one-month change | – |
| 55 Financial activities | 2025 | 6 | 5 | 0.108 | 0.127 | 0.081 | 0.108 | 20 | 0.4 | one-month change | – |
| 60 Professional and business services | 2003 | 11 | 11 | 0.105 | 0.122 | 0.098 | 0.097 | 20 | 0.8 | level | – |
| 60 Professional and business services | 2004 | 12 | 12 | 0.043 | 0.056 | 0.044 | 0.053 | 20 | 0.5 | level | – |
| 60 Professional and business services | 2005 | 12 | 12 | 0.097 | 0.099 | 0.070 | 0.081 | 19 | 0.4 | level | – |
| 60 Professional and business services | 2006 | 12 | 12 | 0.098 | 0.112 | 0.056 | 0.076 | 18 | 0.4 | level | – |
| 60 Professional and business services | 2007 | 12 | 12 | 0.082 | 0.059 | 0.047 | 0.058 | 17 | 0.4 | level | – |
| 60 Professional and business services | 2008 | 12 | 12 | 0.075 | 0.097 | 0.052 | 0.091 | 17 | 0.5 | level | – |
| 60 Professional and business services | 2009 | 12 | 12 | 0.074 | 0.087 | 0.062 | 0.100 | 17 | 0.5 | level | – |
| 60 Professional and business services | 2010 | 12 | 12 | 0.094 | 0.110 | 0.062 | 0.093 | 18 | – | – | no RSE |
| 60 Professional and business services | 2011 | 12 | 12 | 0.070 | 0.069 | 0.056 | 0.069 | 18 | – | – | no RSE |
| 60 Professional and business services | 2012 | 12 | 12 | 0.080 | 0.070 | 0.060 | 0.066 | – | – | – | no table, no RSE |
| 60 Professional and business services | 2013 | 10 | 10 | 0.062 | 0.101 | 0.040 | 0.061 | 20 | – | – | no RSE |
| 60 Professional and business services | 2014 | 12 | 12 | 0.089 | 0.083 | 0.066 | 0.040 | 21 | – | – | no RSE |
| 60 Professional and business services | 2015 | 12 | 12 | 0.033 | 0.049 | 0.032 | 0.038 | 21 | – | – | no RSE |
| 60 Professional and business services | 2016 | 12 | 12 | 0.033 | 0.050 | 0.039 | 0.059 | 20 | – | one-month change | RSE break, no RSE |
| 60 Professional and business services | 2017 | 12 | 12 | 0.043 | 0.042 | 0.028 | 0.055 | 20 | – | one-month change | no RSE |
| 60 Professional and business services | 2018 | 12 | 12 | 0.074 | 0.071 | 0.060 | 0.049 | 20 | 0.5 | one-month change | – |
| 60 Professional and business services | 2019 | 11 | 11 | 0.052 | 0.047 | 0.041 | 0.038 | 20 | 0.4 | one-month change | – |
| 60 Professional and business services | 2020 | 0 | 0 | – | – | – | – | 18 | 0.4 | one-month change | – |
| 60 Professional and business services | 2021 | 3 | 3 | 0.106 | 0.114 | 0.047 | 0.027 | 17 | 0.5 | one-month change | – |
| 60 Professional and business services | 2022 | 12 | 12 | 0.058 | 0.060 | 0.068 | 0.080 | 15 | 0.5 | one-month change | – |
| 60 Professional and business services | 2023 | 12 | 12 | 0.080 | 0.109 | 0.051 | 0.078 | 15 | 0.5 | one-month change | – |
| 60 Professional and business services | 2024 | 12 | 12 | 0.096 | 0.095 | 0.056 | 0.078 | 14 | 0.4 | one-month change | – |
| 60 Professional and business services | 2025 | 6 | 5 | 0.032 | 0.035 | 0.042 | 0.033 | 14 | 0.3 | one-month change | – |
| 65 Private education and health services | 2003 | 11 | 11 | 0.079 | 0.089 | 0.050 | 0.075 | 33 | 0.3 | level | – |
| 65 Private education and health services | 2004 | 12 | 12 | 0.064 | 0.068 | 0.034 | 0.062 | 33 | 0.3 | level | – |
| 65 Private education and health services | 2005 | 12 | 12 | 0.059 | 0.068 | 0.042 | 0.044 | 30 | 0.2 | level | – |
| 65 Private education and health services | 2006 | 12 | 12 | 0.048 | 0.064 | 0.033 | 0.052 | 28 | 0.2 | level | – |
| 65 Private education and health services | 2007 | 12 | 12 | 0.060 | 0.073 | 0.032 | 0.046 | 26 | 0.2 | level | – |
| 65 Private education and health services | 2008 | 12 | 12 | 0.091 | 0.085 | 0.058 | 0.067 | 25 | 0.2 | level | – |
| 65 Private education and health services | 2009 | 12 | 12 | 0.045 | 0.063 | 0.030 | 0.032 | 27 | 0.3 | level | – |
| 65 Private education and health services | 2010 | 12 | 12 | 0.076 | 0.081 | 0.040 | 0.045 | 28 | – | – | no RSE |
| 65 Private education and health services | 2011 | 12 | 12 | 0.061 | 0.063 | 0.037 | 0.044 | 29 | – | – | no RSE |
| 65 Private education and health services | 2012 | 12 | 12 | 0.038 | 0.044 | 0.027 | 0.035 | – | – | – | no table, no RSE |
| 65 Private education and health services | 2013 | 10 | 10 | 0.062 | 0.067 | 0.035 | 0.043 | 31 | – | – | no RSE |
| 65 Private education and health services | 2014 | 12 | 12 | 0.055 | 0.054 | 0.021 | 0.037 | 31 | – | – | no RSE |
| 65 Private education and health services | 2015 | 12 | 12 | 0.073 | 0.086 | 0.050 | 0.050 | 30 | – | – | no RSE |
| 65 Private education and health services | 2016 | 12 | 12 | 0.052 | 0.056 | 0.039 | 0.042 | 30 | – | one-month change | RSE break, no RSE |
| 65 Private education and health services | 2017 | 12 | 12 | 0.053 | 0.061 | 0.040 | 0.041 | 29 | – | one-month change | no RSE |
| 65 Private education and health services | 2018 | 12 | 12 | 0.052 | 0.048 | 0.036 | 0.039 | 29 | 0.3 | one-month change | – |
| 65 Private education and health services | 2019 | 11 | 11 | 0.052 | 0.057 | 0.034 | 0.040 | 29 | 0.3 | one-month change | – |
| 65 Private education and health services | 2020 | 0 | 0 | – | – | – | – | 27 | 0.3 | one-month change | – |
| 65 Private education and health services | 2021 | 3 | 3 | 0.047 | 0.068 | 0.018 | 0.024 | 27 | 0.3 | one-month change | – |
| 65 Private education and health services | 2022 | 12 | 12 | 0.058 | 0.051 | 0.024 | 0.025 | 23 | 0.4 | one-month change | – |
| 65 Private education and health services | 2023 | 12 | 12 | 0.046 | 0.046 | 0.025 | 0.030 | 22 | 0.4 | one-month change | – |
| 65 Private education and health services | 2024 | 12 | 12 | 0.043 | 0.046 | 0.028 | 0.034 | 22 | 0.3 | one-month change | – |
| 65 Private education and health services | 2025 | 6 | 5 | 0.032 | 0.046 | 0.032 | 0.033 | 21 | 0.3 | one-month change | – |
| 70 Leisure and hospitality | 2003 | 11 | 11 | 0.078 | 0.072 | 0.056 | 0.079 | 18 | 0.4 | level | – |
| 70 Leisure and hospitality | 2004 | 12 | 12 | 0.056 | 0.063 | 0.042 | 0.048 | 19 | 0.4 | level | – |
| 70 Leisure and hospitality | 2005 | 12 | 12 | 0.071 | 0.071 | 0.061 | 0.073 | 18 | 0.4 | level | – |
| 70 Leisure and hospitality | 2006 | 12 | 12 | 0.088 | 0.115 | 0.045 | 0.102 | 17 | 0.4 | level | – |
| 70 Leisure and hospitality | 2007 | 12 | 12 | 0.091 | 0.110 | 0.048 | 0.069 | 16 | 0.4 | level | – |
| 70 Leisure and hospitality | 2008 | 12 | 12 | 0.082 | 0.096 | 0.047 | 0.120 | 17 | 0.4 | level | – |
| 70 Leisure and hospitality | 2009 | 12 | 12 | 0.066 | 0.089 | 0.066 | 0.088 | 17 | 0.4 | level | – |
| 70 Leisure and hospitality | 2010 | 12 | 12 | 0.109 | 0.142 | 0.086 | 0.096 | 17 | – | – | no RSE |
| 70 Leisure and hospitality | 2011 | 12 | 12 | 0.080 | 0.102 | 0.057 | 0.085 | 19 | – | – | no RSE |
| 70 Leisure and hospitality | 2012 | 12 | 12 | 0.094 | 0.108 | 0.060 | 0.079 | – | – | – | no table, no RSE |
| 70 Leisure and hospitality | 2013 | 10 | 10 | 0.053 | 0.081 | 0.063 | 0.098 | 20 | – | – | no RSE |
| 70 Leisure and hospitality | 2014 | 12 | 12 | 0.083 | 0.078 | 0.065 | 0.072 | 21 | – | – | no RSE |
| 70 Leisure and hospitality | 2015 | 12 | 12 | 0.056 | 0.066 | 0.036 | 0.054 | 20 | – | – | no RSE |
| 70 Leisure and hospitality | 2016 | 12 | 12 | 0.061 | 0.077 | 0.042 | 0.068 | 19 | – | one-month change | RSE break, no RSE |
| 70 Leisure and hospitality | 2017 | 12 | 12 | 0.029 | 0.054 | 0.030 | 0.052 | 18 | – | one-month change | no RSE |
| 70 Leisure and hospitality | 2018 | 12 | 12 | 0.076 | 0.078 | 0.045 | 0.083 | 18 | 0.6 | one-month change | – |
| 70 Leisure and hospitality | 2019 | 11 | 11 | 0.080 | 0.108 | 0.052 | 0.091 | 19 | 0.6 | one-month change | – |
| 70 Leisure and hospitality | 2020 | 0 | 0 | – | – | – | – | 18 | 0.7 | one-month change | – |
| 70 Leisure and hospitality | 2021 | 3 | 3 | 0.052 | 0.043 | 0.115 | 0.164 | 17 | 0.7 | one-month change | – |
| 70 Leisure and hospitality | 2022 | 12 | 12 | 0.099 | 0.082 | 0.078 | 0.142 | 16 | 0.8 | one-month change | – |
| 70 Leisure and hospitality | 2023 | 12 | 12 | 0.098 | 0.111 | 0.070 | 0.103 | 15 | 1.0 | one-month change | – |
| 70 Leisure and hospitality | 2024 | 12 | 12 | 0.064 | 0.061 | 0.053 | 0.074 | 15 | 0.6 | one-month change | – |
| 70 Leisure and hospitality | 2025 | 6 | 5 | 0.063 | 0.072 | 0.046 | 0.072 | 15 | 0.5 | one-month change | – |
| 80 Other services | 2003 | 11 | 11 | 0.068 | 0.084 | 0.046 | 0.067 | 7 | 1.3 | level | – |
| 80 Other services | 2004 | 12 | 12 | 0.074 | 0.080 | 0.055 | 0.061 | 8 | 1.4 | level | – |
| 80 Other services | 2005 | 12 | 12 | 0.060 | 0.052 | 0.037 | 0.057 | 6 | 2.0 | level | – |
| 80 Other services | 2006 | 12 | 12 | 0.069 | 0.080 | 0.048 | 0.060 | 6 | 1.5 | level | – |
| 80 Other services | 2007 | 12 | 12 | 0.055 | 0.067 | 0.030 | 0.056 | 6 | 1.5 | level | – |
| 80 Other services | 2008 | 12 | 12 | 0.111 | 0.088 | 0.064 | 0.064 | 6 | 1.0 | level | – |
| 80 Other services | 2009 | 12 | 12 | 0.051 | 0.071 | 0.039 | 0.054 | 7 | 0.9 | level | – |
| 80 Other services | 2010 | 12 | 12 | 0.104 | 0.136 | 0.078 | 0.114 | 7 | – | – | no RSE |
| 80 Other services | 2011 | 12 | 12 | 0.029 | 0.038 | 0.031 | 0.044 | 7 | – | – | no RSE |
| 80 Other services | 2012 | 12 | 12 | 0.066 | 0.045 | 0.049 | 0.051 | – | – | – | no table, no RSE |
| 80 Other services | 2013 | 10 | 10 | 0.047 | 0.071 | 0.035 | 0.047 | 8 | – | – | no RSE |
| 80 Other services | 2014 | 12 | 12 | 0.063 | 0.062 | 0.044 | 0.030 | 8 | – | – | no RSE |
| 80 Other services | 2015 | 12 | 12 | 0.078 | 0.082 | 0.058 | 0.060 | 8 | – | – | no RSE |
| 80 Other services | 2016 | 12 | 12 | 0.063 | 0.066 | 0.051 | 0.055 | 7 | – | one-month change | RSE break, no RSE |
| 80 Other services | 2017 | 12 | 12 | 0.086 | 0.075 | 0.076 | 0.068 | 7 | – | one-month change | no RSE |
| 80 Other services | 2018 | 12 | 12 | 0.054 | 0.062 | 0.044 | 0.054 | 7 | 0.5 | one-month change | – |
| 80 Other services | 2019 | 11 | 11 | 0.058 | 0.060 | 0.050 | 0.054 | 7 | 0.6 | one-month change | – |
| 80 Other services | 2020 | 0 | 0 | – | – | – | – | 7 | 0.6 | one-month change | – |
| 80 Other services | 2021 | 3 | 3 | 0.228 | 0.246 | 0.136 | 0.142 | 6 | 0.7 | one-month change | – |
| 80 Other services | 2022 | 12 | 12 | 0.074 | 0.084 | 0.046 | 0.065 | 6 | 0.8 | one-month change | – |
| 80 Other services | 2023 | 12 | 12 | 0.089 | 0.096 | 0.057 | 0.074 | 6 | 0.8 | one-month change | – |
| 80 Other services | 2024 | 12 | 12 | 0.053 | 0.074 | 0.034 | 0.053 | 6 | 0.5 | one-month change | – |
| 80 Other services | 2025 | 6 | 5 | 0.055 | 0.059 | 0.030 | 0.040 | 6 | 0.5 | one-month change | – |
| 90 Government | 2003 | 11 | 11 | 0.087 | 0.084 | 0.051 | 0.058 | 71 | – | level | no RSE |
| 90 Government | 2004 | 12 | 12 | 0.097 | 0.118 | 0.050 | 0.074 | 72 | – | level | no RSE |
| 90 Government | 2005 | 12 | 12 | 0.093 | 0.103 | 0.050 | 0.062 | 70 | – | level | no RSE |
| 90 Government | 2006 | 12 | 12 | 0.060 | 0.082 | 0.048 | 0.070 | 70 | – | level | no RSE |
| 90 Government | 2007 | 12 | 12 | 0.133 | 0.157 | 0.072 | 0.103 | 68 | – | level | no RSE |
| 90 Government | 2008 | 12 | 12 | 0.119 | 0.084 | 0.070 | 0.056 | 67 | – | level | no RSE |
| 90 Government | 2009 | 12 | 12 | 0.123 | 0.137 | 0.062 | 0.080 | 67 | – | level | no RSE |
| 90 Government | 2010 | 12 | 12 | 0.125 | 0.112 | 0.077 | 0.073 | 68 | – | – | no RSE |
| 90 Government | 2011 | 12 | 12 | 0.157 | 0.166 | 0.055 | 0.055 | 68 | – | – | no RSE |
| 90 Government | 2012 | 12 | 12 | 0.145 | 0.164 | 0.075 | 0.087 | – | – | – | no table, no RSE |
| 90 Government | 2013 | 10 | 10 | 0.072 | 0.090 | 0.036 | 0.048 | 76 | – | – | no RSE |
| 90 Government | 2014 | 12 | 12 | 0.045 | 0.042 | 0.020 | 0.028 | 76 | – | – | no RSE |
| 90 Government | 2015 | 12 | 12 | 0.106 | 0.113 | 0.040 | 0.064 | 75 | – | – | no RSE |
| 90 Government | 2016 | 12 | 12 | 0.089 | 0.104 | 0.052 | 0.070 | 74 | 0.3 | one-month change | RSE break |
| 90 Government | 2017 | 12 | 12 | 0.083 | 0.109 | 0.039 | 0.059 | 72 | 0.3 | one-month change | – |
| 90 Government | 2018 | 12 | 12 | 0.091 | 0.095 | 0.036 | 0.054 | 72 | 0.3 | one-month change | – |
| 90 Government | 2019 | 11 | 11 | 0.079 | 0.088 | 0.046 | 0.057 | 70 | 0.3 | one-month change | – |
| 90 Government | 2020 | 0 | 0 | – | – | – | – | 71 | 0.3 | one-month change | – |
| 90 Government | 2021 | 3 | 3 | 0.086 | 0.071 | 0.036 | 0.050 | 70 | 0.4 | one-month change | – |
| 90 Government | 2022 | 12 | 12 | 0.129 | 0.145 | 0.066 | 0.111 | 70 | 0.5 | one-month change | – |
| 90 Government | 2023 | 12 | 12 | 0.125 | 0.131 | 0.060 | 0.110 | 67 | 0.6 | one-month change | – |
| 90 Government | 2024 | 12 | 12 | 0.100 | 0.111 | 0.036 | 0.068 | 67 | 0.4 | one-month change | – |
| 90 Government | 2025 | 6 | 5 | 0.103 | 0.125 | 0.089 | 0.143 | 63 | 0.3 | one-month change | – |

<!-- END GENERATED o14-by-sector-year -->

### Within-sector fits

The 24 primary fits. Each RSE fit has few clusters. The last column gives the sector-year-clustered interval, which is optimistic because it treats the supersectors and months of a year as independent.

```math
r_{s,t} = \alpha_s + \beta\, x_{s,b(t)} + \mu_{m(t)} + \delta\, w_t + \tau(b) + \varepsilon_{s,t}
```

<!-- BEGIN GENERATED o14-within-fits -->

| Covariate | Status | Transition | Form | n | G | Contrast | SE | 95% CI | Sector-year 95% CI (optimistic) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Coverage per 10 points | NSA | F→S | Trend | 2563 | 21 | −0.011 | 0.011 | −0.034 to 0.012 | −0.029 to 0.007 |
| Coverage per 10 points | NSA | F→S | Year effects | 2563 | 21 | 0.010 | 0.010 | −0.012 to 0.032 | −0.009 to 0.029 |
| Coverage per 10 points | NSA | F→T | Trend | 2552 | 21 | −0.014 | 0.011 | −0.035 to 0.008 | −0.032 to 0.005 |
| Coverage per 10 points | NSA | F→T | Year effects | 2552 | 21 | 0.010 | 0.011 | −0.013 to 0.034 | −0.009 to 0.029 |
| Coverage per 10 points | SA | F→S | Trend | 2563 | 21 | −0.008 | 0.009 | −0.026 to 0.009 | −0.022 to 0.005 |
| Coverage per 10 points | SA | F→S | Year effects | 2563 | 21 | 0.005 | 0.007 | −0.009 to 0.019 | −0.008 to 0.018 |
| Coverage per 10 points | SA | F→T | Trend | 2552 | 21 | −0.024 | 0.013 | −0.051 to 0.004 | −0.043 to −0.004 |
| Coverage per 10 points | SA | F→T | Year effects | 2552 | 21 | 0.000 | 0.011 | −0.022 to 0.022 | −0.018 to 0.018 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Trend | 748 | 7 | 0.005 | 0.004 | −0.005 to 0.015 | −0.002 to 0.012 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Year effects | 748 | 7 | 0.005 | 0.005 | −0.007 to 0.017 | −0.003 to 0.013 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Trend | 737 | 7 | 0.006 | 0.004 | −0.004 to 0.017 | −0.002 to 0.014 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Year effects | 737 | 7 | 0.006 | 0.005 | −0.006 to 0.019 | −0.003 to 0.015 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Trend | 748 | 7 | 0.003 | 0.002 | −0.002 to 0.009 | −0.001 to 0.008 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Year effects | 748 | 7 | 0.003 | 0.002 | −0.002 to 0.009 | −0.001 to 0.008 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Trend | 737 | 7 | 0.007 | 0.002 | 0.001 to 0.013 | 0.003 to 0.012 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Year effects | 737 | 7 | 0.007 | 0.002 | 0.002 to 0.013 | 0.003 to 0.012 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Trend | 830 | 7 | 0.007 | 0.002 | 0.002 to 0.012 | 0.003 to 0.011 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Year effects | 830 | 7 | 0.007 | 0.002 | 0.002 to 0.012 | 0.003 to 0.011 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Trend | 830 | 7 | 0.005 | 0.003 | −0.003 to 0.013 | −0.001 to 0.012 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Year effects | 830 | 7 | 0.005 | 0.003 | −0.003 to 0.013 | −0.000 to 0.011 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Trend | 830 | 7 | 0.006 | 0.001 | 0.002 to 0.009 | 0.003 to 0.009 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Year effects | 830 | 7 | 0.005 | 0.002 | 0.002 to 0.009 | 0.003 to 0.008 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Trend | 830 | 7 | 0.011 | 0.002 | 0.007 to 0.015 | 0.007 to 0.015 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Year effects | 830 | 7 | 0.010 | 0.002 | 0.006 to 0.014 | 0.007 to 0.014 |

<!-- END GENERATED o14-within-fits -->

### What the data rule out

For each covariate, status and transition, the span of the two forms' within intervals.

<!-- BEGIN GENERATED o14-ruled-out -->

| Covariate | Status | Transition | Lowest bound | Highest bound |
|---|---|---|---:|---:|
| Coverage per 10 points | NSA | F→S | −0.034 | 0.032 |
| Coverage per 10 points | NSA | F→T | −0.035 | 0.034 |
| Coverage per 10 points | SA | F→S | −0.026 | 0.019 |
| Coverage per 10 points | SA | F→T | −0.051 | 0.022 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | −0.007 | 0.017 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | −0.006 | 0.019 |
| Change RSE per 0.1 point, few clusters | SA | F→S | −0.002 | 0.009 |
| Change RSE per 0.1 point, few clusters | SA | F→T | 0.001 | 0.013 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | 0.002 | 0.012 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | −0.003 | 0.013 |
| Level RSE per 0.1 point, few clusters | SA | F→S | 0.002 | 0.009 |
| Level RSE per 0.1 point, few clusters | SA | F→T | 0.006 | 0.015 |

<!-- END GENERATED o14-ruled-out -->

### Across-sector fits

The 24 secondary fits. Sector traits confound them, so they do not carry the finding.

<!-- BEGIN GENERATED o14-across-fits -->

| Covariate (secondary) | Status | Transition | Form | n | G | Contrast | SE | 95% CI | Sector-year 95% CI (optimistic) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Coverage per 10 points | NSA | F→S | Trend | 2563 | 21 | 0.004 | 0.001 | 0.002 to 0.006 | 0.001 to 0.006 |
| Coverage per 10 points | NSA | F→S | Year effects | 2563 | 21 | 0.004 | 0.001 | 0.002 to 0.006 | 0.002 to 0.007 |
| Coverage per 10 points | NSA | F→T | Trend | 2552 | 21 | 0.004 | 0.001 | 0.001 to 0.007 | 0.001 to 0.007 |
| Coverage per 10 points | NSA | F→T | Year effects | 2552 | 21 | 0.004 | 0.001 | 0.002 to 0.007 | 0.002 to 0.007 |
| Coverage per 10 points | SA | F→S | Trend | 2563 | 21 | −0.001 | 0.001 | −0.003 to −0.000 | −0.003 to 0.000 |
| Coverage per 10 points | SA | F→S | Year effects | 2563 | 21 | −0.001 | 0.001 | −0.002 to 0.000 | −0.003 to 0.000 |
| Coverage per 10 points | SA | F→T | Trend | 2552 | 21 | −0.003 | 0.001 | −0.005 to −0.000 | −0.005 to −0.000 |
| Coverage per 10 points | SA | F→T | Year effects | 2552 | 21 | −0.002 | 0.001 | −0.005 to 0.000 | −0.005 to 0.000 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Trend | 748 | 7 | 0.009 | 0.002 | 0.005 to 0.013 | 0.006 to 0.012 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Year effects | 748 | 7 | 0.009 | 0.002 | 0.005 to 0.013 | 0.006 to 0.012 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Trend | 737 | 7 | 0.010 | 0.002 | 0.005 to 0.014 | 0.006 to 0.013 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Year effects | 737 | 7 | 0.010 | 0.002 | 0.006 to 0.014 | 0.007 to 0.013 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Trend | 748 | 7 | 0.008 | 0.001 | 0.005 to 0.010 | 0.006 to 0.009 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Year effects | 748 | 7 | 0.008 | 0.001 | 0.006 to 0.010 | 0.006 to 0.009 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Trend | 737 | 7 | 0.008 | 0.001 | 0.006 to 0.010 | 0.007 to 0.010 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Year effects | 737 | 7 | 0.008 | 0.001 | 0.007 to 0.010 | 0.007 to 0.010 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Trend | 830 | 7 | 0.008 | 0.001 | 0.005 to 0.012 | 0.005 to 0.011 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Year effects | 830 | 7 | 0.008 | 0.001 | 0.005 to 0.012 | 0.006 to 0.011 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Trend | 830 | 7 | 0.008 | 0.001 | 0.005 to 0.012 | 0.005 to 0.011 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Year effects | 830 | 7 | 0.008 | 0.001 | 0.005 to 0.012 | 0.006 to 0.011 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Trend | 830 | 7 | 0.007 | 0.001 | 0.004 to 0.009 | 0.004 to 0.009 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Year effects | 830 | 7 | 0.007 | 0.001 | 0.004 to 0.009 | 0.004 to 0.009 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Trend | 830 | 7 | 0.009 | 0.002 | 0.005 to 0.013 | 0.006 to 0.013 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Year effects | 830 | 7 | 0.009 | 0.002 | 0.005 to 0.013 | 0.006 to 0.012 |

<!-- END GENERATED o14-across-fits -->

### Leave one out

Each within fit refit without each benchmark year, then without each supersector. The table shows how fragile a fit is. It does not bound the statement.

<!-- BEGIN GENERATED o14-leave-one-out -->

| Covariate | Status | Transition | Form | Left out | Refits | Full fit | Smallest | Largest | Most influential | Contrast without it |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| Coverage per 10 points | NSA | F→S | Trend | Benchmark years | 21 | −0.011 | −0.018 | −0.006 | Benchmark year 2003 | −0.018 |
| Coverage per 10 points | NSA | F→S | Trend | Supersectors | 11 | −0.011 | −0.018 | −0.005 | Supersector 30 Manufacturing | −0.018 |
| Coverage per 10 points | NSA | F→S | Year effects | Benchmark years | 21 | 0.010 | 0.002 | 0.015 | Benchmark year 2003 | 0.002 |
| Coverage per 10 points | NSA | F→S | Year effects | Supersectors | 11 | 0.010 | 0.006 | 0.015 | Supersector 90 Government | 0.015 |
| Coverage per 10 points | NSA | F→T | Trend | Benchmark years | 21 | −0.014 | −0.020 | −0.007 | Benchmark year 2003 | −0.020 |
| Coverage per 10 points | NSA | F→T | Trend | Supersectors | 11 | −0.014 | −0.023 | −0.005 | Supersector 50 Information | −0.023 |
| Coverage per 10 points | NSA | F→T | Year effects | Benchmark years | 21 | 0.010 | 0.003 | 0.016 | Benchmark year 2003 | 0.003 |
| Coverage per 10 points | NSA | F→T | Year effects | Supersectors | 11 | 0.010 | 0.005 | 0.015 | Supersector 65 Private education and health services | 0.005 |
| Coverage per 10 points | SA | F→S | Trend | Benchmark years | 21 | −0.008 | −0.013 | −0.003 | Benchmark year 2008 | −0.003 |
| Coverage per 10 points | SA | F→S | Trend | Supersectors | 11 | −0.008 | −0.014 | −0.004 | Supersector 30 Manufacturing | −0.014 |
| Coverage per 10 points | SA | F→S | Year effects | Benchmark years | 21 | 0.005 | 0.000 | 0.008 | Benchmark year 2003 | 0.000 |
| Coverage per 10 points | SA | F→S | Year effects | Supersectors | 11 | 0.005 | −0.001 | 0.011 | Supersector 30 Manufacturing | −0.001 |
| Coverage per 10 points | SA | F→T | Trend | Benchmark years | 21 | −0.024 | −0.029 | −0.014 | Benchmark year 2008 | −0.014 |
| Coverage per 10 points | SA | F→T | Trend | Supersectors | 11 | −0.024 | −0.029 | −0.015 | Supersector 10 Mining and logging | −0.015 |
| Coverage per 10 points | SA | F→T | Year effects | Benchmark years | 21 | 0.000 | −0.005 | 0.006 | Benchmark year 2003 | −0.005 |
| Coverage per 10 points | SA | F→T | Year effects | Supersectors | 11 | 0.000 | −0.006 | 0.005 | Supersector 65 Private education and health services | −0.006 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Trend | Benchmark years | 7 | 0.005 | 0.002 | 0.010 | Benchmark year 2023 | 0.010 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Trend | Supersectors | 11 | 0.005 | 0.005 | 0.005 | Supersector 50 Information | 0.005 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Year effects | Benchmark years | 7 | 0.005 | 0.000 | 0.010 | Benchmark year 2023 | 0.010 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Year effects | Supersectors | 11 | 0.005 | 0.004 | 0.006 | Supersector 50 Information | 0.006 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Trend | Benchmark years | 7 | 0.006 | 0.002 | 0.011 | Benchmark year 2023 | 0.011 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Trend | Supersectors | 11 | 0.006 | 0.005 | 0.007 | Supersector 10 Mining and logging | 0.005 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Year effects | Benchmark years | 7 | 0.006 | 0.000 | 0.011 | Benchmark year 2022 | 0.000 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Year effects | Supersectors | 11 | 0.006 | 0.005 | 0.008 | Supersector 10 Mining and logging | 0.005 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Trend | Benchmark years | 7 | 0.003 | 0.002 | 0.006 | Benchmark year 2023 | 0.006 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Trend | Supersectors | 11 | 0.003 | 0.002 | 0.005 | Supersector 10 Mining and logging | 0.005 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Year effects | Benchmark years | 7 | 0.003 | 0.002 | 0.006 | Benchmark year 2023 | 0.006 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Year effects | Supersectors | 11 | 0.003 | 0.003 | 0.005 | Supersector 10 Mining and logging | 0.005 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Trend | Benchmark years | 7 | 0.007 | 0.005 | 0.010 | Benchmark year 2023 | 0.010 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Trend | Supersectors | 11 | 0.007 | 0.006 | 0.008 | Supersector 10 Mining and logging | 0.006 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Year effects | Benchmark years | 7 | 0.007 | 0.005 | 0.009 | Benchmark year 2022 | 0.005 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Year effects | Supersectors | 11 | 0.007 | 0.006 | 0.009 | Supersector 10 Mining and logging | 0.006 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Trend | Benchmark years | 7 | 0.007 | 0.005 | 0.008 | Benchmark year 2004 | 0.005 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Trend | Supersectors | 10 | 0.007 | −0.001 | 0.009 | Supersector 10 Mining and logging | −0.001 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Year effects | Benchmark years | 7 | 0.007 | 0.005 | 0.008 | Benchmark year 2004 | 0.005 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Year effects | Supersectors | 10 | 0.007 | −0.001 | 0.009 | Supersector 10 Mining and logging | −0.001 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Trend | Benchmark years | 7 | 0.005 | 0.003 | 0.008 | Benchmark year 2009 | 0.008 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Trend | Supersectors | 10 | 0.005 | −0.001 | 0.007 | Supersector 10 Mining and logging | −0.001 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Year effects | Benchmark years | 7 | 0.005 | 0.002 | 0.008 | Benchmark year 2004 | 0.002 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Year effects | Supersectors | 10 | 0.005 | −0.001 | 0.007 | Supersector 10 Mining and logging | −0.001 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Trend | Benchmark years | 7 | 0.006 | 0.005 | 0.007 | Benchmark year 2004 | 0.005 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Trend | Supersectors | 10 | 0.006 | 0.001 | 0.007 | Supersector 10 Mining and logging | 0.001 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Year effects | Benchmark years | 7 | 0.005 | 0.004 | 0.006 | Benchmark year 2004 | 0.004 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Year effects | Supersectors | 10 | 0.005 | 0.001 | 0.007 | Supersector 10 Mining and logging | 0.001 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Trend | Benchmark years | 7 | 0.011 | 0.009 | 0.012 | Benchmark year 2008 | 0.009 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Trend | Supersectors | 10 | 0.011 | 0.003 | 0.013 | Supersector 10 Mining and logging | 0.003 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Year effects | Benchmark years | 7 | 0.010 | 0.008 | 0.011 | Benchmark year 2008 | 0.008 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Year effects | Supersectors | 10 | 0.010 | 0.003 | 0.012 | Supersector 10 Mining and logging | 0.003 |

<!-- END GENERATED o14-leave-one-out -->

### Benchmark-month check

Each within fit beside its refit without the benchmark-affected months: December for F→S, and November and December for F→T.

<!-- BEGIN GENERATED o14-benchmark-months -->

| Covariate | Status | Transition | Form | n | Contrast | 95% CI | Refit n | Refit contrast | Refit 95% CI | Change |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Coverage per 10 points | NSA | F→S | Trend | 2563 | −0.011 | −0.034 to 0.012 | 2343 | −0.008 | −0.031 to 0.015 | 0.003 |
| Coverage per 10 points | NSA | F→S | Year effects | 2563 | 0.010 | −0.012 to 0.032 | 2343 | 0.009 | −0.015 to 0.032 | −0.001 |
| Coverage per 10 points | NSA | F→T | Trend | 2552 | −0.014 | −0.035 to 0.008 | 2134 | −0.007 | −0.029 to 0.015 | 0.007 |
| Coverage per 10 points | NSA | F→T | Year effects | 2552 | 0.010 | −0.013 to 0.034 | 2134 | 0.010 | −0.015 to 0.035 | −0.000 |
| Coverage per 10 points | SA | F→S | Trend | 2563 | −0.008 | −0.026 to 0.009 | 2343 | −0.008 | −0.027 to 0.010 | −0.000 |
| Coverage per 10 points | SA | F→S | Year effects | 2563 | 0.005 | −0.009 to 0.019 | 2343 | 0.004 | −0.011 to 0.019 | −0.001 |
| Coverage per 10 points | SA | F→T | Trend | 2552 | −0.024 | −0.051 to 0.004 | 2134 | −0.020 | −0.047 to 0.007 | 0.004 |
| Coverage per 10 points | SA | F→T | Year effects | 2552 | 0.000 | −0.022 to 0.022 | 2134 | 0.000 | −0.023 to 0.023 | 0.000 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Trend | 748 | 0.005 | −0.005 to 0.015 | 682 | 0.005 | −0.006 to 0.016 | 0.000 |
| Change RSE per 0.1 point, few clusters | NSA | F→S | Year effects | 748 | 0.005 | −0.007 to 0.017 | 682 | 0.005 | −0.008 to 0.018 | 0.000 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Trend | 737 | 0.006 | −0.004 to 0.017 | 627 | 0.005 | −0.004 to 0.015 | −0.001 |
| Change RSE per 0.1 point, few clusters | NSA | F→T | Year effects | 737 | 0.006 | −0.006 to 0.019 | 627 | 0.005 | −0.006 to 0.016 | −0.001 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Trend | 748 | 0.003 | −0.002 to 0.009 | 682 | 0.003 | −0.003 to 0.009 | 0.000 |
| Change RSE per 0.1 point, few clusters | SA | F→S | Year effects | 748 | 0.003 | −0.002 to 0.009 | 682 | 0.004 | −0.002 to 0.010 | 0.000 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Trend | 737 | 0.007 | 0.001 to 0.013 | 627 | 0.006 | −0.002 to 0.013 | −0.001 |
| Change RSE per 0.1 point, few clusters | SA | F→T | Year effects | 737 | 0.007 | 0.002 to 0.013 | 627 | 0.005 | −0.002 to 0.013 | −0.002 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Trend | 830 | 0.007 | 0.002 to 0.012 | 760 | 0.008 | 0.002 to 0.014 | 0.000 |
| Level RSE per 0.1 point, few clusters | NSA | F→S | Year effects | 830 | 0.007 | 0.002 to 0.012 | 760 | 0.007 | 0.001 to 0.014 | 0.000 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Trend | 830 | 0.005 | −0.003 to 0.013 | 690 | 0.006 | −0.001 to 0.013 | 0.001 |
| Level RSE per 0.1 point, few clusters | NSA | F→T | Year effects | 830 | 0.005 | −0.003 to 0.013 | 690 | 0.006 | −0.001 to 0.013 | 0.001 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Trend | 830 | 0.006 | 0.002 to 0.009 | 760 | 0.006 | 0.003 to 0.010 | 0.001 |
| Level RSE per 0.1 point, few clusters | SA | F→S | Year effects | 830 | 0.005 | 0.002 to 0.009 | 760 | 0.006 | 0.003 to 0.009 | 0.001 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Trend | 830 | 0.011 | 0.007 to 0.015 | 690 | 0.011 | 0.005 to 0.017 | −0.000 |
| Level RSE per 0.1 point, few clusters | SA | F→T | Year effects | 830 | 0.010 | 0.006 to 0.014 | 690 | 0.010 | 0.004 to 0.016 | −0.000 |

<!-- END GENERATED o14-benchmark-months -->

### Pandemic and lapse-delayed months

The months kept apart from the fits: mean scaled absolute revision by supersector and group, with coverage.

<!-- BEGIN GENERATED o14-apart -->

| Sector | Group | Months | NSA F→S | NSA F→T | SA F→S | SA F→T | Coverage (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| 00 Total nonfarm | Pandemic | 22 | 0.059 | 0.085 | 0.066 | 0.116 | 30.0 |
| 00 Total nonfarm | Lapse-delayed | 3 | 0.011 | 0.013 | 0.006 | 0.012 | 30.0 |
| 10 Mining and logging | Pandemic | 22 | 0.352 | 0.439 | 0.350 | 0.432 | 23.1 |
| 10 Mining and logging | Lapse-delayed | 3 | 0.129 | 0.184 | 0.223 | 0.164 | 23.3 |
| 20 Construction | Pandemic | 22 | 0.089 | 0.145 | 0.085 | 0.152 | 10.2 |
| 20 Construction | Lapse-delayed | 3 | 0.066 | 0.057 | 0.041 | 0.066 | 11.7 |
| 30 Manufacturing | Pandemic | 22 | 0.083 | 0.092 | 0.080 | 0.103 | 21.5 |
| 30 Manufacturing | Lapse-delayed | 3 | 0.041 | 0.030 | 0.022 | 0.035 | 23.0 |
| 40 Trade, transportation and utilities | Pandemic | 22 | 0.150 | 0.190 | 0.138 | 0.192 | 32.0 |
| 40 Trade, transportation and utilities | Lapse-delayed | 3 | 0.023 | 0.037 | 0.045 | 0.094 | 26.3 |
| 50 Information | Pandemic | 22 | 0.336 | 0.354 | 0.331 | 0.369 | 29.3 |
| 50 Information | Lapse-delayed | 3 | 0.059 | 0.050 | 0.024 | 0.073 | 25.3 |
| 55 Financial activities | Pandemic | 22 | 0.073 | 0.075 | 0.058 | 0.069 | 23.8 |
| 55 Financial activities | Lapse-delayed | 3 | 0.016 | 0.020 | 0.011 | 0.023 | 22.0 |
| 60 Professional and business services | Pandemic | 22 | 0.084 | 0.091 | 0.083 | 0.123 | 17.7 |
| 60 Professional and business services | Lapse-delayed | 3 | 0.014 | 0.033 | 0.009 | 0.106 | 18.0 |
| 65 Private education and health services | Pandemic | 22 | 0.060 | 0.087 | 0.065 | 0.109 | 27.1 |
| 65 Private education and health services | Lapse-delayed | 3 | 0.050 | 0.062 | 0.031 | 0.016 | 27.7 |
| 70 Leisure and hospitality | Pandemic | 22 | 0.380 | 0.442 | 0.400 | 0.527 | 17.6 |
| 70 Leisure and hospitality | Lapse-delayed | 3 | 0.105 | 0.091 | 0.088 | 0.047 | 18.3 |
| 80 Other services | Pandemic | 22 | 0.116 | 0.199 | 0.122 | 0.224 | 6.6 |
| 80 Other services | Lapse-delayed | 3 | 0.070 | 0.097 | 0.052 | 0.090 | 7.3 |
| 90 Government | Pandemic | 22 | 0.143 | 0.156 | 0.135 | 0.160 | 70.5 |
| 90 Government | Lapse-delayed | 3 | 0.088 | 0.089 | 0.039 | 0.074 | 71.7 |

<!-- END GENERATED o14-apart -->

## Limits

- Coverage moves about 2.8 points within a sector, so the within fit bounds the effect and cannot find a small one.
- Coverage is an active-report proxy, not the matched sample.
- RSE is a model of sampling error, so a link to revisions is partly built in. Its two regimes measure different things, and 2010–2015 has none. In 2016 and 2017 the private supersectors have none either.
- Each RSE fit has only 7 benchmark years as clusters, so its intervals use t on 6 degrees of freedom and rest on few clusters.
- RSE values are rounded to 0.1 percent, which is coarse beside their within-sector range.
- The 2012 table is missing, and the span rule assigns each month by its own position, not by what was published by its release.
- The across reading is confounded by sector traits.
- The benchmark-affected months carry part of the benchmark re-level (D5). The check shows how much they move each slope.
- The association is not causal.

## Measured cost

- **Report.** On the Mac, with `data/panel/` and `data/annual/panel/` already built, `/usr/bin/time -p` gave 1.66 s of wall time for `uv run python scripts/sample_coverage.py report`. The two builds were not rerun or timed for this measurement.
- **Network and models.** None. The stage fetches nothing, and every fit is OLS on the Mac.
- **Sessions.** Plan 19 was executed in one session by subagent-driven-development. The plan, spec and brainstorming sessions before it are not counted here, because the repo does not record their number.
