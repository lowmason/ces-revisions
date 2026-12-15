# Stage 4 findings: BLS funding and staffing and revision size, total nonfarm

Outcome O11 of the [ces-revision-drivers roadmap](../ces-revision-drivers-roadmap.md), Stage 4, implemented by [plan 17](../plans/completed/17-ces-revision-drivers-stage-4.md). `uv run python scripts/funding_staffing.py report` writes the six tables below from the built `data/panel/` and the committed O11 sources in `data/annual/raw/`. Do not edit them by hand.

## Question

Is the absolute revision of total nonfarm employment larger in fiscal years when BLS had less real budget authority or fewer actual FTE, FY2009–FY2025?

## Answer

No. Over FY2009–FY2025 the data show no association between revision size and either covariate. Every one of the 16 intervals contains zero. The data rule out only large associations, and much larger ones for budget than for staff.

A contrast is the change in the mean absolute revision, in thousands of jobs, for a leaner year. For budget it is 10% less real budget authority. For staffing it is 100 fewer actual FTE. A positive value means that leaner years had larger revisions. Each row gives the 95% interval without and with a linear trend in the fiscal year, then the span of the two together, which is the range that the data do not rule out (spec § Fit).

| Series | 10% less real budget: no trend | trend | span | 100 fewer FTE: no trend | trend | span |
|---|---:|---:|---:|---:|---:|---:|
| NSA F→S | −5.7 to 8.1 | −40.9 to 40.2 | −40.9 to 40.2 | −3.9 to 2.6 | −8.5 to 1.9 | −8.5 to 2.6 |
| NSA F→T | −4.4 to 11.5 | −31.8 to 38.5 | −31.8 to 38.5 | −2.8 to 4.5 | −5.9 to 3.2 | −5.9 to 4.5 |
| SA F→S | −8.6 to 6.7 | −32.9 to 15.6 | −32.9 to 15.6 | −3.7 to 1.3 | −7.7 to 1.0 | −7.7 to 1.3 |
| SA F→T | −17.0 to 12.2 | −21.3 to 29.7 | −21.3 to 29.7 | −6.1 to 2.1 | −12.2 to 6.6 | −12.2 to 6.6 |

- **Staffing.** The data rule out that 100 fewer actual FTE went with a mean absolute revision more than 2.6 thousand larger for NSA F→S, 4.5 for NSA F→T, 1.3 for SA F→S and 6.6 for SA F→T. Those bounds are small beside the yearly means of 14.5 to 74.8 thousand in the by-year table. Seven of the eight point estimates are negative: years with fewer staff had, if anything, slightly smaller revisions.
- **Budget.** Without a trend, 10% less real budget authority went with at most 6.7 (SA F→S) to 12.2 (SA F→T) thousand larger revisions. With a trend the intervals are about two to six times as wide, because real budget authority fell in 11 of the 16 years from FY2009 to FY2025 and the trend takes most of its variation. So the span rules out little: up to 40.2 thousand for NSA F→S, and 15.6 to 38.5 thousand for the other series.
- **Fragility.** The leave-one-year-out table shows that the budget fits with a trend depend on one year. Without FY2013, the sequestration year, the NSA F→S contrast moves from −0.4 to −22.2 and the SA F→S contrast from −8.6 to −20.6. The staffing fits move less: every refit of a staffing fit stays between −7.1 and 2.0. This table measures how fragile the result is. It does not bound the statement above.

The association is not causal. Funding and staffing moved together with other things over these years, among them the fall in the first-closing collection rate and the recession at the start of the span (Limits).

The 2025 cuts are not settled (D1). FY2026 has the lowest real budget authority (684,997 thousand FY2025 dollars) and the lowest FTE (1,773) of the table, and its mean absolute revisions (34.0 to 55.8 thousand) are among the larger ones. But FY2026 is outside the fits, its FTE is a plan, it holds only 7 F→S and 6 F→T months, two of its months are lapse-delayed, and its later prints are not all published yet. FY2025's revisions are also large, but FY2025's FTE (2,019) is inside the range of the earlier years (1,910 to 2,341). One or two years cannot separate the cuts from the other events of 2025.

## Data and sources

