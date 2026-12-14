# Stage 6: revision size and sample coverage — Design Spec

> For agentic workers: REQUIRED NEXT SKILL: writing-plans. This spec is one plan.

Status: COMPLETE (2026-12-14), implemented by plan 19 (`specs/plans/completed/19-ces-revision-drivers-stage-6.md`). Approved design, 2026-12-14 (owner). Builder check run on 2026-12-14.\
Source: Stage 6 of `specs/ces-revision-drivers-roadmap.md` (outcome O14), brainstormed on 2026-12-14.\
Owner decisions: the ones in [Decisions](#decisions), all of 2026-12-14. Every other choice is marked "my call".

## Intent

O14 asks whether CES revisions are larger where and when the sample is thinner. "Thinner" has two published measures:

- **Coverage.** CES Table 1 gives, for each supersector, the employees in active sample reports as a share of benchmark employment, for each March. It is a proxy for usable linked coverage, not the matched sample that the estimator uses (`COVERAGE_NOTE` in `ces_revisions.annual.sample`).
- **Relative standard error (RSE).** BLS's design-based estimate of sampling error, by supersector.

The answer has two readings, and both are reported:

1. **Within a sector (primary).** When a supersector's coverage falls below its own usual level, do its revisions grow?
2. **Across sectors (secondary).** Do supersectors with thinner samples revise more?

Coverage barely moves within a sector, so the within reading mostly bounds the effect. The findings state how large an effect the data rule out, as Stage 4's findings do.

## Background

### What is on disk

Counted from the builds on 2026-12-14.

- **`data/annual/panel/sample_panel.parquet`** (288 rows, plan 6). One row for each benchmark year 2002–2025 and each of 12 sectors (`00`, the 10 private supersectors, and `90`). `reference_month` is March of the benchmark year. The table is published the next February (`publication_date`, `observable_at`).
  - `coverage_percent` is published for every year but 2012, which is an `archive_gap`.
  - `rse_value` has two regimes, with nothing in between. In 2002–2009, `rse_measure = level` and `rse_closing = first_closing`, with no value for government (`90`). In 2010–2015, nothing is published. In 2016–2025, `rse_measure = one_month_change` and `rse_closing = not_stated`. `rse_definition_break` flags the change. RSE values are rounded to 0.1 percent.
  - In 2016 and 2017 the archived table gives the one-month-change RSE for total nonfarm (`00`) and government (`90`) only. The 10 private supersectors have it from 2018 (builder check, 2026-12-14, against `data/annual/raw/internet-archive/rse-change/rse-change-2016.htm`).
- **`data/panel/stage_changes.parquet`** (plan 5). Same-release changes from BLS's vintage files (`source = cesvinall`) for the 12 sectors, SA and NSA, at stages F, S, T, M and B, from 2003-05. A row is usable only when `status = observed`. The observed F, S and T rows end at the vintage frontier: F at 2026-01, S at 2025-12, T at 2025-11.
- **`data/panel/panel.parquet`** (plan 5). The `cesvinall` rows with `measure = level` hold each sector's employment level at each stage, from 2003-05.
- **`data/panel/collection_days.parquet`** (Stage 1). The lapse flag of each release.

The revision table (`cesnaicsrev`), which Stages 1, 4 and 9 used, holds total nonfarm only. So the supersector revisions must come from the vintage files. `revision_reconciliation.parquet` already compares the two sources for total nonfarm.

### How much coverage moves (2026-12-14, coverage only)

Across the 11 supersectors and 24 years, coverage has a standard deviation of 15.9 points. Its standard deviation within a sector is 2.8 points. Government runs 63–76%, other services 6–8%, construction 8–13%. Part of the within-sector movement is shared: the mean across sectors falls from about 28% (2004) to about 22% (2025). No revision was joined to coverage or RSE before this spec was written.

## Goals

1. Build a month-by-supersector sample of scaled absolute F→S and F→T revisions, SA and NSA, each joined to its benchmark year's coverage and RSE.
2. Fit the within-sector and the across-sector associations for coverage and for RSE in each of its two regimes, each in two forms (D3).
3. Report, for each supersector and benchmark year, the mean absolute revision beside coverage and RSE, with the RSE regimes and the missing 2012 table marked.
4. Write `specs/ces-revision-drivers-stage-6-findings.md` from generated tables, with a report command that regenerates them.
5. Record the sessions used and the measured cost.

## Non-goals

- The matched sample that the estimator uses. BLS declined on 2026-09-14 to share matched-sample counts (`specs/deferred_items.md`, BLS request, retired 2026-11-16).
- One RSE series across 2002–2025. The two regimes measure different things, so neither is rescaled into the other.
- The S→T, T→B and benchmark transitions.
- A Bayesian fit. O7's joint model covers drivers of revision variance, on Lambda.
- Point-in-time awareness: which table a forecaster could have seen at each release. O8 owns it.
- Any change to the annual or vintage builds or to the committed sources.

## Anti-goals

- Joining a revision to coverage or RSE, or looking at any association, before this spec is committed. Changing a rule after the data are seen.
- Reading the across-sector reading as the effect of coverage. Sector traits confound it, so it is labeled secondary and descriptive.
- Reading RSE as an independent driver. It is BLS's own estimate of sampling error, so some link to revision size is expected by construction. F→S revisions come mostly from late reporters, which RSE does not measure.
- Reading either association as causal.

## Constraints

- **Offline.** Every input is built. The stage fetches nothing.
- **No model run.** OLS only, so the roadmap's Where models run line sends nothing to Lambda.
- **Naming.** In this repository "Stage 6" also names the parked roadmap's pilot (`docs/runs/stage-6/`, `ces_revisions.pilot`). Committed text outside `specs/` names this work by O14 or by its findings file. No module, script, function or directory name contains `stage6` or `stage_6`. This follows plans 16 and 18.
- **Tests and style.** New tests are hermetic and unmarked, on small synthetic frames. The gate is `uv run pytest -m "not slow and not network"`. `uv run ruff check` and `uv run ruff format --check` pass. Markdown in `specs/` follows CLAUDE.md's GitHub-renderable rules.

## Approaches

- **A. A monthly fit with a sector-year covariate (chosen, D2).** Each month's scaled absolute revision is regressed on its sector's coverage or RSE for that benchmark year, with calendar-month effects and Stage 1's 5-week control. The within reading adds supersector effects. It runs in Stage 4's two forms, a linear trend and year effects. This reuses `ols_clustered` and Stage 4's layout. The answer reads in percent of employment per 10 points of coverage. The monthly rows add precision about the noise, not variation in coverage.
- **B. Sector-year means.** About 250 cells, with the log of the mean absolute revision regressed on coverage with supersector effects. It is simpler, but it drops the calendar-month and 5-week controls that Stage 1 found matter, and the log form makes the units harder to state. Rejected.
- **C. A Bayesian hierarchical fit.** Rejected: a model run on Lambda, and O7's place.

## Decisions

All by the owner on 2026-12-14.

- **D1 — Readings.** Both readings are reported. The within-sector reading leads.
- **D2 — Approach.** Approach A.
- **D3 — Forms.** Each fit runs once with a linear trend and once with benchmark-year effects. This was part of approach A as the owner chose it. It differs from Stage 4, whose two forms were no trend and a trend (`FORMS` in `ces_revisions.funding_staffing`), because Stage 4 had one covariate value per year, which year effects would absorb. Here the year effects are Stage 5's primary form: they remove the fall in coverage shared by all supersectors, so the year-form slope rests only on each sector's departure from that year's mean. The findings report the span of the two forms' intervals as what the data rule out (my call, from Stage 4's `ruled_out`).
- **D4 — Clustering.** Errors cluster by benchmark year, with the sector-year-clustered interval as a secondary column. This replaces the sector-year clustering of approach A as first sketched (see [Fit](#fit)).
- **D5 — Benchmark months.** The February benchmark release supplies December's S estimate and November's T estimate. So December's F→S revision, and November's and December's F→T revisions, carry part of the annual re-level to the benchmark, and for SA the new seasonal factors. They stay in the main fits, as in Stages 1, 4 and 9. A check refits each within fit without them (see [Fit](#fit)).

## Design

### The revision sample (my call)

For each supersector s (the 10 private supersectors and `90`), seasonal status and reference month t:

```math
r_{s,t} = 100 \cdot \frac{\lvert c^{L}_{s,t} - c^{F}_{s,t} \rvert}{E^{F}_{s,t}}
```

- `c^F` is the first-print change and `c^L` the change at stage S (F→S) or T (F→T), from `stage_changes.parquet`, both with `status = observed`.
- `E^F` is the sector's employment level in the first-print release, from the `cesvinall` level rows of `panel.parquet`, same seasonal status. The month's own level is the denominator, not `benchmark_employment_thousands` from Table 1, which is also coverage's denominator and would build a link into the fit (advisor, 2026-12-14).
- `r` is the revision in percent of the sector's employment. It makes construction and government comparable.
- Months: 2003-05 to the observed frontier. `DROPPED_MONTHS` (2025-09, 2025-10) are dropped as in Stage 1. Lapse-delayed months and the pandemic months (`PANDEMIC_MONTHS`, 2020-03 to 2021-12) leave the main sample and get their own table rows, as in Stage 4.
- Total nonfarm (`00`) appears in the tables only, never in a pooled fit.

### Benchmark year of a month (my call)

Reference month t takes the table of benchmark year b when t falls from April of b to March of b + 1. This is Stage 5's span, shifted to start at the table's own March. So the table describes the sample at the start of the span it covers.

- The 2012 table is missing, so April 2012 to March 2013 has no coverage. Those months leave the coverage fits and are marked in the tables.
- 2003-05 to 2004-03 take the 2003 table. The 2002 table is not used.
- The 2025 table covers April 2025 onward. No month after the frontier enters.
- Months with no table never get a carried-forward value.

The rule is not a real-time rule. The table is published about 11 months after its March. O8 owns which table a forecaster could see.

### Samples by covariate

| Covariate | Benchmark years | Supersectors | Reading |
|---|---|---|---|
| Coverage | 2003–2011, 2013–2019, 2021–2025 (21) | 11 | within and across |
| RSE, level (first closing) | 2003–2009 (7) | 10 (no `90`) | within and across |
| RSE, one-month change | 2018–2019, 2021–2025 (7) | 11 | within and across |

Benchmark year 2020 (April 2020 to March 2021) lies wholly inside the pandemic months, so it leaves every main fit. Benchmark year 2021 keeps January to March 2022 only. The one-month-change regime starts at 2018 because 2016 and 2017 have no private supersector values (my call). Government's 2016–2017 values appear in the tables only.

### Fit

```math
r_{s,t} = \alpha_s + \beta\, x_{s,b(t)} + \mu_{m(t)} + \delta\, w_t + \tau(b) + \varepsilon_{s,t}
```

- `x` is coverage (percent) or RSE (percent). `m(t)` is the calendar month, with 11 dummies. `w_t` is Stage 1's 5-week indicator (`five_week_interval`).
- `τ(b)` is a linear trend in the benchmark year (trend form) or benchmark-year effects (year form), per D3.
- **Within reading:** supersector effects `α_s`. **Across reading:** a single intercept in place of `α_s`, labeled secondary.
- One fit for each covariate, seasonal status (SA, NSA), transition (F→S, F→T), form and reading: 3 × 2 × 2 × 2 × 2 = 48 fits.
- **Benchmark-month check (D5).** Each of the 24 within fits is refit without its benchmark-affected months: December for F→S, November and December for F→T. That is 24 more fits. The table shows each beside its main fit. The months are identified by rule from the reference month, and checked against `stage_changes.parquet`: the later estimate of each such month comes from a release whose `release_month` is January.
- **Errors (D4).** CR1, clustered by benchmark year (`ols_clustered` in `ces_revisions.collection_window`). This allows for shocks common to all supersectors in a month and for serial correlation within a span. Clustering by sector-year would treat both as independent and give intervals that are too narrow. Clustering by supersector gives only 11 clusters. G is 21, 7 and 7 for the three covariates, and 95% intervals use t on G − 1 degrees of freedom. Both RSE fits are labeled as having few clusters. A secondary column gives the sector-year-clustered interval beside each, labeled as optimistic.
- **Contrasts.** Coverage: the change in `r` per 10 points. RSE: per 0.1 percentage point, the rounding unit of the published value.
- **Leave one out (my call).** Each within fit is refit without each benchmark year in turn and without each supersector in turn. The tables report the smallest and largest contrast and the year or supersector whose removal moves it most. This shows fragility. It does not bound the answer.

### Checks before any fit

Each is a function with a hermetic test on a synthetic frame. The report command runs each on the real data and stops with a message if one fails.

1. Each month and sector in the revision sample has exactly one F level, one F change and one later change for each seasonal status and transition.
2. The 2012 coverage is null for every sector, and every other benchmark year has coverage for all 12 sectors.
3. RSE is non-null exactly in its two regimes, except government in the level regime and the private supersectors in 2016 and 2017.
4. Every month in a fit has exactly one benchmark year by the span rule.

### Tables

All are generated.

1. **By supersector and benchmark year** (the Exit's table). For each of the 12 sectors and each benchmark year 2003–2025: the mean scaled absolute F→S and F→T revision, SA and NSA, the month count, coverage, RSE with its regime, and marks for the 2012 gap, the RSE regime break and the 2010–2015 RSE gap.
2. **Within-sector fits.** The 24 primary fits: contrast, standard error, 95% interval, n, G, and the sector-year-clustered interval.
3. **What the data rule out.** For each covariate, status and transition, the span of the two forms' within intervals.
4. **Across-sector fits.** The 24 secondary fits, labeled secondary.
5. **Leave one out.** The year and supersector refits of the within fits.
6. **Benchmark-month check.** Each within fit beside its refit without the benchmark-affected months.
7. **Apart.** The pandemic and lapse-delayed months: mean scaled absolute revision by supersector and transition, with coverage.

### Findings file and report command

`specs/ces-revision-drivers-stage-6-findings.md` follows the Stage 4 findings' layout: Question, Answer, Data and sources, Results, Limits, Measured cost. The report command (offline) runs the checks, then writes every table into `<!-- BEGIN GENERATED … -->` blocks with `archive_inventory.replace_generated`. The prose is written by hand from the tables.

The Limits section states at least these:

- Coverage moves about 2.8 points within a sector, so the within fit bounds the effect and cannot find a small one.
- Coverage is an active-report proxy, not the matched sample.
- RSE is a model of sampling error, so a link to revisions is partly built in. Its two regimes measure different things, and 2010–2015 has none.
- RSE values are rounded to 0.1 percent, which is coarse beside their within-sector range.
- The 2012 table is missing, and the span rule assigns each month by its own position, not by what was published by its release.
- The across reading is confounded by sector traits.
- The benchmark-affected months carry part of the benchmark re-level (D5). The check shows how much they move each slope.
- The association is not causal.

Measured cost: the wall time of the report run, measured as Stage 1 measured it, and the sessions used.

## Sequence

1. The revision sample, the span rule and the four checks, test first.
2. The 48 fits, the 24 benchmark-month refits and the leave-one-out refits, test first on synthetic frames.
3. The report command and the findings file.
4. The measured cost and the whole-branch review.

## Left to the builder

- Module and script names, within the naming constraint. For example `ces_revisions.sample_coverage` and `scripts/sample_coverage.py report`.
- Table column order and labels, within [Tables](#tables).
- How to share code with `ces_revisions.funding_staffing`, which fits the same two forms.
- The plan's process: how many reviewers, and whether to dispatch subagents.

## Rollout

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 6 — on plan completion, tick the stage and
> re-validate later stages against what shipped.
