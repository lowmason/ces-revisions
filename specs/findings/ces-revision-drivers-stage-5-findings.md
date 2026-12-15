# O13 findings: the birth–death forecast and the benchmark revision, total private and the supersector proxy

Outcome O13 of the [ces-revision-drivers roadmap](../ces-revision-drivers-roadmap.md), Stage 5, implemented by [plan 18](../plans/completed/18-ces-revision-drivers-stage-5.md). `uv run python scripts/birth_death_benchmark.py report` writes the seven tables below from the built `data/annual/panel/`. Do not edit them by hand.

## Question

How does the error of the CES net birth–death forecast relate to the benchmark revision? For total private the error is measured. For each private supersector only the size of the forecast is available, so that part is a labeled proxy.

## Answer

For total private, the revision moves about one for one with the birth–death forecast error, as the accounting requires. The news is in the remainder, which carries most of the mean downward revision. For the supersectors, the proxy slope is negative but its interval contains zero, so the data do not show that a larger forecast went with a more downward revision.

### Total private, 2009–2025

- **Slope.** The OLS slope of the private revision on the forecast error is 1.11, with an HC3 standard error of 0.19 and a 95% interval of 0.71 to 1.51 (n = 17, R² = 0.61). The interval contains the accounting baseline of 1 (p = 0.571) and excludes 0 (p rounds to 0.000). The error is one part of the revision, so a slope near 1 is built in. It is not a discovery.
- **Why the slope is above 1.** With the remainder `u_b` = revision less error, the slope is 1 + Cov(e, u) / Var(e). The variance table gives 2 Cov(e, u) = 18,456, so Cov(e, u) = 9,228, and 1 + 9,228 / 84,853 = 1.11. Years with a more negative error also had a somewhat more negative remainder. That covariance, not the slope, is the information in the fit.
- **Variance.** The revision's variance is 170,829. The error's variance is 84,853 (share 0.50), the remainder's 67,520 (share 0.40) and twice their covariance 18,456 (share 0.11). The variances add exactly. The rounded shares add to 1.01.
- **Level.** The mean private revision is −186 thousand. The mean error is −45 thousand and the mean remainder −142 thousand. So most of the average downward revision is in the remainder, not in the birth–death error. The remainder is everything else in the revision (Limits).
- **Fragility.** Every leave-one-out refit in the table has a slope from 0.99 to 1.34, and every interval contains 1. Without 2022 the slope falls to 0.99, the largest move of the 17 one-year refits. Without 2009 it rises to 1.18. Without the quarterly regime (n = 8) the slope is 1.34, and its interval runs from 0.00 to 2.68. Without 2011 it is 1.10. These refits show how fragile the slope is. They do not bound it.

### Supersector proxy, 2004–2025

The proxy is the forecast's size: each private supersector's forecast in force, summed over the April-to-March span. It is not the forecast's error, because BLS publishes no realized birth–death value by supersector. θ is the difference in the revision, in thousands, that went with 100 thousand more forecast. It has no baseline.

- **Primary fit (supersector and benchmark-year effects).** θ = −55.04, with a standard error of 34.54 and a 95% interval of −126.87 to 16.79 (n = 220, G = 22). The interval contains 0.
- **Secondary fit (supersector effects only).** θ = −36.31, with a standard error of 31.02 and a 95% interval of −100.82 to 28.20. The interval contains 0.
- **Fragility.** Every refit in the table has a negative θ, from −79.58 to −36.89 for the primary fit and from −62.60 to −23.27 for the secondary. Without 2022, both intervals exclude 0: −137.47 to −21.69 (primary) and −110.30 to −14.90 (secondary). Without the pandemic years, the primary interval also excludes 0 (−94.05 to −10.99). These refits show that one year or one regime can change whether the interval contains 0. They are fragility, not evidence for a negative θ.

Neither association is causal. A total-private slope near 1 follows from the accounting. The proxy measures only how the forecast's size went with the revision. The forecast and the revision can both move with other things, such as the business cycle (Limits).

## Data and sources