- **Revisions.** Stage 1's `absolute_revisions`: total nonfarm, NSA and SA, F→S and F→T, in thousands of jobs, from the built `data/panel/`.
- **Fiscal year.** A reference month from October on belongs to the next fiscal year (spec § Fiscal year of a month). The mapping uses the reference month, not the release date. So the collection for September's first print runs into October, the next fiscal year.
- **Main sample.** Reference months 2008-10 to 2025-09 in Stage 1's period `main`, less the lapse-delayed months 2013-09 and 2013-10 (D2): 179 months for each series, in 16 fiscal years. FY2021 has no months, because March 2020 to December 2021 is reported apart. The FY2026 months (2025-12 and 2026-02 to 2026-07) are in the tables only.
- **Budget authority.** The Total, General Funds, Unemployment Trust Funds and one-time lines of the table "Summary Budget Authority and FTE by Activity", first column, from the Congressional Budget Justification (CBJ) of BLS two budget years later. FY2026 comes from the FY2027 CBJ's FY2026 Enacted column. The 17 CBJ volumes keyed are `data/annual/raw/dol/cbj-<YYYY>-v3-01.pdf` for YYYY 2011–2027, with their text files.
- **One-time money.** The one-time lines are FY2020 (27,000), FY2021 (13,000) and FY2022 (28,470), in thousands of dollars. The fitted series subtracts them from the Total. This is a deviation from the review, whose budget authority is the Total row (spec § Real budget authority). Both values are in the by-year table.
- **Actual FTE.** The Total FTE of the same first column, FY2009–FY2025. FY2026 is the FY2027 CBJ's enacted plan, 1,773, marked "(plan)". The BLS transition brief, `data/annual/raw/dol/bls-transition-brief.pdf`, gives actual FTE for FY2009–FY2016. The keyed table holds those values as `brief_fte_actual`, and a test checks each year's `fte_actual` against them.
- **Deflator.** `GDPDEF`, the GDP implicit price deflator, from the ALFRED vintage of 2026-11-25 (`data/annual/raw/alfred/gdpdef-2026-11-25.csv`, from the FRED API). It runs through Q3 2026, so every fiscal year, FY2026 too, has its four quarters. Real budget authority is (Total − one-time) × `d_2025` / `d_f`, in FY2025 thousands of dollars, where `d_f` is the mean of Q4 of `f − 1` and Q1–Q3 of `f`.
- **OPM headcount.** Left out. One request to OPM's API page (data.opm.gov, read 2026-12-13) showed that the API serves only whole monthly employment files of 26 to 75 MiB, with no agency filter and no count endpoint. So no response gives BLS's on-board count without the full file, and the OPM rule of the spec fails. The OPM column of the by-year table is empty.
- **Keyed table.** `data/annual/raw/manual/bls-funding-staffing.csv`, 98 rows. Its tests check every CBJ value against the summary table of that CBJ's text, the funds against the Total, the actual-FTE concept, and the brief's values against the brief's text. Keying read the summary tables and their footnotes only. It did not search the narrative for one-time money inside a standing line.
- **Owner rulings (2026-12-13).**
  - FY2010 Total: the CBJ notes that FY2010 does not reflect a transfer of \$2,700 thousand from BLS to EBSA. Kept as published, with no add-back.
  - FY2018 Total: the CBJ notes a reprogramming in the Department's budget operating plan. Kept as published.
  - FY2016 FTE: the CBJ gives 2,147 and the transition brief 2,141. The CBJ's 2,147 is kept as actual FTE.
  - FY2019 FTE: the CBJ notes that FTE for all years reflects the reduction from the Shared Services Realignment. Kept as published, and flagged in Limits.

## Results

### By fiscal year

<!-- BEGIN GENERATED o11-by-year -->

