# O12 findings: BLS funding and staffing since FY1979 and revision size, total nonfarm

Outcome O12 of the [ces-revision-drivers roadmap](../ces-revision-drivers-roadmap.md), written to [the spec](../completed/ces-revision-drivers-stage-11.md) and implemented by [plan 20](../plans/completed/20-ces-revision-drivers-stage-11.md). `uv run python scripts/funding_staffing_long.py report` writes the nine tables below from the built `data/panel/` and the committed sources in `data/annual/raw/`. Do not edit them by hand.

## Question

Over FY1979–FY2025, were BLS's leaner fiscal years also its years of larger total nonfarm revisions? Leaner means less real budget authority, less real general-fund budget authority, fewer actual FTE, or fewer productivity-adjusted FTE. The revision is the absolute revision in percent of the month's employment level.

## Answer

Yes over FY1979–FY2025, as an association. Within FY2009–FY2025 alone, no: the bridge fits agree with Stage 4's answer of no association. Over 46 fiscal years, leaner years went with larger revisions, for all four covariates and all four series. All 32 point contrasts are positive. Of the 32 intervals, 31 exclude zero, and one includes it (lower bound −0.000). This is a result about association in OLS fits with errors clustered by fiscal year. It is not a causal result (Limits).

A contrast is the change in the mean absolute revision, in percentage points of the level, for 10% less of the covariate. A positive value means that leaner years had larger revisions. The span is the range from the lowest bound to the highest bound of the 95% intervals without and with a linear trend in the fiscal year (spec § Fit). The data rule out values outside the span. The O12 spans come from the fits table: the first table takes the points interval, and the second takes the interval in thousands of jobs at the FY2025 mean level. The Stage 4 spans are copied from its findings, in thousands of jobs, for 10% less real budget authority and for 100 fewer FTE.

| Series | Real budget (points) | Real general fund (points) | Raw FTE (points) | Adjusted FTE (points) |
|---|---:|---:|---:|---:|
| NSA F→S | 0.003 to 0.007 | 0.003 to 0.008 | 0.004 to 0.018 | 0.003 to 0.011 |
| NSA F→T | 0.001 to 0.011 | 0.003 to 0.012 | −0.000 to 0.025 | 0.004 to 0.014 |
| SA F→S | 0.003 to 0.008 | 0.003 to 0.009 | 0.002 to 0.020 | 0.003 to 0.012 |
| SA F→T | 0.005 to 0.010 | 0.004 to 0.011 | 0.003 to 0.024 | 0.004 to 0.012 |

| Series | Real budget −10% (thousands) | Real general fund −10% (thousands) | Raw FTE −10% (thousands) | Adjusted FTE −10% (thousands) | Stage 4: real budget −10% (thousands) | Stage 4: 100 fewer FTE (thousands) |
|---|---:|---:|---:|---:|---:|---:|
| NSA F→S | 4.6 to 11.5 | 4.9 to 12.7 | 5.9 to 27.7 | 4.0 to 16.9 | −40.9 to 40.2 | −8.5 to 2.6 |
| NSA F→T | 2.3 to 18.2 | 4.8 to 19.4 | −0.6 to 40.0 | 6.7 to 22.1 | −31.8 to 38.5 | −5.9 to 4.5 |
| SA F→S | 4.6 to 13.2 | 4.9 to 14.0 | 3.5 to 32.4 | 4.6 to 18.7 | −32.9 to 15.6 | −7.7 to 1.3 |
| SA F→T | 7.5 to 16.4 | 6.9 to 17.4 | 5.5 to 37.5 | 6.2 to 19.3 | −21.3 to 29.7 | −12.2 to 6.6 |

- **Size.** The point contrasts run from 0.004 to 0.014 percentage points for each 10% less. At the FY2025 level that is 6.8 to 21.5 thousand jobs (fits table). The fits table gives each interval in points and in thousands of jobs, and the two span tables above take one unit each.
- **What is ruled out.** The data rule out no association, and they rule out an inverse one, for every fit except NSA F→T raw FTE without a trend. That interval runs from −0.000 to 0.025 points, or −0.6 to 40.0 thousand jobs. In thousands of jobs, the upper bounds are not small. The highest, 40.0 thousand jobs for 10% less raw FTE (NSA F→T), is about Stage 4's own upper bound of 40.2 thousand, which Stage 4's findings say rules out little. For the two budget series the upper bounds are lower, 11.5 to 19.4 thousand.
- **Covariates.** Real budget and real general fund usually give the narrowest spans. Raw FTE gives the widest. The general-fund series leaves out the trust-fund amount that enters `budget_k` in FY1984 (D5). Its contrasts are within 0.001 points of the real-budget contrasts in all eight pairs. So the FY1984 accounting change does not drive the budget result. Adjusting FTE for productivity narrows the FTE spans, and its point contrasts are smaller without a trend.
- **Trend.** The trend form keeps every point contrast positive. It widens the budget intervals much less than in Stage 4. Over 46 years real budget authority does not move like a straight line. It rose from 320,156 thousand FY2025 dollars in FY1982, its lowest, to 876,374 in FY2010, its highest, and then fell.
- **Leave one year out.** No refit changes the sign. The refit contrasts run from 0.004 to 0.015. FY1982 is the year whose removal moves the contrast most in 24 of the 32 fits, FY1980 in 7, and FY1981 in 1. FY1984 is never the year that moves a fit most. FY1982 had the lowest real budget and the largest NSA F→T mean revision (0.148).
- **Beside Stage 4.** The units differ for FTE: Stage 4's FTE contrast is 100 fewer FTE, not 10% fewer. For real budget, both stages give thousands of jobs for 10% less. The 46-year budget spans (2.3 to 18.2 thousand at their widest) are much narrower than Stage 4's (−40.9 to 40.2 at their widest), and they exclude zero. But in each series their upper bounds (11.5 to 18.2) are above the upper bounds of Stage 4's intervals without a trend (6.7 to 12.2). So the 46-year fits do not lower the largest budget association that the data allow. The narrowing comes from the years before FY2009. It does not narrow what the data say about FY2009–FY2025: there the bridge fits still include zero. So only the bridge fits compare like with like.
- **Bridge fits.** Over FY2009–FY2025 only, in O12's unit and log form, all 16 intervals include zero. Fourteen of the 16 point contrasts are negative. That agrees with Stage 4's answer of no association. So the change from Stage 4's answer comes from the longer span, not from the new unit or the log form. The bridge budget intervals with a trend are again much wider than without one, as in Stage 4.

The positive association rests on the years before FY2009. In those years revision size fell as funding and staffing grew. The NSA F→T mean ran from 0.070 to 0.148 percent in FY1979–FY1991, and from 0.021 to 0.048 percent in FY2004–FY2025 (by-year table). Many other things changed over the same years (Limits). A linear trend takes out only a straight-line part of that change.

## Data and sources