- **Inputs.** `data/annual/panel/birth_death.parquet` and `data/annual/panel/benchmarks.parquet`, built offline by `uv run python scripts/annual_sources.py build` from the committed sources in `data/annual/raw/`. All values are NSA, in thousands of jobs. Sector `00` is total private in `birth_death.parquet` and total nonfarm in `benchmarks.parquet`. The tables name the two apart.
- **Forecast in force.** For each month and sector, the `post_benchmark` forecast where one exists, else the `preliminary` forecast, from the `published_schedule` rows. A span's forecast is the sum over its 12 months, April of b − 1 to March of b. For sector `00` this sum equals the article's annual forecast for 2011–2025. For 2009 it gives 717 against the article's 711, and for 2010 336 against 331 (Reconciliation). The total-private fit uses the article's values.
- **Forecast error.** The article's annual `realized_minus_forecast` for total private, 2009–2025: realized minus forecast, from the `forecast_vs_realized` rows.
- **Private revision.** `R_b` is the sum of the 10 private supersector contributions (`10`, `20`, `30`, `40`, `50`, `55`, `60`, `65`, `70`, `80`), `benchmark_status` `final`. It equals the article's total less government. The Table 5 total nonfarm anchor and the government contribution are shown beside it. The article total and Table 5 differ in two years. For 2019 the article gives −505 (−521 + 16) and Table 5 −489. For 2025 the article gives −862 (−845 − 17) and Table 5 −861, which the panel flags `unexplained`.
- **Sector tables.** The supersector contributions come from the article's sector table, as each row's `source_locator` names it: Table 2 for 2003–2017 and Table 3 for 2018–2025. The spec named Table 3 for 2025 only.
- **Regimes.** A benchmark year takes the regime in force in the first month of its span. A month takes the regime of the latest change date that applies to its forecast's schedule, and the 2024 change applies only to `post_benchmark` forecasts. A span straddles when its months hold more than one regime. That gives exactly four straddling spans: 2011, 2020, 2025 and 2026 (Method-change dates). The total-private fit has 3 `annual`, 9 `quarterly`, 4 `pandemic` and 1 `post_benchmark_sample` years. The proxy fits have 8, 9, 4 and 1.
- **2026.** The 2026 row holds the full span's forecast (899), the January 2026 mark and the preliminary total nonfarm revision (−79). No private revision, error or sector contribution exists for it yet, so it is in no fit.
- **Fits.** The total-private fit is OLS with HC3 standard errors, and its intervals use t on 15 degrees of freedom. The proxy fits are OLS with standard errors clustered by benchmark year (CR1), and their intervals use t on 21 degrees of freedom. The primary proxy fit has 32 coefficients: an intercept, 9 supersector effects, 21 benchmark-year effects and θ. The spec counted 31.
- **Checks.** Before any fit, the report command checks that the 10 supersectors' forecasts in force sum to the sector `00` forecast each month, that each span has 12 months of forecasts for each supersector, that the sector `00` forecast sum equals the article's for 2011–2025, and that the 11 contributions sum to the article's total for 2003–2025. All four pass.

## Results

### Total private, by benchmark year

<!-- BEGIN GENERATED o13-total-private-by-year -->

