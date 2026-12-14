# O13 findings: the birth–death forecast and the benchmark revision, total private and the supersector proxy

Outcome O13 of the [ces-revision-drivers roadmap](ces-revision-drivers-roadmap.md), Stage 5, implemented by [plan 18](plans/18-ces-revision-drivers-stage-5.md). `uv run python scripts/birth_death_benchmark.py report` writes the seven tables below from the built `data/annual/panel/`. Do not edit them by hand.

## Question

How does the error of the CES net birth–death forecast relate to the benchmark revision? For total private the error is measured. For each private supersector only the size of the forecast is available, so that part is a labeled proxy.

## Answer

Written in plan 18 Task 5.

## Data and sources

Written in plan 18 Task 5.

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

Written in plan 18 Task 5. It lists at least this one:

- The 2023 contribution of mining and logging is the footnote marker `(1)` in the article, "absolute revision is less than 0.05 percent". The proxy sample counts it as 0 (owner's ruling, 2026-12-13), so it keeps 220 points.

## Measured cost

Written in plan 18 Task 5.