- **Revisions.** Stage 1's `absolute_revisions`: total nonfarm, NSA and SA, F→S and F→T, from the built `data/panel/`. Each is divided by the same month's level in the `cesvinall` vintage `cesvinall:2026-01`, NSA for NSA and SA for SA, and multiplied by 100 (D7). The FY1979–FY2026 span holds 2,268 revision rows. The report drops the 22 that have no level, reference months 2026-02 on, and keeps 2,246: 2,134 in the main sample, 88 in March 2020 to December 2021, 20 lapse-delayed and 4 in FY2026.
- **Fiscal year.** A reference month from October on belongs to the next fiscal year, as in Stage 4.
- **Main sample.** Reference months 1979-01 to 2025-09 in Stage 1's period `main`, less the lapse-delayed months 1995-12, 2013-09 and 2013-10. That leaves 536 months. Three more are out of the fits: 2025-09, which Stage 1 drops (`DROPPED_MONTHS`) and which is also lapse-delayed, 2003-04, which has no second or third print in `cesnaicsrev`, and 2003-03 for F→T only, which has no third print. That gives 534 F→S months and 533 F→T months for each status, in 46 fiscal years. FY1979 has 9 months. FY2021 has none, because March 2020 to December 2021 is reported apart. FY2026 is in the tables only, with 1 month, because the latest `cesvinall` vintage ends at reference month 2026-01.
- **Budget authority (`budget_k`).** FY1979–FY1983: OMB's actual general fund. FY1984–FY1997: that general fund plus the trust-fund amount in the appropriation act (FY1984 from GM85, FY1987 actual collections from APP1989, FY1997 from APP1998). FY1998–FY2008: the final appropriation from the Appropriation History of the DOL Congressional Budget Justifications (CBJs). FY2009 on: Stage 4's keyed Total. A test checks the derived series against the owner's workbook in all 48 years. Real budget authority subtracts Stage 4's one-time lines (FY2020–FY2022) and is deflated to FY2025 dollars.
- **General fund.** OMB's actual general-fund budget authority, FY1979–FY2015, from the FY2017 edition of OMB's Public Budget Database. Stage 4's keyed general funds follow from FY2016. The same one-time lines are subtracted.
- **Actual FTE.** FY1979 is 1,959 direct total compensable workyears less 31 overtime and holiday workyears, which gives 1,928 (D9). FY1980–FY2008 is actual direct FTE from the Personnel Summary of the Budget Appendix two editions later. FY1999–FY2008 fill Stage 4's gap and are marked "(Appendix)" in the by-year table (D1). FY2009 on is Stage 4's `fte_actual`. Reimbursable FTE is shown for FY1980–FY2016 and is not fitted.
- **FTE overlap.** For FY2009–FY2016 the Appendix FTE differs from Stage 4's FTE by 2 in FY2013, by −1 in FY2014 and by 0 in the other years. The stop limit was 50.
- **Productivity.** `OPHNFB`, nonfarm business output per hour, from the ALFRED vintage of 2026-12-14 (`data/annual/raw/alfred/ophnfb-2026-12-14.csv`). The fiscal-year index is the mean of Q4 of `f − 1` and Q1–Q3 of `f`. Adjusted FTE is raw FTE times the year's index over the FY2025 index (D2).
- **Deflator.** Stage 4's `GDPDEF` vintage of 2026-11-25 (`data/annual/raw/alfred/gdpdef-2026-11-25.csv`).
- **Source groups.** Each group was one network run, staged in `data/annual/cache/o12/` and promoted offline, 56 documents in all:
  - OMB: the FY2017 `budauth` file, committed whole (1 document, GitHub).
  - Statutes: the appropriation acts for FY1984–FY1996 (13 documents, govinfo).
  - Early Appendix: the Budget Appendix editions of FY1981–FY2000 and GM85 (22 documents, FRASER and govinfo).
  - Later Appendix: the FY2001–FY2018 Budget Appendix editions (18 documents, govinfo).
  - CBJ: CBJ2008 and CBJ2009 (2 documents, dol.gov, both whole). CBJ2012 and CBJ2015 were already committed.
  - ALFRED: one vintage of `OPHNFB`.
- **Extracts register.** A document above the plan's 5 MB limit is committed as only the pages that hold its values, with their `pdftotext -layout` text. Each such extract has a row in `data/annual/raw/extracts.csv` with the full document's URL, SHA-256, size and the pages taken. A document at or below the limit is committed whole.
- **Keyed table.** `data/annual/raw/manual/bls-funding-staffing-1979.csv`, 149 rows, in Stage 4's columns. Its tests tie each value to the text of its extract in its locator's row, check it against the owner's workbook, check the FY1998–FY2008 identity with the footnoted reductions, and check the FTE overlap and the productivity span.
- **Owner rulings (2026-12-14).**
  - Decisions D1–D9 of the spec, and the spec's rulings marked "owner, plan 20": the extracts register, the locator form, the check-only reductions series and the Appendix enacted amounts for a cut with no stated amount.
  - Each network run: the recon, the five group fetches, the `OPHNFB` fetch, and two reruns of the early-Appendix fetch after it stopped.
  - A one-time read of the CBJ2008 and CBJ2009 PDFs to find their Appropriation History pages.
  - Two values keyed from the page image: the FY1984 trust-fund supplement of 20,400 (GM85) and the FY1979 overtime and holiday workyears of 31 (APP1981).
  - The batched rulings on the keying stops, and the project-guide copy patch.
- **Owner ruling (2026-12-13).** Requests to dol.gov carry the contact address, as in Stage 4. No other request carries it.
- **Rulings by the plan's controller (2026-12-14).** A page vouches for BLS when it names BLS or the account code 16-0200-0-1-505. The APP1984 extract takes pages 576 and 577. An FTE value ties as the first number after its row label, with a small row window for text from HTML. A footnote marker on the line above its row counts. The FY1984 break is kept with no break term.

## Results

### By fiscal year

<!-- BEGIN GENERATED o12-by-year -->