| Benchmark year | Span | Regime | Change marks | Forecast | Realized | Error | Private revision | Remainder | Total nonfarm anchor | Government |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2009 | 2008-04 to 2009-03 | annual | – | 711 | −68 | −779 | −933 | −154 | −902 | 31 |
| 2010 | 2009-04 to 2010-03 | annual | – | 331 | 46 | −285 | −391 | −106 | −378 | 13 |
| 2011 | 2010-04 to 2011-03 | annual | straddles 2011-01 | 427 | 437 | 10 | 134 | 124 | 162 | 28 |
| 2012 | 2011-04 to 2012-03 | quarterly | – | 491 | 917 | 426 | 481 | 55 | 424 | −57 |
| 2013 | 2012-04 to 2013-03 | quarterly | – | 635 | 865 | 230 | −126 | −356 | −119 | 7 |
| 2014 | 2013-04 to 2014-03 | quarterly | – | 769 | 971 | 202 | 105 | −97 | 67 | −38 |
| 2015 | 2014-04 to 2015-03 | quarterly | – | 897 | 976 | 79 | −232 | −311 | −172 | 60 |
| 2016 | 2015-04 to 2016-03 | quarterly | – | 888 | 987 | 99 | −151 | −250 | −81 | 70 |
| 2017 | 2016-04 to 2017-03 | quarterly | – | 930 | 1,111 | 181 | 133 | −48 | 135 | 2 |
| 2018 | 2017-04 to 2018-03 | quarterly | – | 1,104 | 1,039 | −65 | −104 | −39 | −16 | 88 |
| 2019 | 2018-04 to 2019-03 | quarterly | – | 1,068 | 1,078 | 10 | −521 | −531 | −489 | 16 |
| 2020 | 2019-04 to 2020-03 | quarterly | straddles 2020-03 | 1,066 | 824 | −242 | −184 | 58 | −121 | 63 |
| 2021 | 2020-04 to 2021-03 | pandemic | – | 822 | 610 | −212 | −256 | −44 | −7 | 249 |
| 2022 | 2021-04 to 2022-03 | pandemic | – | 1,396 | 1,685 | 289 | 607 | 318 | 506 | −101 |
| 2023 | 2022-04 to 2023-03 | pandemic | – | 1,462 | 1,132 | −330 | −249 | 81 | −187 | 62 |
| 2024 | 2023-04 to 2024-03 | pandemic | – | 1,365 | 1,109 | −256 | −635 | −379 | −598 | 37 |
| 2025 | 2024-04 to 2025-03 | post_benchmark_sample | straddles 2024-04 | 1,102 | 985 | −117 | −845 | −728 | −861 | −17 |
| 2026 | 2025-04 to 2026-03 | post_benchmark_sample | straddles 2026-01 | 899 | – | – | −79 (total nonfarm, preliminary) | – | – | – |

<!-- END GENERATED o13-total-private-by-year -->

### Total-private fit

```math
R_b = \alpha + \beta\, e_b + \varepsilon_b, \qquad b = 2009, \dots, 2025
```

<!-- BEGIN GENERATED o13-total-private-fit -->

| Fit | n | Slope | SE | 95% CI | p (slope = 0) | p (slope = 1) | R² |
|---|---:|---:|---:|---:|---:|---:|---:|
| Revision on error | 17 | 1.11 | 0.19 | 0.71 to 1.51 | 0.000 | 0.571 | 0.61 |

| Term | Mean | SD | Variance | Share of Var(R) |
|---|---:|---:|---:|---:|
| Var(R) | −186 | 413 | 170,829 | 1.00 |
| Var(e) | −45 | 291 | 84,853 | 0.50 |
| Var(u) | −142 | 260 | 67,520 | 0.40 |
| 2 Cov(e, u) | – | – | 18,456 | 0.11 |

<!-- END GENERATED o13-total-private-fit -->

### Total private, leave one out

<!-- BEGIN GENERATED o13-total-private-leave-one-out -->

| Refit | n | Slope | 95% CI |
|---|---:|---:|---:|
| Without annual | 14 | 1.22 | 0.39 to 2.04 |
| Without quarterly | 8 | 1.34 | 0.00 to 2.68 |
| Without pandemic | 13 | 1.03 | 0.62 to 1.45 |
| Without post_benchmark_sample | 16 | 1.08 | 0.73 to 1.42 |
| Without each year (17 refits): smallest, without 2022 | 16 | 0.99 | 0.63 to 1.34 |
| Without each year (17 refits): largest, without 2009 | 16 | 1.18 | 0.51 to 1.84 |
| Without each year (17 refits): moves most, without 2022 | 16 | 0.99 | 0.63 to 1.34 |
| Without 2011 | 16 | 1.10 | 0.67 to 1.53 |

<!-- END GENERATED o13-total-private-leave-one-out -->

### Supersector proxy, by benchmark year

The proxy is the forecast's size, not its error.

<!-- BEGIN GENERATED o13-proxy-by-year -->

