# Stage 6 — Revision Size and Sample Coverage Implementation Plan

**Status: COMPLETE (2026-12-14)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [x]`) syntax for tracking.

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 6 — on plan completion, tick the stage and re-validate later stages against what shipped.

**Goal:** Report, in `specs/ces-revision-drivers-stage-6-findings.md`, whether CES supersector revisions are larger where and when the sample is thinner: the scaled absolute F→S and F→T revisions beside Table 1's coverage and RSE for each supersector and benchmark year, and their within-sector (primary) and across-sector (secondary) association, with every table generated (O14).

**Architecture:** A new module, `ces_revisions.sample_coverage`, builds a month-by-supersector revision sample from the vintage files (`stage_changes.parquet`, the `cesvinall` F levels of `panel.parquet`, the lapse flags of `collection_days.parquet`), assigns each month the Table 1 of its April-to-March benchmark year from `sample_panel.parquet`, runs five checks, and fits 48 OLS associations with CR1 errors clustered by benchmark year, plus 24 benchmark-month refits and leave-one-out refits. A new script, `scripts/sample_coverage.py report`, runs the checks and rewrites seven generated blocks of the findings file. No source, build or committed table changes.

**Tech Stack:** Python 3.14, Polars, NumPy, SciPy (t quantiles), pytest, ruff. No new dependency. `statsmodels` appears only in `/tmp` cross-checks through `uv run --with statsmodels`.

**Spec:** `specs/ces-revision-drivers-stage-6.md`, approved 2026-12-14, as of commit a4a187f. Executors read the spec beside this plan.

## Outline

1. The revision sample of 11 supersectors and total nonfarm, the April-to-March benchmark-year rule and the five checks  (Task 1)
   Check: on the real data every check passes, and a deliberately broken input fails each check by name.
   Needs you: open item 1, the benchmark-month check
2. Coverage and RSE by sector and year, the table by supersector and benchmark year, and the table of months kept apart  (Task 2)
   Check: 276 rows, 12 sectors by 23 years, with 2012 marked as having no table and 2010–2015 as having no RSE.
   Needs you: none
3. The 48 fits, the 24 refits without the benchmark-affected months and the leave-one-out refits  (Task 3)
   Check: on a small made-up sample the contrast and both intervals equal an independent statistics package's to six decimals.
   Needs you: none
4. The report command, the findings skeleton and two new project-guide lines  (Task 4)
   Check: one command fills all seven tables, with 21, 7 and 7 benchmark years in the three covariates' fits; it refuses to write when a check fails or either build is missing.
   Needs you: the copy patch adding the O14 bullet and command to the project guide
5. The hand-written findings and the measured cost  (Task 5)
   Check: the findings lead with the within reading, state what the data rule out, and list the eight Limits.
   Needs you: none

**Scope:** in: the revision sample, five checks, 48 fits and their refits, seven generated tables, the findings prose · out: the matched sample, a spliced RSE series, the S→T and later transitions, a Bayesian fit, point-in-time table availability (O8), any change to the builds or committed sources, any refactor of the O11 module.

## Open for plan review

1. The benchmark-month check. The spec says the later estimate of each benchmark-affected month comes from a release whose reference month is January. The data hold that for December's S and November's T, but December's T comes from the February release. Default: a month is benchmark-affected when its later estimate's release falls in a later calendar year than its first print's. This picks out the same months the spec names (December for F→S, November and December for F→T), and the check compares that with the rule from the reference month. No spec amendment, because the months do not change. Other choice: an amendment task that rewrites the spec's check sentence. Task 1.
2. Benchmark year 2020 holds only pandemic months, so the table by supersector and year shows it with 0 months in the main sample. That table counts main-sample months only. The pandemic and lapse-delayed months appear in the table kept apart. Task 2.
3. In the table kept apart, coverage is the mean over the group's months of each month's benchmark-year coverage, skipping months with no table. Task 2.
4. The year or supersector whose removal moves a contrast most is the one with the largest absolute change from the full fit, as in O11. Leave-one-out covers the 24 within fits only. Task 3.
5. The secondary interval clusters by sector-year and uses t on the number of sector-years less 1. Task 3.
6. Every dummy set (supersector, calendar month, benchmark year) is built from the rows present, dropping the first present level, so a refit that removes December or a whole year stays solvable. Task 3.
7. The new module carries its own fit design and the script its own table renderer, as the O11 and O13 scripts do. Sharing code with the O11 module is out of scope. Tasks 3 and 4.
8. The report test runs on the real builds, cached once per test session, as the O11 and O13 report tests do, so it can pin known counts. Every module test uses small made-up frames. Task 4.

## Global Constraints

- **Offline (spec).** The stage fetches nothing. Never run a network command of any script.
- **Inputs.** `ces_revisions.vintages.raw.PANEL_DIR` (`data/panel/`): `stage_changes.parquet`, `panel.parquet`, `collection_days.parquet`, built by `uv run python scripts/vintage_sources.py build`. `ces_revisions.annual.raw.PANEL_DIR` (`data/annual/panel/`): `sample_panel.parquet`, built by `uv run python scripts/annual_sources.py build`.
- **Source rows.** Only `source == "cesvinall"`, `status == "observed"` changes, and `measure == "level"`, `release_stage == "F"` levels. Never `cesnaicsrev`: it holds total nonfarm only.
- **Revision (spec § The revision sample).** `revision = 100 * abs(later_change - first_change) / first_level`, thousands over thousands, same sector and seasonal status. Never `benchmark_employment_thousands` as a denominator.
- **Drop order.** `DROPPED_MONTHS` (2025-09, 2025-10) leave before any check runs: 2025-10 has null F levels and 2025-09 a `missing_vintage` S row.
- **Benchmark year (spec).** `benchmark_year = year` from April on, else `year - 1`. The 2012 table is missing, and no month ever gets a carried-forward value.
- **No model run (spec).** OLS only. Nothing goes to Lambda.
- **Naming (spec Constraints).** Committed text outside `specs/` names this work O14 or by its findings file. No module, script, function, block marker or directory name contains `stage6` or `stage_6`. Block markers are `o14-…`.
- **Rules fixed before data (spec Anti-goals).** No join of a revision to coverage or RSE, and no fit, on the real data before Task 4 Step 6. The counts in this plan come from month counts alone.
- **Reuse.** From `ces_revisions.collection_window` import only `ols_clustered`, `five_week_interval`, `PANDEMIC_MONTHS`, `DROPPED_MONTHS`, `TRANSITIONS` and `CONFIDENCE`. Never `absolute_revisions` or `signed_revisions`, which read `cesnaicsrev`.
- **Tests and style (spec).** New module tests are hermetic and unmarked, on small synthetic frames. The gate is `uv run pytest -m "not slow and not network"`. `uv run ruff check` and `uv run ruff format --check` pass. The findings file follows CLAUDE.md's GitHub-renderable Markdown rules.

## Review Focus

1. Either build missing: the report exits 1, names the build command that each missing file needs, and leaves the findings file byte for byte unchanged (Task 4).
2. A refit that removes every December, the first benchmark year or the first supersector: the design is rebuilt from the rows left, and the contrast stays finite and exact (Task 3).
3. A month of benchmark year 2012: it never carries another year's coverage, never enters a coverage fit, and its table row is marked (Tasks 2 and 3).
4. A duplicated change or level row on the real data: the first check names the key, and the report writes nothing (Tasks 1 and 4).
5. Government in the level regime and the private supersectors in 2016 and 2017: they never enter an RSE fit, and the table by sector and year still shows the values that exist (Tasks 2 and 3).

## Decisions

The owner's design decisions of 2026-12-14 are D1–D5 in the spec.

- Plan review (owner, 2026-12-14): approved the plan with the defaults of all 8 open items. For open item 1, the spec stays unchanged, and Task 1 applies the calendar-year rule. Applies to Tasks 1–3.
- Execution (owner, 2026-12-14): subagent-driven-development, in a fresh session.

---

### Task 1: The revision sample, the benchmark-year rule and the five checks

**Files:**
- Create: `src/ces_revisions/sample_coverage.py`
- Test: `tests/test_sample_coverage.py`

**Interfaces:**
- Consumes: `DROPPED_MONTHS`, `PANDEMIC_MONTHS`, `TRANSITIONS`, `five_week_interval` from `ces_revisions.collection_window`.
- Produces, in `ces_revisions.sample_coverage`:
  - Constants: `TOTAL_NONFARM = "00"`, `GOVERNMENT = "90"`, `SUPERSECTORS = ("10", "20", "30", "40", "50", "55", "60", "65", "70", "80", "90")`, `SECTORS = (TOTAL_NONFARM, *SUPERSECTORS)`, `FIRST_TABLE_YEAR = 2003`, `LAST_TABLE_YEAR = 2025`, `MISSING_TABLE_YEAR = 2012`, `BENCHMARK_MONTHS = {"F_S": (12,), "F_T": (11, 12)}`.
  - `benchmark_year(column: str | pl.Expr) -> pl.Expr`: Int32, the year from April on, else the year less 1.
  - `revision_sample(changes: pl.DataFrame, panel: pl.DataFrame, days: pl.DataFrame) -> pl.DataFrame`: one row per sector in `SECTORS`, reference month, seasonal status and transition whose F change, F level and later change all exist, after dropping `DROPPED_MONTHS`. Columns: `sector`, `reference_month`, `seasonal_status`, `transition`, `first_change`, `later_change`, `first_level` (Int64 thousands), `first_release_month`, `later_release_month` (Date), `revision` (Float64), `benchmark_year` (Int32), `five_week`, `lapse_delayed` (Boolean), `benchmark_month` (Boolean, by rule: the calendar month is in `BENCHMARK_MONTHS[transition]`), `sample` (`"lapse"` when `lapse_delayed`, else `"pandemic"` inside `PANDEMIC_MONTHS`, else `"main"`). Raises `ValueError` when a revised month has no row in `days`.
  - Five checks, each returning `list[str]` (empty passes), each message naming the sector, month or year:
    - `key_failures(changes, panel)` (spec check 1): after the drop, no sector, month, status and stage has more than one change row, and each F change has exactly one non-null F level.
    - `coverage_failures(sample_panel)` (check 2): `coverage_percent` is null for all 12 sectors in 2012 and non-null for all 12 in every other year 2002–2025.
    - `rse_failures(sample_panel)` (check 3): `rse_value` is non-null exactly in 2002–2009 (`rse_measure` `level`) and 2016–2025 (`one_month_change`), except null for `GOVERNMENT` in the level years and for the 10 private supersectors in 2016 and 2017.
    - `span_failures(sample)` (check 4): each row's month lies from April of its `benchmark_year` to March of the next, and its `benchmark_year` lies in `FIRST_TABLE_YEAR`–`LAST_TABLE_YEAR`.
    - `benchmark_month_failures(sample)` (D5 check, open item 1): `benchmark_month` equals "the later release month's year exceeds the first release month's year" on every row.
  - `run_checks(changes, panel, sample_panel, sample) -> list[str]`: the five lists, concatenated, each message prefixed by its check's name (`keys`, `coverage`, `rse`, `spans`, `benchmark months`).

- [x] **Step 1: Write the failing tests** in `tests/test_sample_coverage.py`, on synthetic frames built by helpers in the file (a `stage_changes` frame with F, S and T rows for a few sectors and months, a matching `cesvinall` F-level panel frame, a `collection_days` frame, and a `sample_panel` frame for 12 sectors × 2002–2025 shaped like the real one):
  - `test_benchmark_year_starts_in_april`: 2010-03 → 2009, 2010-04 → 2010, 2003-05 → 2003, 2026-01 → 2025
  - `test_revision_is_scaled_by_the_first_print_level`: F change 30, S change 45, F level 6000 (thousands) gives `revision` 0.25. An SA row uses the SA level, not the NSA one
  - `test_cesnaicsrev_and_unobserved_rows_never_enter`: a `cesnaicsrev` row and a `right_censored` S row add no row
  - `test_dropped_months_leave_before_the_key_check`: a 2025-10 F row with a null level and a 2025-09 `missing_vintage` S row give no `key_failures` and no sample row
  - `test_samples_are_labelled`: 2013-10 (lapse in `days`) is `lapse`, 2020-06 is `pandemic`, 2019-06 is `main`
  - `test_benchmark_month_rule`: December F→S, November F→T and December F→T are `benchmark_month`, October F→T and November F→S are not
  - `test_a_duplicated_change_fails_the_key_check`: two S rows for sector `20`, 2015-06, NSA give one failure naming `20` and 2015-06 (Review Focus 4)
  - `test_coverage_check`: the synthetic panel passes. A 2012 coverage of 30 fails naming 2012, and a null 2014 coverage for `40` fails naming 2014 and `40`
  - `test_rse_check`: the synthetic panel passes. A level value for `90` in 2005 fails, and a missing 2018 value for `70` fails, each naming the year and sector
  - `test_span_check`: a row with month 2011-03 and `benchmark_year` 2011 fails naming 2011-03
  - `test_benchmark_month_check`: a December F→T row whose later release month is 2016-02 and first 2015-12 passes. The same row with `benchmark_month` false fails
  - `test_run_checks_names_each_check`: one failure of each kind carries its check's name
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_sample_coverage.py -q`. Expected: a collection error, `ModuleNotFoundError: No module named 'ces_revisions.sample_coverage'`.
- [x] **Step 3: Implement** the Interfaces. The module docstring names O14 and the spec's path.
- [x] **Step 4: Run the tests to verify they pass.** Run: the Step 2 command. Expected: 12 passed.
  > Deviation: 14 passed, not 12: the implementer added a test for a month missing from `days` and a test for a null F level. Later mutant-step rounds raised the file to 23 tests.
