# How large are CES payroll revisions, and what explains their size? A bounded null from public data

## 1. Abstract

The Current Employment Statistics (CES) survey revises each monthly payroll estimate several times.
This paper asks which public factors explain the size of those revisions, not their mean.
The main result is a bounded null.
A bounded null means that the data rule out large associations, and the paper reports the bounds.
Each bound is a confidence interval from one OLS fit or a posterior interval from one model.
Each result is an association, never a cause.

The headline table has <!-- BEGIN FIGURE headline-row-count -->53<!-- END FIGURE headline-row-count --> rows.
Each row gives one driver's interval in percent of that row's own mean absolute revision.
For the scale model's ratio rows, the percent is the distance from a ratio of one.
For <!-- BEGIN FIGURE headline-bounded-count -->50<!-- END FIGURE headline-bounded-count --> of the <!-- BEGIN FIGURE headline-row-count -->53<!-- END FIGURE headline-row-count --> rows, both ends lie within ±<!-- BEGIN FIGURE headline-bounded-cut -->100%<!-- END FIGURE headline-bounded-cut --> of that mean.
So the data rule out an association as large as a typical revision.
For <!-- BEGIN FIGURE headline-tight-count -->34<!-- END FIGURE headline-tight-count --> rows, both ends lie within ±<!-- BEGIN FIGURE headline-tight-cut -->50%<!-- END FIGURE headline-tight-cut -->.
So the data also rule out an association half that size.

The data do not rule out a large association for every row.
These rows have an interval beyond the outer cut: <!-- BEGIN FIGURE headline-uninformative-rows -->O1 Collection window (NSA F→T), O11 Real budget authority (SA F→S) and O13 Birth–death forecast size (Supersectors)<!-- END FIGURE headline-uninformative-rows -->.
For those rows the paper claims nothing beyond "the data cannot say".
The headline table lists every row, and its last column names each row's grade.

The one exception is O12, the long-span funding association.
Here "exception" means three things.
First, its intervals exclude zero: <!-- BEGIN FIGURE o12-excluding-zero-count -->31<!-- END FIGURE o12-excluding-zero-count --> of its <!-- BEGIN FIGURE o12-fit-count -->32<!-- END FIGURE o12-fit-count --> fits.
Second, every O12 interval lies within the outer cut, so the data bound the association from both sides.
Third, the intervals come from all four covariates and all four series, and every point estimate has the same sign.
Over fiscal years <!-- BEGIN FIGURE o12-first-year -->FY1979<!-- END FIGURE o12-first-year --> to <!-- BEGIN FIGURE o12-last-year -->FY2025<!-- END FIGURE o12-last-year -->, leaner budget years went with larger revisions.
The paper reads it as an association and not as a cause.
It is also not stable across spans, as the funding section shows.

<!-- BEGIN FIGURE headline-excluding-zero-count -->19<!-- END FIGURE headline-excluding-zero-count --> headline rows exclude zero: <!-- BEGIN FIGURE headline-excluding-zero-rows -->O12 Real budget authority (NSA F→S), O12 Actual direct FTE (NSA F→S), O12 Productivity-adjusted FTE (NSA F→S), O12 Real general-fund budget authority (NSA F→S), O12 Real budget authority (NSA F→T), O12 Productivity-adjusted FTE (NSA F→T), O12 Real general-fund budget authority (NSA F→T), O12 Real budget authority (SA F→S), O12 Actual direct FTE (SA F→S), O12 Productivity-adjusted FTE (SA F→S), O12 Real general-fund budget authority (SA F→S), O12 Real budget authority (SA F→T), O12 Actual direct FTE (SA F→T), O12 Productivity-adjusted FTE (SA F→T), O12 Real general-fund budget authority (SA F→T), O14 RSE, level (2003–2009) (NSA F→S), O14 RSE, level (2003–2009) (SA F→S), O14 RSE, level (2003–2009) (SA F→T) and O14 RSE, one-month change (2018–2025) (SA F→T)<!-- END FIGURE headline-excluding-zero-rows -->.
The O14 rows in that list are not counted as the exception.
They come from the RSE fits, which have few benchmark years as clusters.
Stage 6 finds that the level-RSE link rests on one supersector and that part of the RSE link is built in.
The sample-coverage section gives these limits.

## 2. Introduction

BLS publishes a first estimate of payroll employment for each month.
It then revises the estimate twice with late reports.
A yearly benchmark re-anchors the level to a near-complete count.
Most work on these revisions studies their mean or whether they are forecastable.
This paper studies their scale.
It asks whether the size of a revision moves with the public factors that earlier writing names as likely drivers.

The claim is a bounded null.
The paper does not show that these drivers have no effect.
It shows how large an effect the public data can still allow.
The intervals are the contribution.
The drivers with at least one row beyond the outer cut are <!-- BEGIN FIGURE headline-uninformative-drivers -->Collection window (O1), Real budget authority (O11) and Birth–death forecast size (O13)<!-- END FIGURE headline-uninformative-drivers -->.

<!-- outcome O16 -->

The table below puts every bound in one unit, percent of the row's own mean absolute revision.
The grading subsection below defines the grades.
A row that excludes zero is marked in the table and in the figure.