| Benchmark year | Regime | Change marks | Mining and logging (forecast sum / revision) | Construction (forecast sum / revision) | Manufacturing (forecast sum / revision) | Trade, transportation, and utilities (forecast sum / revision) | Information (forecast sum / revision) | Financial activities (forecast sum / revision) | Professional and business services (forecast sum / revision) | Private education and health services (forecast sum / revision) | Leisure and hospitality (forecast sum / revision) | Other services (forecast sum / revision) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2004 | annual | – | 0 / 4 | 54 / 39 | −55 / −52 | 68 / 38 | 6 / −32 | 65 / 8 | 138 / −36 | 102 / 35 | 239 / 150 | 25 / 26 |
| 2005 | annual | – | −2 / −2 | 95 / 35 | −29 / −47 | 100 / 74 | 10 / −64 | 62 / −68 | 129 / −64 | 143 / −5 | 292 / 44 | 26 / −69 |
| 2006 | annual | – | −1 / 8 | 88 / 189 | −16 / −21 | 120 / 158 | 4 / −15 | 56 / 35 | 178 / 230 | 122 / 96 | 309 / 42 | 15 / 27 |
| 2007 | annual | – | 7 / 0 | 119 / 6 | −14 / −137 | 149 / 140 | 12 / −54 | 94 / −111 | 188 / 44 | 133 / −39 | 357 / −108 | 28 / 18 |
| 2008 | annual | – | 9 / 3 | 90 / 49 | −47 / −17 | 120 / 65 | −6 / 8 | 27 / −23 | 105 / −63 | 111 / −17 | 347 / −151 | 26 / 9 |
| 2009 | annual | – | 8 / −25 | 75 / −171 | −36 / −84 | 107 / −300 | 9 / −42 | 9 / −4 | 107 / −137 | 106 / −56 | 305 / −72 | 27 / −42 |
| 2010 | annual | – | 6 / −20 | −24 / −67 | −43 / −119 | 47 / −143 | −2 / −11 | −8 / 34 | 38 / −3 | 75 / 7 | 239 / −80 | 8 / 11 |
| 2011 | annual | straddles 2011-01 | 8 / −3 | −35 / −26 | −20 / 9 | 12 / 95 | 9 / −12 | 10 / 69 | 113 / 125 | 122 / −108 | 197 / 93 | 11 / −108 |
| 2012 | quarterly | – | 13 / 13 | −17 / 93 | −19 / −25 | 41 / 145 | 10 / 47 | −4 / 45 | 118 / 2 | 115 / −2 | 220 / 104 | 14 / 59 |
| 2013 | quarterly | – | 12 / −10 | 9 / 14 | −10 / 23 | 73 / −131 | 12 / −5 | 15 / −10 | 145 / 4 | 120 / −61 | 239 / 72 | 20 / −22 |
| 2014 | quarterly | – | 14 / −16 | 43 / 90 | −3 / 43 | 105 / −31 | 8 / 66 | 28 / 19 | 167 / −147 | 117 / −16 | 269 / 38 | 21 / 59 |
| 2015 | quarterly | – | 13 / −19 | 71 / 39 | 9 / −12 | 111 / −5 | 15 / −44 | 36 / −9 | 189 / −110 | 105 / −7 | 317 / −45 | 31 / −20 |
| 2016 | quarterly | – | 6 / −22 | 76 / 47 | 14 / 58 | 91 / −110 | 17 / −2 | 26 / −4 | 179 / −125 | 126 / −83 | 325 / 102 | 28 / −12 |
| 2017 | quarterly | – | 1 / −30 | 92 / 52 | 20 / 15 | 90 / 75 | 8 / 70 | 27 / 7 | 185 / −270 | 131 / 70 | 345 / 126 | 31 / 18 |
| 2018 | quarterly | – | 2 / −8 | 101 / 44 | 21 / −18 | 150 / −77 | 17 / 59 | 32 / −12 | 204 / −72 | 156 / 5 | 385 / −4 | 36 / −21 |
| 2019 | quarterly | – | 4 / −15 | 111 / −4 | 23 / −4 | 105 / −133 | 26 / 35 | 31 / 68 | 195 / −159 | 164 / −95 | 376 / −170 | 33 / −44 |
| 2020 | quarterly | straddles 2020-03 | 3 / −27 | 106 / 2 | 21 / −75 | 115 / 24 | 23 / 14 | 33 / 25 | 204 / −123 | 168 / −47 | 354 / 31 | 39 / −8 |
| 2021 | pandemic | – | 1 / −63 | 75 / −41 | 12 / −42 | 78 / 307 | 20 / 84 | 30 / −64 | 127 / 218 | 125 / 125 | 323 / −572 | 31 / −208 |
| 2022 | pandemic | – | 4 / −18 | 112 / 70 | 38 / 22 | 209 / 32 | 34 / 80 | 53 / 94 | 322 / 230 | 174 / −69 | 388 / 161 | 62 / 5 |
| 2023 | pandemic | – | 1 / 0 | 108 / 44 | 36 / −44 | 261 / −35 | 55 / −36 | 47 / 55 | 327 / −113 | 181 / −46 | 390 / −29 | 56 / −45 |
| 2024 | pandemic | – | 4 / −10 | 102 / −32 | 32 / −65 | 201 / −88 | 39 / −63 | 43 / −76 | 319 / −380 | 193 / 143 | 374 / −116 | 58 / 52 |
| 2025 | post_benchmark_sample | straddles 2024-04 | 0 / −4 | 96 / −22 | 23 / −94 | 123 / −308 | 30 / −65 | 28 / −35 | 244 / −131 | 161 / 9 | 344 / −152 | 53 / −43 |