| Fiscal year | n F→S | n F→T | NSA F→S (%) | NSA F→T (%) | SA F→S (%) | SA F→T (%) | Budget (\$000) | Real budget (FY2025 \$000) | General fund (\$000) | Real general fund (FY2025 \$000) | Actual FTE | FTE source | Productivity | Adjusted FTE | Reimbursable FTE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 1979 | 9 | 9 | 0.067 | 0.087 | 0.068 | 0.090 | 94,752 | 342,705 | 94,752 | 342,705 | 1,928 | derived | 49.7 | 812 | – |
| 1980 | 12 | 12 | 0.087 | 0.130 | 0.098 | 0.142 | 102,890 | 342,116 | 102,890 | 342,116 | 2,030 | Appendix | 49.4 | 850 | 341 |
| 1981 | 12 | 12 | 0.047 | 0.070 | 0.053 | 0.108 | 111,081 | 336,490 | 111,081 | 336,490 | 2,069 | Appendix | 50.2 | 881 | 220 |
| 1982 | 12 | 12 | 0.091 | 0.148 | 0.104 | 0.105 | 113,067 | 320,156 | 113,067 | 320,156 | 1,881 | Appendix | 49.7 | 793 | 195 |
| 1983 | 12 | 12 | 0.081 | 0.103 | 0.078 | 0.095 | 121,743 | 330,325 | 121,743 | 330,325 | 1,870 | Appendix | 51.3 | 813 | 193 |
| 1984 | 12 | 12 | 0.042 | 0.100 | 0.043 | 0.068 | 157,737 | 413,226 | 137,337 | 359,784 | 1,947 | Appendix | 52.8 | 872 | 189 |
| 1985 | 12 | 12 | 0.045 | 0.077 | 0.044 | 0.048 | 173,280 | 439,236 | 152,860 | 387,475 | 2,032 | Appendix | 53.6 | 924 | 188 |
| 1986 | 12 | 12 | 0.056 | 0.092 | 0.061 | 0.081 | 188,128 | 466,326 | 151,819 | 376,325 | 2,108 | Appendix | 55.2 | 987 | 195 |
| 1987 | 12 | 12 | 0.037 | 0.090 | 0.037 | 0.035 | 205,797 | 499,137 | 167,925 | 407,283 | 2,076 | Appendix | 55.6 | 980 | 198 |
| 1988 | 12 | 12 | 0.053 | 0.091 | 0.048 | 0.054 | 218,050 | 512,023 | 176,481 | 414,411 | 2,081 | Appendix | 56.6 | 999 | 204 |
| 1989 | 12 | 12 | 0.035 | 0.083 | 0.042 | 0.041 | 234,437 | 529,339 | 188,114 | 424,746 | 2,092 | Appendix | 57.1 | 1,013 | 202 |
| 1990 | 12 | 12 | 0.066 | 0.072 | 0.071 | 0.090 | 242,103 | 527,210 | 192,585 | 419,378 | 2,142 | Appendix | 58.1 | 1,055 | 189 |
| 1991 | 12 | 12 | 0.045 | 0.092 | 0.043 | 0.057 | 256,576 | 539,533 | 203,816 | 428,588 | 2,177 | Appendix | 58.7 | 1,083 | 205 |
| 1992 | 12 | 12 | 0.035 | 0.087 | 0.031 | 0.032 | 301,782 | 619,035 | 251,383 | 515,653 | 2,336 | Appendix | 61.1 | 1,211 | 216 |
| 1993 | 12 | 12 | 0.029 | 0.069 | 0.025 | 0.039 | 324,403 | 650,248 | 275,102 | 551,427 | 2,550 | Appendix | 61.9 | 1,340 | 89 |
| 1994 | 12 | 12 | 0.026 | 0.082 | 0.029 | 0.050 | 343,028 | 672,848 | 291,101 | 570,994 | 2,466 | Appendix | 62.1 | 1,300 | 86 |
| 1995 | 12 | 12 | 0.041 | 0.073 | 0.038 | 0.039 | 350,102 | 672,467 | 296,000 | 568,549 | 2,301 | Appendix | 62.8 | 1,225 | 103 |
| 1996 | 11 | 11 | 0.024 | 0.101 | 0.033 | 0.046 | 343,278 | 647,134 | 292,000 | 550,467 | 2,194 | Appendix | 63.9 | 1,190 | 121 |
| 1997 | 12 | 12 | 0.027 | 0.039 | 0.031 | 0.038 | 361,053 | 668,775 | 309,000 | 572,358 | 2,296 | Appendix | 65.1 | 1,268 | 59 |
| 1998 | 12 | 12 | 0.021 | 0.059 | 0.021 | 0.037 | 380,457 | 696,057 | 327,000 | 598,256 | 2,400 | Appendix | 67.1 | 1,366 | 60 |
| 1999 | 12 | 12 | 0.027 | 0.032 | 0.029 | 0.035 | 397,703 | 718,412 | 344,000 | 621,403 | 2,325 (Appendix) | Appendix | 69.6 | 1,373 | 81 |
| 2000 | 12 | 12 | 0.025 | 0.040 | 0.027 | 0.033 | 413,177 | 731,273 | 358,000 | 633,617 | 2,319 (Appendix) | Appendix | 72.0 | 1,416 | 81 |
| 2001 | 12 | 12 | 0.028 | 0.055 | 0.028 | 0.040 | 450,887 | 779,539 | 383,000 | 662,169 | 2,419 (Appendix) | Appendix | 73.8 | 1,514 | 31 |
| 2002 | 12 | 12 | 0.031 | 0.060 | 0.034 | 0.031 | 474,613 | 807,531 | 405,000 | 689,088 | 2,506 (Appendix) | Appendix | 77.0 | 1,636 | 25 |
| 2003 | 11 | 10 | 0.037 | 0.039 | 0.036 | 0.043 | 492,234 | 821,959 | 420,000 | 701,339 | 2,469 (Appendix) | Appendix | 79.3 | 1,660 | 61 |
| 2004 | 12 | 12 | 0.024 | 0.027 | 0.020 | 0.028 | 518,496 | 845,045 | 444,000 | 723,632 | 2,427 (Appendix) | Appendix | 82.4 | 1,697 | 16 |
| 2005 | 12 | 12 | 0.028 | 0.026 | 0.019 | 0.022 | 529,004 | 836,611 | 451,000 | 713,249 | 2,368 (Appendix) | Appendix | 84.2 | 1,691 | 15 |
| 2006 | 12 | 12 | 0.036 | 0.048 | 0.023 | 0.040 | 537,098 | 822,704 | 460,000 | 704,609 | 2,366 (Appendix) | Appendix | 85.2 | 1,710 | 15 |
| 2007 | 12 | 12 | 0.028 | 0.041 | 0.019 | 0.029 | 548,123 | 817,371 | 471,000 | 702,364 | 2,386 (Appendix) | Appendix | 86.3 | 1,746 | 14 |
| 2008 | 12 | 12 | 0.035 | 0.035 | 0.017 | 0.033 | 544,251 | 794,723 | 469,000 | 684,841 | 2,270 (Appendix) | Appendix | 87.8 | 1,691 | 14 |
| 2009 | 12 | 12 | 0.036 | 0.039 | 0.028 | 0.056 | 597,182 | 863,128 | 519,000 | 750,129 | 2,210 | O11 | 90.0 | 1,688 | 14 |
| 2010 | 12 | 12 | 0.038 | 0.033 | 0.031 | 0.037 | 611,447 | 876,374 | 530,000 | 759,638 | 2,341 | O11 | 94.0 | 1,867 | 6 |
| 2011 | 12 | 12 | 0.041 | 0.045 | 0.020 | 0.032 | 610,224 | 857,424 | 532,000 | 747,511 | 2,313 | O11 | 94.4 | 1,853 | 6 |
| 2012 | 12 | 12 | 0.029 | 0.030 | 0.018 | 0.026 | 609,071 | 840,475 | 542,000 | 747,922 | 2,304 | O11 | 95.1 | 1,859 | 4 |
| 2013 | 11 | 11 | 0.040 | 0.041 | 0.022 | 0.037 | 577,213 | 782,391 | 514,000 | 696,708 | 2,254 | O11 | 95.3 | 1,823 | 49 |
| 2014 | 11 | 11 | 0.015 | 0.021 | 0.011 | 0.022 | 592,212 | 788,637 | 527,000 | 701,796 | 2,165 | O11 | 96.7 | 1,775 | 84 |
| 2015 | 12 | 12 | 0.033 | 0.030 | 0.020 | 0.025 | 592,212 | 780,053 | 527,000 | 694,156 | 2,166 | O11 | 97.8 | 1,797 | 101 |
| 2016 | 12 | 12 | 0.021 | 0.022 | 0.016 | 0.018 | 609,000 | 795,720 | 544,000 | 710,791 | 2,147 | O11 | 98.2 | 1,789 | 133 |
| 2017 | 12 | 12 | 0.023 | 0.030 | 0.013 | 0.018 | 609,000 | 782,843 | 544,000 | 699,289 | 2,153 | O11 | 99.6 | 1,819 | – |
| 2018 | 12 | 12 | 0.026 | 0.030 | 0.016 | 0.019 | 612,000 | 769,644 | 547,000 | 687,900 | 1,988 | O11 | 101.4 | 1,709 | – |
| 2019 | 12 | 12 | 0.030 | 0.032 | 0.017 | 0.027 | 615,000 | 759,436 | 550,000 | 679,170 | 1,910 | O11 | 102.7 | 1,664 | – |
| 2020 | 5 | 5 | 0.016 | 0.024 | 0.012 | 0.013 | 655,000 | 765,636 | 587,000 | 682,732 | 1,910 | O11 | 107.8 | 1,746 | – |
| 2021 | 0 | 0 | – | – | – | – | 655,000 | 757,105 | 587,000 | 676,913 | 1,945 | O11 | 111.3 | 1,837 | – |
| 2022 | 9 | 9 | 0.037 | 0.044 | 0.013 | 0.021 | 687,952 | 726,258 | 619,952 | 651,373 | 1,951 | O11 | 110.3 | 1,826 | – |
| 2023 | 12 | 12 | 0.031 | 0.029 | 0.020 | 0.028 | 697,952 | 734,289 | 629,952 | 662,748 | 2,036 | O11 | 111.3 | 1,922 | – |
| 2024 | 12 | 12 | 0.030 | 0.032 | 0.024 | 0.031 | 697,952 | 715,310 | 629,952 | 645,619 | 2,062 | O11 | 115.0 | 2,012 | – |
| 2025 | 11 | 11 | 0.033 | 0.037 | 0.022 | 0.038 | 703,952 | 703,952 | 635,952 | 635,952 | 2,019 | O11 | 117.9 | 2,019 | – |
| 2026 | 1 | 1 | 0.010 | 0.013 | 0.001 | 0.042 | 708,500 | 684,997 | 640,500 | 619,253 | – | – | 120.8 | – | – |

<!-- END GENERATED o12-by-year -->

### Sources

<!-- BEGIN GENERATED o12-sources -->