- [x] **Step 5: Check the real data in `/tmp`.** Build both panels if missing, then run a `/tmp` script under `uv run python` that calls `revision_sample` and `run_checks` and prints the main-sample month count of sector `20`, NSA, per transition. Expected: `run_checks` returns `[]`. Main months: 245 for F→S and 244 for F→T. Benchmark year 2021 has 3 main months, and 2025 has 6 (F→S) and 5 (F→T). The script joins nothing to coverage or RSE and fits nothing.
- [x] **Step 6: Commit.** `git add src/ces_revisions/sample_coverage.py tests/test_sample_coverage.py`, then `git commit -m "Add the O14 revision sample, benchmark-year rule and checks"`.

### Task 2: Covariates and the descriptive tables

**Files:**
- Modify: `src/ces_revisions/sample_coverage.py`
- Test: `tests/test_sample_coverage.py`

**Interfaces:**
- Consumes: Task 1's sample and constants.
- Produces:
  - `REVISION_COLUMNS = ("NSA_F_S", "NSA_F_T", "SA_F_S", "SA_F_T")`.
  - `covariates(sample_panel: pl.DataFrame) -> pl.DataFrame`: one row per `benchmark_year` and `sector`: `coverage` (Float64), `rse_level` (the `rse_value` where `rse_measure == "level"`, else null), `rse_change` (where `"one_month_change"`, else null), `rse_value`, `rse_measure`, `rse_definition_break`.
  - `sector_year_table(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame`: one row for each sector in `SECTORS` and benchmark year 2003–2025 (276 rows), from `main` rows: `sector`, `benchmark_year`, `months_f_s`, `months_f_t` (NSA month counts, 0 where none), the four `REVISION_COLUMNS` means, `coverage`, `rse_value`, `rse_measure`, `marks`. `marks` joins, by `, `: `no table` (2012), `RSE break` (`rse_definition_break`), `no RSE` (2010–2015 and any other null RSE). Raises `ValueError` naming the year when NSA and SA month counts differ.
  - `apart_table(sample, covariates) -> pl.DataFrame`: one row per sector in `SECTORS` and group (`pandemic`, `lapse`): `sector`, `group`, `months`, the four means, `coverage` (open item 3).