<!-- END GENERATED o13-proxy-by-year -->

### Supersector proxy fits and leave one out

```math
R_{s,b} = \alpha_s + \gamma_b + \theta\, f_{s,b} + \varepsilon_{s,b}
```

<!-- BEGIN GENERATED o13-proxy-fits -->

| Fit | Refit | n | G | SE | Slope per 100 thousand | 95% CI |
|---|---|---:|---:|---:|---:|---:|
| Primary (supersector and benchmark-year effects) | Full fit | 220 | 22 | 34.54 | −55.04 | −126.87 to 16.79 |
| Primary (supersector and benchmark-year effects) | Without annual | 140 | 14 | – | −57.80 | −197.75 to 82.15 |
| Primary (supersector and benchmark-year effects) | Without quarterly | 130 | 13 | – | −59.40 | −157.11 to 38.32 |
| Primary (supersector and benchmark-year effects) | Without pandemic | 180 | 18 | – | −52.52 | −94.05 to −10.99 |
| Primary (supersector and benchmark-year effects) | Without post_benchmark_sample | 210 | 21 | – | −55.82 | −129.41 to 17.77 |
| Primary (supersector and benchmark-year effects) | Without each year (22 refits): smallest, without 2022 | 210 | 21 | – | −79.58 | −137.47 to −21.69 |
| Primary (supersector and benchmark-year effects) | Without each year (22 refits): largest, without 2021 | 210 | 21 | – | −36.89 | −97.12 to 23.34 |
| Primary (supersector and benchmark-year effects) | Without each year (22 refits): moves most, without 2022 | 210 | 21 | – | −79.58 | −137.47 to −21.69 |
| Secondary (supersector effects only) | Full fit | 220 | 22 | 31.02 | −36.31 | −100.82 to 28.20 |
| Secondary (supersector effects only) | Without annual | 140 | 14 | – | −47.27 | −149.70 to 55.16 |
| Secondary (supersector effects only) | Without quarterly | 130 | 13 | – | −28.09 | −111.19 to 55.01 |
| Secondary (supersector effects only) | Without pandemic | 180 | 18 | – | −48.91 | −102.66 to 4.83 |
| Secondary (supersector effects only) | Without post_benchmark_sample | 210 | 21 | – | −32.45 | −97.80 to 32.91 |
| Secondary (supersector effects only) | Without each year (22 refits): smallest, without 2022 | 210 | 21 | – | −62.60 | −110.30 to −14.90 |
| Secondary (supersector effects only) | Without each year (22 refits): largest, without 2024 | 210 | 21 | – | −23.27 | −88.06 to 41.51 |
| Secondary (supersector effects only) | Without each year (22 refits): moves most, without 2022 | 210 | 21 | – | −62.60 | −110.30 to −14.90 |

<!-- END GENERATED o13-proxy-fits -->

### Method-change dates

<!-- BEGIN GENERATED o13-method-changes -->

| Date | What changed | Applies to | Span it falls in | Regime rule |
|---|---|---|---|---|
| 2011-01 | Forecasts are made quarterly from the January 2011 estimates. | `post_benchmark`, `preliminary` | 2011 (2010-04 to 2011-03) | Regime `quarterly` from this month, for those forecasts. A span takes the regime of its first month. |
| 2020-03 | The pandemic modification applies from the final March 2020 estimate. | `post_benchmark`, `preliminary` | 2020 (2019-04 to 2020-03) | Regime `pandemic` from this month, for those forecasts. A span takes the regime of its first month. |
| 2024-04 | Current sample information enters the post-benchmark forecasts from the 2024 benchmark, starting April 2024. | `post_benchmark` | 2025 (2024-04 to 2025-03) | Regime `post_benchmark_sample` from this month, for those forecasts. A span takes the regime of its first month. |
| 2026-01 | Current sample information enters the first preliminary forecasts from January 2026. | `preliminary` | 2026 (2025-04 to 2026-03) | Regime `preliminary_sample` from this month, for those forecasts. A span takes the regime of its first month. |