| Fiscal year | Series | Value | Unit | Source | Locator |
|---|---|---:|---|---|---|
| 1979 | `budget_authority_general_funds_omb` | 94,752 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1979, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1979 | `workyears_direct_total` | 1,959 | workyears | `fraser/app-1981.pdf` | Personnel Summary, 1979 actual, Direct, Total compensable workyears |
| 1979 | `workyears_overtime_holiday` | 31 | workyears | `fraser/app-1981.pdf` | Personnel Summary, 1979 actual, Direct, Full-time equivalent of overtime and holiday hours |
| 1980 | `budget_authority_general_funds_omb` | 102,890 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1980, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1980 | `fte_direct_actual` | 2,030 | FTE | `fraser/app-1982.pdf` | Personnel Summary, 1980 actual, Direct, Full-time equivalent employment |
| 1980 | `fte_reimbursable_actual` | 341 | FTE | `fraser/app-1982.pdf` | Personnel Summary, 1980 actual, Reimbursable, Full-time equivalent employment |
| 1981 | `budget_authority_general_funds_omb` | 111,081 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1981, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1981 | `fte_direct_actual` | 2,069 | FTE | `fraser/app-1983.pdf` | Personnel Summary, 1981 actual, Direct, Full-time equivalent employment |
| 1981 | `fte_reimbursable_actual` | 220 | FTE | `fraser/app-1983.pdf` | Personnel Summary, 1981 actual, Reimbursable, Full-time equivalent employment |
| 1982 | `budget_authority_general_funds_omb` | 113,067 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1982, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1982 | `fte_direct_actual` | 1,881 | FTE | `fraser/app-1984.pdf` | Personnel Summary, 1982 actual, Direct, Full-time equivalent employment |
| 1982 | `fte_reimbursable_actual` | 195 | FTE | `fraser/app-1984.pdf` | Personnel Summary, 1982 actual, Reimbursable, lent employment |
| 1983 | `budget_authority_general_funds_omb` | 121,743 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1983, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1983 | `fte_direct_actual` | 1,870 | FTE | `fraser/app-1985.pdf` | Personnel Summary, 1983 actual, Direct, Full-time equivalent employment |
| 1983 | `fte_reimbursable_actual` | 193 | FTE | `fraser/app-1985.pdf` | Personnel Summary, 1983 actual, Reimbursable, lent employment |
| 1984 | `budget_authority_general_funds_omb` | 137,337 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1984, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1984 | `budget_authority_trust_funds_enacted` | 20,400 | thousands of dollars | `fraser/gm85.pdf` | Table 7, footnote 1, trust fund supplement |
| 1984 | `fte_direct_actual` | 1,947 | FTE | `fraser/app-1986.pdf` | Personnel Summary, 1984 actual, Direct, Full-time equivalent employment |
| 1984 | `fte_reimbursable_actual` | 189 | FTE | `fraser/app-1986.pdf` | Personnel Summary, 1984 actual, Reimbursable, lent employment |
| 1985 | `budget_authority_general_funds_omb` | 152,860 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1985, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1985 | `budget_authority_trust_funds_enacted` | 20,420 | thousands of dollars | `govinfo/pl98-619.pdf` | 98 Stat. 3310, Salaries and expenses |
| 1985 | `fte_direct_actual` | 2,032 | FTE | `fraser/app-1987.pdf` | Personnel Summary, 1985 actual, Direct, Full-time equivalent employment |
| 1985 | `fte_reimbursable_actual` | 188 | FTE | `fraser/app-1987.pdf` | Personnel Summary, 1985 actual, Reimbursable, lent employment |
| 1986 | `budget_authority_general_funds_omb` | 151,819 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1986, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1986 | `budget_authority_trust_funds_enacted` | 36,309 | thousands of dollars | `govinfo/pl99-178.pdf` | 99 Stat. 1108, Salaries and expenses |
| 1986 | `fte_direct_actual` | 2,108 | FTE | `fraser/app-1988.pdf` | Personnel Summary, 1986 actual, Direct, Full-time equivalent employment |
| 1986 | `fte_reimbursable_actual` | 195 | FTE | `fraser/app-1988.pdf` | Personnel Summary, 1986 actual, Reimbursable, Full-time equivalent employment |
| 1987 | `budget_authority_general_funds_omb` | 167,925 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1987, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1987 | `budget_authority_trust_funds_enacted` | 37,872 | thousands of dollars | `fraser/app-1989.pdf` | Program and Financing, 1987 actual, 13.00 Trust funds |
| 1987 | `fte_direct_actual` | 2,076 | FTE | `fraser/app-1989.pdf` | Personnel Summary, 1987 actual, Direct, Full-time equivalent employment |
| 1987 | `fte_reimbursable_actual` | 198 | FTE | `fraser/app-1989.pdf` | Personnel Summary, 1987 actual, Reimbursable, Full-time equivalent employment |
| 1988 | `budget_authority_general_funds_omb` | 176,481 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1988, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1988 | `budget_authority_trust_funds_enacted` | 41,569 | thousands of dollars | `govinfo/pl100-202.pdf` | 101 Stat. 1329-262, Salaries and expenses |
| 1988 | `fte_direct_actual` | 2,081 | FTE | `fraser/app-1990.pdf` | Personnel Summary, 1988 actual, Direct, Full-time equivalent employment |
| 1988 | `fte_reimbursable_actual` | 204 | FTE | `fraser/app-1990.pdf` | Personnel Summary, 1988 actual, Reimbursable, Full-time equivalent employment |
| 1989 | `budget_authority_general_funds_omb` | 188,114 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1989, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1989 | `budget_authority_trust_funds_enacted` | 46,323 | thousands of dollars | `govinfo/pl100-436.pdf` | 102 Stat. 1686, Salaries and expenses |
| 1989 | `fte_direct_actual` | 2,092 | FTE | `fraser/bud-1991.pdf` | Personnel Summary, 1989 actual, Direct, Full-time equivalent employment |
| 1989 | `fte_reimbursable_actual` | 202 | FTE | `fraser/bud-1991.pdf` | Personnel Summary, 1989 actual, Reimbursable, Full-time equivalent employment |
| 1990 | `budget_authority_general_funds_omb` | 192,585 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1990, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1990 | `budget_authority_trust_funds_enacted` | 49,518 | thousands of dollars | `govinfo/pl101-166.pdf` | 103 Stat. 1164, Salaries and expenses |
| 1990 | `fte_direct_actual` | 2,142 | FTE | `fraser/bud-1992.pdf` | Personnel Summary, 1990 actual, Direct, Full-time equivalent employment |
| 1990 | `fte_reimbursable_actual` | 189 | FTE | `fraser/bud-1992.pdf` | Personnel Summary, 1990 actual, Reimbursable, Full-time equivalent employment |
| 1991 | `budget_authority_general_funds_omb` | 203,816 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1991, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1991 | `budget_authority_trust_funds_enacted` | 52,760 | thousands of dollars | `govinfo/pl101-517.pdf` | 104 Stat. 2196, Salaries and expenses |
| 1991 | `fte_direct_actual` | 2,177 | FTE | `fraser/bud-1993.pdf` | Personnel Summary, 1991 actual, Direct, Full-time equivalent employment |
| 1991 | `fte_reimbursable_actual` | 205 | FTE | `fraser/bud-1993.pdf` | Personnel Summary, 1991 actual, Reimbursable, employment |
| 1992 | `budget_authority_general_funds_omb` | 251,383 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1992, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1992 | `budget_authority_trust_funds_enacted` | 50,399 | thousands of dollars | `govinfo/pl102-170.pdf` | 105 Stat. 1113, Salaries and expenses |
| 1992 | `fte_direct_actual` | 2,336 | FTE | `fraser/bud-1994.pdf` | Personnel Summary, 1992 actual, Direct, 1001 Full-time equivalent employment |
| 1992 | `fte_reimbursable_actual` | 216 | FTE | `fraser/bud-1994.pdf` | Personnel Summary, 1992 actual, Reimbursable, equivalent employment |
| 1993 | `budget_authority_general_funds_omb` | 275,102 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1993, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1993 | `budget_authority_trust_funds_enacted` | 49,301 | thousands of dollars | `govinfo/pl102-394.pdf` | 106 Stat. 1798, Salaries and expenses |
| 1993 | `fte_direct_actual` | 2,550 | FTE | `fraser/app-1995.pdf` | Personnel Summary, 1993 actual, Direct, employment |
| 1993 | `fte_reimbursable_actual` | 89 | FTE | `fraser/app-1995.pdf` | Personnel Summary, 1993 actual, Reimbursable, employment |
| 1994 | `budget_authority_general_funds_omb` | 291,101 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1994, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1994 | `budget_authority_trust_funds_enacted` | 51,927 | thousands of dollars | `govinfo/pl103-112.pdf` | 107 Stat. 1088, Salaries and expenses |
| 1994 | `fte_direct_actual` | 2,466 | FTE | `fraser/app-1996.pdf` | Personnel Summary, 1994 actual, Direct, employment |
| 1994 | `fte_reimbursable_actual` | 86 | FTE | `fraser/app-1996.pdf` | Personnel Summary, 1994 actual, Reimbursable, employment |
| 1995 | `budget_authority_general_funds_omb` | 296,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1995, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1995 | `budget_authority_trust_funds_enacted` | 54,102 | thousands of dollars | `govinfo/pl103-333.pdf` | 108 Stat. 2546, Salaries and expenses |
| 1995 | `fte_direct_actual` | 2,301 | FTE | `govinfo/app-1997.htm` | Personnel Summary, 1995 actual, Direct, 1001 Full-time equivalent employment |
| 1995 | `fte_reimbursable_actual` | 103 | FTE | `govinfo/app-1997.htm` | Personnel Summary, 1995 actual, Reimbursable, time equivalent employment |
| 1996 | `budget_authority_general_funds_omb` | 292,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1996, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1996 | `budget_authority_trust_funds_enacted` | 51,278 | thousands of dollars | `govinfo/pl104-134.htm` | 110 Stat. 1321-218, Salaries and expenses |
| 1996 | `fte_direct_actual` | 2,194 | FTE | `govinfo/app-1998.htm` | Personnel Summary, 1996 actual, Direct, 1001 Full-time equivalent employment |
| 1996 | `fte_reimbursable_actual` | 121 | FTE | `govinfo/app-1998.htm` | Personnel Summary, 1996 actual, Reimbursable, time equivalent employment |
| 1997 | `budget_authority_general_funds_omb` | 309,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1997, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1997 | `budget_authority_trust_funds_enacted` | 52,053 | thousands of dollars | `govinfo/app-1998.htm` | Salaries and Expenses appropriation language, bracketed 1997 enacted amount, together with not to exceed |
| 1997 | `fte_direct_actual` | 2,296 | FTE | `govinfo/app-1999.htm` | Personnel Summary, 1997 actual, Direct, time equivalent employment |
| 1997 | `fte_reimbursable_actual` | 59 | FTE | `govinfo/app-1999.htm` | Personnel Summary, 1997 actual, Reimbursable, time equivalent employment |
| 1998 | `budget_authority_general_funds_omb` | 327,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1998, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1998 | `budget_authority_reductions` | 0 | thousands of dollars | `dol/cbj-2008-v3-01.pdf` | Appropriation History, Appropriation footnotes, 1998 |
| 1998 | `budget_authority_total_final` | 380,457 | thousands of dollars | `dol/cbj-2008-v3-01.pdf` | Appropriation History, Appropriation, 1998 |
| 1998 | `fte_direct_actual` | 2,400 | FTE | `govinfo/app-2000.htm` | Personnel Summary, 1998 actual, Direct, time equivalent employment |
| 1998 | `fte_reimbursable_actual` | 60 | FTE | `govinfo/app-2000.htm` | Personnel Summary, 1998 actual, Reimbursable, time equivalent employment |
| 1999 | `budget_authority_general_funds_omb` | 344,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 1999, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 1999 | `budget_authority_reductions` | 1,167 | thousands of dollars | `dol/cbj-2009-v3-01.pdf` | Appropriation History, Appropriation footnotes, 1999 |
| 1999 | `budget_authority_total_final` | 397,703 | thousands of dollars | `dol/cbj-2009-v3-01.pdf` | Appropriation History, Appropriation, 1999 |
| 1999 | `fte_direct_actual` | 2,325 | FTE | `govinfo/app-2001.htm` | Personnel Summary, 1999 actual, Direct, time equivalent employment |
| 1999 | `fte_reimbursable_actual` | 81 | FTE | `govinfo/app-2001.htm` | Personnel Summary, 1999 actual, Reimbursable, time equivalent employment |
| 2000 | `budget_authority_general_funds_omb` | 358,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2000, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2000 | `budget_authority_reductions` | 267 | thousands of dollars | `dol/cbj-2009-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2000 |
| 2000 | `budget_authority_total_final` | 413,177 | thousands of dollars | `dol/cbj-2009-v3-01.pdf` | Appropriation History, Appropriation, 2000 |
| 2000 | `fte_direct_actual` | 2,319 | FTE | `govinfo/app-2002.htm` | Personnel Summary, 2000 actual, Direct, time equivalent employment |
| 2000 | `fte_reimbursable_actual` | 81 | FTE | `govinfo/app-2002.htm` | Personnel Summary, 2000 actual, Reimbursable, time equivalent employment |
| 2001 | `budget_authority_general_funds_omb` | 383,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2001, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2001 | `budget_authority_reductions` | 697 | thousands of dollars | `dol/cbj-2009-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2001 |
| 2001 | `budget_authority_total_final` | 450,887 | thousands of dollars | `dol/cbj-2009-v3-01.pdf` | Appropriation History, Appropriation, 2001 |
| 2001 | `fte_direct_actual` | 2,419 | FTE | `govinfo/app-2003.htm` | Personnel Summary, 2001 actual, Direct, time equivalent employment |
| 2001 | `fte_reimbursable_actual` | 31 | FTE | `govinfo/app-2003.htm` | Personnel Summary, 2001 actual, Reimbursable, time equivalent employment |
| 2002 | `budget_authority_general_funds_omb` | 405,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2002, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2002 | `budget_authority_reductions` | 1,941 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2002 |
| 2002 | `budget_authority_total_final` | 474,613 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Appropriation History, Appropriation, 2002 |
| 2002 | `fte_direct_actual` | 2,506 | FTE | `govinfo/app-2004.htm` | Personnel Summary, 2002 actual, Direct, employment |
| 2002 | `fte_reimbursable_actual` | 25 | FTE | `govinfo/app-2004.htm` | Personnel Summary, 2002 actual, Reimbursable, employment |
| 2003 | `budget_authority_general_funds_omb` | 420,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2003, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2003 | `budget_authority_reductions` | 3,220 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2003 |
| 2003 | `budget_authority_total_final` | 492,234 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Appropriation History, Appropriation, 2003 |
| 2003 | `fte_direct_actual` | 2,469 | FTE | `govinfo/app-2005.htm` | Personnel Summary, 2003 actual, Direct, employment |
| 2003 | `fte_reimbursable_actual` | 61 | FTE | `govinfo/app-2005.htm` | Personnel Summary, 2003 actual, Reimbursable, employment |
| 2004 | `budget_authority_general_funds_omb` | 444,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2004, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2004 | `budget_authority_reductions` | 3,702 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2004 |
| 2004 | `budget_authority_total_final` | 518,496 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Appropriation History, Appropriation, 2004 |
| 2004 | `fte_direct_actual` | 2,427 | FTE | `govinfo/app-2006.htm` | Personnel Summary, 2004 actual, Direct, employment |
| 2004 | `fte_reimbursable_actual` | 16 | FTE | `govinfo/app-2006.htm` | Personnel Summary, 2004 actual, Reimbursable, employment |
| 2005 | `budget_authority_general_funds_omb` | 451,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2005, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2005 | `budget_authority_reductions` | 4,514 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2005 |
| 2005 | `budget_authority_total_final` | 529,004 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Appropriation History, Appropriation, 2005 |
| 2005 | `fte_direct_actual` | 2,368 | FTE | `govinfo/app-2007.htm` | Personnel Summary, 2005 actual, Direct, employment |
| 2005 | `fte_reimbursable_actual` | 15 | FTE | `govinfo/app-2007.htm` | Personnel Summary, 2005 actual, Reimbursable, employment |
| 2006 | `budget_authority_general_funds_omb` | 460,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2006, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2006 | `budget_authority_reductions` | 5,425 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2006 |
| 2006 | `budget_authority_total_final` | 537,098 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Appropriation History, Appropriation, 2006 |
| 2006 | `fte_direct_actual` | 2,366 | FTE | `govinfo/app-2008.htm` | Employment Summary, 2006 actual, Direct, employment |
| 2006 | `fte_reimbursable_actual` | 15 | FTE | `govinfo/app-2008.htm` | Employment Summary, 2006 actual, Reimbursable, employment |
| 2007 | `budget_authority_general_funds_omb` | 471,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2007, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2007 | `budget_authority_reductions` | 0 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2007 |
| 2007 | `budget_authority_total_final` | 548,123 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Appropriation History, Appropriation, 2007 |
| 2007 | `fte_direct_actual` | 2,386 | FTE | `govinfo/app-2009.pdf` | Employment Summary, 2007 actual, Direct, 1001 Civilian full-time equivalent employment |
| 2007 | `fte_reimbursable_actual` | 14 | FTE | `govinfo/app-2009.pdf` | Employment Summary, 2007 actual, Reimbursable, 2001 Civilian full-time equivalent employment |
| 2008 | `budget_authority_general_funds_omb` | 469,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2008, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2008 | `budget_authority_reductions` | 9,677 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Appropriation History, Appropriation footnotes, 2008 |
| 2008 | `budget_authority_total_final` | 544,251 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Appropriation History, Appropriation, 2008 |
| 2008 | `fte_direct_actual` | 2,270 | FTE | `govinfo/app-2010.pdf` | Employment Summary, 2008 actual, Direct, 1001 Civilian full-time equivalent employment |
| 2008 | `fte_reimbursable_actual` | 14 | FTE | `govinfo/app-2010.pdf` | Employment Summary, 2008 actual, Reimbursable, 2001 Civilian full-time equivalent employment |
| 2009 | `budget_authority_general_funds_omb` | 519,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2009, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2009 | `fte_direct_actual` | 2,210 | FTE | `govinfo/app-2011.pdf` | Employment Summary, 2009 actual, Direct, 1001 Civilian full-time equivalent employment |
| 2009 | `fte_reimbursable_actual` | 14 | FTE | `govinfo/app-2011.pdf` | Employment Summary, 2009 actual, Reimbursable, 2001 Civilian full-time equivalent employment |
| 2010 | `budget_authority_general_funds_omb` | 530,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2010, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2010 | `fte_direct_actual` | 2,341 | FTE | `govinfo/app-2012.pdf` | Employment Summary, 2010 actual, Direct, 1001 Direct civilian full-time equivalent employment |
| 2010 | `fte_reimbursable_actual` | 6 | FTE | `govinfo/app-2012.pdf` | Employment Summary, 2010 actual, Reimbursable, 2001 Reimbursable civilian full-time equivalent employment |
| 2011 | `budget_authority_general_funds_omb` | 532,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2011, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2011 | `fte_direct_actual` | 2,313 | FTE | `govinfo/app-2013.htm` | Employment Summary, 2011 actual, Direct, Direct civilian full-time equivalent employment |
| 2011 | `fte_reimbursable_actual` | 6 | FTE | `govinfo/app-2013.htm` | Employment Summary, 2011 actual, Reimbursable, Reimbursable civilian full-time equivalent employment |
| 2012 | `budget_authority_general_funds_omb` | 542,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2012, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2012 | `fte_direct_actual` | 2,304 | FTE | `govinfo/app-2014.htm` | Employment Summary, 2012 actual, Direct, Direct civilian full-time equivalent employment |
| 2012 | `fte_reimbursable_actual` | 4 | FTE | `govinfo/app-2014.htm` | Employment Summary, 2012 actual, Reimbursable, Reimbursable civilian full-time equivalent employment |
| 2013 | `budget_authority_general_funds_omb` | 514,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2013, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2013 | `fte_direct_actual` | 2,256 | FTE | `govinfo/app-2015.htm` | Employment Summary, 2013 actual, Direct, Direct civilian full-time equivalent employment |
| 2013 | `fte_reimbursable_actual` | 49 | FTE | `govinfo/app-2015.htm` | Employment Summary, 2013 actual, Reimbursable, Reimbursable civilian full-time equivalent employment |
| 2014 | `budget_authority_general_funds_omb` | 527,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2014, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2014 | `fte_direct_actual` | 2,164 | FTE | `govinfo/app-2016.htm` | Employment Summary, 2014 actual, Direct, Direct civilian full-time equivalent employment |
| 2014 | `fte_reimbursable_actual` | 84 | FTE | `govinfo/app-2016.htm` | Employment Summary, 2014 actual, Reimbursable, Reimbursable civilian full-time equivalent employment |
| 2015 | `budget_authority_general_funds_omb` | 527,000 | thousands of dollars | `omb/budauth-fy2017.csv` | Public Budget Database budauth, column 2015, row 012-20-0200-16 Bureau of Labor Statistics Salaries and Expenses |
| 2015 | `fte_direct_actual` | 2,166 | FTE | `govinfo/app-2017.htm` | Employment Summary, 2015 actual, Direct, Direct civilian full-time equivalent employment |
| 2015 | `fte_reimbursable_actual` | 101 | FTE | `govinfo/app-2017.htm` | Employment Summary, 2015 actual, Reimbursable, Reimbursable civilian full-time equivalent employment |
| 2016 | `fte_direct_actual` | 2,147 | FTE | `govinfo/app-2018.htm` | Employment Summary, 2016 actual, Direct, Direct civilian full-time equivalent employment |
| 2016 | `fte_reimbursable_actual` | 133 | FTE | `govinfo/app-2018.htm` | Employment Summary, 2016 actual, Reimbursable, Reimbursable civilian full-time equivalent employment |