| Fiscal year | n F→S | n F→T | NSA F→S | NSA F→T | SA F→S | SA F→T | Budget authority (\$000) | One-time (\$000) | Real budget authority (FY2025 \$000) | Actual FTE | OPM headcount |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2009 | 12 | 12 | 47.7 | 51.3 | 37.2 | 74.8 | 597,182 | 0 | 863,128 | 2,210 | – |
| 2010 | 12 | 12 | 49.0 | 42.6 | 40.6 | 48.3 | 611,447 | 0 | 876,374 | 2,341 | – |
| 2011 | 12 | 12 | 54.2 | 60.0 | 26.5 | 42.5 | 610,224 | 0 | 857,424 | 2,313 | – |
| 2012 | 12 | 12 | 39.1 | 40.0 | 24.6 | 34.2 | 609,071 | 0 | 840,475 | 2,304 | – |
| 2013 | 11 | 11 | 54.2 | 56.0 | 30.4 | 50.7 | 577,213 | 0 | 782,391 | 2,254 | – |
| 2014 | 11 | 11 | 20.9 | 29.1 | 14.5 | 30.6 | 592,212 | 0 | 788,637 | 2,165 | – |
| 2015 | 12 | 12 | 46.0 | 42.9 | 28.0 | 35.6 | 592,212 | 0 | 780,053 | 2,166 | – |
| 2016 | 12 | 12 | 29.8 | 31.3 | 22.4 | 25.6 | 609,000 | 0 | 795,720 | 2,147 | – |
| 2017 | 12 | 12 | 33.2 | 44.3 | 19.7 | 26.7 | 609,000 | 0 | 782,843 | 2,153 | – |
| 2018 | 12 | 12 | 38.3 | 43.9 | 24.4 | 28.8 | 612,000 | 0 | 769,644 | 1,988 | – |
| 2019 | 12 | 12 | 45.2 | 47.4 | 25.9 | 40.9 | 615,000 | 0 | 759,436 | 1,910 | – |
| 2020 | 5 | 5 | 23.8 | 36.4 | 18.0 | 20.2 | 655,000 | 27,000 | 765,636 | 1,910 | – |
| 2021 | 0 | 0 | – | – | – | – | 655,000 | 13,000 | 757,105 | 1,945 | – |
| 2022 | 9 | 9 | 55.7 | 66.7 | 20.3 | 31.9 | 687,952 | 28,470 | 726,258 | 1,951 | – |
| 2023 | 12 | 12 | 47.8 | 45.8 | 31.1 | 42.9 | 697,952 | 0 | 734,289 | 2,036 | – |
| 2024 | 12 | 12 | 47.2 | 49.7 | 37.3 | 48.8 | 697,952 | 0 | 715,310 | 2,062 | – |
| 2025 | 11 | 11 | 52.8 | 59.0 | 35.0 | 60.8 | 703,952 | 0 | 703,952 | 2,019 | – |
| 2026 | 7 | 6 | 55.0 | 53.3 | 34.0 | 55.8 | 708,500 | 0 | 684,997 | 1,773 (plan) | – |

<!-- END GENERATED o11-by-year -->

### Sources

<!-- BEGIN GENERATED o11-sources -->