<!-- BEGIN FIGURE headline-table -->
| Outcome | Driver | Contrast | Series | Sample | Unit | 95% interval | Mean absolute revision | Interval in % of mean | Excludes zero | Tier |
|---|---|---|---|---|---|---:|---:|---:|---|---|
| O1 | Collection window | 12 → 19 business days | NSA F→S | 1979–2026, main period | thousands | −22.8 to 18.9 | 44.5 | −51.3 to 42.4 | no | bounded |
| O1 | Collection window | 12 → 19 business days | NSA F→T | 1979–2026, main period | thousands | −70.9 to 57.2 | 66.4 | −106.8 to 86.2 | no | uninformative |
| O1 | Collection window | 12 → 19 business days | SA F→S | 1979–2026, main period | thousands | −18.0 to 20.1 | 38.5 | −46.7 to 52.1 | no | bounded |
| O1 | Collection window | 12 → 19 business days | SA F→T | 1979–2026, main period | thousands | −24.0 to 22.7 | 52.1 | −46.0 to 43.6 | no | tight |
| O1 scale model | Collection window | 12 → 19 business days | NSA F→S | 2003 on | ratio | 0.47 to 1.38 | n/a | −52.6 to 38.1 | no | bounded |
| O1 scale model | Collection window | 12 → 19 business days | NSA F→T | 2003 on | ratio | 0.49 to 1.43 | n/a | −50.6 to 43.1 | no | bounded |
| O1 scale model | Collection window | 12 → 19 business days | SA F→S | 2003 on | ratio | 0.51 to 1.54 | n/a | −48.8 to 54.1 | no | bounded |
| O1 scale model | Collection window | 12 → 19 business days | SA F→T | 2003 on | ratio | 0.61 to 1.77 | n/a | −38.9 to 76.8 | no | bounded |
| O3b | First-closing collection rate | 10 more points of C1 | NSA F→S | 2003–2026, main period | thousands | −14.4 to 3.1 | 43.3 | −33.1 to 7.2 | no | tight |
| O3b | First-closing collection rate | 10 more points of C1 | NSA F→T | 2003–2026, main period | thousands | −15.5 to 3.6 | 47.6 | −32.6 to 7.6 | no | tight |
| O3b | First-closing collection rate | 10 more points of C1 | SA F→S | 2003–2026, main period | thousands | −9.2 to 5.1 | 28.0 | −32.8 to 18.2 | no | tight |
| O3b | First-closing collection rate | 10 more points of C1 | SA F→T | 2003–2026, main period | thousands | −7.7 to 16.8 | 41.8 | −18.4 to 40.2 | no | tight |
| O4 | Window to first closing | 7 more days to first closing | NSA F→S | 2003–2026, main period | thousands | −36.5 to 28.1 | 43.3 | −84.3 to 64.9 | no | bounded |
| O4 | Window to first closing | 7 more days to first closing | NSA F→T | 2003–2026, main period | thousands | −35.4 to 32.4 | 47.6 | −74.3 to 68.0 | no | bounded |
| O4 | Window to first closing | 7 more days to first closing | SA F→S | 2003–2026, main period | thousands | −25.6 to 19.7 | 28.0 | −91.4 to 70.1 | no | bounded |
| O4 | Window to first closing | 7 more days to first closing | SA F→T | 2003–2026, main period | thousands | −24.7 to 26.0 | 41.8 | −59.0 to 62.2 | no | bounded |
| O11 | Real budget authority | 10% less real budget authority | NSA F→S | FY2009–FY2025, main sample | thousands | −40.9 to 40.2 | 43.3 | −94.4 to 92.7 | no | bounded |
| O11 | Actual FTE | 100 fewer actual FTE | NSA F→S | FY2009–FY2025, main sample | thousands | −8.5 to 2.6 | 43.3 | −19.7 to 6.0 | no | tight |
| O11 | Real budget authority | 10% less real budget authority | NSA F→T | FY2009–FY2025, main sample | thousands | −31.8 to 38.5 | 46.7 | −68.2 to 82.4 | no | bounded |
| O11 | Actual FTE | 100 fewer actual FTE | NSA F→T | FY2009–FY2025, main sample | thousands | −5.9 to 4.5 | 46.7 | −12.5 to 9.6 | no | tight |
| O11 | Real budget authority | 10% less real budget authority | SA F→S | FY2009–FY2025, main sample | thousands | −32.9 to 15.6 | 27.7 | −118.7 to 56.4 | no | uninformative |
| O11 | Actual FTE | 100 fewer actual FTE | SA F→S | FY2009–FY2025, main sample | thousands | −7.7 to 1.3 | 27.7 | −27.6 to 4.7 | no | tight |
| O11 | Real budget authority | 10% less real budget authority | SA F→T | FY2009–FY2025, main sample | thousands | −21.3 to 29.7 | 41.0 | −51.9 to 72.4 | no | bounded |
| O11 | Actual FTE | 100 fewer actual FTE | SA F→T | FY2009–FY2025, main sample | thousands | −12.2 to 6.6 | 41.0 | −29.7 to 16.2 | no | tight |
| O12 | Real budget authority | 10% less real budget authority | NSA F→S | FY1979–FY2025, main sample | percentage points | 0.003 to 0.007 | 0.038 | 7.8 to 19.2 | yes | tight |
| O12 | Actual direct FTE | 10% less actual direct FTE | NSA F→S | FY1979–FY2025, main sample | percentage points | 0.004 to 0.018 | 0.038 | 9.8 to 46.3 | yes | tight |
| O12 | Productivity-adjusted FTE | 10% less productivity-adjusted FTE | NSA F→S | FY1979–FY2025, main sample | percentage points | 0.003 to 0.011 | 0.038 | 6.7 to 28.2 | yes | tight |
| O12 | Real general-fund budget authority | 10% less real general-fund budget authority | NSA F→S | FY1979–FY2025, main sample | percentage points | 0.003 to 0.008 | 0.038 | 8.1 to 21.2 | yes | tight |
| O12 | Real budget authority | 10% less real budget authority | NSA F→T | FY1979–FY2025, main sample | percentage points | 0.001 to 0.011 | 0.058 | 2.5 to 19.7 | yes | tight |
| O12 | Actual direct FTE | 10% less actual direct FTE | NSA F→T | FY1979–FY2025, main sample | percentage points | 0.000 to 0.025 | 0.058 | −0.6 to 43.2 | no | tight |
| O12 | Productivity-adjusted FTE | 10% less productivity-adjusted FTE | NSA F→T | FY1979–FY2025, main sample | percentage points | 0.004 to 0.014 | 0.058 | 7.2 to 23.9 | yes | tight |
| O12 | Real general-fund budget authority | 10% less real general-fund budget authority | NSA F→T | FY1979–FY2025, main sample | percentage points | 0.003 to 0.012 | 0.058 | 5.2 to 21.0 | yes | tight |
| O12 | Real budget authority | 10% less real budget authority | SA F→S | FY1979–FY2025, main sample | percentage points | 0.003 to 0.008 | 0.034 | 8.4 to 24.4 | yes | tight |
| O12 | Actual direct FTE | 10% less actual direct FTE | SA F→S | FY1979–FY2025, main sample | percentage points | 0.002 to 0.020 | 0.034 | 6.5 to 60.0 | yes | bounded |
| O12 | Productivity-adjusted FTE | 10% less productivity-adjusted FTE | SA F→S | FY1979–FY2025, main sample | percentage points | 0.003 to 0.012 | 0.034 | 8.6 to 34.6 | yes | tight |
| O12 | Real general-fund budget authority | 10% less real general-fund budget authority | SA F→S | FY1979–FY2025, main sample | percentage points | 0.003 to 0.009 | 0.034 | 9.0 to 25.9 | yes | tight |
| O12 | Real budget authority | 10% less real budget authority | SA F→T | FY1979–FY2025, main sample | percentage points | 0.005 to 0.010 | 0.046 | 10.3 to 22.7 | yes | tight |
| O12 | Actual direct FTE | 10% less actual direct FTE | SA F→T | FY1979–FY2025, main sample | percentage points | 0.003 to 0.024 | 0.046 | 7.6 to 52.0 | yes | bounded |
| O12 | Productivity-adjusted FTE | 10% less productivity-adjusted FTE | SA F→T | FY1979–FY2025, main sample | percentage points | 0.004 to 0.012 | 0.046 | 8.6 to 26.8 | yes | tight |
| O12 | Real general-fund budget authority | 10% less real general-fund budget authority | SA F→T | FY1979–FY2025, main sample | percentage points | 0.004 to 0.011 | 0.046 | 9.6 to 24.0 | yes | tight |
| O13 | Birth–death forecast size | 100 thousand more forecast | Supersectors | 2004–2025 | thousands | −126.9 to 16.8 | 64.2 | −197.5 to 26.1 | no | uninformative |
| O14 | Sample coverage | 10 points less coverage | NSA F→S | benchmark years 2003–2025, main sample | percentage points | −0.032 to 0.034 | 0.093 | −34.3 to 36.6 | no | tight |
| O14 | Sample coverage | 10 points less coverage | NSA F→T | benchmark years 2003–2025, main sample | percentage points | −0.034 to 0.035 | 0.101 | −33.6 to 35.0 | no | tight |
| O14 | Sample coverage | 10 points less coverage | SA F→S | benchmark years 2003–2025, main sample | percentage points | −0.019 to 0.026 | 0.068 | −27.6 to 38.6 | no | tight |
| O14 | Sample coverage | 10 points less coverage | SA F→T | benchmark years 2003–2025, main sample | percentage points | −0.022 to 0.051 | 0.088 | −25.2 to 58.0 | no | bounded |
| O14 | RSE, level (2003–2009) | 0.1 points more RSE (level) | NSA F→S | benchmark years 2003–2009, main sample | percentage points | 0.002 to 0.012 | 0.090 | 1.8 to 13.7 | yes | tight |
| O14 | RSE, level (2003–2009) | 0.1 points more RSE (level) | NSA F→T | benchmark years 2003–2009, main sample | percentage points | −0.003 to 0.013 | 0.099 | −3.0 to 13.6 | no | tight |
| O14 | RSE, level (2003–2009) | 0.1 points more RSE (level) | SA F→S | benchmark years 2003–2009, main sample | percentage points | 0.002 to 0.009 | 0.068 | 2.4 to 14.0 | yes | tight |
| O14 | RSE, level (2003–2009) | 0.1 points more RSE (level) | SA F→T | benchmark years 2003–2009, main sample | percentage points | 0.006 to 0.015 | 0.096 | 6.4 to 15.5 | yes | tight |
| O14 | RSE, one-month change (2018–2025) | 0.1 points more RSE (one-month change) | NSA F→S | benchmark years 2018–2025, main sample | percentage points | −0.007 to 0.017 | 0.101 | −7.4 to 16.7 | no | tight |
| O14 | RSE, one-month change (2018–2025) | 0.1 points more RSE (one-month change) | NSA F→T | benchmark years 2018–2025, main sample | percentage points | −0.006 to 0.019 | 0.108 | −6.0 to 17.5 | no | tight |
| O14 | RSE, one-month change (2018–2025) | 0.1 points more RSE (one-month change) | SA F→S | benchmark years 2018–2025, main sample | percentage points | −0.002 to 0.009 | 0.073 | −2.8 to 11.9 | no | tight |
| O14 | RSE, one-month change (2018–2025) | 0.1 points more RSE (one-month change) | SA F→T | benchmark years 2018–2025, main sample | percentage points | 0.001 to 0.013 | 0.088 | 1.6 to 15.0 | yes | tight |
<!-- END FIGURE headline-table -->

<!-- BEGIN FIGURE headline-table-note -->The table leaves out four results. O3a measures C1, not revision size. The O13 total-private slope is near 1 by accounting. O5 and O9 are decompositions.<!-- END FIGURE headline-table-note -->