- [x] **Step 1: Write the failing tests:**
  - `test_covariates_split_the_rse_regimes`: a 2005 level value lands in `rse_level` only, a 2019 change value in `rse_change` only, and 2012 has null coverage
  - `test_sector_year_table_has_every_cell`: on a synthetic sample, 276 rows, `months_f_s` 0 for 2020, and the 2012 row of `20` has null coverage and `no table` in `marks` (Review Focus 3)
  - `test_rse_marks`: 2011 is marked `no RSE`, the break year is marked `RSE break`, and government 2005 is marked `no RSE` while its coverage shows (Review Focus 5)
  - `test_mean_and_counts`: two NSA F→S months with revisions 0.1 and 0.3 give `NSA_F_S` 0.2 and `months_f_s` 2
  - `test_apart_table_keeps_pandemic_and_lapse_apart`: a pandemic month and a lapse month land in their own rows, never in `sector_year_table`, and a lapse month in 2012 gives null `coverage` beside a non-null mean
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_sample_coverage.py -q`. Expected: `ImportError` for `covariates`.
- [x] **Step 3: Implement** the Interfaces.
- [x] **Step 4: Run the tests to verify they pass.** Run: the Step 2 command. Expected: all pass.
- [x] **Step 5: Commit.** `git add src/ces_revisions/sample_coverage.py tests/test_sample_coverage.py`, then `git commit -m "Add the O14 covariates and descriptive tables"`.

### Task 3: The fits and their refits

**Files:**
- Modify: `src/ces_revisions/sample_coverage.py`
- Test: `tests/test_sample_coverage.py`

**Interfaces:**
- Consumes: Tasks 1–2. `ols_clustered`, `CONFIDENCE` from `ces_revisions.collection_window`.
- Produces:
  - Constants: `COVARIATES = ("coverage", "rse_level", "rse_change")`, `COVARIATE_YEARS = {"coverage": (2003, 2025), "rse_level": (2003, 2009), "rse_change": (2018, 2025)}`, `CONTRAST_UNIT = {"coverage": 10.0, "rse_level": 0.1, "rse_change": 0.1}`, `READINGS = ("within", "across")`, `FORMS = ("trend", "year")`, `FIT_KEYS = ["covariate", "seasonal_status", "transition", "reading", "form"]`.
  - `fit_frame(sample, covariates, covariate: str) -> pl.DataFrame`: the `main` rows of `SUPERSECTORS` (never `TOTAL_NONFARM`) with `benchmark_year` in `COVARIATE_YEARS[covariate]` and a non-null covariate, which is joined as column `x`.
  - `ContrastFit`, a frozen dataclass: `n: int`, `clusters: int`, `contrast: float`, `se: float`, `low: float`, `high: float`.
  - `fit_contrast(frame: pl.DataFrame, covariate: str, *, reading: str, form: str, cluster: str = "year") -> ContrastFit`: OLS of `revision` on an intercept, supersector dummies (`within` only), `x`, 11 calendar-month dummies, `five_week`, and either `benchmark_year` as a linear term (`trend`) or benchmark-year dummies (`year`). All dummies come from the rows present (open item 6). CR1 errors clustered by `benchmark_year` (`cluster="year"`) or by sector and year (`"sector_year"`). `contrast = CONTRAST_UNIT[covariate] * beta_x`, and the interval uses t on `clusters - 1`.
  - `association_fits(sample, covariates) -> pl.DataFrame`: 48 rows, `FIT_KEYS` plus `n`, `clusters`, `contrast`, `se`, `low`, `high`, `sector_year_clusters`, `sector_year_low`, `sector_year_high`, sorted by `FIT_KEYS`.
  - `ruled_out(fits) -> pl.DataFrame`: the within rows grouped by `covariate`, `seasonal_status`, `transition`: `low` (min of both forms' `low`), `high` (max of `high`).
  - `benchmark_month_refits(sample, covariates) -> pl.DataFrame`: the 24 within fits: `FIT_KEYS`, `n`, `contrast`, `low`, `high`, then `refit_n`, `refit_contrast`, `refit_low`, `refit_high` from the fit without `benchmark_month` rows.
  - `leave_one_out(sample, covariates) -> pl.DataFrame`: 48 rows, each within fit by `dropped` (`"benchmark_year"`, `"supersector"`): `FIT_KEYS`, `dropped`, `refits`, `contrast`, `min_contrast`, `max_contrast`, `influential` (String), `influential_contrast` (open item 4).

- [x] **Step 1: Write the failing tests**, on a synthetic sample whose `revision` is built exactly as supersector effect + benchmark-year effect + calendar-month effect + 0.2 × `five_week` + 0.004 × coverage, over 4 supersectors × 6 benchmark years × 12 months:
  - `test_the_year_form_recovers_an_exact_slope`: the within year-form contrast for coverage is 0.04 (per 10 points) to 1e-9, with a finite `se` (filter `RuntimeWarning` from the rank-deficient CR1 covariance, as `tests/test_funding_staffing.py` does)
  - `test_refits_without_december_or_the_first_year_or_sector_stay_exact`: dropping every December, the first benchmark year or the first supersector still gives 0.04 (Review Focus 2)
  - `test_fit_frame_keeps_each_covariate_in_its_years`: `rse_level` rows hold only 2003–2009 and no `90`, `rse_change` rows only 2018 on, `coverage` rows no 2012 and no `00` (Review Focus 3 and 5)
  - `test_association_fits_has_48_rows`: one row per `FIT_KEYS` combination, and `clusters` equals the count of distinct benchmark years in each frame
  - `test_rse_contrast_is_per_tenth_of_a_point`: with revision 0.5 × `x` exactly, the `rse_change` contrast is 0.05
  - `test_sector_year_interval_uses_its_own_clusters`: `sector_year_clusters` is the count of distinct sector-years
  - `test_ruled_out_spans_both_forms`: two within rows with intervals (−1, 2) and (0, 3) give (−1, 3)
  - `test_benchmark_month_refits_drop_the_rule_months`: `refit_n` equals `n` less the `benchmark_month` rows of that frame
  - `test_leave_one_out_names_the_influential_unit`: a planted outlier year gives that year as `influential`, and `refits` equals the count of years (or supersectors)
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_sample_coverage.py -q`. Expected: `ImportError` for `fit_contrast`.
- [x] **Step 3: Implement** the Interfaces.
- [x] **Step 4: Run the tests to verify they pass.** Run: the Step 2 command. Expected: all pass.
- [x] **Step 5: Cross-check in `/tmp`.** On a synthetic frame with noise, compare one within year-form fit with `statsmodels` OLS, `cov_type="cluster"` grouped by benchmark year, under `uv run --with statsmodels python /tmp/…`. Expected: contrast, `se`, `low` and `high` agree to 6 decimals. This step uses no real data.
- [x] **Step 6: Commit.** `git add src/ces_revisions/sample_coverage.py tests/test_sample_coverage.py`, then `git commit -m "Fit the O14 coverage and RSE associations with their refits"`.