| Fiscal year | Series | Value | Unit | Source | Locator |
|---|---|---:|---|---|---|
| 2009 | `brief_fte_actual` | 2,210 | FTE | `dol/bls-transition-brief.pdf` | Authorized FTE vs. Actuals, FY 2009-2017, FY 2009, Actuals |
| 2009 | `budget_authority_general_funds` | 518,918 | thousands of dollars | `dol/cbj-2011-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2009 Enacted, Total, General Funds, Amount |
| 2009 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2011-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2009 Enacted, no one-time activity line |
| 2009 | `budget_authority_total` | 597,182 | thousands of dollars | `dol/cbj-2011-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2009 Enacted, Total, Amount |
| 2009 | `budget_authority_trust_funds` | 78,264 | thousands of dollars | `dol/cbj-2011-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2009 Enacted, Total, Unemployment Trust Funds, Amount |
| 2009 | `fte_actual` | 2,210 | FTE | `dol/cbj-2011-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2009 Enacted, Total, FTE |
| 2010 | `brief_fte_actual` | 2,341 | FTE | `dol/bls-transition-brief.pdf` | Authorized FTE vs. Actuals, FY 2009-2017, FY 2010, Actuals |
| 2010 | `budget_authority_general_funds` | 533,183 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2010 Enacted, Total, General Funds, Amount |
| 2010 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2010 Enacted, no one-time activity line |
| 2010 | `budget_authority_total` | 611,447 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2010 Enacted, Total, Amount |
| 2010 | `budget_authority_trust_funds` | 78,264 | thousands of dollars | `dol/cbj-2012-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2010 Enacted, Total, Unemployment Trust Funds, Amount |
| 2010 | `fte_actual` | 2,341 | FTE | `dol/cbj-2012-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2010 Enacted, Total, FTE |
| 2011 | `brief_fte_actual` | 2,313 | FTE | `dol/bls-transition-brief.pdf` | Authorized FTE vs. Actuals, FY 2009-2017, FY 2011, Actuals |
| 2011 | `budget_authority_general_funds` | 542,921 | thousands of dollars | `dol/cbj-2013-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2011 Enacted, Total, General Funds, Amount |
| 2011 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2013-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2011 Enacted, no one-time activity line |
| 2011 | `budget_authority_total` | 610,224 | thousands of dollars | `dol/cbj-2013-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2011 Enacted, Total, Amount |
| 2011 | `budget_authority_trust_funds` | 67,303 | thousands of dollars | `dol/cbj-2013-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2011 Enacted, Total, Unemployment Trust Funds, Amount |
| 2011 | `fte_actual` | 2,313 | FTE | `dol/cbj-2013-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2011 Enacted, Total, FTE |
| 2012 | `brief_fte_actual` | 2,304 | FTE | `dol/bls-transition-brief.pdf` | Authorized FTE vs. Actuals, FY 2009-2017, FY 2012, Actuals |
| 2012 | `budget_authority_general_funds` | 541,895 | thousands of dollars | `dol/cbj-2014-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2012 Revised Enacted, Total, General Funds, Amount |
| 2012 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2014-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2012 Revised Enacted, no one-time activity line |
| 2012 | `budget_authority_total` | 609,071 | thousands of dollars | `dol/cbj-2014-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2012 Revised Enacted, Total, Amount |
| 2012 | `budget_authority_trust_funds` | 67,176 | thousands of dollars | `dol/cbj-2014-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2012 Revised Enacted, Total, Unemployment Trust Funds, Amount |
| 2012 | `fte_actual` | 2,304 | FTE | `dol/cbj-2014-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2012 Revised Enacted, Total, FTE |
| 2013 | `brief_fte_actual` | 2,254 | FTE | `dol/bls-transition-brief.pdf` | Authorized FTE vs. Actuals, FY 2009-2017, FY 2013, Actuals |
| 2013 | `budget_authority_general_funds` | 513,551 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2013 Enacted, Total, General Funds, Amount |
| 2013 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2013 Enacted, no one-time activity line |
| 2013 | `budget_authority_total` | 577,213 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2013 Enacted, Total, Amount |
| 2013 | `budget_authority_trust_funds` | 63,662 | thousands of dollars | `dol/cbj-2015-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2013 Enacted, Total, Unemployment Trust Funds, Amount |
| 2013 | `fte_actual` | 2,254 | FTE | `dol/cbj-2015-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2013 Enacted, Total, FTE |
| 2014 | `brief_fte_actual` | 2,165 | FTE | `dol/bls-transition-brief.pdf` | Authorized FTE vs. Actuals, FY 2009-2017, FY 2014, Actuals |
| 2014 | `budget_authority_general_funds` | 527,212 | thousands of dollars | `dol/cbj-2016-v3-01.pdf` | Summary Budget Authority and FTE by Activity, 2014, Total, General Funds, Amount |
| 2014 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2016-v3-01.pdf` | Summary Budget Authority and FTE by Activity, 2014, no one-time activity line |
| 2014 | `budget_authority_total` | 592,212 | thousands of dollars | `dol/cbj-2016-v3-01.pdf` | Summary Budget Authority and FTE by Activity, 2014, Total, Amount |
| 2014 | `budget_authority_trust_funds` | 65,000 | thousands of dollars | `dol/cbj-2016-v3-01.pdf` | Summary Budget Authority and FTE by Activity, 2014, Total, Unemployment Trust Funds, Amount |
| 2014 | `fte_actual` | 2,165 | FTE | `dol/cbj-2016-v3-01.pdf` | Summary Budget Authority and FTE by Activity, 2014, Total, FTE |
| 2015 | `brief_fte_actual` | 2,166 | FTE | `dol/bls-transition-brief.pdf` | Authorized FTE vs. Actuals, FY 2009-2017, FY 2015, Actuals |
| 2015 | `budget_authority_general_funds` | 527,212 | thousands of dollars | `dol/cbj-2017-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2015 Enacted, Total, General Funds, Amount |
| 2015 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2017-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2015 Enacted, no one-time activity line |
| 2015 | `budget_authority_total` | 592,212 | thousands of dollars | `dol/cbj-2017-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2015 Enacted, Total, Amount |
| 2015 | `budget_authority_trust_funds` | 65,000 | thousands of dollars | `dol/cbj-2017-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2015 Enacted, Total, Unemployment Trust Funds, Amount |
| 2015 | `fte_actual` | 2,166 | FTE | `dol/cbj-2017-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2015 Enacted, Total, FTE |
| 2016 | `brief_fte_actual` | 2,141 | FTE | `dol/bls-transition-brief.pdf` | Authorized FTE vs. Actuals, FY 2009-2017, FY 2016, Actuals |
| 2016 | `budget_authority_general_funds` | 544,000 | thousands of dollars | `dol/cbj-2018-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2016 Enacted, Total, General Funds, Amount |
| 2016 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2018-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2016 Enacted, no one-time activity line |
| 2016 | `budget_authority_total` | 609,000 | thousands of dollars | `dol/cbj-2018-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2016 Enacted, Total, Amount |
| 2016 | `budget_authority_trust_funds` | 65,000 | thousands of dollars | `dol/cbj-2018-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2016 Enacted, Total, Unemployment Trust Funds, Amount |
| 2016 | `fte_actual` | 2,147 | FTE | `dol/cbj-2018-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2016 Enacted, Total, FTE |
| 2017 | `budget_authority_general_funds` | 544,000 | thousands of dollars | `dol/cbj-2019-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2017 Enacted, Total, General Funds, Amount |
| 2017 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2019-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2017 Enacted, no one-time activity line |
| 2017 | `budget_authority_total` | 609,000 | thousands of dollars | `dol/cbj-2019-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2017 Enacted, Total, Amount |
| 2017 | `budget_authority_trust_funds` | 65,000 | thousands of dollars | `dol/cbj-2019-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2017 Enacted, Total, Unemployment Trust Funds, Amount |
| 2017 | `fte_actual` | 2,153 | FTE | `dol/cbj-2019-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2017 Enacted, Total, FTE |
| 2018 | `budget_authority_general_funds` | 547,000 | thousands of dollars | `dol/cbj-2020-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2018 Enacted, Total, General Funds, Amount |
| 2018 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2020-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2018 Enacted, no one-time activity line |
| 2018 | `budget_authority_total` | 612,000 | thousands of dollars | `dol/cbj-2020-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2018 Enacted, Total, Amount |
| 2018 | `budget_authority_trust_funds` | 65,000 | thousands of dollars | `dol/cbj-2020-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2018 Enacted, Total, Unemployment Trust Funds, Amount |
| 2018 | `fte_actual` | 1,988 | FTE | `dol/cbj-2020-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2018 Enacted, Total, FTE |
| 2019 | `budget_authority_general_funds` | 550,000 | thousands of dollars | `dol/cbj-2021-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2019 Enacted, Total, General Funds, Amount |
| 2019 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2021-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2019 Enacted, Headquarters Relocation, Amount |
| 2019 | `budget_authority_total` | 615,000 | thousands of dollars | `dol/cbj-2021-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2019 Enacted, Total, Amount |
| 2019 | `budget_authority_trust_funds` | 65,000 | thousands of dollars | `dol/cbj-2021-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2019 Enacted, Total, Unemployment Trust Funds, Amount |
| 2019 | `fte_actual` | 1,910 | FTE | `dol/cbj-2021-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2019 Enacted, Total, FTE |
| 2020 | `budget_authority_general_funds` | 587,000 | thousands of dollars | `dol/cbj-2022-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2020 Revised Enacted, Total, General Funds, Amount |
| 2020 | `budget_authority_one_time` | 27,000 | thousands of dollars | `dol/cbj-2022-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2020 Revised Enacted, Headquarters Relocation, Amount |
| 2020 | `budget_authority_total` | 655,000 | thousands of dollars | `dol/cbj-2022-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2020 Revised Enacted, Total, Amount |
| 2020 | `budget_authority_trust_funds` | 68,000 | thousands of dollars | `dol/cbj-2022-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2020 Revised Enacted, Total, Unemployment Trust Funds, Amount |
| 2020 | `fte_actual` | 1,910 | FTE | `dol/cbj-2022-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2020 Revised Enacted, Total, FTE |
| 2021 | `budget_authority_general_funds` | 587,000 | thousands of dollars | `dol/cbj-2023-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2021 Revised Enacted, Total, General Funds, Amount |
| 2021 | `budget_authority_one_time` | 13,000 | thousands of dollars | `dol/cbj-2023-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2021 Revised Enacted, Headquarters Relocation, Amount |
| 2021 | `budget_authority_total` | 655,000 | thousands of dollars | `dol/cbj-2023-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2021 Revised Enacted, Total, Amount |
| 2021 | `budget_authority_trust_funds` | 68,000 | thousands of dollars | `dol/cbj-2023-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2021 Revised Enacted, Total, Unemployment Trust Funds, Amount |
| 2021 | `fte_actual` | 1,945 | FTE | `dol/cbj-2023-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2021 Revised Enacted, Total, FTE |
| 2022 | `budget_authority_general_funds` | 619,952 | thousands of dollars | `dol/cbj-2024-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2022 Revised Enacted, Total, General Funds, Amount |
| 2022 | `budget_authority_one_time` | 28,470 | thousands of dollars | `dol/cbj-2024-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2022 Revised Enacted, Headquarters Relocation, Amount |
| 2022 | `budget_authority_total` | 687,952 | thousands of dollars | `dol/cbj-2024-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2022 Revised Enacted, Total, Amount |
| 2022 | `budget_authority_trust_funds` | 68,000 | thousands of dollars | `dol/cbj-2024-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2022 Revised Enacted, Total, Unemployment Trust Funds, Amount |
| 2022 | `fte_actual` | 1,951 | FTE | `dol/cbj-2024-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2022 Revised Enacted, Total, FTE |
| 2023 | `budget_authority_general_funds` | 629,952 | thousands of dollars | `dol/cbj-2025-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2023 Enacted, Total, General Funds, Amount |
| 2023 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2025-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2023 Enacted, Headquarters Relocation, Amount |
| 2023 | `budget_authority_total` | 697,952 | thousands of dollars | `dol/cbj-2025-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2023 Enacted, Total, Amount |
| 2023 | `budget_authority_trust_funds` | 68,000 | thousands of dollars | `dol/cbj-2025-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2023 Enacted, Total, Unemployment Trust Funds, Amount |
| 2023 | `fte_actual` | 2,036 | FTE | `dol/cbj-2025-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2023 Enacted, Total, FTE |
| 2024 | `budget_authority_general_funds` | 629,952 | thousands of dollars | `dol/cbj-2026-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2024 Revised Enacted, Total, General Funds, Amount |
| 2024 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2026-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2024 Revised Enacted, no one-time activity line |
| 2024 | `budget_authority_total` | 697,952 | thousands of dollars | `dol/cbj-2026-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2024 Revised Enacted, Total, Amount |
| 2024 | `budget_authority_trust_funds` | 68,000 | thousands of dollars | `dol/cbj-2026-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2024 Revised Enacted, Total, Unemployment Trust Funds, Amount |
| 2024 | `fte_actual` | 2,062 | FTE | `dol/cbj-2026-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2024 Revised Enacted, Total, FTE |
| 2025 | `budget_authority_general_funds` | 635,952 | thousands of dollars | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2025 Enacted, Total, General Funds, Amount |
| 2025 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2025 Enacted, no one-time activity line |
| 2025 | `budget_authority_total` | 703,952 | thousands of dollars | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2025 Enacted, Total, Amount |
| 2025 | `budget_authority_trust_funds` | 68,000 | thousands of dollars | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2025 Enacted, Total, Unemployment Trust Funds, Amount |
| 2025 | `fte_actual` | 2,019 | FTE | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2025 Enacted, Total, FTE |
| 2026 | `budget_authority_general_funds` | 640,500 | thousands of dollars | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2026 Enacted, Total, General Funds, Amount |
| 2026 | `budget_authority_one_time` | 0 | thousands of dollars | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2026 Enacted, no one-time activity line |
| 2026 | `budget_authority_total` | 708,500 | thousands of dollars | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2026 Enacted, Total, Amount |
| 2026 | `budget_authority_trust_funds` | 68,000 | thousands of dollars | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2026 Enacted, Total, Unemployment Trust Funds, Amount |
| 2026 | `fte_plan` | 1,773 | FTE | `dol/cbj-2027-v3-01.pdf` | Summary Budget Authority and FTE by Activity, FY 2026 Enacted, Total, FTE |

