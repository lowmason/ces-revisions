# Stage 5 — Birth–Death Forecast Error and Benchmark Revisions Implementation Plan

**Status: COMPLETE (2026-12-13)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 5 — on plan completion, tick the stage and re-validate later stages against what shipped.

**Goal:** Report, in `specs/ces-revision-drivers-stage-5-findings.md`, how the CES net birth–death forecast error relates to the benchmark revision for total private (2009–2025), and how the forecast's size relates to it by supersector as a labeled proxy (2004–2025), with the four method-change dates marked and every table generated (O13).

**Architecture:** A new module, `ces_revisions.birth_death_benchmark`, reads `birth_death.parquet` and `benchmarks.parquet` from the built `data/annual/panel/`. It picks the forecast in force for each month, assigns spans and regimes, runs the spec's four source checks, builds the two samples and fits them by OLS (HC3 for total private, CR1 clustered by benchmark year for the proxy), with leave-one-regime-out and leave-one-year-out refits. A new script, `scripts/birth_death_benchmark.py report`, runs the checks and rewrites seven generated blocks of the findings file. No source, build or committed table changes.

**Tech Stack:** Python 3.14, Polars, NumPy, SciPy (t quantiles), pytest, ruff. No new dependency. `statsmodels` appears only in `/tmp` cross-checks through `uv run --with statsmodels`.

**Spec:** `specs/ces-revision-drivers-stage-5.md`, approved 2026-12-13, as of commit 419f0e4. Executors read the spec beside this plan.

## Outline

1. The forecast BLS used each month, the April-to-March spans, the regimes and the four source checks  (Task 1)
   Check: the straddling spans are exactly 2011, 2020, 2025 and 2026, and a deliberately broken input fails each check by name.
   Needs you: none
2. The total-private sample and fit, with the variance decomposition and the leave-one-out refits  (Task 2)
   Check: on a small made-up sample the slope, its interval and both p-values equal an independent statistics package's to six decimals.
   Needs you: none
3. The supersector proxy sample and its primary and secondary fits  (Task 3)
   Check: 220 points, 10 supersectors by 22 years, and an independent package's clustered errors match.
   Needs you: none
4. The report command, the findings skeleton and two new project-guide lines  (Task 4)
   Check: one command fills all seven tables; it refuses to write when a check fails or the annual build is missing.
   Needs you: the copy patch adding the O13 bullet and command to the project guide
5. The hand-written findings, the measured cost and a deferred note for the 2011 conflict  (Task 5)
   Check: the findings answer both questions, read the slope against the baseline of 1, and list the eight Limits.
   Needs you: none

**Scope:** in: both fits, seven generated tables, the findings prose, one deferred item for Stage 7 · out: any change to the review document, the annual sources or build, regime coefficients, a Bayesian fit, a realized birth–death value by supersector.

## Open for plan review

The owner approved the plan with these defaults on 2026-12-13 ("Yes").

1. Straddling. The spec marks 2025 as straddling although its first month is the change month. Default: each month takes the regime of the latest change that applies to its forecast's schedule, and the post-benchmark change applies only to post-benchmark months. A span straddles when its months hold more than one regime. This gives exactly the spec's four spans. Other choice: a hand-listed set of straddling years. Task 1.
2. The 12-month check covers spans 2004–2026 only. The build holds 5 months of span 2027, which no table uses. Task 1.
3. The year whose removal moves a slope most is the year with the largest absolute change from the full fit, as in plan 17. Task 2.
4. Variances use the sample form (divisor n − 1). The shares sum to 1 either way. Task 2.
5. The proxy table by year has one row per year and one cell per supersector, written as forecast sum / revision. Other choice: 220 long rows. Task 4.
6. The spec says the contributions come from Table 2, and Table 3 in 2025. The data say Table 3 for 2018–2025. The findings take table numbers from each row's source locator and state the fact once. No spec amendment, because no requirement changes. Task 5.
7. The new script carries its own small table renderer, as the three earlier report scripts do. Extracting a shared one is out of scope. Task 4.
8. The report test runs on the real annual build, cached once per test session, as the existing annual contract tests and plan 17's report test do. The spec asks for small made-up frames. Default: made-up frames for every module test, the real build for the report test only, so it can pin known figures such as 899 and −79. Other choice: a made-up panel for the report test too. Task 4.
9. The primary proxy fit has 32 coefficients (intercept, 9 supersector, 21 year, θ), not the spec's 31. The code counts them from the design, so only the findings' wording is affected. Task 5.

## Global Constraints