<!-- END GENERATED o12-sources -->

### FTE overlap, FY2009–FY2016

<!-- BEGIN GENERATED o12-fte-overlap -->

| Fiscal year | Appendix FTE | Stage 4 FTE | Difference |
|---|---:|---:|---:|
| 2009 | 2,210 | 2,210 | 0 |
| 2010 | 2,341 | 2,341 | 0 |
| 2011 | 2,313 | 2,313 | 0 |
| 2012 | 2,304 | 2,304 | 0 |
| 2013 | 2,256 | 2,254 | 2 |
| 2014 | 2,164 | 2,165 | -1 |
| 2015 | 2,166 | 2,166 | 0 |
| 2016 | 2,147 | 2,147 | 0 |

<!-- END GENERATED o12-fte-overlap -->

### Definition breaks

<!-- BEGIN GENERATED o12-breaks -->

| Fiscal years | Series | Change | Treatment | Detail |
|---|---|---|---|---|
| FY1984 | `budget_k` | trust-fund amount enters; absent from the general-fund series | kept, no break term | – |
| FY1987 | `budget_k` | actual collections, not the enacted amount | kept, no break term | – |
| FY1989 | `budget_k` | probably 556 high | kept, no break term | – |
| FY1993 | `general fund, FTE` | OSHA activities and about 150 FTE move from reimbursable to direct | kept, no break term | actual FTE, direct and reimbursable: FY1992 2,336 and 216; FY1993 2,550 and 89 |
| FY1994 | `general fund` | OMB actual 9,083 above the act, cause unknown | kept, no break term | – |
| FY1998 | `budget_k` | construction changes to the final appropriation | kept, no break term | – |
| FY2001 | `budget_k` | trust-fund amount rises 11.6 million (ETA transfer) | kept, no break term | – |
| FY2003–FY2004 | `budget_k` | OES financing moves to a fiscal-year basis | kept, no break term | – |
| FY2009 | `budget_k, FTE` | source changes to Stage 4's CBJ summary table | kept, no break term | – |
| FY2011 | `general fund` | 10.8 million moves from trust funds to the general fund | kept, no break term | – |
| FY2016 | `general fund` | source changes from OMB to Stage 4's CBJ summary table | kept, no break term | – |
| FY2019 | `FTE` | Shared Services Realignment (Stage 4 Limits) | kept, no break term | – |