<!-- END GENERATED o11-sources -->

### Fits

```math
|r_t| = \alpha + \theta\, x_{f(t)} + \delta F_t + \nu_{m(t)} + \varepsilon_t
```

`x` is the natural log of real budget authority or actual FTE divided by 100, one per fit. `F_t` is the 5-week dummy, and `ν` is a calendar-month effect. The trend form adds a linear term in the fiscal year. Standard errors cluster by fiscal year with the CR1 factor, and the 95% intervals use a t quantile on G − 1 = 15 degrees of freedom. The contrasts are $`\theta \ln 0.9`$ for 10% less real budget authority and $`-\theta`$ for 100 fewer FTE, in thousands of jobs. An independent refit with statsmodels' clustered OLS gave the same coefficients and standard errors to within 1e-6 (`test_fits_match_an_independent_statsmodels_fit`).

<!-- BEGIN GENERATED o11-fits -->

| Status | Transition | Contrast | n | G | No trend | SE | 95% CI | Trend | SE | 95% CI | Span of the two intervals |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NSA | F→S | Real budget −10% | 179 | 16 | 1.2 | 3.2 | -5.7 to 8.1 | -0.4 | 19.0 | -40.9 to 40.2 | -40.9 to 40.2 |
| NSA | F→S | 100 fewer FTE | 179 | 16 | -0.7 | 1.5 | -3.9 to 2.6 | -3.3 | 2.4 | -8.5 to 1.9 | -8.5 to 2.6 |
| NSA | F→T | Real budget −10% | 179 | 16 | 3.6 | 3.7 | -4.4 to 11.5 | 3.3 | 16.5 | -31.8 to 38.5 | -31.8 to 38.5 |
| NSA | F→T | 100 fewer FTE | 179 | 16 | 0.8 | 1.7 | -2.8 to 4.5 | -1.3 | 2.1 | -5.9 to 3.2 | -5.9 to 4.5 |
| SA | F→S | Real budget −10% | 179 | 16 | -0.9 | 3.6 | -8.6 to 6.7 | -8.6 | 11.4 | -32.9 to 15.6 | -32.9 to 15.6 |
| SA | F→S | 100 fewer FTE | 179 | 16 | -1.2 | 1.2 | -3.7 to 1.3 | -3.3 | 2.0 | -7.7 to 1.0 | -7.7 to 1.3 |
| SA | F→T | Real budget −10% | 179 | 16 | -2.4 | 6.8 | -17.0 to 12.2 | 4.2 | 12.0 | -21.3 to 29.7 | -21.3 to 29.7 |
| SA | F→T | 100 fewer FTE | 179 | 16 | -2.0 | 1.9 | -6.1 to 2.1 | -2.8 | 4.4 | -12.2 to 6.6 | -12.2 to 6.6 |

