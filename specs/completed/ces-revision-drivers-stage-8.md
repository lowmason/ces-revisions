# Stage 8: the report, written as a technical paper — Design Spec

> For agentic workers: REQUIRED NEXT SKILL: writing-plans. This spec is one plan.

Status: COMPLETE (2026-12-16), implemented by plan 22 (`specs/plans/completed/22-ces-revision-drivers-stage-8.md`). Approved design, 2026-12-15 (owner). Builder check run on 2026-12-15.\
Source: Stage 8 of `specs/ces-revision-drivers-roadmap.md` (outcome O16), brainstormed on 2026-12-15.\
Owner decisions: the ones in [Decisions](#decisions), all of 2026-12-15. Every other choice is marked "my call".

## Intent

O16 asks for a written report of the answers that the ticked stages found, with intervals and stated limits. The owner wants it written for a technical audience, as if it were a submission to arXiv. So the report is a paper. It has an abstract, an introduction, related work, data, methods, results, limits and an appendix. It does not have one section for each stage.

The paper's main claim is a bounded null. Across the usual explanations for the size of CES revisions, the public data rule out large associations, and the paper reports those bounds. The intervals are the contribution. The one exception, O12's long-span funding association, is stated as an exception in the abstract.

## Background

### What is on disk

Eight driver and decomposition stages have ticked, and Stage 7 finished the literature review:

| Stage | Outcome | What its findings file says (2026-12-15) | Where its numbers come from |
|---|---|---|---|
| 1 | O1 | No clear effect of 12 vs 19 business days. The F→S interval is about −23 to +20 thousand against a mean near 40. F→T is uninformative. | `ces_revisions.collection_window` (`absolute_revisions`, `days_regression`, `five_week_interval`) on `data/panel/` |
| 1 (scale model) | O1 | `exp(7β)` about 0.84, 95% interval about 0.5 to 1.4, NSA F→S, 2003+ | committed JSON in `docs/runs/stage-1-scale-model/` |
| 2 | O5 | F→S news share 0.723 (90% interval 0.553 to 0.853), S→T 0.652 (0.300 to 0.847) | `docs/runs/stage-6/news-shares.json` |
| 3 | O9 | Seasonal share of SA revision variance, descriptive, no interval | `ces_revisions.seasonal_share.seasonal_shares` on `data/panel/accounting_decomposition.parquet` |
| 4 | O11 | No association over FY2009–FY2025. All 16 intervals contain zero. | `ces_revisions.funding_staffing` (`funding_fits`, `ruled_out`) |
| 5 | O13 | Total-private slope 1.11 (built in by accounting). Supersector proxy θ negative, interval contains zero. | `ces_revisions.birth_death_benchmark` on `data/annual/panel/` |
| 6 | O14 | No detectable within-sector link of coverage. Some RSE fits positive, with 7 benchmark years. | `ces_revisions.sample_coverage` on both panels |
| 9 | O3, O4 | A longer window raises C1 (8 to 15 days: +11.7 to +19.2 points). C1 has no clear link to revision size. `W_t` changes the Stage 1 answer little. | `ces_revisions.first_closing` on `data/panel/` |
| 11 | O12 | Over FY1979–FY2025, leaner years went with larger revisions. 31 of 32 intervals exclude zero. Within FY2009–FY2025, no association. | `ces_revisions.funding_staffing_long` |
| 7 | O15 | The literature by driver, a gap table of 17 rows, a bibliography of 50 entries | `docs/ces-revisions-review.md` |

Each findings file has two layers. Its tables come from a `report` command. Its Answer, Limits and prose figures are hand-written, and no test guards them. Stage 4's Answer interval table and Stage 11's "Stage 4 spans" columns are hand-copied. So the paper cannot copy a number from any findings file.

### The two notes outside the stages

- `specs/findings/exploratory-interactions.md` (2026-12-15) is exploratory, not pre-registered, and untested. It found no robust interaction.
- `docs/runs/stage-1-scale-model/report.md` is the Bayesian report of the Stage 1 scale model. Its result had no agreed home (`specs/deferred_items.md`, § stage-1-scale-model). Decision 4 gives it one.

## Goals

1. One paper in Markdown under `docs/paper/`, with a section for each ticked outcome (O1, O3, O4, O5, O9, O11, O12, O13, O14 and O15), each with its interval or uncertainty and its limits. Where a result has no interval (O9), the section says that the result is descriptive.
2. Every number and table in the paper comes from code that reads committed artifacts, or the builds that rebuild offline from them. A test enforces this.
3. A headline table and one figure that put every driver bound in one comparable unit.
4. A fast test that the paper equals its rendering, and a slow test that the rendering's inputs equal a fresh computation.

## Non-goals

- New estimation. The paper recomputes what the stages computed. It fits nothing new, and it adds no covariate, control or sample.
- The deferred scale-model work: Fit 2, A vs A′, the Gamma GLM cross-check, SA F→T's serial dependence and C1 on the log scale all stay in `specs/deferred_items.md`.
- A LaTeX or PDF build. Converting the Markdown for an actual submission is later work.
- Changes to any findings file, report command or stage module, except a small pure helper that the paper needs and that a stage module is the right home for (builder's call, stated in the plan).

## Anti-goals

- A sentence that claims more than its interval. In particular, each row's claim follows its tier under Decision 6, and the abstract must name every row that is uninformative or excludes zero.
- A causal reading of any association. Every result is an association in OLS fits or a posterior under one model, and the paper says so where the result is stated.
- A hand-typed number in the paper's prose.
- Mentioning a source for the first-closing rule. It is cited only as the owner's rule (`tests/test_review_document.py::test_first_closing_rule_is_cited_only_as_the_owners`).

## Constraints

- CLAUDE.md's Markdown conventions: display math in ```` ```math ```` fences, inline math in `` $`…`$ ``, dollar amounts as `\$`, real headings, and hard breaks as a trailing `\`. `uv run ruff format --check` passes on the paper.
- The plain-technical-English rule (about 80% of ASD-STE100) applies to the paper's prose.
- Inputs: the vintage build (`scripts/vintage_sources.py build`) and the annual build (`scripts/annual_sources.py build`), both offline from committed sources, and committed JSON under `docs/runs/`. Nothing reads `data/runs/`.
- Each stage's stop checks run before its numbers are used (Stages 5, 6, 9 and 11 have them).
- The review document's label "this project's unpublished result" and its test stay unchanged (Decision 7).

## Approaches

Three ways to generate the numbers were weighed. A fourth, parsing numbers from the findings files, was dropped, because it would carry their hand-written figures into the paper.

- **A. One live renderer.** A module recomputes every number from the panels and fills the paper's markers in one step. One source of truth, but the paper's consistency test needs both builds, so it runs only in the slow tier, and a data refresh changes the paper with no reviewable step in between.
- **B. Compute, commit, render.** One command recomputes every number into a committed `docs/paper/figures.json` and draws the figure. A second command fills the paper's markers from that JSON alone. A fast test checks the rendering. A slow test checks the JSON against a fresh computation. A data refresh shows as a JSON diff before the prose changes. This is the pattern of Stage 2's `news-shares.json` and `shares-report`.
- **C. Each stage emits its own JSON.** Each of the eight `report` scripts also writes a figures JSON. Ownership is clean, but the change touches eight scripts and their tests for one consumer.

Picked: **B**, by the owner on 2026-12-15, on my recommendation, for the fast check, the reviewable diff and the reuse of a tested pattern.

## Decisions

Decisions 1 to 6 are the owner's, 2026-12-15. Decision 7 is my call.

1. **Audience.** Technical. Written as if for arXiv.
2. **Main claim.** A bounded null across drivers. The collection chain (window → C1 → revision size, O3a, O3b, O1, O4) gets the fullest treatment. O12 is reported as the exception, with its span dependence and its Limits.
3. **Format.** Markdown under `docs/`, with generated numbers between markers.
4. **Scale model.** It sits beside the Stage 1 OLS as a robustness check. The OLS over 1979–2026 stays the O1 answer and does not move to 2003+. The scale model gives `exp(7β)` over 2003+ for each series, named as a second estimator. This resolves the "where the scale model's result lands" item in `specs/deferred_items.md`. The Stage 1 findings file stays unchanged.
5. **Exploratory note.** One sentence in Limits points to `specs/findings/exploratory-interactions.md` and says that no robust interaction was found. It quotes no number.
6. **What "large" means: graded tiers, both cuts fixed now, before any headline number is computed.** *Tight*: both ends of the interval within ±50% of the row's mean absolute revision. *Bounded*: within ±100%, which rules out an association as large as a typical revision. *Uninformative*: beyond ±100% at either end. The claim reads "the data rule out associations as large as a typical revision for N of M contrasts, and associations half that size for K". The owner chose this over one cut at ±100% (weaker, hides tight rows) or one at ±50% (many rows wide, the collection chain among them).
7. **Review label.** Unchanged. The paper is not actually submitted, so this project's results stay "unpublished" in the review (my call, not contested by the owner).

The headline table in a common unit and the one forest plot were my proposals, and the owner did not object.

## Design

### Files

| Path | What it is |
|---|---|
| `docs/paper/ces-revisions-paper.md` | The paper. Hand-written prose with generated spans between markers. |
| `docs/paper/figures.json` | Every number the paper quotes, keyed by name, with the inputs' provenance. Written only by `figures`. |
| `docs/paper/forest.png` | The forest plot. Written only by `figures`. |
| `src/ces_revisions/paper/` | The computation and the rendering (my call: a subpackage with `figures.py` for the computation, `headline.py` for the headline rows and their classification, and `render.py` for the markers). |
| `scripts/paper.py` | Commands `figures` and `render`. |
| `tests/test_paper.py` | The tests below. |

### Commands

- `uv run python scripts/paper.py figures` (offline, needs both builds): runs every stage's stop checks and stops on any failure, writing nothing. Then it computes every figure, writes `figures.json` and draws `forest.png`. The JSON records the SHA-256 of each input file it read (the committed JSON files and the built parquet files), and `forest.png` carries the SHA-256 of `figures.json` in its PNG text metadata (my call; a sidecar file is the fallback if matplotlib's metadata proves awkward).
- `uv run python scripts/paper.py render` (offline, fast): reads `figures.json` alone and rewrites the text inside every marker in the paper. It exits 1 if the paper names a figure that the JSON lacks, or if the JSON holds a figure that no marker uses.

### Markers

A generated span is `<!-- BEGIN FIGURE name -->…<!-- END FIGURE name -->`, the pattern of `quoted_figures` and `render_figures` in `scripts/archive_inventory.py`. A whole generated table is one span. The renderer formats each value with the rounding that the JSON entry names, so the prose and the tables round alike. The builder may copy the pattern into the subpackage rather than import from `scripts/`.

### What `figures` computes

Each figure calls the stage's own functions on the built panels, as its `report` command does. None is copied from a findings file.

- **O1.** From `collection_window`: the mean absolute F→S and F→T revision, NSA and SA, and the 95% interval for 12 → 19 business days with the 5-week control, and without it. The pandemic and lapse handling follows the Stage 1 findings.
- **O1, scale model.** For each of the four series, from `docs/runs/stage-1-scale-model/<series>/`: the point is the posterior mean of `scale_ratio` in `summary.csv`, and the 95% interval is `exp(7 × estimates.beta.eti95)` in `fit-beta0.1.json` (the prior that `sensitivity.json` kept). For NSA F→S this gives 0.84 and about 0.47 to 1.38, which matches the report's 0.84 and "0.5 to 1.4". The builder confirms the kept prior from `sensitivity.json` rather than assuming 0.1.
- **O3a.** From `first_closing`: the C1 slope per business day with its SE, and the 95% interval for 8 → 15 days, beside the mean C1.
- **O3b and O4.** From `first_closing`: the interval for 10 points more C1, and the 7-day intervals with `W_t` and `D_t`, for each series.
- **O5.** From `news-shares.json`: `share_s` and `share_t`, median and 90% interval. The paper labels these 90%.
- **O9.** From `seasonal_shares`: the median adjustment share of the supersector rows for each transition and regime, and the counts of rows outside [0, 1]. Labeled descriptive.
- **O11.** From `funding_staffing`: the 16 fits and the `ruled_out` spans. This replaces the hand-copied Stage 4 interval table.
- **O12.** From `funding_staffing_long`: the 32 fits, the spans, the bridge fits over FY2009–FY2025, and the count of intervals that exclude zero.
- **O13.** From `birth_death_benchmark`: the total-private slope with its HC3 interval and the variance decomposition, and the supersector proxy θ with its interval.
- **O14.** From `sample_coverage`: the within-sector coverage and RSE fits and their spans. The across-sector fits are secondary and go to the appendix.
- **O15.** From `docs/ces-revisions-review.md`, counted by code: the number of gap-table rows, of rows with project findings, and of bibliography entries.
- **Headline rows and their classification** (below).

### The headline table

One row for each driver contrast that bears on revision size. Each row gives the contrast, the series, its sample, the 95% interval in the native unit, the mean absolute revision of the same series over the same sample (the denominator), and the interval as a percentage of that mean. Rows:

- O1: 12 → 19 business days, four series, OLS with the 5-week control.
- O1, scale model: `exp(7β)`, four series. Its percentage is `(ratio − 1) × 100`, which is already relative, so it needs no denominator.
- O3b: 10 points more C1, four series.
- O4: 7 more days of `W_t`, four series.
- O11: 10% less real budget authority and 100 fewer actual FTE, four series each, by the span of the no-trend and trend intervals.
- O12: the four covariates, four series each, by span.
- O13: the supersector proxy θ per 100 thousand more forecast.
- O14: 10 points less coverage, and the RSE contrast in each of its two regimes, within sectors, four series each, by span.

**Denominators (my call).** A row's denominator is the mean of the absolute value of that row's own fit outcome, over exactly the rows that its fit uses. So it excludes the same pandemic, lapse and FY2026 months as the fit, and it is in the fit's unit:

- O11: thousands, over the Stage 4 fit sample.
- O12: percent of the level, over the FY1979–FY2025 fit sample.
- O13: the absolute supersector benchmark revision, pooled over the supersectors and benchmark years that the proxy fit uses.
- O14: percent of the first-print level, pooled over the supersectors and over the years of that covariate's own sample (coverage 2003–2025 without 2012, RSE level 2003–2009, RSE change 2018–2025).

Where a row is a span of two fits (no trend, trend), the two fits share one sample, so they share one denominator. The two RSE regimes are never spliced, so each regime gets its own rows.

Rows left out, each with its reason in the table's note: O3a measures C1, not revision size. O13's total-private slope near 1 is built in by accounting. O5 and O9 are decompositions.

**Classification.** Each row gets one tier by Decision 6: *tight* (both ends within ±50% of its mean), *bounded* (within ±100%) or *uninformative* (beyond ±100% at either end). A tight row is also bounded, so the abstract's "N" counts tight and bounded rows together. Separately, a row *excludes zero* when its interval does. For the scale-model rows the relative interval is `(ratio − 1) × 100` at each end. The abstract's counts (N, K and M) and the lists of uninformative rows and of rows that exclude zero are generated. The abstract names O12 as the exception in words, and the prose around the headline table names every uninformative row's driver. The prose describes each section's result by its rows' tiers, so a refresh that moves a row between tiers fails the rendering test only if a marker changes, and the plan adds a fast test that the tier words in the prose match the tiers in `figures.json` (builder's choice of mechanism, for example a generated tier word inside each section's marker).

### The forest plot

One panel. Each headline row is a horizontal interval in percent of its mean, grouped by driver, with two shaded bands, at ±50% and ±100%. Rows that exclude zero are marked. Drawn with matplotlib (a dev dependency, which is enough for a script). No test compares pixels.

### Sections (my call)

1. Abstract.
2. Introduction: the question, the bounded-null claim, the headline table and the figure.
3. Related work (O15): condensed from the review's literature by driver, citing the review for the full bibliography.
4. Data: the vintage panel, the release calendar, the annual sources, the samples and the pandemic and lapse exclusions.
5. What a revision is made of: O5 and O9.
6. The collection chain: O3a, then O1 with the scale model beside the OLS, then O4 and O3b.
7. Funding and staffing: O11, then O12 with its span dependence and Stage 11's Limits. Any reason for the span dependence beyond those Limits is labeled as conjecture.
8. Birth–death: O13.
9. Sample coverage: O14.
10. Limits: the shared limits, and the one sentence on the exploratory note.
11. Appendix: the full tables.

Each outcome's section carries an HTML comment `<!-- outcome O1 -->` (and so on) so that a test can find it. O3 and O4 share section 6.

### Tests

Fast tier:

- **Rendering.** `render` applied to the committed `figures.json` reproduces the committed paper byte for byte.
- **No stray numbers.** Remove the marker spans, code spans, math, link targets and the HTML comments from the paper, then fail on any digit left over, except an allow-list: four-digit years from 1979 to 2026 with an optional `FY` prefix, stage and outcome numbers (`Stage 8`, `O12`), section numbers in headings, and the reference list's citation years. This is the test that the findings files never had.
- **Coverage of outcomes.** Every ticked outcome (O1, O3, O4, O5, O9, O11, O12, O13, O14, O15) has its outcome comment.
- **Figure provenance.** The hash in `forest.png` equals the SHA-256 of `figures.json`.
- **Interval labels.** Every interval that the paper quotes from O5 carries "90%", and no other interval does.

Slow tier:

- **Recompute.** `figures` computed afresh from the builds equals the committed `figures.json`, value by value. It uses `tests/vintage_data.py` and `tests/annual_data.py` for the builds.

### `specs/deferred_items.md`

The spec's commit ticks the item "Where the scale model's result lands" in § stage-1-scale-model: sit beside, and the OLS stays 1979–2026 (owner, 2026-12-15), → Stage 8. The C1 item that "meets the same open decision" stays open, and its note gains that the decision is now made.

### CLAUDE.md

The plan adds the two commands to the Commands block and one Layout bullet for `src/ces_revisions/paper/` and `docs/paper/`, in the style of the stage bullets.

## Sequence

1. The marker renderer and its tests, on a toy document.
2. `figures` for each outcome, one at a time, each with a test that its value equals the stage's own report output.
3. The headline rows, the classification and the forest plot.
4. The paper's prose, with markers, then `render`.
5. The stray-number, outcome and label tests pass. `ruff format --check` passes.

## Left to the builder

- The JSON's key names and rounding rules.
- The exact wording of the prose, under the plain-technical-English rule and the anti-goals.
- Whether a helper goes in the paper subpackage or in a stage module.
- The forest plot's styling.

## Rollout

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 8 — on plan completion, tick the stage and
> re-validate later stages against what shipped.