<!-- END GENERATED o12-breaks -->

### Fits

<!-- BEGIN GENERATED o12-fits -->

| Status | Transition | Covariate | Form | n | G | Contrast, 10% less (points) | SE | 95% CI | Contrast, 10% less (thousands of jobs, FY2025 level) | 95% CI, 10% less (thousands of jobs, FY2025 level) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| NSA | F→S | Real budget | No trend | 534 | 46 | 0.005 | 0.001 | 0.003 to 0.006 | 7.6 | 5.0 to 10.1 |
| NSA | F→S | Real budget | Trend | 534 | 46 | 0.005 | 0.001 | 0.003 to 0.007 | 8.1 | 4.6 to 11.5 |
| NSA | F→S | Raw FTE | No trend | 534 | 46 | 0.011 | 0.003 | 0.004 to 0.018 | 16.8 | 5.9 to 27.7 |
| NSA | F→S | Raw FTE | Trend | 534 | 46 | 0.009 | 0.002 | 0.005 to 0.014 | 14.9 | 7.9 to 22.0 |
| NSA | F→S | Adjusted FTE | No trend | 534 | 46 | 0.004 | 0.001 | 0.003 to 0.006 | 6.8 | 4.0 to 9.6 |
| NSA | F→S | Adjusted FTE | Trend | 534 | 46 | 0.007 | 0.002 | 0.003 to 0.011 | 10.5 | 4.1 to 16.9 |
| NSA | F→S | Real general fund | No trend | 534 | 46 | 0.005 | 0.001 | 0.003 to 0.007 | 7.7 | 4.9 to 10.6 |
| NSA | F→S | Real general fund | Trend | 534 | 46 | 0.006 | 0.001 | 0.003 to 0.008 | 8.8 | 4.9 to 12.7 |
| NSA | F→T | Real budget | No trend | 533 | 46 | 0.009 | 0.001 | 0.007 to 0.011 | 14.3 | 10.5 to 18.2 |
| NSA | F→T | Real budget | Trend | 533 | 46 | 0.005 | 0.002 | 0.001 to 0.008 | 7.8 | 2.3 to 13.2 |
| NSA | F→T | Raw FTE | No trend | 533 | 46 | 0.012 | 0.006 | -0.000 to 0.025 | 19.7 | -0.6 to 40.0 |
| NSA | F→T | Raw FTE | Trend | 533 | 46 | 0.009 | 0.003 | 0.003 to 0.016 | 15.0 | 5.1 to 24.9 |
| NSA | F→T | Adjusted FTE | No trend | 533 | 46 | 0.010 | 0.001 | 0.008 to 0.012 | 15.4 | 12.2 to 18.5 |
| NSA | F→T | Adjusted FTE | Trend | 533 | 46 | 0.009 | 0.002 | 0.004 to 0.014 | 14.4 | 6.7 to 22.1 |
| NSA | F→T | Real general fund | No trend | 533 | 46 | 0.010 | 0.001 | 0.008 to 0.012 | 15.9 | 12.3 to 19.4 |
| NSA | F→T | Real general fund | Trend | 533 | 46 | 0.006 | 0.002 | 0.003 to 0.010 | 10.2 | 4.8 to 15.5 |
| SA | F→S | Real budget | No trend | 534 | 46 | 0.007 | 0.001 | 0.005 to 0.008 | 10.4 | 7.5 to 13.2 |
| SA | F→S | Real budget | Trend | 534 | 46 | 0.005 | 0.001 | 0.003 to 0.008 | 8.3 | 4.6 to 12.1 |
| SA | F→S | Raw FTE | No trend | 534 | 46 | 0.011 | 0.005 | 0.002 to 0.020 | 18.0 | 3.5 to 32.4 |
| SA | F→S | Raw FTE | Trend | 534 | 46 | 0.009 | 0.003 | 0.004 to 0.015 | 15.0 | 7.0 to 23.0 |
| SA | F→S | Adjusted FTE | No trend | 534 | 46 | 0.006 | 0.001 | 0.005 to 0.008 | 10.1 | 7.1 to 13.1 |
| SA | F→S | Adjusted FTE | Trend | 534 | 46 | 0.007 | 0.002 | 0.003 to 0.012 | 11.6 | 4.6 to 18.7 |
| SA | F→S | Real general fund | No trend | 534 | 46 | 0.007 | 0.001 | 0.005 to 0.009 | 10.9 | 7.8 to 14.0 |
| SA | F→S | Real general fund | Trend | 534 | 46 | 0.006 | 0.001 | 0.003 to 0.008 | 9.1 | 4.9 to 13.4 |
| SA | F→T | Real budget | No trend | 533 | 46 | 0.008 | 0.001 | 0.006 to 0.010 | 13.0 | 9.7 to 16.4 |
| SA | F→T | Real budget | Trend | 533 | 46 | 0.007 | 0.001 | 0.005 to 0.010 | 11.4 | 7.5 to 15.3 |
| SA | F→T | Raw FTE | No trend | 533 | 46 | 0.014 | 0.005 | 0.003 to 0.024 | 21.5 | 5.5 to 37.5 |
| SA | F→T | Raw FTE | Trend | 533 | 46 | 0.011 | 0.002 | 0.006 to 0.016 | 17.9 | 10.1 to 25.7 |
| SA | F→T | Adjusted FTE | No trend | 533 | 46 | 0.008 | 0.001 | 0.005 to 0.010 | 12.2 | 8.2 to 16.1 |
| SA | F→T | Adjusted FTE | Trend | 533 | 46 | 0.008 | 0.002 | 0.004 to 0.012 | 12.8 | 6.2 to 19.3 |
| SA | F→T | Real general fund | No trend | 533 | 46 | 0.008 | 0.001 | 0.006 to 0.011 | 13.4 | 9.3 to 17.4 |
| SA | F→T | Real general fund | Trend | 533 | 46 | 0.007 | 0.001 | 0.004 to 0.010 | 11.6 | 6.9 to 16.3 |