### Task 4: The report command and the findings skeleton

**Files:**
- Create: `scripts/sample_coverage.py`
- Create: `specs/ces-revision-drivers-stage-6-findings.md`
- Modify: `CLAUDE.md` (by `specs/plans/19-copy.patch` only)
- Test: `tests/test_sample_coverage_report.py`

**Interfaces:**
- Consumes: every public function of Tasks 1–3. `replace_generated` and `generated_block` from `archive_inventory`. Both `PANEL_DIR`s. `tests/vintage_data.py` (`stage_changes`, `long_panel`, `collection_days`) and `tests/annual_data.py` (`artifact("sample_panel")`).
- Produces, in `scripts/sample_coverage.py`:
  - `FINDINGS = ROOT / "specs" / "ces-revision-drivers-stage-6-findings.md"`, `VINTAGE_PANEL_DIR`, `ANNUAL_PANEL_DIR`, `VINTAGE_INPUTS = ("stage_changes.parquet", "panel.parquet", "collection_days.parquet")`, `ANNUAL_INPUTS = ("sample_panel.parquet",)`, `NO_VALUE = "–"`.
  - `BLOCKS`, in spec § Tables order: `o14-by-sector-year`, `o14-within-fits`, `o14-ruled-out`, `o14-across-fits`, `o14-leave-one-out`, `o14-benchmark-months`, `o14-apart`.
  - One renderer per block, `render_<name with underscores, without o14>(…) -> str`, each a GitHub Markdown table. Columns follow spec § Tables 1–7. The across-fits table's heading row or caption says `secondary`. Each RSE row says `few clusters`, and each sector-year interval is headed `optimistic`. Contrasts, SEs and bounds print to 3 decimals, coverage and RSE as published, revisions to 3 decimals.
  - `report() -> int` and `main(argv: list[str] | None = None) -> int` with the single command `report`, after the shape of `scripts/funding_staffing.py`. `report` exits 1 naming `scripts/vintage_sources.py build` or `scripts/annual_sources.py build` for each missing input, and exits 1 printing each `run_checks` failure to stderr before writing anything. Otherwise it rewrites each block with `replace_generated(document, name, f"\n{body}\n\n")` and prints each covariate's n and G and the wall time. It reads `panel.parquet` with `pl.scan_parquet` filtered to the `cesvinall` F levels.

