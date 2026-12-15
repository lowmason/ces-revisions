# Exploratory interactions between revision drivers that BLS does not control

Written 2026-12-15 at `e4d4cd9`. This note is exploratory. It is not a roadmap stage, no fit in it was pre-registered, and no test guards its figures. It records the results so that no one runs these fits again without a new reason.

## Question

The owner asked whether drivers that the stages tested one at a time interact. The rule for a candidate term was that BLS has no control over it. A term that BLS controls can respond to past revisions, and that reverse path would contaminate an interaction.

| Driver | Who sets it | Passes the rule? |
|---|---|---|
| 5-week survey interval, holidays, where the 12th falls | The calendar | Yes, and it varies by month |
| Window length `D_t`, `W_t` | Mostly the calendar. BLS sets the release rule. | Yes for the calendar part |
| Real budget authority | Congress | Yes, but it varies only by year |
| Lapses in appropriations | Congress | Yes, but there are only 5 lapse-delayed releases |
| NBER recession months | The economy | Yes |
| Actual FTE | BLS hires within its budget | Partly |
| Birth–death forecast error | BLS's model and the economy | Partly |
| C1 (first-closing collection rate) | Respondents and BLS follow-up | Partly. It is also a result of the window (O3). |
| Sample coverage, RSE | BLS sample design | Mostly no |
| Seasonal adjustment | BLS method | No |

So the funding × coverage or funding × RSE interaction fails the rule. Coverage and RSE are candidate mediators between funding and revisions, not moderators.

## Answer

No interaction whose terms both pass the rule shows a robust effect over FY1979–FY2025. The fits with fiscal-year fixed effects find nothing. The one apparent signal, recession × lean budget, comes from the early-1980s recessions and goes away without them. That era also precedes the CES probability sample (phased in from 2000 to 2003), a change that BLS controlled. This is association in OLS fits, not a causal result.

## Data and fits