<!-- END GENERATED o12-fits -->

### Bridge fits

<!-- BEGIN GENERATED o12-bridge -->

| Status | Transition | Covariate | Form | n | G | Contrast, 10% less (points) | 95% CI | Stage 4 contrast | Stage 4 value (thousands of jobs) | Stage 4 95% CI |
|---|---|---|---|---:|---:|---:|---:|---|---:|---:|
| NSA | F→S | Real budget | No trend | 179 | 16 | -0.003 | -0.007 to 0.002 | Real budget −10% | 1.2 | -5.7 to 8.1 |
| NSA | F→S | Real budget | Trend | 179 | 16 | -0.001 | -0.031 to 0.029 | Real budget −10% | -0.4 | -40.9 to 40.2 |
| NSA | F→S | Raw FTE | No trend | 179 | 16 | -0.004 | -0.009 to 0.001 | 100 fewer FTE | -0.7 | -3.9 to 2.6 |
| NSA | F→S | Raw FTE | Trend | 179 | 16 | -0.005 | -0.013 to 0.003 | 100 fewer FTE | -3.3 | -8.5 to 1.9 |
| NSA | F→T | Real budget | No trend | 179 | 16 | -0.001 | -0.007 to 0.005 | Real budget −10% | 3.6 | -4.4 to 11.5 |
| NSA | F→T | Real budget | Trend | 179 | 16 | 0.002 | -0.024 to 0.028 | Real budget −10% | 3.3 | -31.8 to 38.5 |
| NSA | F→T | Raw FTE | No trend | 179 | 16 | -0.002 | -0.008 to 0.004 | 100 fewer FTE | 0.8 | -2.8 to 4.5 |
| NSA | F→T | Raw FTE | Trend | 179 | 16 | -0.002 | -0.009 to 0.005 | 100 fewer FTE | -1.3 | -5.9 to 3.2 |
| SA | F→S | Real budget | No trend | 179 | 16 | -0.003 | -0.008 to 0.002 | Real budget −10% | -0.9 | -8.6 to 6.7 |
| SA | F→S | Real budget | Trend | 179 | 16 | -0.007 | -0.025 to 0.011 | Real budget −10% | -8.6 | -32.9 to 15.6 |
| SA | F→S | Raw FTE | No trend | 179 | 16 | -0.004 | -0.008 to 0.000 | 100 fewer FTE | -1.2 | -3.7 to 1.3 |
| SA | F→S | Raw FTE | Trend | 179 | 16 | -0.005 | -0.012 to 0.001 | 100 fewer FTE | -3.3 | -7.7 to 1.0 |
| SA | F→T | Real budget | No trend | 179 | 16 | -0.005 | -0.015 to 0.005 | Real budget −10% | -2.4 | -17.0 to 12.2 |
| SA | F→T | Real budget | Trend | 179 | 16 | 0.003 | -0.016 to 0.022 | Real budget −10% | 4.2 | -21.3 to 29.7 |
| SA | F→T | Raw FTE | No trend | 179 | 16 | -0.006 | -0.013 to 0.001 | 100 fewer FTE | -2.0 | -6.1 to 2.1 |
| SA | F→T | Raw FTE | Trend | 179 | 16 | -0.004 | -0.018 to 0.010 | 100 fewer FTE | -2.8 | -12.2 to 6.6 |

<!-- END GENERATED o12-bridge -->

### Leave one fiscal year out

<!-- BEGIN GENERATED o12-leave-one-out -->