- [x] **Step 1: Write the failing tests** in `tests/test_sample_coverage_report.py`, with both panel dirs and `FINDINGS` monkeypatched to `tmp_path`, a findings stub holding the seven empty blocks, and the panels written from the cached real builds:
  - `test_report_refuses_without_the_vintage_build` and `test_report_refuses_without_the_annual_build`: exit 1, stderr names the right build command, and the stub is unchanged (Review Focus 1)
  - `test_a_failed_check_writes_nothing`: with one `stage_changes` row duplicated, exit 1, stderr names `keys`, and the stub is byte for byte unchanged (Review Focus 4)
  - `test_report_fills_every_generated_block`: exit 0, each block equals its renderer's output on the same frames, and the text outside the blocks is unchanged
  - `test_report_tables_hold_the_known_counts`: the by-sector-year block has 276 data rows and every 2012 row says `no table`. The within-fits block shows n 2563 (coverage, F→S), 2552 (coverage, F→T), 830 (level RSE), 748 and 737 (change RSE, F→S and F→T), with G 21, 7 and 7. The across-fits block says `secondary`. The apart block has 24 rows
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_sample_coverage_report.py -q`. Expected: a collection error, `ModuleNotFoundError: No module named 'sample_coverage'`.
- [x] **Step 3: Implement** the script. Write the findings skeleton: a title naming O14, an opening paragraph naming the roadmap, plan 19 and the command, and saying not to edit the tables by hand. Then Question, Answer (one line, `Written in plan 19 Task 5.`), Data and sources, Results (the seven blocks, each under its own `###` heading, with the spec's fit formula in a ```` ```math ```` fence above the within block), Limits and Measured cost.
- [x] **Step 4: Apply the copy patch.** Run: `git apply --check specs/plans/19-copy.patch && git apply specs/plans/19-copy.patch`. Expected: no output. If the check fails, stop, re-cut the patch against the current tree, and get the owner's approval of the re-cut patch.
- [x] **Step 5: Run the tests to verify they pass.** Run: the Step 2 command. Expected: 5 passed.
  > Deviation: 16 passed, not 5: the mutant step added 11 tests that check each table cell against the library frame.