- **Offline (spec).** Stage 5 fetches nothing. Never run a network command of any script.
- **Inputs.** `ces_revisions.annual.raw.PANEL_DIR` (`data/annual/panel/`), built by `uv run python scripts/annual_sources.py build`. Never `ces_revisions.vintages.raw.PANEL_DIR` (`data/panel/`), which `scripts/funding_staffing.py` imports.
- **No model run (spec).** OLS only. Nothing goes to Lambda.
- **Units and signs (spec).** NSA, thousands of jobs. The error is realized minus forecast. The revision is the benchmark less the estimate. The accounting baseline slope is +1.
- **Sector codes (spec § Left to the builder).** `"00"` is total private in `birth_death.parquet` and total nonfarm in `benchmarks.parquet`. Code names them `TOTAL_PRIVATE` and `TOTAL_NONFARM`, never a bare `"00"` outside the constants.
- **Proxy naming (spec Anti-goals).** No function, column, block marker or table header on the proxy path holds the word "error". Use `forecast_sum`.
- **Private revision (spec § Design).** `R_b` is the sum of the 10 private supersector `sector_contribution` rows (`10`, `20`, `30`, `40`, `50`, `55`, `60`, `65`, `70`, `80`), `benchmark_status` `final`.
- **Forecast in force (spec § Checks already run).** For each month and sector, the `post_benchmark` row where one exists, else the `preliminary` row. Chosen by an explicit rule on `schedule_kind`, never by sort order.
- **Naming (spec).** Committed text outside `specs/` names this work O13 or by its findings file, never "Stage 5" alone: docstrings, block markers (`o13-…`), commit messages and CLAUDE.md lines.
- **Rules fixed before data (spec Anti-goals).** No fit on the real data before Task 4's report runs, and no rule changes after it.
- **Tests and style (spec).** New tests are hermetic and unmarked, on small synthetic frames, except the report test, which uses the cached annual build of `tests/annual_data.py` as the existing contract tests do. The gate is `uv run pytest -m "not slow and not network"`. `uv run ruff check` and `uv run ruff format --check` pass. The findings file follows CLAUDE.md's GitHub-renderable Markdown rules.

## Review Focus

1. A duplicated schedule row for one month, sector and schedule kind: the forecast in force refuses with a message naming the key, never sums or picks one in silence (Task 1).
2. A leave-one-out refit that drops the reference year or a whole regime: the design is rebuilt from the subset, and the slope stays finite and exact, never a singular matrix that returns garbage (Tasks 2 and 3).
3. A partial span outside 2004–2026, such as the 5 months of span 2027 in today's build: the 12-month check ignores it (Task 1).
4. A failed check on the real data: the report exits 1, names the check and the year or sector, and leaves the findings file byte for byte unchanged (Task 4).
5. The proxy wording: no proxy table header or block marker holds "error" (Task 4).

## Decisions

None. The owner's decisions of 2026-12-13 are D1–D5 in the spec.

---

### Task 1: Forecast in force, spans, regimes and the source checks

**Files:**
- Create: `src/ces_revisions/birth_death_benchmark.py`
- Test: `tests/test_birth_death_benchmark.py`