| Status | Transition | Covariate | Form | Full fit | Smallest | Largest | Year that moves it most | Contrast without it |
|---|---|---|---|---:|---:|---:|---:|---:|
| NSA | F→S | Real budget | No trend | 0.005 | 0.004 | 0.005 | FY1982 | 0.004 |
| NSA | F→S | Real budget | Trend | 0.005 | 0.004 | 0.006 | FY1982 | 0.004 |
| NSA | F→S | Raw FTE | No trend | 0.011 | 0.008 | 0.012 | FY1982 | 0.008 |
| NSA | F→S | Raw FTE | Trend | 0.009 | 0.008 | 0.010 | FY1982 | 0.008 |
| NSA | F→S | Adjusted FTE | No trend | 0.004 | 0.004 | 0.004 | FY1982 | 0.004 |
| NSA | F→S | Adjusted FTE | Trend | 0.007 | 0.005 | 0.007 | FY1982 | 0.005 |
| NSA | F→S | Real general fund | No trend | 0.005 | 0.004 | 0.005 | FY1982 | 0.004 |
| NSA | F→S | Real general fund | Trend | 0.006 | 0.005 | 0.006 | FY1982 | 0.005 |
| NSA | F→T | Real budget | No trend | 0.009 | 0.008 | 0.010 | FY1981 | 0.010 |
| NSA | F→T | Real budget | Trend | 0.005 | 0.004 | 0.006 | FY1982 | 0.004 |
| NSA | F→T | Raw FTE | No trend | 0.012 | 0.008 | 0.015 | FY1982 | 0.008 |
| NSA | F→T | Raw FTE | Trend | 0.009 | 0.007 | 0.010 | FY1982 | 0.007 |
| NSA | F→T | Adjusted FTE | No trend | 0.010 | 0.009 | 0.010 | FY1982 | 0.009 |
| NSA | F→T | Adjusted FTE | Trend | 0.009 | 0.007 | 0.010 | FY1982 | 0.007 |
| NSA | F→T | Real general fund | No trend | 0.010 | 0.009 | 0.011 | FY1982 | 0.009 |
| NSA | F→T | Real general fund | Trend | 0.006 | 0.005 | 0.007 | FY1982 | 0.005 |
| SA | F→S | Real budget | No trend | 0.007 | 0.006 | 0.007 | FY1982 | 0.006 |
| SA | F→S | Real budget | Trend | 0.005 | 0.004 | 0.006 | FY1982 | 0.004 |
| SA | F→S | Raw FTE | No trend | 0.011 | 0.008 | 0.013 | FY1982 | 0.008 |
| SA | F→S | Raw FTE | Trend | 0.009 | 0.008 | 0.010 | FY1982 | 0.008 |
| SA | F→S | Adjusted FTE | No trend | 0.006 | 0.006 | 0.007 | FY1982 | 0.006 |
| SA | F→S | Adjusted FTE | Trend | 0.007 | 0.006 | 0.008 | FY1982 | 0.006 |
| SA | F→S | Real general fund | No trend | 0.007 | 0.006 | 0.007 | FY1982 | 0.006 |
| SA | F→S | Real general fund | Trend | 0.006 | 0.005 | 0.006 | FY1982 | 0.005 |
| SA | F→T | Real budget | No trend | 0.008 | 0.007 | 0.009 | FY1980 | 0.007 |
| SA | F→T | Real budget | Trend | 0.007 | 0.006 | 0.008 | FY1980 | 0.006 |
| SA | F→T | Raw FTE | No trend | 0.014 | 0.011 | 0.015 | FY1980 | 0.011 |
| SA | F→T | Raw FTE | Trend | 0.011 | 0.010 | 0.012 | FY1980 | 0.010 |
| SA | F→T | Adjusted FTE | No trend | 0.008 | 0.007 | 0.008 | FY1980 | 0.007 |
| SA | F→T | Adjusted FTE | Trend | 0.008 | 0.007 | 0.009 | FY1982 | 0.007 |
| SA | F→T | Real general fund | No trend | 0.008 | 0.007 | 0.009 | FY1980 | 0.007 |
| SA | F→T | Real general fund | Trend | 0.007 | 0.006 | 0.008 | FY1980 | 0.006 |

<!-- END GENERATED o12-leave-one-out -->

### March 2020 to December 2021

<!-- BEGIN GENERATED o12-pandemic -->

| Fiscal year | Months | NSA F→S (%) | NSA F→T (%) | SA F→S (%) | SA F→T (%) |
|---|---:|---:|---:|---:|---:|
| 2020 | 7 | 0.075 | 0.139 | 0.071 | 0.134 |
| 2021 | 12 | 0.056 | 0.062 | 0.060 | 0.082 |
| 2022 | 3 | 0.035 | 0.051 | 0.081 | 0.210 |

<!-- END GENERATED o12-pandemic -->

### Lapse-delayed months

The table shows 5 of the 6 lapse-delayed months that the spec names. Stage 1 drops 2025-09 (`DROPPED_MONTHS`), so it has no revision row.

<!-- BEGIN GENERATED o12-lapse -->

| Reference month | Fiscal year | Release date | NSA F→S (%) | NSA F→T (%) | SA F→S (%) | SA F→T (%) |
|---|---|---|---:|---:|---:|---:|
| 1995-12 | 1996 | 1996-01-19 | 0.009 | 0.007 | 0.008 | 0.005 |
| 2013-09 | 2013 | 2013-10-22 | 0.010 | 0.001 | 0.011 | 0.020 |
| 2013-10 | 2014 | 2013-11-08 | 0.022 | 0.021 | 0.003 | 0.003 |
| 2025-11 | 2026 | 2025-12-16 | 0.001 | 0.016 | 0.005 | 0.015 |
| 2026-01 | 2026 | 2026-02-11 | 0.009 | 0.012 | 0.003 | 0.019 |

<!-- END GENERATED o12-lapse -->

## Limits

- The association is not causal. Over 46 years, funding and staffing moved with the 2003 sample redesign, the NAICS conversion, the birth–death model, falling collection rates and four recessions. The fits have no control for any of them, and the trend is only linear.
- Each covariate is constant within a fiscal year. So each fit has 46 clusters, not about 500 months. Forty-six clusters are more than Stage 4's 16, but CR1 can still understate the interval.
- The fits span 12 definition breaks, and no fit has a break term. They are:
  - FY1984: the trust-fund amount enters `budget_k`. It is absent from the general-fund series.
  - FY1987: `budget_k` takes actual trust-fund collections, not the enacted amount.
  - FY1989: `budget_k` is probably 556 thousand dollars high.
  - FY1993: OSHA activities and about 150 FTE move from reimbursable to direct. Direct and reimbursable FTE go from 2,336 and 216 in FY1992 to 2,550 and 89 in FY1993.
  - FY1994: OMB's actual general fund is 9,083 thousand dollars above the act, for an unknown cause.
  - FY1998: `budget_k` changes to the final appropriation.
  - FY2001: the trust-fund amount rises 11.6 million dollars with an ETA transfer.
  - FY2003–FY2004: OES financing moves to a fiscal-year basis.
  - FY2009: `budget_k` and FTE change to Stage 4's CBJ summary table.
  - FY2011: 10.8 million dollars moves from trust funds to the general fund.
  - FY2016: the general fund changes from OMB to Stage 4's CBJ summary table.
  - FY2019: FTE spans the Shared Services Realignment (Stage 4 Limits).
- Nonfarm business output per hour stands in for BLS's own productivity, which nobody measures.
- Actual FTE counts all of BLS. CES is a small part of it.
- FY1979 FTE is derived from workyears, not printed as FTE.
- The revision's denominator is today's level, from the `cesvinall:2026-01` vintage, not the level known at the time.
- `GDPDEF` measures general prices, not the cost of BLS's staff and contracts.
- March 2020 to December 2021 and the lapse-delayed months are out of the fits, in their own tables. FY2026 has 1 month and is outside the fits.
- Stage 4's limits carry over:
  - One-time money that a source folds into a standing line, with no label, stays in the fitted series.
  - Each fiscal year's value sits on the basis of its own source. Stage 4's FY2010 Total leaves out a \$2,700 thousand transfer to EBSA, and its FY2018 Total reflects a reprogramming.
  - Fiscal years follow the reference month, and September's collection runs into the next fiscal year.
  - Later prints from a lapse-delayed release stay in the sample, benchmark effects enter some months' F→T and F→S revisions, and BLS rounds to thousands.

## Measured cost

- **Report.** `/usr/bin/time -p uv run python scripts/funding_staffing_long.py report` gave 4.31 s of wall time on the Mac.
- **Network.** Each run was timed apart:
  - OMB fetch: about 0.3 s.
  - Statutes fetch: 42.3 s.
  - Early-Appendix fetch: stopped after 11.8 s at APP1982, then stopped after 10.6 s at APP1984. The ledger records the run that succeeded as "84 s after 2 reruns".
  - Later-Appendix fetch: 3.5 s.
  - CBJ fetch: about 3 s.
  - `OPHNFB` fetch: 0.5 s.
  - The recon and the one-time read of the two CBJ PDFs: not timed. Task 2 Step 2 required a recorded wall time, and the step was missed.
- **Keying.** 3 min 40 s to type the 149 rows. The time to read the sources before keying was not recorded.
- **Sessions.** One session, with at least one context compaction (the ledger records none beyond that).