- [x] **Step 6: Run the report on the real data.** Run: `uv run python scripts/vintage_sources.py build && uv run python scripts/annual_sources.py build && uv run python scripts/sample_coverage.py report`. Expected: exit 0, and the printed n and G match Step 1's counts. This is the first real fit.
- [x] **Step 7: Verify the gate.** Run: `uv run pytest -m "not slow and not network" -q && uv run ruff check && uv run ruff format --check`. Expected: all pass.
- [x] **Step 8: Commit.** `git add scripts/sample_coverage.py tests/test_sample_coverage_report.py specs/ces-revision-drivers-stage-6-findings.md CLAUDE.md`, then `git commit -m "Add the O14 report command and findings tables"`.

### Task 5: The findings prose and the measured cost

**Files:**
- Modify: `specs/ces-revision-drivers-stage-6-findings.md` (outside the generated blocks)

**Interfaces:**
- Consumes: the tables Task 4 wrote.

- [x] **Step 1: Measure the cost.** Run: `/usr/bin/time -p uv run python scripts/sample_coverage.py report`. Expected: exit 0. Record the wall time, as Stage 1 measured it.
- [x] **Step 2: Write the prose** from the tables, after the Stage 4 findings' layout:
  > Deviation: the Limits list holds nine bullets, not eight: a bullet on few clusters (G 7, t on 6 degrees of freedom) joined the spec's eight. A review finding led to one wording change, "No detectable link within a sector", in the Answer's first sentence.
  - Question: the spec's two readings.
  - Answer: the within reading first (D1): for coverage, each status and transition, the contrast per 10 points with its interval in both forms, and the span that the data rule out. Then the two RSE regimes, labeled few clusters and partly built in. Then the across reading, labeled secondary and confounded by sector traits. Give the leave-one-out and benchmark-month results as fragility, not as a bound. Say that no association is causal.
  - Data and sources: the four built files, the revision formula, the benchmark-year rule, the three covariate samples (21, 7 and 7 benchmark years), and the benchmark-month rule (open item 1).
  - Limits: the eight of spec § Findings file.
  - Measured cost: the Step 1 wall time and the sessions used.