![Forest plot of every headline row, in percent of the row's mean absolute revision, with bands at the two cuts.](forest.png)

### 2.1 Grading the bounds

<!-- BEGIN FIGURE tier-definitions -->A row is tight when both ends of its interval lie within ±50% of the mean absolute revision of its own series. For the scale model's ratio rows, the percent is the distance from a ratio of one. It is bounded when both ends lie within ±100%. It is uninformative when either end lies beyond ±100%. A bound exactly at a cut counts as inside it. A tight row also counts as bounded.<!-- END FIGURE tier-definitions -->

The cuts were fixed before any headline number was computed.
The paper's sentence for each row follows its grade and says no more.
A grade rules out associations of a given size.
It does not show that a smaller association is absent or present.

### 2.2 What each result is

Every OLS result in this paper is an association, with errors clustered as each section states.
Every Bayesian result is a posterior under one model.
Neither reading is causal.
The paper does not control for confounders that the data lack.

## 3. Related work

<!-- outcome O15 -->

The project's review of the literature holds <!-- BEGIN FIGURE o15-bibliography-entries -->50<!-- END FIGURE o15-bibliography-entries --> annotated entries, a gap table of <!-- BEGIN FIGURE o15-gap-rows -->17<!-- END FIGURE o15-gap-rows --> rows, and a data inventory.
Project findings answer <!-- BEGIN FIGURE o15-gap-rows-with-findings -->8<!-- END FIGURE o15-gap-rows-with-findings --> of the gap rows.
The review is in [the literature review](../ces-revisions-review.md).
This section condenses it by driver.

**Revision stages.**
BLS publishes three sample-based estimates and then a benchmark.
BLS names four sources of revision: sample, seasonal adjustment, benchmark and reconstruction.
BLS's own table gives the mean absolute revision of the over-the-month change.
It gives no variance and no covariate.

**Seasonality.**
CES adjusts concurrently, so new factors revise earlier adjusted months.
Wright (2013) argues that the Great Recession distorted payroll seasonal factors.
Hudson, Mercurio and Kropf (2022) describe the pandemic changes to the outlier treatment.
No published study found here splits a revision into its unadjusted and factor parts at each stage.

**Collection interval and response.**
Late reports enter at the second and third prints.
Robertson (2013) and Dixon and Tucker (2016) study late reporting.
Leduc, Oliveira and Paulson (2025) find that early revisions were about as large as before the pandemic, although response fell.
No published source states when first closing falls.
This project uses the owner's rule (owner, 2026-11-17).
No published study found here relates the window or the first-closing collection rate to revision size.

**Funding and staffing.**
BLS notices tie budget cuts to CES output and response.
Commentary asserts that funding explains part of the decline in early accuracy, without a fit.
No published study found here relates funding or staff to revision size.

**Sample design.**
Kelter (2016) describes the move to a probability sample.
That move came with other changes in the same years, so a break cannot be traced to the sample alone.
Huff and Gershunskaya (2009) separate sampling error from other errors with QCEW counts.
No published study found here relates coverage or RSE to revision size by industry.

**Birth–death model.**
The estimator adds a forecast of net births and deaths each month.
BLS reports persistent forecast errors since the 2020 benchmark.
Clausen (2011) expected quarterly forecasts to cut the benchmark revision.
No published study found here relates the forecast error to the benchmark revision by industry.

**The general revision literature.**
Mankiw and Shapiro (1986) set out the news and noise test.
Faust, Rogers and Wright (2005) and Aruoba (2008) disagree on how predictable revisions are.
Neumark and Wascher (1991) find that preliminary CES growth is not an efficient forecast.
Jacobs and van Norden (2011) model each release as a latent value plus news and noise.
Clements and Galvão (2023) estimate time-varying volatility beside a revision model.
Among the references that the project's research drafts cite, none models the variance of CES revisions with covariates.
This paper sits there.

## 4. Data

The paper recomputes what the stages computed.
It fits nothing new.
Every number comes from code that reads committed files or the builds that rebuild offline from them.

**Vintage panel.**
BLS's vintage files give every published value of each month, by sector, for the first, second and third prints.
BLS's revision table and the Philadelphia Fed's EMPLOY vintages cover the earlier years.
The panel builds the revision of the over-the-month change from each pair of prints.
It does this for the not seasonally adjusted series (NSA) and the seasonally adjusted series (SA).
The paper names the first-to-second revision F→S and the first-to-third revision F→T.

**Release calendar.**
The calendar of release dates gives the window from the start of collection to the first closing.
The first closing falls one week before the release (owner, 2026-11-17).
The paper uses the business-day window $`W_t`$ to first closing and the collection-window day count $`D_t`$.
Collection rates C1, C2 and C3 come from BLS's database and from archived copies of its registry page.
LABSTAT is the primary source, and the archived copies are a check.

**Annual sources.**
The benchmark revisions, the net birth–death forecasts, and the sample coverage and relative standard errors (RSE) come from the annual build.
BLS's funding and staffing tables come from budget documents, keyed by hand with owner rulings and tested against their sources.
Real values use a price deflator.
Sample coverage and RSE are annual.
The two RSE definitions are not harmonized across their break, so no fit splices them.

**Samples.**
Each fit uses the months its outcome allows.
The pandemic months from March 2020 to December 2021 stay out of the main fits.
The lapse-delayed releases stay out of the other fits, but the O1 main-period fits keep them with an indicator.
The collection chain starts in 1979 or 2003 as each section says.
The scale model uses 2003 on.
O12 stops at fiscal year <!-- BEGIN FIGURE o12-last-year -->FY2025<!-- END FIGURE o12-last-year -->, because a later year has too few months.
Stage 11 lists the other breaks.

**Intervals.**
Every interval is a <!-- BEGIN FIGURE o1-confidence -->95%<!-- END FIGURE o1-confidence --> interval, except the O5 shares.
The O5 shares are <!-- BEGIN FIGURE o5-level -->90%<!-- END FIGURE o5-level --> posterior intervals.
Each row's denominator is the mean of the absolute value of that row's own fit outcome, over the rows its fit uses.

## 5. What a revision is made of

<!-- outcome O5 -->

A revision is news when the earlier print could not have known it.
A revision is noise when it corrects a measurement error of the earlier print.
The news share is the news variance divided by the sum of the news variance and the noise variance.
A linear-Gaussian state-space model of total nonfarm employment splits each revision's variance this way.
A Kalman filter integrates out the latent states, and NUTS samples the static parameters.
The result is a posterior under that one model.

The F→S news share has a posterior median of <!-- BEGIN FIGURE o5-share-s-median -->0.723<!-- END FIGURE o5-share-s-median -->.
Its <!-- BEGIN FIGURE o5-level -->90%<!-- END FIGURE o5-level --> interval runs from <!-- BEGIN FIGURE o5-share-s-interval -->0.553 to 0.853<!-- END FIGURE o5-share-s-interval -->.
The S→T news share has a median of <!-- BEGIN FIGURE o5-share-t-median -->0.652<!-- END FIGURE o5-share-t-median -->.
Its <!-- BEGIN FIGURE o5-level -->90%<!-- END FIGURE o5-level --> interval runs from <!-- BEGIN FIGURE o5-share-t-interval -->0.300 to 0.847<!-- END FIGURE o5-share-t-interval -->.
The F→S interval lies above one half.
The S→T interval spans one half.
So the data do not rule out that noise is the larger part of the S→T revision.
These two intervals are the only <!-- BEGIN FIGURE o5-level -->90%<!-- END FIGURE o5-level --> intervals in the paper.

<!-- outcome O9 -->

The seasonal share describes how much of the SA revision variance comes from the change in seasonal adjustment.
The identity is exact:

```math
\operatorname{Var}(r^S) = \operatorname{Var}(r^N) + \operatorname{Var}(\Delta a) - 2\operatorname{Cov}(r^N, \Delta a)
```

Here $`r^S`$ and $`r^N`$ are the SA and NSA revisions, and $`\Delta a`$ is the change in the implied adjustment.
The adjustment share is $`(\operatorname{Var}(\Delta a) - C) / V`$.
Here $`V`$ is the SA revision variance and $`C`$ is the covariance of $`r^N`$ with $`\Delta a`$.
The table of shares has <!-- BEGIN FIGURE o9-rows -->110<!-- END FIGURE o9-rows --> rows.
It includes the total-nonfarm rows, and it has no interval.
The shares are descriptive.
They are not clipped, and they are not probabilities.
Some lie outside the range from zero to one:

- The adjustment share is below zero in <!-- BEGIN FIGURE o9-share-adjustment-below-0 -->27<!-- END FIGURE o9-share-adjustment-below-0 --> rows and above one in <!-- BEGIN FIGURE o9-share-adjustment-above-1 -->2<!-- END FIGURE o9-share-adjustment-above-1 --> rows.
- The plain ratio share is above one in <!-- BEGIN FIGURE o9-share-ratio-above-1 -->12<!-- END FIGURE o9-share-ratio-above-1 --> rows and below zero in <!-- BEGIN FIGURE o9-share-ratio-below-0 -->0<!-- END FIGURE o9-share-ratio-below-0 --> rows.
- The NSA share is above one in <!-- BEGIN FIGURE o9-share-nsa-above-1 -->27<!-- END FIGURE o9-share-nsa-above-1 --> rows and below zero in <!-- BEGIN FIGURE o9-share-nsa-below-0 -->2<!-- END FIGURE o9-share-nsa-below-0 --> rows.

For F→S, the median adjustment share of the supersector rows is below zero in all three regimes.
The medians are <!-- BEGIN FIGURE o9-share-adjustment-median-f-s-2003-2019 -->−0.20<!-- END FIGURE o9-share-adjustment-median-f-s-2003-2019 -->, <!-- BEGIN FIGURE o9-share-adjustment-median-f-s-2020-2022 -->−0.01<!-- END FIGURE o9-share-adjustment-median-f-s-2020-2022 --> and <!-- BEGIN FIGURE o9-share-adjustment-median-f-s-2023-present -->−0.28<!-- END FIGURE o9-share-adjustment-median-f-s-2023-present --> for 2003–2019, 2020–2022 and 2023 on.
For S→T the medians are <!-- BEGIN FIGURE o9-share-adjustment-median-s-t-2003-2019 -->0.54<!-- END FIGURE o9-share-adjustment-median-s-t-2003-2019 -->, <!-- BEGIN FIGURE o9-share-adjustment-median-s-t-2020-2022 -->0.32<!-- END FIGURE o9-share-adjustment-median-s-t-2020-2022 --> and <!-- BEGIN FIGURE o9-share-adjustment-median-s-t-2023-present -->0.57<!-- END FIGURE o9-share-adjustment-median-s-t-2023-present -->.
For the revision from the third print to the benchmark (T→B) they are <!-- BEGIN FIGURE o9-share-adjustment-median-t-b-2003-2019 -->0.66<!-- END FIGURE o9-share-adjustment-median-t-b-2003-2019 -->, <!-- BEGIN FIGURE o9-share-adjustment-median-t-b-2020-2022 -->0.82<!-- END FIGURE o9-share-adjustment-median-t-b-2020-2022 --> and <!-- BEGIN FIGURE o9-share-adjustment-median-t-b-2023-present -->0.68<!-- END FIGURE o9-share-adjustment-median-t-b-2023-present -->.
So in S→T and T→B, the change in seasonal adjustment carries a large part of the SA revision variance.
In F→S it carries little or none.
This is a description of these rows.
It does not rank the drivers, and no row here is in the headline table.

## 6. The collection chain

The collection chain asks one question in steps.
Does a longer window to first closing raise the first-closing collection rate?
Does either one move revision size?

### 6.1 Window to collection rate (O3a)

<!-- outcome O3 -->

The window to first closing is measured in business days.
The contrast of <!-- BEGIN FIGURE o3a-contrast-days -->7<!-- END FIGURE o3a-contrast-days --> more days is the one of the O1 fits.
The C1 association is an OLS fit of the first-closing collection rate on the window, with clustered errors.
The fit has <!-- BEGIN FIGURE o3a-n -->256<!-- END FIGURE o3a-n --> months and <!-- BEGIN FIGURE o3a-clusters -->23<!-- END FIGURE o3a-clusters --> clusters.
The mean C1 is <!-- BEGIN FIGURE o3a-c1-mean -->69.9<!-- END FIGURE o3a-c1-mean --> percent.
Each added business day goes with a C1 higher by <!-- BEGIN FIGURE o3a-slope -->2.20<!-- END FIGURE o3a-slope --> points, with a standard error of <!-- BEGIN FIGURE o3a-slope-se -->0.26<!-- END FIGURE o3a-slope-se -->.
Moving from <!-- BEGIN FIGURE o3a-base-days -->8<!-- END FIGURE o3a-base-days --> to <!-- BEGIN FIGURE o3a-top-days -->15<!-- END FIGURE o3a-top-days --> business days goes with a C1 change of <!-- BEGIN FIGURE o3a-c1-interval -->11.7 to 19.2<!-- END FIGURE o3a-c1-interval --> points.
This link is a step of the chain, not a row of the headline table, because C1 is not a revision.

### 6.2 Window to revision size (O1)

<!-- outcome O1 -->

The outcome is the absolute revision in thousands of jobs, for four series: NSA and SA, F→S and F→T.
The contrast is <!-- BEGIN FIGURE o1-contrast-days -->7<!-- END FIGURE o1-contrast-days --> more business days in the window.
The errors are clustered, with <!-- BEGIN FIGURE o1-nsa-f-s-clusters -->47<!-- END FIGURE o1-nsa-f-s-clusters --> clusters in the NSA F→S fit, <!-- BEGIN FIGURE o1-sa-f-s-clusters -->47<!-- END FIGURE o1-sa-f-s-clusters --> in the SA F→S fit, <!-- BEGIN FIGURE o1-nsa-f-t-clusters -->47<!-- END FIGURE o1-nsa-f-t-clusters --> in the NSA F→T fit and <!-- BEGIN FIGURE o1-sa-f-t-clusters -->47<!-- END FIGURE o1-sa-f-t-clusters --> in the SA F→T fit.
A five-week control marks the months with five weeks between reference periods.
The intervals with the control and without it are below, in thousands of jobs.
The mean absolute revision is the denominator of the headline row.

| Series | n | Mean absolute revision | With the control | Without the control |
|---|---:|---:|---:|---:|
| NSA F→S | <!-- BEGIN FIGURE o1-nsa-f-s-n -->546<!-- END FIGURE o1-nsa-f-s-n --> | <!-- BEGIN FIGURE o1-nsa-f-s-mean -->44.5<!-- END FIGURE o1-nsa-f-s-mean --> | <!-- BEGIN FIGURE o1-nsa-f-s-interval -->−22.8 to 18.9<!-- END FIGURE o1-nsa-f-s-interval --> | <!-- BEGIN FIGURE o1-nsa-f-s-interval-no-control -->−23.1 to 8.5<!-- END FIGURE o1-nsa-f-s-interval-no-control --> |
| NSA F→T | <!-- BEGIN FIGURE o1-nsa-f-t-n -->544<!-- END FIGURE o1-nsa-f-t-n --> | <!-- BEGIN FIGURE o1-nsa-f-t-mean -->66.4<!-- END FIGURE o1-nsa-f-t-mean --> | <!-- BEGIN FIGURE o1-nsa-f-t-interval -->−70.9 to 57.2<!-- END FIGURE o1-nsa-f-t-interval --> | <!-- BEGIN FIGURE o1-nsa-f-t-interval-no-control -->−33.3 to 29.5<!-- END FIGURE o1-nsa-f-t-interval-no-control --> |
| SA F→S | <!-- BEGIN FIGURE o1-sa-f-s-n -->546<!-- END FIGURE o1-sa-f-s-n --> | <!-- BEGIN FIGURE o1-sa-f-s-mean -->38.5<!-- END FIGURE o1-sa-f-s-mean --> | <!-- BEGIN FIGURE o1-sa-f-s-interval -->−18.0 to 20.1<!-- END FIGURE o1-sa-f-s-interval --> | <!-- BEGIN FIGURE o1-sa-f-s-interval-no-control -->−18.0 to 11.7<!-- END FIGURE o1-sa-f-s-interval-no-control --> |
| SA F→T | <!-- BEGIN FIGURE o1-sa-f-t-n -->544<!-- END FIGURE o1-sa-f-t-n --> | <!-- BEGIN FIGURE o1-sa-f-t-mean -->52.1<!-- END FIGURE o1-sa-f-t-mean --> | <!-- BEGIN FIGURE o1-sa-f-t-interval -->−24.0 to 22.7<!-- END FIGURE o1-sa-f-t-interval --> | <!-- BEGIN FIGURE o1-sa-f-t-interval-no-control -->−9.7 to 25.0<!-- END FIGURE o1-sa-f-t-interval-no-control --> |

All four intervals contain zero.
The grading gives these rows: <!-- BEGIN FIGURE o1-tiers -->one tight, two bounded and one uninformative rows<!-- END FIGURE o1-tiers -->.
For any row beyond the outer cut, the data cannot say.
No row shows that the window changes revision size.

The scale model is a second estimator.
It is a location-scale Student-t regression on the signed revision, fit to the months from 2003 on.
Its result is a posterior under that one model.
The window enters the scale, and the ratio of scales for the same contrast is $`\exp(7\beta)`$ with $`\beta`$ the scale coefficient per day.
A ratio of one means no change in scale.
The OLS fit over 1979–2026 stays the O1 answer, and the scale model does not replace it.

| Series | Posterior mean ratio | Interval |
|---|---:|---:|
| NSA F→S | <!-- BEGIN FIGURE o1-scale-nsa-f-s-point -->0.84<!-- END FIGURE o1-scale-nsa-f-s-point --> | <!-- BEGIN FIGURE o1-scale-nsa-f-s-interval -->0.47 to 1.38<!-- END FIGURE o1-scale-nsa-f-s-interval --> |
| NSA F→T | <!-- BEGIN FIGURE o1-scale-nsa-f-t-point -->0.87<!-- END FIGURE o1-scale-nsa-f-t-point --> | <!-- BEGIN FIGURE o1-scale-nsa-f-t-interval -->0.49 to 1.43<!-- END FIGURE o1-scale-nsa-f-t-interval --> |
| SA F→S | <!-- BEGIN FIGURE o1-scale-sa-f-s-point -->0.92<!-- END FIGURE o1-scale-sa-f-s-point --> | <!-- BEGIN FIGURE o1-scale-sa-f-s-interval -->0.51 to 1.54<!-- END FIGURE o1-scale-sa-f-s-interval --> |
| SA F→T | <!-- BEGIN FIGURE o1-scale-sa-f-t-point -->1.08<!-- END FIGURE o1-scale-sa-f-t-point --> | <!-- BEGIN FIGURE o1-scale-sa-f-t-interval -->0.61 to 1.77<!-- END FIGURE o1-scale-sa-f-t-interval --> |

All four intervals contain one.
The grading gives these rows: <!-- BEGIN FIGURE o1-scale-model-tiers -->four bounded rows<!-- END FIGURE o1-scale-model-tiers -->.
The scale model gives no sign of a change in scale.
Each interval rules out a doubling of the scale.
The lower ends of the NSA intervals reach a halving, so those rows do not rule it out.
In the headline table, each ratio becomes $`(\text{ratio} - 1) \times 100`$ percent, because a ratio has no mean absolute revision.

### 6.3 Window and collection rate against revision size (O4 and O3b)

<!-- outcome O4 -->

O4 repeats the O1 contrast with each of the two window measures, $`W_t`$ and $`D_t`$.
The contrast is <!-- BEGIN FIGURE o4-contrast-days -->7<!-- END FIGURE o4-contrast-days --> more days.
The intervals are in thousands of jobs.

| Series | $`W_t`$ | $`D_t`$ |
|---|---:|---:|
| NSA F→S | <!-- BEGIN FIGURE o4-nsa-f-s-w-interval -->−36.5 to 28.1<!-- END FIGURE o4-nsa-f-s-w-interval --> | <!-- BEGIN FIGURE o4-nsa-f-s-d-interval -->−37.1 to 24.6<!-- END FIGURE o4-nsa-f-s-d-interval --> |
| NSA F→T | <!-- BEGIN FIGURE o4-nsa-f-t-w-interval -->−35.4 to 32.4<!-- END FIGURE o4-nsa-f-t-w-interval --> | <!-- BEGIN FIGURE o4-nsa-f-t-d-interval -->−36.3 to 26.6<!-- END FIGURE o4-nsa-f-t-d-interval --> |
| SA F→S | <!-- BEGIN FIGURE o4-sa-f-s-w-interval -->−25.6 to 19.7<!-- END FIGURE o4-sa-f-s-w-interval --> | <!-- BEGIN FIGURE o4-sa-f-s-d-interval -->−24.1 to 17.0<!-- END FIGURE o4-sa-f-s-d-interval --> |
| SA F→T | <!-- BEGIN FIGURE o4-sa-f-t-w-interval -->−24.7 to 26.0<!-- END FIGURE o4-sa-f-t-w-interval --> | <!-- BEGIN FIGURE o4-sa-f-t-d-interval -->−25.3 to 21.3<!-- END FIGURE o4-sa-f-t-d-interval --> |

The grading gives these headline rows: <!-- BEGIN FIGURE o4-tiers -->four bounded rows<!-- END FIGURE o4-tiers -->.
The choice of window measure changes the O1 answer little.

<!-- outcome O3 -->

O3b asks whether the first-closing collection rate itself moves revision size.
The contrast is <!-- BEGIN FIGURE o3b-contrast-points -->10<!-- END FIGURE o3b-contrast-points --> more points of C1.
The intervals, in thousands of jobs, are <!-- BEGIN FIGURE o3b-nsa-f-s-interval -->−14.4 to 3.1<!-- END FIGURE o3b-nsa-f-s-interval --> for NSA F→S, <!-- BEGIN FIGURE o3b-nsa-f-t-interval -->−15.5 to 3.6<!-- END FIGURE o3b-nsa-f-t-interval --> for NSA F→T, <!-- BEGIN FIGURE o3b-sa-f-s-interval -->−9.2 to 5.1<!-- END FIGURE o3b-sa-f-s-interval --> for SA F→S and <!-- BEGIN FIGURE o3b-sa-f-t-interval -->−7.7 to 16.8<!-- END FIGURE o3b-sa-f-t-interval --> for SA F→T.
The grading gives these rows: <!-- BEGIN FIGURE o3b-tiers -->four tight rows<!-- END FIGURE o3b-tiers -->.
Along the chain, a longer window goes with a higher C1, and C1 has no detectable link to revision size.
The paper does not read this as a mechanism.

## 7. Funding and staffing

### 7.1 Fiscal years 2009 to 2025 (O11)

<!-- outcome O11 -->

O11 asks whether revision size moves with BLS's real budget authority or its actual full-time equivalent staff (FTE).
Each covariate is constant within a fiscal year.
So each fit has few clusters, and CR1 errors can understate the interval.
The paper reports <!-- BEGIN FIGURE o11-fit-count -->16<!-- END FIGURE o11-fit-count --> OLS fits, with and without a linear trend in the fiscal year.
The contrasts are <!-- BEGIN FIGURE o11-budget-contrast-percent -->10%<!-- END FIGURE o11-budget-contrast-percent --> less real budget authority and <!-- BEGIN FIGURE o11-fte-contrast-count -->100<!-- END FIGURE o11-fte-contrast-count --> fewer FTE.
The span of a row runs from the lowest bound to the highest bound of its two intervals, in thousands of jobs.

| Series | Real budget authority | Actual FTE |
|---|---:|---:|
| NSA F→S | <!-- BEGIN FIGURE o11-budget-nsa-f-s-span -->−40.9 to 40.2<!-- END FIGURE o11-budget-nsa-f-s-span --> | <!-- BEGIN FIGURE o11-fte-nsa-f-s-span -->−8.5 to 2.6<!-- END FIGURE o11-fte-nsa-f-s-span --> |
| NSA F→T | <!-- BEGIN FIGURE o11-budget-nsa-f-t-span -->−31.8 to 38.5<!-- END FIGURE o11-budget-nsa-f-t-span --> | <!-- BEGIN FIGURE o11-fte-nsa-f-t-span -->−5.9 to 4.5<!-- END FIGURE o11-fte-nsa-f-t-span --> |
| SA F→S | <!-- BEGIN FIGURE o11-budget-sa-f-s-span -->−32.9 to 15.6<!-- END FIGURE o11-budget-sa-f-s-span --> | <!-- BEGIN FIGURE o11-fte-sa-f-s-span -->−7.7 to 1.3<!-- END FIGURE o11-fte-sa-f-s-span --> |
| SA F→T | <!-- BEGIN FIGURE o11-budget-sa-f-t-span -->−21.3 to 29.7<!-- END FIGURE o11-budget-sa-f-t-span --> | <!-- BEGIN FIGURE o11-fte-sa-f-t-span -->−12.2 to 6.6<!-- END FIGURE o11-fte-sa-f-t-span --> |

Every interval contains zero.
The grading gives these rows: <!-- BEGIN FIGURE o11-tiers -->four tight, three bounded and one uninformative rows<!-- END FIGURE o11-tiers -->.
The tier span above counts the row beyond the outer cut. The headline table names it.
Conjecture: budget and trend move together in a short span, so the trend takes much of the budget's variation.
The full fits are below.

<!-- BEGIN FIGURE o11-fits -->
| Series | Driver | Form | n | Clusters | Contrast | 95% interval |
|---|---|---|---:|---:|---:|---:|
| NSA F→S | Real budget authority | no trend | 179 | 16 | 1.2 | −5.7 to 8.1 |
| NSA F→S | Real budget authority | trend | 179 | 16 | −0.4 | −40.9 to 40.2 |
| NSA F→S | Actual FTE | no trend | 179 | 16 | −0.7 | −3.9 to 2.6 |
| NSA F→S | Actual FTE | trend | 179 | 16 | −3.3 | −8.5 to 1.9 |
| NSA F→T | Real budget authority | no trend | 179 | 16 | 3.6 | −4.4 to 11.5 |
| NSA F→T | Real budget authority | trend | 179 | 16 | 3.3 | −31.8 to 38.5 |
| NSA F→T | Actual FTE | no trend | 179 | 16 | 0.8 | −2.8 to 4.5 |
| NSA F→T | Actual FTE | trend | 179 | 16 | −1.3 | −5.9 to 3.2 |
| SA F→S | Real budget authority | no trend | 179 | 16 | −0.9 | −8.6 to 6.7 |
| SA F→S | Real budget authority | trend | 179 | 16 | −8.6 | −32.9 to 15.6 |
| SA F→S | Actual FTE | no trend | 179 | 16 | −1.2 | −3.7 to 1.3 |
| SA F→S | Actual FTE | trend | 179 | 16 | −3.3 | −7.7 to 1.0 |
| SA F→T | Real budget authority | no trend | 179 | 16 | −2.4 | −17.0 to 12.2 |
| SA F→T | Real budget authority | trend | 179 | 16 | 4.2 | −21.3 to 29.7 |
| SA F→T | Actual FTE | no trend | 179 | 16 | −2.0 | −6.1 to 2.1 |
| SA F→T | Actual FTE | trend | 179 | 16 | −2.8 | −12.2 to 6.6 |
<!-- END FIGURE o11-fits -->

### 7.2 Fiscal years 1979 to 2025 (O12)

<!-- outcome O12 -->

O12 extends O11 to the fiscal years <!-- BEGIN FIGURE o12-first-year -->FY1979<!-- END FIGURE o12-first-year --> to <!-- BEGIN FIGURE o12-last-year -->FY2025<!-- END FIGURE o12-last-year -->.
It uses four covariates: real budget authority, real general-fund budget authority, actual direct FTE and productivity-adjusted FTE.
The outcome is the revision in percent of the month's level.
The contrast is <!-- BEGIN FIGURE o12-contrast-percent -->10%<!-- END FIGURE o12-contrast-percent --> less of the covariate.
A positive value means that leaner years had larger revisions.
The paper reports <!-- BEGIN FIGURE o12-fit-count -->32<!-- END FIGURE o12-fit-count --> fits.
The intervals below are spans over the trend and no-trend forms, in percentage points of the level.

| Series | Real budget | Real general fund | Actual FTE | Adjusted FTE |
|---|---:|---:|---:|---:|
| NSA F→S | <!-- BEGIN FIGURE o12-budget-nsa-f-s-span -->0.003 to 0.007<!-- END FIGURE o12-budget-nsa-f-s-span --> | <!-- BEGIN FIGURE o12-general-fund-nsa-f-s-span -->0.003 to 0.008<!-- END FIGURE o12-general-fund-nsa-f-s-span --> | <!-- BEGIN FIGURE o12-fte-nsa-f-s-span -->0.004 to 0.018<!-- END FIGURE o12-fte-nsa-f-s-span --> | <!-- BEGIN FIGURE o12-fte-adjusted-nsa-f-s-span -->0.003 to 0.011<!-- END FIGURE o12-fte-adjusted-nsa-f-s-span --> |
| NSA F→T | <!-- BEGIN FIGURE o12-budget-nsa-f-t-span -->0.001 to 0.011<!-- END FIGURE o12-budget-nsa-f-t-span --> | <!-- BEGIN FIGURE o12-general-fund-nsa-f-t-span -->0.003 to 0.012<!-- END FIGURE o12-general-fund-nsa-f-t-span --> | <!-- BEGIN FIGURE o12-fte-nsa-f-t-span -->0.000 to 0.025<!-- END FIGURE o12-fte-nsa-f-t-span --> | <!-- BEGIN FIGURE o12-fte-adjusted-nsa-f-t-span -->0.004 to 0.014<!-- END FIGURE o12-fte-adjusted-nsa-f-t-span --> |
| SA F→S | <!-- BEGIN FIGURE o12-budget-sa-f-s-span -->0.003 to 0.008<!-- END FIGURE o12-budget-sa-f-s-span --> | <!-- BEGIN FIGURE o12-general-fund-sa-f-s-span -->0.003 to 0.009<!-- END FIGURE o12-general-fund-sa-f-s-span --> | <!-- BEGIN FIGURE o12-fte-sa-f-s-span -->0.002 to 0.020<!-- END FIGURE o12-fte-sa-f-s-span --> | <!-- BEGIN FIGURE o12-fte-adjusted-sa-f-s-span -->0.003 to 0.012<!-- END FIGURE o12-fte-adjusted-sa-f-s-span --> |
| SA F→T | <!-- BEGIN FIGURE o12-budget-sa-f-t-span -->0.005 to 0.010<!-- END FIGURE o12-budget-sa-f-t-span --> | <!-- BEGIN FIGURE o12-general-fund-sa-f-t-span -->0.004 to 0.011<!-- END FIGURE o12-general-fund-sa-f-t-span --> | <!-- BEGIN FIGURE o12-fte-sa-f-t-span -->0.003 to 0.024<!-- END FIGURE o12-fte-sa-f-t-span --> | <!-- BEGIN FIGURE o12-fte-adjusted-sa-f-t-span -->0.004 to 0.012<!-- END FIGURE o12-fte-adjusted-sa-f-t-span --> |

<!-- BEGIN FIGURE o12-excluding-zero-count -->31<!-- END FIGURE o12-excluding-zero-count --> of the <!-- BEGIN FIGURE o12-fit-count -->32<!-- END FIGURE o12-fit-count --> intervals exclude zero.
The grading gives these rows: <!-- BEGIN FIGURE o12-tiers -->fourteen tight and two bounded rows<!-- END FIGURE o12-tiers -->.
So O12 is the exception to the bounded null.
Every point estimate has the same sign, and the association is not a cause.

The result depends on the span.
The bridge fits restrict the same covariates to the fiscal years <!-- BEGIN FIGURE o12-bridge-first-year -->FY2009<!-- END FIGURE o12-bridge-first-year --> to <!-- BEGIN FIGURE o12-last-year -->FY2025<!-- END FIGURE o12-last-year -->.
There are <!-- BEGIN FIGURE o12-bridge-count -->16<!-- END FIGURE o12-bridge-count --> bridge fits.
Stage 11 reports that they agree with O11, and their intervals include zero.
The table below gives their intervals beside the O11 intervals.

<!-- BEGIN FIGURE o12-bridge -->
| Series | Covariate | Form | O12 interval (percentage points) | O11 contrast | O11 interval (thousands) |
|---|---|---|---:|---|---:|
| NSA F→S | budget | no trend | −0.007 to 0.002 | Real budget −10% | −5.7 to 8.1 |
| NSA F→S | budget | trend | −0.031 to 0.029 | Real budget −10% | −40.9 to 40.2 |
| NSA F→S | fte | no trend | −0.009 to 0.001 | 100 fewer FTE | −3.9 to 2.6 |
| NSA F→S | fte | trend | −0.013 to 0.003 | 100 fewer FTE | −8.5 to 1.9 |
| NSA F→T | budget | no trend | −0.007 to 0.005 | Real budget −10% | −4.4 to 11.5 |
| NSA F→T | budget | trend | −0.024 to 0.028 | Real budget −10% | −31.8 to 38.5 |
| NSA F→T | fte | no trend | −0.008 to 0.004 | 100 fewer FTE | −2.8 to 4.5 |
| NSA F→T | fte | trend | −0.009 to 0.005 | 100 fewer FTE | −5.9 to 3.2 |
| SA F→S | budget | no trend | −0.008 to 0.002 | Real budget −10% | −8.6 to 6.7 |
| SA F→S | budget | trend | −0.025 to 0.011 | Real budget −10% | −32.9 to 15.6 |
| SA F→S | fte | no trend | −0.008 to 0.000 | 100 fewer FTE | −3.7 to 1.3 |
| SA F→S | fte | trend | −0.012 to 0.001 | 100 fewer FTE | −7.7 to 1.0 |
| SA F→T | budget | no trend | −0.015 to 0.005 | Real budget −10% | −17.0 to 12.2 |
| SA F→T | budget | trend | −0.016 to 0.022 | Real budget −10% | −21.3 to 29.7 |
| SA F→T | fte | no trend | −0.013 to 0.001 | 100 fewer FTE | −6.1 to 2.1 |
| SA F→T | fte | trend | −0.018 to 0.010 | 100 fewer FTE | −12.2 to 6.6 |
<!-- END FIGURE o12-bridge -->

Stage 11 lists the limits of the long span.
The covariates moved with the 2003 sample redesign, the NAICS conversion, the birth–death model, falling collection rates and recessions.
No fit controls for any of them, and the trend is only linear.
Each covariate is constant within a fiscal year, so CR1 can understate the interval.
Several definition breaks lie in the span, and no fit has a break term.
Actual FTE counts all of BLS, and CES is a small part of it.
Productivity-adjusted FTE uses nonfarm business output per hour as a stand-in for BLS's own productivity.
The revision's denominator is today's level, not the level known at the time.

Conjecture, not tested here: the long span adds early years that differ from the later ones in several ways at once.
Those years may have had both leaner budgets and larger revisions for reasons that the covariates do not capture.
The data in this paper cannot separate that reading from a funding association.

The full O12 fits are below.

<!-- BEGIN FIGURE o12-fits -->
| Series | Driver | Form | n | Clusters | Contrast | 95% interval |
|---|---|---|---:|---:|---:|---:|
| NSA F→S | Real budget authority | no trend | 534 | 46 | 0.005 | 0.003 to 0.006 |
| NSA F→S | Real budget authority | trend | 534 | 46 | 0.005 | 0.003 to 0.007 |
| NSA F→S | Actual direct FTE | no trend | 534 | 46 | 0.011 | 0.004 to 0.018 |
| NSA F→S | Actual direct FTE | trend | 534 | 46 | 0.009 | 0.005 to 0.014 |
| NSA F→S | Productivity-adjusted FTE | no trend | 534 | 46 | 0.004 | 0.003 to 0.006 |
| NSA F→S | Productivity-adjusted FTE | trend | 534 | 46 | 0.007 | 0.003 to 0.011 |
| NSA F→S | Real general-fund budget authority | no trend | 534 | 46 | 0.005 | 0.003 to 0.007 |
| NSA F→S | Real general-fund budget authority | trend | 534 | 46 | 0.006 | 0.003 to 0.008 |
| NSA F→T | Real budget authority | no trend | 533 | 46 | 0.009 | 0.007 to 0.011 |
| NSA F→T | Real budget authority | trend | 533 | 46 | 0.005 | 0.001 to 0.008 |
| NSA F→T | Actual direct FTE | no trend | 533 | 46 | 0.012 | 0.000 to 0.025 |
| NSA F→T | Actual direct FTE | trend | 533 | 46 | 0.009 | 0.003 to 0.016 |
| NSA F→T | Productivity-adjusted FTE | no trend | 533 | 46 | 0.010 | 0.008 to 0.012 |
| NSA F→T | Productivity-adjusted FTE | trend | 533 | 46 | 0.009 | 0.004 to 0.014 |
| NSA F→T | Real general-fund budget authority | no trend | 533 | 46 | 0.010 | 0.008 to 0.012 |
| NSA F→T | Real general-fund budget authority | trend | 533 | 46 | 0.006 | 0.003 to 0.010 |
| SA F→S | Real budget authority | no trend | 534 | 46 | 0.007 | 0.005 to 0.008 |
| SA F→S | Real budget authority | trend | 534 | 46 | 0.005 | 0.003 to 0.008 |
| SA F→S | Actual direct FTE | no trend | 534 | 46 | 0.011 | 0.002 to 0.020 |
| SA F→S | Actual direct FTE | trend | 534 | 46 | 0.009 | 0.004 to 0.015 |
| SA F→S | Productivity-adjusted FTE | no trend | 534 | 46 | 0.006 | 0.005 to 0.008 |
| SA F→S | Productivity-adjusted FTE | trend | 534 | 46 | 0.007 | 0.003 to 0.012 |
| SA F→S | Real general-fund budget authority | no trend | 534 | 46 | 0.007 | 0.005 to 0.009 |
| SA F→S | Real general-fund budget authority | trend | 534 | 46 | 0.006 | 0.003 to 0.008 |
| SA F→T | Real budget authority | no trend | 533 | 46 | 0.008 | 0.006 to 0.010 |
| SA F→T | Real budget authority | trend | 533 | 46 | 0.007 | 0.005 to 0.010 |
| SA F→T | Actual direct FTE | no trend | 533 | 46 | 0.014 | 0.003 to 0.024 |
| SA F→T | Actual direct FTE | trend | 533 | 46 | 0.011 | 0.006 to 0.016 |
| SA F→T | Productivity-adjusted FTE | no trend | 533 | 46 | 0.008 | 0.005 to 0.010 |
| SA F→T | Productivity-adjusted FTE | trend | 533 | 46 | 0.008 | 0.004 to 0.012 |
| SA F→T | Real general-fund budget authority | no trend | 533 | 46 | 0.008 | 0.006 to 0.011 |
| SA F→T | Real general-fund budget authority | trend | 533 | 46 | 0.007 | 0.004 to 0.010 |
<!-- END FIGURE o12-fits -->

## 8. Birth–death forecast and the benchmark

<!-- outcome O13 -->

The benchmark revision includes the error of the net birth–death forecast that the estimator adds each month.
For each April-to-March span, the paper sums the forecast in force.
It then fits two associations.

**Total private.**
The first fit regresses the private benchmark revision on the realized-minus-forecast error.
The slope is <!-- BEGIN FIGURE o13-total-private-slope -->1.11<!-- END FIGURE o13-total-private-slope -->, with an HC3 interval of <!-- BEGIN FIGURE o13-total-private-interval -->0.71 to 1.51<!-- END FIGURE o13-total-private-interval -->, over <!-- BEGIN FIGURE o13-total-private-n -->17<!-- END FIGURE o13-total-private-n --> benchmark years.
The R-squared is <!-- BEGIN FIGURE o13-total-private-r-squared -->0.61<!-- END FIGURE o13-total-private-r-squared -->.
The slope is close to one because accounting builds it in.
The benchmark revision contains the forecast error by construction.
So the closeness to one is not a finding about the model.
The variance of the revision splits into the forecast error's own variance of <!-- BEGIN FIGURE o13-variance-error -->84,853<!-- END FIGURE o13-variance-error -->, a covariance term of <!-- BEGIN FIGURE o13-variance-covariance -->18,456<!-- END FIGURE o13-variance-covariance --> and a remainder of <!-- BEGIN FIGURE o13-variance-remainder -->67,520<!-- END FIGURE o13-variance-remainder -->.
Their sum is <!-- BEGIN FIGURE o13-variance-revision -->170,829<!-- END FIGURE o13-variance-revision -->, in thousands squared.
As shares of the revision variance, they are <!-- BEGIN FIGURE o13-variance-error-share -->0.50<!-- END FIGURE o13-variance-error-share -->, <!-- BEGIN FIGURE o13-variance-covariance-share -->0.11<!-- END FIGURE o13-variance-covariance-share --> and <!-- BEGIN FIGURE o13-variance-remainder-share -->0.40<!-- END FIGURE o13-variance-remainder-share -->, which add to <!-- BEGIN FIGURE o13-variance-revision-share -->1.00<!-- END FIGURE o13-variance-revision-share -->.
This slope has no row in the headline table.

**Supersector proxy.**
BLS publishes no realized birth–death value by supersector.
So the second fit uses the size of the forecast as its proxy, and never calls it the forecast's error.
Its covariate is the forecast, per <!-- BEGIN FIGURE o13-forecast-unit -->100<!-- END FIGURE o13-forecast-unit --> thousand jobs.
The primary fit has <!-- BEGIN FIGURE o13-proxy-primary-n -->220<!-- END FIGURE o13-proxy-primary-n --> supersector-year rows in <!-- BEGIN FIGURE o13-proxy-primary-clusters -->22<!-- END FIGURE o13-proxy-primary-clusters --> clusters.
Its coefficient is <!-- BEGIN FIGURE o13-proxy-primary-theta -->−55.04<!-- END FIGURE o13-proxy-primary-theta -->, with an interval of <!-- BEGIN FIGURE o13-proxy-primary-interval -->−126.87 to 16.79<!-- END FIGURE o13-proxy-primary-interval -->.
The secondary fit has <!-- BEGIN FIGURE o13-proxy-secondary-n -->220<!-- END FIGURE o13-proxy-secondary-n --> rows in <!-- BEGIN FIGURE o13-proxy-secondary-clusters -->22<!-- END FIGURE o13-proxy-secondary-clusters --> clusters.
Its coefficient is <!-- BEGIN FIGURE o13-proxy-secondary-theta -->−36.31<!-- END FIGURE o13-proxy-secondary-theta -->, with an interval of <!-- BEGIN FIGURE o13-proxy-secondary-interval -->−100.82 to 28.20<!-- END FIGURE o13-proxy-secondary-interval -->.
Both intervals contain zero.
The grading gives this row: <!-- BEGIN FIGURE o13-tiers -->one uninformative row<!-- END FIGURE o13-tiers -->.
So the data cannot say whether a larger forecast goes with a larger or smaller benchmark revision.

## 9. Sample coverage

<!-- outcome O14 -->

O14 asks whether revisions are larger where and when the sample is thinner.
The outcome is the absolute revision in percent of the sector's first-print level.
The primary fits are within supersectors.
A sector's coverage or RSE enters as a deviation from its own level, in a trend form and a benchmark-year form.
Errors cluster by benchmark year.
The two RSE regimes are never spliced.

The coverage contrast is <!-- BEGIN FIGURE o14-coverage-unit -->10<!-- END FIGURE o14-coverage-unit --> points less coverage.
The RSE contrasts are <!-- BEGIN FIGURE o14-rse-level-unit -->0.1<!-- END FIGURE o14-rse-level-unit --> points more RSE of the level in the first regime, and <!-- BEGIN FIGURE o14-rse-change-unit -->0.1<!-- END FIGURE o14-rse-change-unit --> points more RSE of the one-month change in the second.
The spans below are in percentage points of the level.
The coverage column is for less coverage, so its sign is the reverse of the fit tables, which give each contrast per more coverage.
The RSE columns are for more RSE.

| Series | Coverage (less) | RSE, level (more) | RSE, change (more) |
|---|---:|---:|---:|
| NSA F→S | <!-- BEGIN FIGURE o14-coverage-nsa-f-s-span -->−0.032 to 0.034<!-- END FIGURE o14-coverage-nsa-f-s-span --> | <!-- BEGIN FIGURE o14-rse-level-nsa-f-s-span -->0.002 to 0.012<!-- END FIGURE o14-rse-level-nsa-f-s-span --> | <!-- BEGIN FIGURE o14-rse-change-nsa-f-s-span -->−0.007 to 0.017<!-- END FIGURE o14-rse-change-nsa-f-s-span --> |
| NSA F→T | <!-- BEGIN FIGURE o14-coverage-nsa-f-t-span -->−0.034 to 0.035<!-- END FIGURE o14-coverage-nsa-f-t-span --> | <!-- BEGIN FIGURE o14-rse-level-nsa-f-t-span -->−0.003 to 0.013<!-- END FIGURE o14-rse-level-nsa-f-t-span --> | <!-- BEGIN FIGURE o14-rse-change-nsa-f-t-span -->−0.006 to 0.019<!-- END FIGURE o14-rse-change-nsa-f-t-span --> |
| SA F→S | <!-- BEGIN FIGURE o14-coverage-sa-f-s-span -->−0.019 to 0.026<!-- END FIGURE o14-coverage-sa-f-s-span --> | <!-- BEGIN FIGURE o14-rse-level-sa-f-s-span -->0.002 to 0.009<!-- END FIGURE o14-rse-level-sa-f-s-span --> | <!-- BEGIN FIGURE o14-rse-change-sa-f-s-span -->−0.002 to 0.009<!-- END FIGURE o14-rse-change-sa-f-s-span --> |
| SA F→T | <!-- BEGIN FIGURE o14-coverage-sa-f-t-span -->−0.022 to 0.051<!-- END FIGURE o14-coverage-sa-f-t-span --> | <!-- BEGIN FIGURE o14-rse-level-sa-f-t-span -->0.006 to 0.015<!-- END FIGURE o14-rse-level-sa-f-t-span --> | <!-- BEGIN FIGURE o14-rse-change-sa-f-t-span -->0.001 to 0.013<!-- END FIGURE o14-rse-change-sa-f-t-span --> |

The grading gives these rows: <!-- BEGIN FIGURE o14-tiers -->eleven tight and one bounded rows<!-- END FIGURE o14-tiers -->.
The data detect no within-sector link of coverage to revision size.
Some RSE spans exclude zero, with a higher RSE going with larger revisions.
Each RSE regime has few benchmark years as clusters, so CR1 errors can understate the interval.
Stage 6 reports that the level-RSE link rests on one supersector, mining and logging.
Stage 6 also reports a refit of the change-RSE fits without the benchmark-affected months, in which the SA F→T row does not hold.
Stage 6 notes that part of the RSE link is built in.
The paper does not read it as a cause.

The within-sector fits are below.
Across-sector fits are in the appendix.
They are confounded by sector, so the paper does not use them in the headline table.

<!-- BEGIN FIGURE o14-within-fits -->
| Series | Covariate | Form | n | Clusters | Contrast | 95% interval |
|---|---|---|---:|---:|---:|---:|
| NSA F→S | Sample coverage (per 10 points more) | trend | 2,563 | 21 | −0.011 | −0.034 to 0.012 |
| NSA F→S | Sample coverage (per 10 points more) | year | 2,563 | 21 | 0.010 | −0.012 to 0.032 |
| NSA F→T | Sample coverage (per 10 points more) | trend | 2,552 | 21 | −0.014 | −0.035 to 0.008 |
| NSA F→T | Sample coverage (per 10 points more) | year | 2,552 | 21 | 0.010 | −0.013 to 0.034 |
| SA F→S | Sample coverage (per 10 points more) | trend | 2,563 | 21 | −0.008 | −0.026 to 0.009 |
| SA F→S | Sample coverage (per 10 points more) | year | 2,563 | 21 | 0.005 | −0.009 to 0.019 |
| SA F→T | Sample coverage (per 10 points more) | trend | 2,552 | 21 | −0.024 | −0.051 to 0.004 |
| SA F→T | Sample coverage (per 10 points more) | year | 2,552 | 21 | 0.000 | −0.022 to 0.022 |
| NSA F→S | RSE, one-month change (2018–2025) (per 0.1 points more) | trend | 748 | 7 | 0.005 | −0.005 to 0.015 |
| NSA F→S | RSE, one-month change (2018–2025) (per 0.1 points more) | year | 748 | 7 | 0.005 | −0.007 to 0.017 |
| NSA F→T | RSE, one-month change (2018–2025) (per 0.1 points more) | trend | 737 | 7 | 0.006 | −0.004 to 0.017 |
| NSA F→T | RSE, one-month change (2018–2025) (per 0.1 points more) | year | 737 | 7 | 0.006 | −0.006 to 0.019 |
| SA F→S | RSE, one-month change (2018–2025) (per 0.1 points more) | trend | 748 | 7 | 0.003 | −0.002 to 0.009 |
| SA F→S | RSE, one-month change (2018–2025) (per 0.1 points more) | year | 748 | 7 | 0.003 | −0.002 to 0.009 |
| SA F→T | RSE, one-month change (2018–2025) (per 0.1 points more) | trend | 737 | 7 | 0.007 | 0.001 to 0.013 |
| SA F→T | RSE, one-month change (2018–2025) (per 0.1 points more) | year | 737 | 7 | 0.007 | 0.002 to 0.013 |
| NSA F→S | RSE, level (2003–2009) (per 0.1 points more) | trend | 830 | 7 | 0.007 | 0.002 to 0.012 |
| NSA F→S | RSE, level (2003–2009) (per 0.1 points more) | year | 830 | 7 | 0.007 | 0.002 to 0.012 |
| NSA F→T | RSE, level (2003–2009) (per 0.1 points more) | trend | 830 | 7 | 0.005 | −0.003 to 0.013 |
| NSA F→T | RSE, level (2003–2009) (per 0.1 points more) | year | 830 | 7 | 0.005 | −0.003 to 0.013 |
| SA F→S | RSE, level (2003–2009) (per 0.1 points more) | trend | 830 | 7 | 0.006 | 0.002 to 0.009 |
| SA F→S | RSE, level (2003–2009) (per 0.1 points more) | year | 830 | 7 | 0.005 | 0.002 to 0.009 |
| SA F→T | RSE, level (2003–2009) (per 0.1 points more) | trend | 830 | 7 | 0.011 | 0.007 to 0.015 |
| SA F→T | RSE, level (2003–2009) (per 0.1 points more) | year | 830 | 7 | 0.010 | 0.006 to 0.014 |
<!-- END FIGURE o14-within-fits -->

## 10. Limits

- Every result is an association in an OLS fit or a posterior under one model. No result is causal.
- The covariates of O11, O12 and O14 vary by year, so the number of independent years is small. CR1 errors can understate the interval.
- The grading depends on the mean absolute revision of each row's own sample. A different sample gives a different denominator.
- Public data lack respondent-level reports, internal staffing and the true birth–death error by supersector.
- The first-closing window rests on the owner's rule (owner, 2026-11-17).
- Collection rates, response rates and window length are easy to confuse. The paper uses collection rates only.
- The paper does not model interactions. A separate exploratory note, `specs/findings/exploratory-interactions.md`, found no robust interaction.
- Work deferred beyond this paper includes a second scale-model fit and a Gamma cross-check.

## 11. Appendix

### 11.1 Across-sector fits for O14

These fits compare supersectors with one another.
Supersectors differ in size, industry and revision history, so these fits are confounded by sector.
They are secondary.
The paper reports <!-- BEGIN FIGURE o14-across-fit-count -->24<!-- END FIGURE o14-across-fit-count --> of them and reads none as an effect of the sample.

<!-- BEGIN FIGURE o14-across-fits -->
| Series | Covariate | Form | n | Clusters | Contrast | 95% interval |
|---|---|---|---:|---:|---:|---:|
| NSA F→S | Sample coverage (per 10 points more) | trend | 2,563 | 21 | 0.004 | 0.002 to 0.006 |
| NSA F→S | Sample coverage (per 10 points more) | year | 2,563 | 21 | 0.004 | 0.002 to 0.006 |
| NSA F→T | Sample coverage (per 10 points more) | trend | 2,552 | 21 | 0.004 | 0.001 to 0.007 |
| NSA F→T | Sample coverage (per 10 points more) | year | 2,552 | 21 | 0.004 | 0.002 to 0.007 |
| SA F→S | Sample coverage (per 10 points more) | trend | 2,563 | 21 | −0.001 | −0.003 to 0.000 |
| SA F→S | Sample coverage (per 10 points more) | year | 2,563 | 21 | −0.001 | −0.002 to 0.000 |
| SA F→T | Sample coverage (per 10 points more) | trend | 2,552 | 21 | −0.003 | −0.005 to 0.000 |
| SA F→T | Sample coverage (per 10 points more) | year | 2,552 | 21 | −0.002 | −0.005 to 0.000 |
| NSA F→S | RSE, one-month change (2018–2025) (per 0.1 points more) | trend | 748 | 7 | 0.009 | 0.005 to 0.013 |
| NSA F→S | RSE, one-month change (2018–2025) (per 0.1 points more) | year | 748 | 7 | 0.009 | 0.005 to 0.013 |
| NSA F→T | RSE, one-month change (2018–2025) (per 0.1 points more) | trend | 737 | 7 | 0.010 | 0.005 to 0.014 |
| NSA F→T | RSE, one-month change (2018–2025) (per 0.1 points more) | year | 737 | 7 | 0.010 | 0.006 to 0.014 |
| SA F→S | RSE, one-month change (2018–2025) (per 0.1 points more) | trend | 748 | 7 | 0.008 | 0.005 to 0.010 |
| SA F→S | RSE, one-month change (2018–2025) (per 0.1 points more) | year | 748 | 7 | 0.008 | 0.006 to 0.010 |
| SA F→T | RSE, one-month change (2018–2025) (per 0.1 points more) | trend | 737 | 7 | 0.008 | 0.006 to 0.010 |
| SA F→T | RSE, one-month change (2018–2025) (per 0.1 points more) | year | 737 | 7 | 0.008 | 0.007 to 0.010 |
| NSA F→S | RSE, level (2003–2009) (per 0.1 points more) | trend | 830 | 7 | 0.008 | 0.005 to 0.012 |
| NSA F→S | RSE, level (2003–2009) (per 0.1 points more) | year | 830 | 7 | 0.008 | 0.005 to 0.012 |
| NSA F→T | RSE, level (2003–2009) (per 0.1 points more) | trend | 830 | 7 | 0.008 | 0.005 to 0.012 |
| NSA F→T | RSE, level (2003–2009) (per 0.1 points more) | year | 830 | 7 | 0.008 | 0.005 to 0.012 |
| SA F→S | RSE, level (2003–2009) (per 0.1 points more) | trend | 830 | 7 | 0.007 | 0.004 to 0.009 |
| SA F→S | RSE, level (2003–2009) (per 0.1 points more) | year | 830 | 7 | 0.007 | 0.004 to 0.009 |
| SA F→T | RSE, level (2003–2009) (per 0.1 points more) | trend | 830 | 7 | 0.009 | 0.005 to 0.013 |
| SA F→T | RSE, level (2003–2009) (per 0.1 points more) | year | 830 | 7 | 0.009 | 0.005 to 0.013 |
<!-- END FIGURE o14-across-fits -->

### 11.2 Fit counts

The paper's within-sector O14 table holds <!-- BEGIN FIGURE o14-within-fit-count -->24<!-- END FIGURE o14-within-fit-count --> fits.

## 12. References

Each entry gives the authors, the year and the address that the project's review records.

- Abeln, B., and Jacobs, J. 2022. https://doi.org/10.1007/s41549-022-00071-z
- Aruoba, S. B. 2008. https://doi.org/10.1111/j.1538-4616.2008.00115.x
- Clausen, J. 2011. https://www.bls.gov/osmr/research-papers/2011/st110020.htm
- Clements, M. P., and Galvão, A. B. 2023. https://doi.org/10.1002/jae.2944
- Dixon, J., and Tucker, C. 2016. https://www.bls.gov/osmr/research-papers/2016/st160080.htm
- Faust, J., Rogers, J. H., and Wright, J. H. 2005. https://doi.org/10.1353/mcb.2005.0029
- Hudson, J., Mercurio, M., and Kropf, J. 2022. https://doi.org/10.21916/mlr.2022.14
- Huff, L., and Gershunskaya, J. 2009. https://www.bls.gov/osmr/research-papers/2009/st090050.htm
- Jacobs, J. P. A. M., and van Norden, S. 2011. https://doi.org/10.1016/j.jeconom.2010.04.010
- Kelter, L. 2016. https://doi.org/10.21916/mlr.2016.35
- Leduc, S., Oliveira, L., and Paulson, A. 2025. https://www.frbsf.org/research-and-insights/publications/economic-letter/2025/03/do-low-survey-response-rates-threaten-data-dependence/
- Mankiw, N. G., and Shapiro, M. D. 1986. https://doi.org/10.3386/w1939
- Neumark, D., and Wascher, W. 1991. https://doi.org/10.1080/07350015.1991.10509845
- Robertson, J. 2013. https://www.bls.gov/osmr/research-papers/2013/ec130070.htm
- Wright, J. H. 2013. https://doi.org/10.1353/eca.2013.0017

The full bibliography, with evidence labels, is in [the literature review](../ces-revisions-review.md).