<!-- END GENERATED o11-fits -->

### Leave one fiscal year out

<!-- BEGIN GENERATED o11-leave-one-out -->

| Status | Transition | Contrast | Form | Full fit | Smallest | Largest | Year that moves it most | Contrast without it |
|---|---|---|---|---:|---:|---:|---:|---:|
| NSA | F→S | Real budget −10% | No trend | 1.2 | -0.7 | 3.3 | FY2011 | 3.3 |
| NSA | F→S | Real budget −10% | Trend | -0.4 | -22.2 | 13.7 | FY2013 | -22.2 |
| NSA | F→S | 100 fewer FTE | No trend | -0.7 | -1.4 | 0.1 | FY2011 | 0.1 |
| NSA | F→S | 100 fewer FTE | Trend | -3.3 | -5.4 | -2.2 | FY2019 | -5.4 |
| NSA | F→T | Real budget −10% | No trend | 3.6 | 1.6 | 6.4 | FY2011 | 6.4 |
| NSA | F→T | Real budget −10% | Trend | 3.3 | -15.3 | 14.9 | FY2013 | -15.3 |
| NSA | F→T | 100 fewer FTE | No trend | 0.8 | -0.2 | 2.0 | FY2011 | 2.0 |
| NSA | F→T | 100 fewer FTE | Trend | -1.3 | -2.6 | -0.1 | FY2009 | -2.6 |
| SA | F→S | Real budget −10% | No trend | -0.9 | -2.8 | 1.9 | FY2010 | 1.9 |
| SA | F→S | Real budget −10% | Trend | -8.6 | -20.6 | 0.3 | FY2013 | -20.6 |
| SA | F→S | 100 fewer FTE | No trend | -1.2 | -1.6 | -0.2 | FY2010 | -0.2 |
| SA | F→S | 100 fewer FTE | Trend | -3.3 | -4.9 | -2.3 | FY2009 | -4.9 |
| SA | F→T | Real budget −10% | No trend | -2.4 | -7.1 | 3.8 | FY2009 | 3.8 |
| SA | F→T | Real budget −10% | Trend | 4.2 | -7.8 | 11.6 | FY2013 | -7.8 |
| SA | F→T | 100 fewer FTE | No trend | -2.0 | -3.0 | -0.9 | FY2009 | -0.9 |
| SA | F→T | 100 fewer FTE | Trend | -2.8 | -7.1 | -0.7 | FY2009 | -7.1 |