- [x] **Step 3: Check the prose figures by hand** against the generated tables. Every number in the prose appears in a table or follows from one by the stated arithmetic.
- [x] **Step 4: Verify.** Run: `uv run python scripts/sample_coverage.py report && git diff --stat`. Expected: the report changes no generated block. `uv run ruff format --check` passes.
- [x] **Step 5: Commit.** `git add specs/ces-revision-drivers-stage-6-findings.md`, then `git commit -m "Write the O14 findings"`.

After Task 5, run the final whole-branch review (code-reviewer, Opus), then writing-plans' Plan Completion Protocol. Its retire commit moves the spec to `specs/completed/`, which is the path the CLAUDE.md bullet already cites. Step 3a ticks Stage 6 in the roadmap, and its Handoff tells Stage 8 the findings file and its command.

## Handoff to later stages

- **Stage 8 (report, O16).**
  - **What it consumes.** `specs/ces-revision-drivers-stage-6-findings.md` and the command that regenerates its seven tables: `uv run python scripts/sample_coverage.py report`. Run both builds first (`uv run python scripts/vintage_sources.py build` and `uv run python scripts/annual_sources.py build`). The tables rebuild from the committed `data/raw/` and `data/annual/raw/`, so they meet Stage 8's rule for generated numbers.
  - **Hand-written figures.** The Answer, Data and sources, Limits and Measured cost prose are hand-written. No test guards them, as with Stages 1, 4, 5 and 9.
  - **The result.** Within a sector, no coverage interval excludes zero, and the data rule out only large effects, because coverage moves about 2.8 points within a sector. The level-RSE link rests on mining and logging. The across-sector fits are secondary and confounded. The findings call no association causal.
  - **What this changes from the roadmap's Produces.** Nothing.
  - **Limits to carry.** The nine of the findings file, among them: the 2012 table is missing, RSE has two regimes and none in 2010–2015, RSE fits have 7 clusters, and the benchmark-affected months carry part of the re-level.
  - **Traps.**
    - The benchmark-month check uses the calendar-year rule (the later release falls in a later year than the first print), not the spec's January-release wording, because December's F→T estimate comes from the February release (owner, 2026-12-14). It picks the same months.
    - The module fixes `LAST_TABLE_YEAR = 2025`. After the next vintage refresh, the span check fails loudly for any month from April 2026 until the constant moves. The deferred item in `specs/deferred_items.md`, § 19-ces-revision-drivers-stage-6, holds this.
    - "Moves it most" in the leave-one-out table follows leverage, not only contamination. The prose never calls that unit an outlier.