**Interfaces:**
- Produces, in `ces_revisions.birth_death_benchmark`:
  - Constants: `TOTAL_PRIVATE = "00"` (birth–death data), `TOTAL_NONFARM = "00"` (benchmarks), `GOVERNMENT = "90"`, `PRIVATE_SUPERSECTORS = ("10", "20", "30", "40", "50", "55", "60", "65", "70", "80")`, `SUPERSECTOR_NAMES = {"10": "Mining and logging", "20": "Construction", "30": "Manufacturing", "40": "Trade, transportation, and utilities", "50": "Information", "55": "Financial activities", "60": "Professional and business services", "65": "Private education and health services", "70": "Leisure and hospitality", "80": "Other services"}`. `FIRST_PROXY_YEAR = 2004`, `FIRST_ERROR_YEAR = 2009`, `LAST_FIT_YEAR = 2025`, `MARK_YEAR = 2026`, `ARTICLE_MATCH_FROM = 2011`, `FIRST_CONTRIBUTION_YEAR = 2003`.
  - `REGIMES = ("annual", "quarterly", "pandemic", "post_benchmark_sample", "preliminary_sample")`.
  - `MethodChange`, a frozen dataclass: `regime: str`, `effective: date`, `schedules: frozenset[str]` (the `schedule_kind` values it applies to), `description: str`. `METHOD_CHANGES`: quarterly from 2011-01-01 (both kinds), pandemic from 2020-03-01 (both), post_benchmark_sample from 2024-04-01 (`post_benchmark` only), preliminary_sample from 2026-01-01 (`preliminary` only). Descriptions paraphrase the spec's § Method-change dates.
  - `span_year(column: str | pl.Expr) -> pl.Expr`: the benchmark year of a month, `year + 1` from April on, else `year`.
  - `forecasts_in_force(birth_death: pl.DataFrame) -> pl.DataFrame`: columns `reference_month` (Date), `sector`, `schedule_kind`, `forecast` (Float64), `benchmark_year` (Int32), `regime`, from the `published_schedule` rows. Raises `ValueError` naming the month, sector and schedule kind of any key with more than one row. A month's regime is that of the latest `METHOD_CHANGES` entry with `effective <= reference_month` whose `schedules` holds the row's `schedule_kind`, else `"annual"`.
  - `spans(in_force: pl.DataFrame) -> pl.DataFrame`: one row per `benchmark_year` from `TOTAL_PRIVATE` rows: `span_start`, `span_end`, `regime` (its first month's), `straddles` (Boolean, more than one regime among its months), `change_marks` (the `effective` months, as `YYYY-MM`, of the changes with `span_start <= effective <= span_end`, joined by `, `, else empty).
  - `forecast_sums(in_force: pl.DataFrame) -> pl.DataFrame`: `benchmark_year`, `sector`, `forecast_sum`, `months`.
  - Four checks, each returning `list[str]` of failure messages (empty passes), each message naming the year or month and the sector:
    - `supersector_sum_failures(in_force)`: for each month of spans `FIRST_PROXY_YEAR`–`MARK_YEAR`, the `PRIVATE_SUPERSECTORS` forecasts sum to the `TOTAL_PRIVATE` one.
    - `month_count_failures(in_force)`: each span `FIRST_PROXY_YEAR`–`MARK_YEAR` has 12 months for `TOTAL_PRIVATE` and each private supersector. Spans outside that range are ignored.
    - `article_forecast_failures(sums, birth_death)`: for `ARTICLE_MATCH_FROM`–`LAST_FIT_YEAR`, the `TOTAL_PRIVATE` `forecast_sum` equals the article's annual `forecast` (`forecast_vs_realized`, `frequency` `annual`).
    - `contribution_failures(benchmarks)`: for `FIRST_CONTRIBUTION_YEAR`–`LAST_FIT_YEAR`, the 11 `final` `sector_contribution` rows sum to the `final` `anchor` row's `article_revision_thousands`, never `revision_thousands` (Table 5).
  - `run_checks(birth_death: pl.DataFrame, benchmarks: pl.DataFrame) -> list[str]`: the four lists, concatenated, each message prefixed by its check's name.
  - `forecast_reconciliation(sums, birth_death) -> pl.DataFrame`: `benchmark_year` 2009–2025, `used_forecast` (the `TOTAL_PRIVATE` `forecast_sum`), `article_forecast`, `difference` (used less article).
  - `anchor_differences(benchmarks) -> pl.DataFrame`: the `final` anchor rows where `article_revision_thousands` differs from `revision_thousands`: `benchmark_year`, `article_total`, `table_5_total`, `difference`, `discrepancy_status`.

- [x] **Step 1: Write the failing tests** in `tests/test_birth_death_benchmark.py`, on synthetic frames built by helpers in the file (a schedule frame with post-benchmark April–December and preliminary January–December tables per benchmark year, and a benchmarks frame):
  - `test_span_year_starts_in_april`: 2010-03 → 2010, 2010-04 → 2011, 2010-12 → 2011
  - `test_post_benchmark_wins_where_it_exists`: a month with both kinds keeps the `post_benchmark` row (its `schedule_kind` and value), a January month keeps the `preliminary` row, and the result is the same after the input rows are reversed
  - `test_a_duplicated_schedule_row_is_refused`: two `post_benchmark` rows for 2012-05 sector `20` raise `ValueError` matching `2012-05` and `20` (Review Focus 1)
  - `test_regimes_and_straddles_match_the_spec`: on a schedule covering spans 2004–2026, `spans` gives regime `annual` for 2004–2011, `quarterly` for 2012–2020, `pandemic` for 2021–2024, `post_benchmark_sample` for 2025 and 2026. `straddles` is true for exactly 2011, 2020, 2025 and 2026. `change_marks` is `2011-01` for 2011, `2020-03` for 2020, `2024-04` for 2025, `2026-01` for 2026, and empty elsewhere
  - `test_the_preliminary_months_of_span_2025_keep_the_pandemic_regime`: 2025-01 to 2025-03 rows have regime `pandemic`, and 2024-04 has `post_benchmark_sample`
  - `test_supersector_sums_must_match_total_private`: raising one supersector's 2015-06 value by 1 gives one failure naming 2015-06
  - `test_a_span_short_of_twelve_months_fails`: dropping 2016-02 for sector `40` gives one failure naming 2016 and `40`. A partial span 2027 with 5 months gives none (Review Focus 3)
  - `test_article_forecast_must_match_from_2011`: a 2012 article forecast 1 above the sum fails naming 2012. A 2009 or 2010 mismatch passes
  - `test_contributions_check_the_article_total_not_table_5`: a year whose 11 contributions sum to `article_revision_thousands` −505 while `revision_thousands` is −489 passes. Changing one contribution by 1 fails, naming the year
  - `test_run_checks_names_each_check`: each failure carries its check's name
  - `test_reconciliation_shows_the_2009_and_2010_gaps`: a used sum of 717 against an article forecast of 711 gives `difference` 6, and matching years give 0
  - `test_anchor_differences_list_only_differing_years`: anchors with article −505 against Table 5 −489 (2019) and −862 against −861 (2025, `unexplained`) give exactly those two rows, with `difference` −16 and −1
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_birth_death_benchmark.py -q`. Expected: a collection error, `ModuleNotFoundError: No module named 'ces_revisions.birth_death_benchmark'`.
- [x] **Step 3: Implement** the module as the Interfaces state. Its docstring names O13 and the spec's path.
- [x] **Step 4: Run the tests to verify they pass.** Run: the Step 2 command. Expected: 12 passed.
- [x] **Step 5: Check the real data in `/tmp`.** Run a `/tmp` script under `uv run python` that calls `run_checks` and `spans` on the built `data/annual/panel/` (build it first with `uv run python scripts/annual_sources.py build` if missing). Expected: `run_checks` returns `[]`. `spans` marks 2011, 2020, 2025 and 2026 as straddling. The `TOTAL_PRIVATE` `forecast_sum` is 717 for 2009, 336 for 2010 and 899 for 2026. This step calls no fit.
- [x] **Step 6: Commit.** `git add src/ces_revisions/birth_death_benchmark.py tests/test_birth_death_benchmark.py`, then `git commit -m "Add the O13 forecast in force, spans, regimes and source checks"`.

### Task 2: The total-private sample and fit

**Files:**
- Modify: `src/ces_revisions/birth_death_benchmark.py`
- Test: `tests/test_birth_death_benchmark.py`

**Interfaces:**
- Consumes: Task 1's functions and constants. `CONFIDENCE` and `ols_clustered` from `ces_revisions.collection_window`.
- Produces:
  - `ols_hc3(y: np.ndarray, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]`: OLS coefficients and HC3 standard errors (each squared residual divided by `(1 − h_ii)²`).
  - `SlopeFit`, a frozen dataclass: `n: int`, `clusters: int | None`, `slope`, `se`, `low`, `high`, `p_zero: float`, `p_one: float | None`, `r_squared: float | None`. Intervals and p-values are two-sided, from a t quantile on `n − 2` degrees of freedom (total private) or `clusters − 1` (proxy).
  - `total_private_sample(birth_death, benchmarks, in_force) -> pl.DataFrame`: one row per benchmark year 2009–2026 with `benchmark_year`, `span_start`, `span_end`, `regime`, `straddles`, `change_marks`, `forecast`, `realized`, `error`, `private_revision`, `remainder` (`private_revision − error`), `total_nonfarm_anchor` (final Table 5 `revision_thousands`), `government`, `total_nonfarm_preliminary`. 2009–2025 take `forecast`, `realized` and `error` from the article's annual cells. 2026 takes `forecast` from `forecast_sums` (899 on the real data), `total_nonfarm_preliminary` from the preliminary anchor (−79), and nulls for the rest.
  - `fit_total_private(sample: pl.DataFrame) -> SlopeFit`: OLS of `private_revision` on an intercept and `error` over rows with an `error`, HC3 errors, `p_one` testing slope 1, `p_zero` slope 0, `r_squared`, `clusters` `None`.
  - `variance_decomposition(sample) -> pl.DataFrame`: rows `Var(R)`, `Var(e)`, `Var(u)`, `2 Cov(e, u)` with `value` and `share` (of `Var(R)`), divisor n − 1, over fitted rows.
  - `moments(sample) -> pl.DataFrame`: rows `revision`, `error`, `remainder`, with `mean` and `sd` (divisor n − 1).
  - Both leave-one-out helpers take the sample as given and call `fit` on subsets. The caller passes only fitted rows: `fitted(sample) -> pl.DataFrame` keeps the rows with a non-null `error` (total private), and the proxy sample has no unfitted rows.
  - `leave_one_regime_out(sample: pl.DataFrame, fit: Callable[[pl.DataFrame], SlopeFit]) -> pl.DataFrame`: one row per regime present, in `REGIMES` order: `regime`, `n`, `clusters`, `slope`, `low`, `high`, each from `fit` on the rows outside that regime.
  - `leave_one_year_out(sample, fit) -> pl.DataFrame`: one row per benchmark year dropped, sorted: `benchmark_year`, `n`, `clusters`, `slope`, `low`, `high`.
  - `year_refit_summary(refits: pl.DataFrame, full: SlopeFit) -> dict`: `refits` (row count), `min_slope`, `max_slope`, `influential_year` (largest absolute change from `full.slope`), `influential_slope`.

- [x] **Step 1: Write the failing tests** (golden values computed on 2026-12-13 with statsmodels `OLS(...).fit(cov_type="HC3", use_t=True)`):
  - `test_hc3_matches_an_independent_fit`: `e = [-3, -1, 0, 2, 5, 1]`, `R = [-2, 0.5, 1, 2.5, 6, 0]` as a six-year sample: `slope` 0.941964, `se` 0.212357, `low` 0.352365, `high` 1.531563, `p_zero` 0.011371, `p_one` 0.798159, `r_squared` 0.899341, all to 1e-6, `n` 6
  - `test_variance_decomposition_adds_up`: on the same sample, `Var(R)` 7.366667, `Var(e)` 7.466667, `Var(u)` 0.766667, `2 Cov(e, u)` −0.866667, the three terms sum to `Var(R)` to 1e-12, and the shares sum to 1
  - `test_an_exact_slope_is_recovered`: `R = 2e + 3` gives slope 2 and `se` 0, both to 1e-9 (p-values not asserted)
  - `test_total_private_sample_rows`: on synthetic inputs, 2009–2025 rows carry the article's cells, `private_revision` is the 10 private contributions' sum (government left out), `remainder` is revision less error, and 2026 has the schedule forecast, the preliminary total nonfarm value and null `error`
  - `test_the_2026_row_never_enters_the_fit`: an outlying 2026 value leaves `fit_total_private` unchanged
  - `test_leave_one_regime_out_drops_each_regime`: on a 2009–2026 synthetic sample whose 2026 row has a null `error`, `leave_one_regime_out(fitted(sample), fit_total_private)` gives four rows with `n` 14, 8, 13 and 16, in `REGIMES` order
  - `test_leave_one_year_out_names_the_outlier`: on the same sample with one outlying year, `leave_one_year_out(fitted(sample), fit_total_private)` has 17 rows, each with `n` 16, none for 2026, and the row for 2011 is present. `year_refit_summary` names the outlying year, gives `refits` 17 and `min_slope <= max_slope`
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_birth_death_benchmark.py -q`. Expected: `ImportError` for `ols_hc3`.
- [x] **Step 3: Implement** the Interfaces. `leave_one_regime_out` and `leave_one_year_out` call `fit` on each subset, so Task 3 reuses them.
> Deviation: the implementer added a public helper `slope_fit(...)` that Task 3 reuses to build a `SlopeFit` from a clustered fit, and one extra test, `test_moments_use_the_sample_divisor`. Source: ledger, Task 2.
- [x] **Step 4: Run the tests to verify they pass.** Run: the Step 2 command. Expected: all pass.
- [x] **Step 5: Commit.** `git add src/ces_revisions/birth_death_benchmark.py tests/test_birth_death_benchmark.py`, then `git commit -m "Fit the O13 total-private benchmark revision on the birth–death forecast error"`.

### Task 3: The supersector proxy sample and fits

**Files:**
- Modify: `src/ces_revisions/birth_death_benchmark.py`
- Test: `tests/test_birth_death_benchmark.py`

**Interfaces:**
- Consumes: Tasks 1 and 2. `ols_clustered`.
- Produces:
  - `proxy_sample(in_force: pl.DataFrame, benchmarks: pl.DataFrame) -> pl.DataFrame`: one row per private supersector and benchmark year 2004–2025: `benchmark_year`, `supersector`, `forecast_sum`, `revision` (its final `sector_contribution`), `source_locator`, `regime`, `straddles`, `change_marks`. Raises `ValueError` naming any supersector and year that lacks either side.
  - `fit_proxy(sample: pl.DataFrame, *, year_effects: bool) -> SlopeFit`: OLS of `revision` on supersector dummies (all but the first present), benchmark-year dummies when `year_effects` (all but the first present), and `forecast_sum / 100`. The design is built from the rows given, so a subset has no empty dummy column. CR1 errors clustered by `benchmark_year`. `slope` is θ per 100 thousand of forecast. `p_one` and `r_squared` are `None`.

- [x] **Step 1: Write the failing tests** (golden values from statsmodels `cov_type="cluster"` on 2026-12-13, which equal `ols_clustered`):
  - `test_proxy_fits_match_an_independent_fit`: 3 supersectors × 4 years, `forecast_sum = [500, 700, 300, 900, 200, 400, 800, 600, 100, 300, 200, 700]`, `revision = [1, -2, 0.5, 3, -1, 2, 1, -0.5, 0.2, 1.5, -2, 1]`, supersector-major order. Primary: slope 0.173620, se 0.365894. Secondary: slope 0.220988, se 0.144672. Both to 1e-6, `clusters` 4
  - `test_an_exact_theta_is_recovered_after_dropping_the_reference_year`: revisions built as supersector effect + year effect + 0.3 × `forecast_sum / 100`. The primary fit gives 0.3, also on the subset without the first year, and every slope is finite (Review Focus 2)
  - `test_proxy_sample_has_220_rows_on_a_full_input`: synthetic spans 2004–2025 with all 10 supersectors give 220 rows, and government never appears
  - `test_a_missing_contribution_is_refused`: dropping one supersector's 2010 contribution raises `ValueError` naming 2010 and the code
  - `test_proxy_leave_one_out_reuses_the_helpers`: `leave_one_regime_out(sample, partial(fit_proxy, year_effects=True))` on a 2004–2025 synthetic sample gives `clusters` 14, 13, 18 and 21, and `leave_one_year_out` gives 22 rows, each with `clusters` 21
  - `test_no_proxy_name_says_error`: no column of `proxy_sample`'s result holds the substring `error`
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_birth_death_benchmark.py -q`. Expected: `ImportError` for `proxy_sample`.
- [x] **Step 3: Implement** the Interfaces.
- [x] **Step 4: Run the tests to verify they pass.** Run: the Step 2 command. Expected: all pass.
- [x] **Step 5: Commit.** `git add src/ces_revisions/birth_death_benchmark.py tests/test_birth_death_benchmark.py`, then `git commit -m "Fit the O13 supersector proxy: benchmark revision on forecast size"`.

### Task 4: The report command and the findings skeleton

**Files:**
- Create: `scripts/birth_death_benchmark.py`
- Create: `specs/ces-revision-drivers-stage-5-findings.md`
- Modify: `CLAUDE.md` (by `specs/plans/18-copy.patch` only)
- Test: `tests/test_birth_death_benchmark_report.py`

**Interfaces:**
- Consumes: every public function of Tasks 1–3. `replace_generated` and `generated_block` from `archive_inventory`. `ces_revisions.annual.raw.PANEL_DIR`. `tests/annual_data.py`'s `artifact`.
- Produces, in `scripts/birth_death_benchmark.py`:
  - `FINDINGS = ROOT / "specs" / "ces-revision-drivers-stage-5-findings.md"`, `PANEL_DIR` (from `ces_revisions.annual.raw`), `INPUTS = ("birth_death.parquet", "benchmarks.parquet")`, `NO_VALUE = "–"`.
  - `BLOCKS`: the seven block names, in spec § Tables order: `o13-total-private-by-year`, `o13-total-private-fit`, `o13-total-private-leave-one-out`, `o13-proxy-by-year`, `o13-proxy-fits`, `o13-method-changes`, `o13-reconciliation`.
  - One renderer per block, `render_<name with underscores>(…) -> str`, each a GitHub Markdown table (or, for `o13-total-private-fit` and `o13-reconciliation`, two tables separated by a blank line). Columns follow spec § Tables 1–7. The proxy-by-year table has one row per year with the year, regime and change marks, then one `forecast sum / revision` cell per supersector, headed by `SUPERSECTOR_NAMES` (open item 5). The 2026 row of table 1 labels its revision column value as total nonfarm, preliminary. `o13-total-private-leave-one-out` holds the four regime refits, then the year summary, then the refit without 2011 (spec § 2011). `o13-proxy-fits` holds, for the primary and the secondary fit, each labeled: the full fit, the four regime refits (G 14, 13, 18 and 21) and the year summary (22 refits, G 21). Slopes, SEs and bounds print to 2 decimals, p-values to 3, thousands as whole numbers with commas.
  - `report() -> int` and `main(argv: list[str] | None = None) -> int` with the single command `report`, after the shape of `scripts/funding_staffing.py`. `report` exits 1 naming `scripts/annual_sources.py build` when an input is missing, and exits 1 printing each `run_checks` failure to stderr before writing anything. Otherwise it rewrites each block with `replace_generated(document, name, f"\n{body}\n\n")` and prints the fitted n of each part and the wall time.

- [x] **Step 1: Write the failing tests** in `tests/test_birth_death_benchmark_report.py`, with `PANEL_DIR` and `FINDINGS` monkeypatched to `tmp_path`, a findings stub holding the seven empty blocks, and the panel written from `annual_data.artifact("birth_death")` and `annual_data.artifact("benchmarks")`:
  - `test_report_refuses_without_a_built_panel`: exit 1, and stderr names `scripts/annual_sources.py build`
  - `test_a_failed_check_writes_nothing`: with one 2015 contribution changed by 1, exit 1, stderr names the check and 2015, and the findings stub is byte for byte unchanged (Review Focus 4)
  - `test_report_fills_every_generated_block`: exit 0, each block equals its renderer's output on the same frames, and the text outside the blocks is unchanged
  - `test_report_tables_hold_the_known_figures`: in the rendered blocks, the 2011 row shows error 10 and is marked straddling, the 2026 row shows forecast 899 and −79, the reconciliation shows 717 against 711, 336 against 331, −505 against −489 for 2019 and −862 against −861 for 2025, the fit tables show n 17 and n 220, the total-private leave-one-out block has a row without 2011, and `o13-proxy-fits` holds both the primary and the secondary label, G values 14, 13, 18 and 21 under each, and 22 year refits under each
  - `test_no_proxy_header_says_error`: no header line of `o13-proxy-by-year` or `o13-proxy-fits`, and no block name with `proxy`, holds `error` (Review Focus 5)
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_birth_death_benchmark_report.py -q`. Expected: a collection error, `ModuleNotFoundError: No module named 'birth_death_benchmark'`.
- [x] **Step 3: Implement** the script. Write the findings skeleton: a title naming O13, an opening paragraph naming the roadmap, plan 18 and the command, and saying not to edit the tables by hand. Then Question, Answer (left as one line, `Written in plan 18 Task 5.`), Data and sources, Results (the seven blocks, each under its own `###` heading, with the two fit formulas from the spec in ```` ```math ```` fences above their blocks), Limits and Measured cost.
> Deviation: the null 2023 mining and logging contribution (source cell `(1)`, footnote "absolute revision is less than 0.05 percent") counts as 0 in `proxy_sample` through `FOOTNOTED_ZERO_CONTRIBUTIONS`, on the owner's ruling of 2026-12-13, so the proxy n stays 220. Limits carries it as a ninth item. Source: ledger, Task 4.
- [x] **Step 4: Apply the copy patch.** Run: `git apply --check specs/plans/18-copy.patch && git apply specs/plans/18-copy.patch`. Expected: no output. If the check fails, stop, re-cut the patch against the current tree, and get the owner's approval of the re-cut patch.
- [x] **Step 5: Run the tests to verify they pass.** Run: the Step 2 command. Expected: 5 passed.
- [x] **Step 6: Run the report on the real data.** Run: `uv run python scripts/annual_sources.py build`, then `uv run python scripts/birth_death_benchmark.py report`. Expected: exit 0, total private n 17, proxy n 220. This is the first real fit.
- [x] **Step 7: Verify the gate.** Run: `uv run pytest -m "not slow and not network" -q && uv run ruff check && uv run ruff format --check`. Expected: all pass.
- [x] **Step 8: Commit.** `git add scripts/birth_death_benchmark.py tests/test_birth_death_benchmark_report.py specs/ces-revision-drivers-stage-5-findings.md CLAUDE.md`, then `git commit -m "Add the O13 report command and findings tables"`.

### Task 5: The findings prose, measured cost and the 2011 deferred item

**Files:**
- Modify: `specs/ces-revision-drivers-stage-5-findings.md` (outside the generated blocks)
- Modify: `specs/deferred_items.md`

**Interfaces:**
- Consumes: the tables Task 4 wrote.

- [x] **Step 1: Measure the cost.** Run: `rm -rf data/annual/panel`, then `/usr/bin/time -p uv run python scripts/annual_sources.py build` and `/usr/bin/time -p uv run python scripts/birth_death_benchmark.py report`. Expected: both exit 0. Record both wall times.
- [x] **Step 2: Write the prose** from the tables, after the Stage 4 findings' layout:
  - Question: the spec's two questions.
  - Answer: the total-private slope with its interval, read against the baseline of 1 and against 0, then the variance shares, saying that the remainder, not the slope, carries the news. Then θ of the primary and secondary proxy fits, each labeled, the proxy named as the forecast's size and never as its error. Give the leave-one-out results as fragility, not as a bound. Say that neither association is causal.
  - Data and sources: the two built files, the forecast-in-force rule, the private revision as the 10 private contributions, the regime rule and the straddling spans, and the sector tables by `source_locator` (Table 2 to 2017, Table 3 from 2018, open item 6).
  - Limits: the eight of spec § Findings file, quoting the 2011 article's table (+10) and prose (about 12,000 below).
  - Measured cost: the two Step 1 wall times and the sessions used.
- [x] **Step 3: Check the prose figures by hand** against the generated tables. Every number in the prose appears in a table or follows from one by the stated arithmetic.
- [x] **Step 4: Add the deferred item.** Append a section `## 18-ces-revision-drivers-stage-5 — <today>` to `specs/deferred_items.md` with one item: the `birth_death_forecast_vs_realized` row of `docs/ces-revisions-review.md` quotes the 2011 article's prose ("approximately 12,000 below"), while the article's Exhibit 6 and the keyed cells give +10. Stage 7 owns the review. Size: plan. Done when: the review row states both figures and which one the data use, or the owner drops the item. The Plan Completion Protocol adds any later items to this same section.
- [x] **Step 5: Verify.** Run: `uv run python scripts/birth_death_benchmark.py report && git diff --stat`. Expected: the report changes no generated block. `uv run ruff format --check` passes.
- [x] **Step 6: Commit.** `git add specs/ces-revision-drivers-stage-5-findings.md specs/deferred_items.md`, then `git commit -m "Write the O13 findings and defer the 2011 review conflict to Stage 7"`.

After Task 5, run the final whole-branch review (code-reviewer, Opus), then writing-plans' Plan Completion Protocol. Its retire commit moves the spec to `specs/completed/`, which is the path the CLAUDE.md bullet already cites. Step 3a ticks Stage 5 in the roadmap, and its Handoff records D1 against the Stage 5 Exit: the error is reported for total private, and the supersector rows carry the labeled proxy. Stage 7 consumes the 2011 deferred item, and Stage 8 consumes the findings file and its report command.

## Handoff to later stages

- **Stage 7 (verified literature review, O15).**
  - **What it consumes.** The deferred item in `specs/deferred_items.md`, § 18-ces-revision-drivers-stage-5: the `birth_death_forecast_vs_realized` row of `docs/ces-revisions-review.md` quotes the 2011 article's prose ("approximately 12,000 below"), while the article's Exhibit 6 and the keyed cells give +10. The O13 fit uses +10.
  - **What this changes from the roadmap's Produces.** Nothing. Stage 5 changed no review text.
- **Stage 8 (report, O16).**
  - **What it consumes.** `specs/ces-revision-drivers-stage-5-findings.md` and the command that regenerates its seven tables: `uv run python scripts/birth_death_benchmark.py report`. Run the annual build first (`uv run python scripts/annual_sources.py build`). The tables rebuild from the committed `data/annual/raw/`, so they meet Stage 8's rule for generated numbers.
  - **Hand-written figures.** The Answer, Data and sources, Limits and Measured cost prose are hand-written. No test guards them, as with Stages 1, 4 and 9.
  - **The result.** For total private, 2009–2025, the revision slope on the forecast error is near the accounting baseline of 1, so the slope is not a discovery. The remainder carries the news. The supersector proxy slope is negative with an interval that contains 0 in both fits. The leave-one-year-out table shows how much one year moves it. The proxy is the forecast's size, never its error (spec D1).
  - **What this changes from the roadmap's Produces.** The Exit's "for each supersector" is met by the labeled proxy, not by a supersector error: BLS publishes no realized birth–death value by supersector (spec D1). The primary proxy fit has 32 coefficients, not the spec's 31.
  - **Limits to carry.** The nine of the findings file, among them: 17 points for total private, the 2011 table-versus-prose conflict, four straddling spans, January 2026 marked only, and the 2023 mining and logging cell counted as 0 (owner's ruling).
  - **Traps.**
    - The built `benchmarks.parquet` holds a null final contribution for 2023 supersector `10` (source cell `(1)`). `proxy_sample` counts it as 0 only through the named constant `FOOTNOTED_ZERO_CONTRIBUTIONS`, and any other null refuses. On the total-private path the null is skipped by the sum, and `contribution_failures` would fail any null that is not about 0.
    - Sector `00` is total private in `birth_death.parquet` and total nonfarm in `benchmarks.parquet`. The code names them `TOTAL_PRIVATE` and `TOTAL_NONFARM`.
    - The 12-month check covers spans 2004–2026 only. The build holds 5 months of span 2027.
  - **Deferred.** The 2011 item above, in `specs/deferred_items.md`, § 18-ces-revision-drivers-stage-5, owned by Stage 7.
