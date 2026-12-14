# Stage 5: birth–death forecast error and benchmark revisions — Design Spec

> For agentic workers: REQUIRED NEXT SKILL: writing-plans. This spec is one plan.

Status: COMPLETE (2026-12-13), implemented by plan 18 (`specs/plans/completed/18-ces-revision-drivers-stage-5.md`). Approved design, 2026-12-13 (owner).\
Source: Stage 5 of `specs/ces-revision-drivers-roadmap.md` (outcome O13), brainstormed on 2026-12-13.\
Owner decisions: the ones in [Decisions](#decisions), all of 2026-12-13. Every other choice is marked "my call".

## Intent

O13 asks how the error of the CES net birth–death forecast relates to the benchmark revision. The benchmark revision is the gap, at each March, between the QCEW-based benchmark level and the sample-based CES estimate. The birth–death forecast stands in for employment at new firms and closed firms, which the sample cannot see. When the forecast misses, the estimate drifts away from the universe count until the next benchmark corrects it.

So Stage 5 answers two questions:

1. **Total private, 2009–2025.** How much of each year's benchmark revision is the birth–death forecast error, and how much is everything else? BLS publishes the realized net birth–death residual beside its forecast for each April–March span. This is the only true forecast error on record.
2. **Supersectors, 2004–2025.** BLS publishes no realized birth–death value by supersector. So, as a labeled proxy, do supersectors with larger birth–death forecasts get more downward benchmark revisions? This measures how the forecast's size relates to the revision, not the forecast's error.

The answer is a slope with an interval, read against a known baseline, beside yearly tables that mark the four method-change dates the owner chose.

## Background

### What is on disk

Both inputs are built by `scripts/annual_sources.py build` (plan 6) into the gitignored `data/annual/panel/`. Counted from that build on 2026-12-13:

- **`birth_death.parquet`, `series_kind = forecast_vs_realized`** (1,326 rows). From the benchmark articles of 2009–2025, keyed in `data/annual/raw/manual/birth-death-annual-cells.csv`. Each benchmark year has the April-to-March total (`frequency = annual`) and the 12 months (`monthly`), each with `forecast`, `realized` and `realized_minus_forecast`. The only sector is `00`, which here is total private, plus government (`90`) as a structural zero from `manual/birth-death-rules.csv`.
- **`birth_death.parquet`, `series_kind = published_schedule`** (5,748 rows). The forecasts BLS used, by supersector (12 codes: `00`, the 10 private supersectors and `90` at zero), from the historical and current birth–death pages. Each `benchmark_year` b has a `post_benchmark` table for April–December of year b and a `preliminary` table for January–December of year b + 1. They run from 2003-04 to 2026-08.
- **`benchmarks.parquet`** (327 rows). One `anchor` row for total nonfarm for each benchmark year 1979–2025 (Table 5 of the CES technical notes, `final`), with preliminary rows from 2009 to 2026. One `sector_contribution` row for each of the 11 supersectors, government included, for 2003–2025, from Table 2 of each benchmark article. All values are NSA and in thousands.

### Checks already run (2026-12-13)

- **The used forecast reproduces the article.** Take the forecast in force for each month: the `post_benchmark` value for April–December where one exists, else the `preliminary` value. Sum it over a benchmark year's April-to-March span for sector `00`. It equals the article's annual `forecast` exactly for 2011–2025. For 2009 it gives 717 against the article's 711, and for 2010 336 against 331.
- **The sector contributions sum to the article total.** For every year 2003–2025 the 11 contributions sum to the article's total nonfarm revision. That matches the Table 5 anchor in every year but two: 2019 (−505 from the article, −489 from Table 5) and 2025 (−862 against −861, flagged `unexplained` in the panel).
- **The 2011 article contradicts itself.** Its Exhibit 6 gives actual 437 and forecast 427, a difference of +10, and the keyed cells match that table. Its prose says that the actual residual "was approximately 12,000 below the forecasted amount". The `birth_death_forecast_vs_realized` row of `docs/ces-revisions-review.md` quotes the prose. Every other year's table total matches the prose that the review quotes.

### Method-change dates (Req 11, amended 2026-12-13)

The roadmap's Req 11 line gives four dates: quarterly forecasts from the January 2011 estimates, the pandemic modification from the final March 2020 estimate, current sample information in the post-benchmark forecasts from the 2024 benchmark, and current sample information in the first preliminary estimates from January 2026. Benchmark year b covers April of b − 1 to March of b. So 2011-01 falls inside the 2011 span, 2020-03 is the last month of the 2020 span, and the 2024 benchmark's post-benchmark forecasts start in April 2024, the first month of the 2025 span. January 2026 falls in the 2026 span, which has only a preliminary benchmark (−79) and no realized birth–death value yet.

## Goals

1. Build the total-private sample, 2009–2025, and fit the benchmark revision on the forecast error (D2).
2. Build the supersector proxy sample, 2004–2025, and fit the benchmark revision on the forecast size (D1).
3. Mark the four method-change dates in every yearly table, and refit leaving out each regime (D3).
4. Write `specs/ces-revision-drivers-stage-5-findings.md` from generated tables, with a report command that regenerates them.
5. Record the sessions used and the measured cost.

## Non-goals

- A realized birth–death value or a forecast error by supersector. No BLS source gives one (D1).
- Regime coefficients or interactions. The regimes hold 1 to 9 points each (D3).
- The F→S and S→T transitions. The forecast is fixed across the three monthly closings (old spec, Req 11), so its error enters only at the benchmark.
- Benchmark years before 2004, the first April–March span that the published schedules cover.
- A Bayesian fit. The joint model of O7 covers it, on Lambda.
- Any change to `docs/ces-revisions-review.md` (Stage 7 owns it), to the committed sources in `data/annual/raw/`, or to the annual build.

## Anti-goals

- Reading the total-private slope as a discovery. The error is one part of the revision, so a slope near 1 is the accounting baseline (D2).
- Calling the supersector proxy a forecast error, anywhere in the findings or the code.
- A fit run before this spec's rules are fixed, or a rule changed after the data are seen.
- Reading either association as causal.

## Constraints

- **Offline.** Every input is built. Stage 5 fetches nothing, so no network gate applies.
- **No model run.** OLS only, so the roadmap's Where models run line sends nothing to Lambda.
- **Units and signs.** NSA, thousands of jobs. BLS's sign convention: the error is realized minus forecast, and the revision is the benchmark less the estimate. A realized value above the forecast leaves the estimate too low, which pushes the revision up. So the accounting baseline slope is +1.
- **Naming.** Committed text outside `specs/` names this work by O13 or by its findings file, never "Stage 5" alone. CLAUDE.md's stage numbers name the parked roadmap's stages. This is plan 16's convention.
- **Tests and style.** New tests are hermetic and unmarked, on small synthetic frames. The gate is `uv run pytest -m "not slow and not network"`. `uv run ruff check` and `uv run ruff format --check` pass. Markdown in `specs/` follows CLAUDE.md's GitHub-renderable rules.

## Approaches

- **A. A new module and a report command (chosen, D4).** `ces_revisions.birth_death_benchmark` builds the two samples from the built parquet and fits them. A report command rewrites the generated tables of the findings file, as Stages 1, 3, 4 and 9 do. Stage 8 then has a command that regenerates every number of this stage.
- **B. Derived tables in the annual build.** The samples become parquet in `data/annual/panel/` through plan 6's build, and a thin script reports them. Rejected: it ties an analysis to the provenance layer and widens plan 6's tested surface for no reader gain.
- **C. A one-off script with hand-written tables.** Cheapest now. Rejected: Stage 8's Exit requires every number to be generated by code from committed artifacts.

## Decisions

All by the owner on 2026-12-13.

- **D1 — Scope.** Both parts, each labeled. The true forecast error for total private, 2009–2025, against the private benchmark revision. And a supersector proxy: each private supersector's forecast summed over the April–March span, against its benchmark revision, 2004–2025. The proxy measures the forecast's size, not its error, and the findings say so wherever it appears. This is how the stage meets the roadmap Exit's "for each supersector and benchmark year" (see [Rollout](#rollout)).
- **D2 — Association.** For total private, the OLS slope of the revision on the error, with a robust interval, tested against the accounting baseline of 1 and against 0. Beside it, a yearly table of the remainder (revision less error) and the decomposition of the revision's variance.
- **D3 — Method-change dates.** Each date is marked in every yearly table. Each fit is refit leaving out each regime in turn, and the table reports how far the slope moves. No regime coefficients.
- **D4 — Approach.** Approach A.
- **D5 — Proxy fit form.** Both forms are reported. The primary has supersector and benchmark-year effects. The secondary has supersector effects only, as first drafted, and is labeled secondary.

## Design

### Private benchmark revision (my call)

For benchmark year b, the private revision `R_b` is the sum of the 10 private supersector contributions (`10`, `20`, `30`, `40`, `50`, `55`, `60`, `65`, `70`, `80`), which is the article's total less government. The 2009–2025 forecast-error values come from the same articles, so both sides of the fit share one source. The Table 5 total nonfarm anchor, the government contribution and their difference are shown beside it. They differ only in 2019 and 2025 (see [Checks already run](#checks-already-run-2026-12-13)).

This changes what the first brainstorming message proposed: it named the Table 5 anchor (−489 for 2019).

### 2011 (my call)

The fit uses the Exhibit 6 total (+10), which matches the keyed cells and is the sum of its 12 monthly differences. The yearly table marks 2011, and the findings' Limits section quotes both figures. The leave-one-year-out table shows how far 2011 moves the slope. The conflict with the review's quote of the prose goes to Stage 7 as a `specs/deferred_items.md` entry, because Stage 7 owns the review.

### Regimes (my call)

A benchmark year takes the regime in force in the first month of its span (April of b − 1). A span that contains a change date is marked "straddles" in the tables.

| Regime | From | Total-private years | Proxy years | Straddling span |
|---|---|---|---|---|
| Annual forecasts | before 2011-01 | 2009–2011 (3) | 2004–2011 (8) | 2011 |
| Quarterly forecasts | 2011-01 | 2012–2020 (9) | 2012–2020 (9) | 2020 |
| Pandemic modification | 2020-03 | 2021–2024 (4) | 2021–2024 (4) | none |
| Current sample in post-benchmark forecasts | 2024 benchmark (April 2024) | 2025 (1) | 2025 (1) | 2025 (January–March 2025 still use the earlier preliminary forecasts) |
| Current sample in first preliminary estimates | 2026-01 | none (2026 has no final benchmark) | none | 2026, table only |

This replaces the split in the brainstorming conversation, which put 2011 in the quarterly regime and showed four regimes of 2, 9, 5 and 1 points.

### Total-private fit

```math
R_b = \alpha + \beta\, e_b + \varepsilon_b, \qquad b = 2009, \dots, 2025
```

- `e_b` is the article's `realized_minus_forecast` for sector `00`, annual. n = 17.
- Standard errors are HC3. With one point for each year, clustering adds nothing. 95% intervals use a t quantile on n − 2 = 15 degrees of freedom.
- Two tests: β = 1 (the accounting baseline) and β = 0. Report β, its standard error, the 95% interval and both two-sided p-values, plus R².
- **Variance decomposition.** With remainder `u_b = R_b − e_b`, `Var(R) = Var(e) + Var(u) + 2 Cov(e, u)`. Report the three terms and each as a share of `Var(R)`. The remainder's mean and standard deviation go beside the revision's.
- **Leave one regime out (D3).** Refit without each of the four regimes in turn (n = 14, 8, 13 and 16). Report each refit's β and interval.
- **Leave one year out (my call).** Refit 17 times, once without each year (n = 16, t on 14 degrees of freedom). Report the smallest and largest β and the year whose removal moves β most. This shows how fragile the result is. It does not bound the answer.

### Supersector proxy fit

```math
R_{s,b} = \alpha_s + \gamma_b + \theta\, f_{s,b} + \varepsilon_{s,b}
```

- **Primary (D5).** Supersector effects `α_s` and benchmark-year effects `γ_b`. θ then reads: a supersector whose forecast ran high, relative to its own usual level and to the other supersectors that year, got a revision this much different. The year effects take out the year-wide swing that the total-private fit already covers. With 22 years and 10 supersectors the fit has 31 parameters on 220 points.
- **Secondary (D5).** The same fit without `γ_b`, labeled secondary. About half of its within-supersector variation in `f` is the year mean shared by all supersectors (builder check, 2026-12-13, on the forecasts only).
- `f_{s,b}` is supersector s's forecast in force, summed over b's April-to-March span (the rule of [Checks already run](#checks-already-run-2026-12-13)). `R_{s,b}` is its contribution from the article's sector table (Table 2 in most years, Table 3 in 2025, as each row's `source_locator` names).
- Sample: the 10 private supersectors, benchmark years 2004–2025, n = 220.
- Standard errors cluster by benchmark year with the CR1 factor (`ols_clustered` in `ces_revisions.collection_window`). G = 22, so 95% intervals use t on 21 degrees of freedom.
- Report θ per 100 thousand of forecast, its standard error and its 95% interval. No baseline: a negative θ would mean that a larger forecast went with a more downward revision.
- Leave one regime out, as above (G = 14, 13, 18 and 21). Leave one year out, as above (G = 21). Both refits run for the primary and the secondary fit.

### Checks before any fit

Each is a function with a hermetic test on a synthetic frame. On the real data the report command runs each before it fits and stops with a message if one fails.

1. For each month and benchmark year, the 10 private supersectors' forecasts in force sum to the sector `00` forecast.
2. Each span has exactly 12 months of forecasts for each supersector.
3. The sector `00` forecast sum equals the article's annual forecast for 2011–2025. For 2009 and 2010 the difference is shown in a generated table, not stopped on.
4. The 11 contributions sum to the article's total for every year 2003–2025.

### Tables

All are generated.

1. **Total private, by benchmark year, 2009–2025** (the Exit's table). Span, regime, change-date mark, forecast, realized, error, private revision, remainder, total nonfarm anchor, government contribution. A last row for 2026 holds the full span's forecast (899), the January 2026 mark, and the preliminary total nonfarm revision (−79), labeled as total nonfarm because no private value or sector contributions exist for it yet. It has no error.
2. **Total-private fit.** The main fit, both tests, R² and the variance decomposition.
3. **Total private, leave one out.** The four regime refits and the leave-one-year-out summary.
4. **Supersector proxy, by benchmark year.** For each of the 10 supersectors and each year 2004–2025: the forecast sum and the revision, with the regime and the change-date marks. Labeled as the proxy.
5. **Supersector proxy fits and leave one out.** The primary and the secondary fit, each labeled.
6. **Method-change dates.** Each date, what changed, the span it falls in and the regime rule.
7. **Reconciliation.** The used-forecast sum against the article's forecast, 2009–2025, and the 2019 and 2025 differences between the article and Table 5.

### Findings file and report command

`specs/ces-revision-drivers-stage-5-findings.md` follows the Stage 4 findings' layout: Question, Answer, Data and sources, Results, Limits, Measured cost. The report command (offline) runs the checks, then writes every table into `<!-- BEGIN GENERATED … -->` blocks with `archive_inventory.replace_generated`. The prose is written by hand from the tables.

The Limits section states at least these:

- The total-private slope is partly built in. The error is one part of the revision, so the remainder, not the slope, carries the news.
- 17 points. One year can move the slope (leave-one-year-out table).
- The supersector proxy is the forecast's size, not its error. A forecast can be large and right.
- 2011: the article's table and its prose disagree. The fit uses the table.
- The regime rule assigns each span by its first month, and four spans straddle a change.
- January 2026 is marked only. No realized value exists yet.
- The benchmark revision also carries sample error, response error, reclassification and scope changes, such as the 2025 taxi and limousine exclusion that the review's Table 5 ruling names.
- The association is not causal.

Measured cost: the wall time of the report run, measured as Stage 1 measured it, and the sessions used.

## Sequence

1. The used-forecast rule, the span and regime rules, and the four checks, test first.
2. The two samples and the two fits, with the leave-one-out refits, test first on synthetic frames.
3. The report command and the findings file. Then the deferred entry for the 2011 conflict.
4. The measured cost and the whole-branch review.

## Left to the builder

- Module and script names within [Approaches](#approaches). For example `ces_revisions.birth_death_benchmark` and `scripts/birth_death_benchmark.py report`.
- Where HC3 lives: beside `ols_clustered` in `ces_revisions.collection_window`, or in the new module.
- Table column order and labels, within [Tables](#tables). Sector `00` is total private in `birth_death.parquet` but total nonfarm in `benchmarks.parquet`, so name the two apart in code and tables (my call).
- The plan's process: how many reviewers, and whether to dispatch subagents.

## Rollout

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 5 — on plan completion, tick the stage and
> re-validate later stages against what shipped.

On completion, the re-validation records D1 against the roadmap's Stage 5 Exit: the error is reported for total private, and the supersector rows carry the labeled proxy.