- **Outcome.** The absolute total-nonfarm revision in percent of the month's level, F→S and F→T, NSA and SA, from O12's revision sample (`revision_sample` in `ces_revisions.funding_staffing_long`). Only main months enter: the pandemic months, the lapse-delayed months and FY2026 are excluded. FY1979–FY2025 has 533 or 534 months for each series, in 46 fiscal years. FY2021 lies wholly in the pandemic months.
- **Budget.** O12's log real budget authority (`covariates` in the same module). A contrast is for 10% less budget. With fiscal-year fixed effects the budget main effect is absorbed. With a trend term, the budget enters as its deviation from a linear fiscal-year trend.
- **Recessions.** NBER's months after each peak through the trough: 1980-01 to 1980-07, 1981-07 to 1982-11, 1990-07 to 1991-03, 2001-03 to 2001-11, 2007-12 to 2009-06, and 2020-02 to 2020-04. The dates come from [Wikipedia's list](https://en.wikipedia.org/wiki/List_of_recessions_in_the_United_States), which cites NBER's chronology. nber.org refused the automated fetch. The 2020 months are pandemic months, so 56 recession months enter.
- **Holiday in the final week.** A release whose `D_t` is 3 business days longer than its `W_t`, not 4 (`data/panel/collection_days.parquet`). 90 main-month releases qualify.
- **Errors.** Clustered by fiscal year with `ols_clustered` (CR1), with t on G − 1 degrees of freedom. Every fit has calendar-month fixed effects.

The scripts are `scripts/exploratory_budget_window.py`, `scripts/exploratory_other_interactions.py` and `scripts/exploratory_recession_budget_fragility.py`. They read the built `data/panel/` and the committed sources in `data/annual/raw/`, so run `uv run python scripts/vintage_sources.py build` first. They have no tests.

## Results

Values are in percentage points of the level. Each cell gives the point contrast and its 95% interval. The mean revisions over FY1979–FY2025 are 0.038 (NSA F→S), 0.058 (NSA F→T), 0.034 (SA F→S) and 0.046 (SA F→T).

### Budget × 5-week interval, with fiscal-year fixed effects

The contrast is the change in the 5-week effect in a year with 10% less budget. Controls: the 5-week indicator and 5-week × trend.

| Series | FY1979–FY2025 (46 years) | FY2009–FY2025 (16 years) |
|---|---:|---:|
| NSA F→S | −0.003 (−0.009 to 0.003) | −0.013 (−0.078 to 0.052) |
| NSA F→T | 0.003 (−0.005 to 0.010) | −0.006 (−0.069 to 0.058) |
| SA F→S | −0.002 (−0.006 to 0.003) | −0.000 (−0.030 to 0.029) |
| SA F→T | 0.003 (−0.002 to 0.007) | 0.016 (−0.004 to 0.035) |

- **FY1979–FY2025.** Every interval contains zero, and the signs are mixed. The data rule out an interaction larger than about 15–20% of the mean revision.
- **FY2009–FY2025.** The intervals are wider than the mean revisions. Over this span, log real budget has a residual standard deviation of 0.020 about its linear trend, and its largest deviation is 0.047. No year is 10% below trend, so the contrast is an extrapolation. Over FY1979–FY2025 the residual standard deviation is 0.178.
- **`D_t` in place of the 5-week indicator.** A second fit added `D_t` × budget beside the 5-week terms. Over FY1979–FY2025 some of its intervals exclude zero, but the two interaction terms have opposite signs and nearly cancel. A 5-week month has about 2.5 more business days, so the two terms are collinear and cannot be read apart. `D_t` also holds BLS's release rule, so it fits the rule less well.

### Recession × 5-week interval, with fiscal-year fixed effects

| Series | Recession × 5-week |
|---|---:|
| NSA F→S | −0.013 (−0.026 to −0.001) |
| NSA F→T | −0.006 (−0.038 to 0.026) |
| SA F→S | 0.006 (−0.005 to 0.017) |
| SA F→T | 0.003 (−0.023 to 0.027) |

One interval of four excludes zero, and the signs are mixed. That is what chance gives.

### Holiday in the final week × budget, with fiscal-year fixed effects

| Series | Holiday × 10% less budget |
|---|---:|
| NSA F→S | −0.002 (−0.006 to 0.003) |
| NSA F→T | 0.002 (−0.006 to 0.010) |
| SA F→S | −0.000 (−0.003 to 0.003) |
| SA F→T | 0.001 (−0.004 to 0.006) |

Every interval contains zero, and the intervals are narrow.

### Recession × lean budget, with a trend and no fiscal-year fixed effects

Fiscal-year fixed effects would absorb the budget, so this fit uses a linear trend, the detrended budget, the 5-week indicator and the recession indicator.

| Series | All recessions | Without 1980 and 1981–82 | FY1984 on |
|---|---:|---:|---:|
| NSA F→S | 0.006 (0.002 to 0.010) | 0.003 (−0.011 to 0.016) | 0.005 (−0.010 to 0.020) |
| NSA F→T | 0.014 (0.009 to 0.019) | 0.025 (0.003 to 0.048) | 0.021 (0.001 to 0.041) |
| SA F→S | 0.006 (0.002 to 0.010) | −0.003 (−0.015 to 0.008) | −0.001 (−0.013 to 0.011) |
| SA F→T | 0.004 (−0.003 to 0.011) | −0.003 (−0.016 to 0.011) | 0.001 (−0.012 to 0.014) |

- **Why the first column is not a finding.** The fit has 46 fiscal-year clusters but only 5 recession episodes. The detrended budget during each recession is −0.254 (1980), −0.344 (1981–82), +0.010 (1990–91), +0.211 (2001) and +0.137 (2007–09). Only the two early-1980s recessions had a budget below trend.
- **Leave one recession out.** Removing any one recession keeps the sign, and most intervals still exclude zero. This check cannot see the problem, because the two early-1980s recessions share one cause.
- **Without the early 1980s.** Without both early-1980s recessions, or from FY1984 on, three of four intervals contain zero and the signs are mixed. Only NSA F→T stays positive.
- **Reading.** The first column says that the early-1980s recessions had larger revisions than later ones, beyond the trend. The CES sample changed from a quota-based design to a probability sample after them, and BLS controlled that change. The linear trend does not absorb it.

## Mediation check: does funding predict sample quality?

Added 2026-12-15. Coverage, C1 and RSE fail the rule, so they are candidate mediators between funding and revision size, not moderators. A path through one of them needs two links: funding → sample quality, and sample quality → revisions. This check fits only the first link. Stage 6 measured the second for coverage and RSE, and Stage 9 for C1.

### Answer

No sample-quality measure shows a robust link to funding. Each measure fails a different check:

- **C1** goes with budget and FTE in levels over FY1982–FY2025. The difference fits do not agree, and the FTE difference has the opposite sign. So the levels fits follow two slow trends, not a link.
- **Coverage** goes with budget in the difference fit. Dropping any one year keeps it, but the levels fit does not agree. It is 1 of 20 fits, and the coverage figures are whole percents that move by 0 to 3 points a year.
- **RSE** has too few years and too coarse a value to say anything.

The second link is also not there. Stage 6 found no detectable link between coverage and revisions within a supersector, and Stage 9 found none between C1 and revisions. So the data cannot show a path from funding to revisions through sample quality.

### Data and fits

- **Unit.** One row per fiscal year, total nonfarm.
- **Funding.** O12's log real budget authority and log actual direct FTE (`covariates` in `ces_revisions.funding_staffing_long`). A contrast is for 10% less.
- **C1.** LABSTAT's first-closing collection rate (`CEU00000000C1`), averaged over each complete fiscal year. Fiscal years come from `fiscal_year` in `ces_revisions.funding_staffing`. LABSTAT's C1 starts in January 1981, so the first complete year is FY1982.
- **Coverage and RSE.** Total nonfarm, from `sample_panel.parquet` in the built `data/annual/panel/`. Benchmark year b's table refers to March of b, which is in FY b. The 2012 table is missing. RSE is published only as 0.1 or 0.2, and its two regimes (level, 2002–2009, and one-month change, 2016–2025) are kept apart.
- **Span.** The deferred item said that coverage and RSE overlap funding over FY2009–FY2025 only. That was O11's span. With O12's covariates, coverage overlaps FY2002–FY2025.
- **Forms.**
  - Levels: the measure on funding and a linear fiscal-year trend.
  - Differences: the change in the measure on the change in funding, over consecutive years only. A difference across the missing 2012 table is dropped.
- **Errors.** One row per year leaves the residuals correlated across years, so the errors are Newey–West (Bartlett, 2 lags in levels, 1 lag in differences), with t on n − k degrees of freedom.
- **Spans, declared before any fit.**
  - C1: FY1982–FY2025, and FY2004 on. The second span starts after the probability sample was phased in from 2000 to 2003, and it mirrors the FY1984-on check above.
  - Coverage: FY2002–FY2025.
  - RSE: FY2002–FY2009 (level) and FY2016–FY2025 (change).

The script is `scripts/exploratory_funding_sample_quality.py`. It reads the built `data/panel/` and `data/annual/panel/` and the committed sources in `data/annual/raw/`. It has no tests.

### Results

Each cell gives the point contrast for 10% less budget or FTE and its 95% interval, in percentage points of the measure. A negative value means that less funding goes with lower C1 or coverage, or with lower RSE.

| Measure | Span | Years | Mean | Budget, levels | Budget, differences | FTE, levels | FTE, differences |
|---|---|---:|---:|---:|---:|---:|---:|
| C1 | FY1982–FY2025 | 44 | 62.6 | −2.09 (−3.45 to −0.73) | −1.39 (−3.25 to 0.48) | −2.98 (−5.02 to −0.95) | 0.86 (−1.82 to 3.54) |
| C1 | FY2004–FY2025 | 22 | 70.6 | −7.61 (−16.08 to 0.86) | −4.09 (−10.14 to 1.97) | 4.37 (−2.21 to 10.95) | 3.30 (−1.24 to 7.83) |
| Coverage | FY2002–FY2025 | 23 | 30.0 | −1.92 (−4.82 to 0.98) | −2.75 (−4.54 to −0.95) | 1.71 (−0.72 to 4.15) | 0.05 (−2.01 to 2.11) |
| Level RSE | FY2002–FY2009 | 8 | 0.137 | 0.001 (−0.111 to 0.112) | 0.014 (−0.121 to 0.150) | 0.111 (−0.026 to 0.247) | 0.121 (−0.179 to 0.421) |
| Change RSE | FY2016–FY2025 | 10 | 0.170 | −0.205 (−0.506 to 0.095) | −0.175 (−0.540 to 0.190) | 0.003 (−0.082 to 0.087) | −0.021 (−0.116 to 0.074) |

- **C1, full span.** Both levels intervals exclude zero. Neither difference interval does, and the FTE difference has the other sign. C1 rose from 43 in FY1982 to 79 in FY2015 and then fell, and real budget has its own slow path. A linear trend does not remove two such paths, so the levels fits can show a link that the year-to-year changes do not.
- **C1, FY2004 on.** Every interval contains zero, and budget and FTE point in opposite directions.
- **Coverage.** Only the budget difference excludes zero. Dropping any one difference keeps it below zero, with point values from −4.15 (without the FY2009 change) to −2.31 (without FY2003). The FY2009 change is the largest rise in budget, +8.3%, and coverage rose 1 point that year. The levels fit has the same sign, but its interval contains zero. FTE shows nothing.
- **RSE.** With 8 and 10 years, two parameters and values of 0.1 or 0.2 only, these fits cannot detect a link. Do not read their intervals.

### Limits

- **Multiplicity.** This check fits 20 contrasts. One interval of 20 that excludes zero is what chance gives, and the coverage difference is that one. Of the three levels intervals that exclude zero, all are C1 over the full span, and the difference fits do not support them.
- **Timing.** The fits pair coverage in March of FY b with FY b's funding. FY b's funds often arrive late through continuing resolutions, and a sample responds slowly, so a lag may fit better. No lag was declared, so none was fitted.
- **Annual data.** Only 8 to 44 years enter, so only large links could be seen.
- **No causal reading.** These are OLS associations over years. BLS chose the sample design, its collection methods and the probability-sample phase-in, and these changes move with time as funding does.

## Limits

- **Multiplicity.** This work estimated about 40 interaction coefficients across spans, specifications and series, and none was pre-registered. A few intervals that exclude zero is the count that chance gives.
- **Episodes, not rows.** A monthly interaction with an annual or episodic term is identified by the number of years or episodes, not by the number of months. With 46 years and 5 recessions, a retest on the same data cannot add information.
- **Lapses.** Not fitted. There are 5 lapse-delayed releases.
- **FY2009–FY2025.** O11's null over this span shows that the budget barely varied about its trend, not that it varied without effect. That is the main use of this note for the written report (O16).

## What follows

- No confirmatory interaction stage. The same data cannot answer it better.
- O16 can cite the FY2009–FY2025 point as a limit of O11.
- If O6 and O7 resume, the calendar terms (the 5-week interval and a holiday in the final week) are the cleanest exogenous scale covariates for the joint variance model. The Stage 1 scale model covers 2003 on only, so it cannot carry the long-span budget term.
- The mediation check (does funding predict coverage, C1 or RSE?) is above. It finds no robust first link, and Stages 6 and 9 found no second link, so O16 should not claim a path from funding to revisions through sample quality.