<!-- END GENERATED o11-leave-one-out -->

### March 2020 to December 2021

<!-- BEGIN GENERATED o11-pandemic -->

| Fiscal year | Months | NSA F→S | NSA F→T | SA F→S | SA F→T |
|---|---:|---:|---:|---:|---:|
| 2020 | 7 | 104.9 | 197.6 | 98.1 | 190.1 |
| 2021 | 12 | 81.4 | 88.8 | 86.8 | 118.7 |
| 2022 | 3 | 53.3 | 76.3 | 121.7 | 314.3 |

<!-- END GENERATED o11-pandemic -->

### Lapse-delayed months

<!-- BEGIN GENERATED o11-lapse -->

| Reference month | Fiscal year | Release date | NSA F→S | NSA F→T | SA F→S | SA F→T |
|---|---|---|---:|---:|---:|---:|
| 2013-09 | 2013 | 2013-10-22 | 14.0 | 2.0 | 15.0 | 27.0 |
| 2013-10 | 2014 | 2013-11-08 | 31.0 | 29.0 | 4.0 | 4.0 |
| 2025-11 | 2026 | 2025-12-16 | 2.0 | 25.0 | 8.0 | 23.0 |
| 2026-01 | 2026 | 2026-02-11 | 14.0 | 19.0 | 4.0 | 30.0 |