<!-- END GENERATED o13-method-changes -->

### Reconciliation

<!-- BEGIN GENERATED o13-reconciliation -->

| Benchmark year | Forecast used | Article forecast | Difference |
|---|---:|---:|---:|
| 2009 | 717 | 711 | 6 |
| 2010 | 336 | 331 | 5 |
| 2011 | 427 | 427 | 0 |
| 2012 | 491 | 491 | 0 |
| 2013 | 635 | 635 | 0 |
| 2014 | 769 | 769 | 0 |
| 2015 | 897 | 897 | 0 |
| 2016 | 888 | 888 | 0 |
| 2017 | 930 | 930 | 0 |
| 2018 | 1,104 | 1,104 | 0 |
| 2019 | 1,068 | 1,068 | 0 |
| 2020 | 1,066 | 1,066 | 0 |
| 2021 | 822 | 822 | 0 |
| 2022 | 1,396 | 1,396 | 0 |
| 2023 | 1,462 | 1,462 | 0 |
| 2024 | 1,365 | 1,365 | 0 |
| 2025 | 1,102 | 1,102 | 0 |

| Benchmark year | Article total | Table 5 total | Difference | Status |
|---|---:|---:|---:|---|
| 2019 | −505 | −489 | −16 | – |
| 2025 | −862 | −861 | −1 | unexplained |

<!-- END GENERATED o13-reconciliation -->

## Limits

- The total-private slope is partly built in. The error is one part of the revision, so a slope near 1 is the accounting baseline. The remainder, not the slope, carries the news.
- The total-private fit has 17 points. One year can move the slope: without 2022 it is 0.99, and without 2009 it is 1.18 (leave-one-out table).
- The supersector proxy is the forecast's size, not its error. A forecast can be large and right. No BLS source gives a realized birth–death value by supersector.
- 2011: the article's table and its prose disagree. Its Exhibit 6 gives actual 437 and forecast 427, a difference of +10, and the keyed cells match that table. Its prose says that the actual residual "was approximately 12,000 below the forecasted amount". The fit uses the table. Without 2011 the slope is 1.10, against 1.11 in the full fit. The `birth_death_forecast_vs_realized` row of `docs/ces-revisions-review.md` quotes the prose. That conflict goes to Stage 7, which owns the review (`specs/deferred_items.md`).
- The regime rule assigns each span by its first month, and four spans straddle a change: 2011, 2020, 2025 and 2026. In 2025, January to March 2025 still use the earlier preliminary forecasts. The regimes hold 1 to 9 points each, so the fits have no regime terms. The leave-one-regime-out refits show only how far each regime moves the slope.
- January 2026 is marked only. The 2026 span has no final benchmark and no realized birth–death value yet.
- The benchmark revision also carries sample error, response error, reclassification and scope changes, such as the 2025 taxi and limousine exclusion that the review's Table 5 ruling names. The remainder holds all of these, so it is not one cause.
- Neither association is causal.
- The 2023 contribution of mining and logging is the footnote marker `(1)` in the article: "absolute revision is less than 0.05 percent". The proxy sample counts it as 0 (owner's ruling, 2026-12-13), so it keeps 220 points. The total-private sum adds the 9 other contributions, which also counts it as 0.

## Measured cost

- **Report.** On the Mac, after `rm -rf data/annual/panel`, `/usr/bin/time -p` gave 1.71 s of wall time for `uv run python scripts/annual_sources.py build` and 1.33 s for `uv run python scripts/birth_death_benchmark.py report`. Other pytest runs were active at the time, and the load average was 6 to 13, so both times may be high.
- **Network.** None. O13 fetches nothing.
- **Sessions.** One controller session, which ran plan 18 with subagent runs for its tasks and reviews, on 2026-12-13.