<!-- END GENERATED o11-lapse -->

## Limits

- The association is not causal. Funding and staffing trend together with other things. The yearly mean first-closing collection rate fell from 77.3 percent in 2013 to 60.4 in 2024 (Stage 9 spec). FY2009 falls in the 2007–2009 recession, when revisions run large.
- Each covariate is constant within each of 16 clusters. With so few clusters, CR1 can understate the interval.
- Actual FTE counts all of BLS. CES is a small part of it: about 595 FTE in FY2015, federal, state and contract together (Robertson 2016, the review's `ces_workyears` row).
- FY2026 is a partial year, and its FTE is a plan. The 2025 cuts are not settled (D1).
- The fit subtracts the one-time lines, which the review's Total includes. One-time money that a CBJ folds into a standing line, with no footnote, stays in the fitted series.
- Each fiscal year's value sits on the basis of the CBJ it comes from, not on one common basis. The FY2010 Total leaves out a \$2,700 thousand transfer to EBSA, and the FY2018 Total reflects a reprogramming. Both are kept as published.
- The FTE series spans the Shared Services Realignment. The FY2019 value comes from a CBJ whose note says that its FTE reflect the reduction from that realignment. The values from earlier CBJs may not. The fits have no break term (owner's ruling, 2026-12-13).
- `GDPDEF` measures general prices, not the cost of BLS's staff and contracts.
- Fiscal years follow the reference month, and September's collection runs into the next fiscal year.
- OPM headcount is not in the tables, so the CBJ's actual FTE has no outside cross-check after FY2016, the last year of the transition brief.
- The lapse-delayed months are out of the fits (D2). The shutdown and continuing-resolution rows are with O7 (D2, D3).
- Stage 1's limits carry over: later prints that come from a lapse-delayed release stay in the sample, benchmark effects enter some months' F→T and F→S revisions, and BLS rounds to thousands.

## Measured cost

- **Report.** On the Mac, after `uv sync` and `rm -rf data/panel`, `/usr/bin/time -p` gave 7.14 s of wall time for `uv run python scripts/vintage_sources.py build` and 1.44 s for `uv run python scripts/funding_staffing.py report`.
- **Network.** `funding_sources.py fetch-dol` took 19.40 s for the 15 CBJs and the transition brief. Its first run stopped after 31.51 s on dol.gov's HTTP 403 to a User-Agent without a contact address. Two diagnostic GETs of one CBJ followed: HTTP 403 with the bare User-Agent, then 200 with the address in it. Two reads of the ALFRED download form timed out, after 60 s and after 120 s. One GET of FRED's vintage dates for `GDPDEF` found the 2026-11-25 vintage, and `funding_sources.py fetch-alfred` took 0.60 s. The OPM recon was one request to the API page. The wall times of the two diagnostic GETs, the vintage-dates GET and the OPM request were not measured.
- **Keying.** About 15 minutes to read and type the 98 values from the CBJ and brief text files.
- **Sessions.** One session, with one context compaction.
