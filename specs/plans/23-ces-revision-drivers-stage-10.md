# Stage 10 Supersector News and Noise Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 10

**Goal:** Estimate the posterior news share of six revisions (F→S, S→T and T→B, each NSA and SA) for each of the 11 supersectors, from one independent state-space model per supersector, with the final benchmark and the seasonal revisions inside it.

**Architecture:** Approach A of the spec. A new package `src/ces_revisions/sector_model/` reuses the pilot's dummy-seasonal layout, the Kalman engine and the run harness by import, and never changes `src/ces_revisions/pilot/`. Each supersector panel has eight cells a month and each model 20 states. `scripts/sector_model_run.py` drives the prior predictive check, the fits, the SBC and the shares record. The SBC and the real-panel fits run on the owner's host (D1, not yet chosen); this plan writes their commands and never runs them.

**Tech Stack:** Python 3.14, JAX float64, NumPyro (NUTS), ArviZ 1.x, Polars, NumPy, pytest.

**Spec:** `specs/ces-revision-drivers-stage-10.md`

## Outline

1. Each supersector gets a panel of eight monthly cells, 2003-05 to 2026-01, with its final March benchmarks and its recoding offsets  (Tasks 1-2)
   Check: every sector has 273 months, 22 anchors and the same observed counts; only sector 55 has sampled recoding shifts.
   Needs you: open items 1 and 2.
2. The 20-state model, its priors and its six news shares, checked row by row and against simulation  (Tasks 3-5)
   Check: each of the eight rows matches its equation, and each share's noise term matches a long simulation.
   Needs you: open items 3 and 4.
3. The prior predictive check for each supersector, on the Mac  (Task 6)
   Check: all 11 sectors pass the base check; the doubled-scale run is reported beside it.
   Needs you: open item 5.
4. A synthetic recovery fit, the fit command and the side-by-side launch  (Task 7)
   Check: a fit to a simulated sector panel recovers all six shares, and one command line per sector starts the 11 fits.
   Needs you: open item 7.
5. The four-chain SBC on sector 10's design, as code and a short local smoke run  (Task 8)
   Check: a replicate missing from the SBC directory makes the summary fail and name it.
   Needs you: open item 6.
6. The shares record, its findings table and the project instructions  (Task 9)
   Check: a sector that fails Req 18 shows "fails Req 18" in place of its shares.
   Needs you: approve the instruction-file copy patch.
7. Owner gates: the SBC, one timed fit, then the other ten fits on the chosen host  (Tasks 10-12)
   Check: the SBC passes its pre-registered rule, and each fit meets Req 18 or has a recorded failure.
   Needs you: choose the host, start each run, and copy the run directories back.
8. The findings file  (Task 13)
   Check: the findings show 11 sectors by six shares, the national shares beside them, the cost, the host and the sessions used.
   Needs you: a read of the findings' prose.

**Scope:** in: the sector panel, model, simulator, checks, SBC, shares, run script, tests, the findings file and one instruction-file bullet · out: the joint model, M and the post-March recursion, the preliminary benchmark, Student-t errors and covariates, the paper, any change to `pilot/` or its evidence.

## Open for plan review

1. **Sector 55's two recodings with no recorded size (2013 and 2025).** Their March reconstruction term in the wedge fixtures is exactly 0, so BLS's published revision already holds the recoding, and the event year's own anchor is on the new basis. Default: each event gets one sampled shift, Normal(0, 500 × the sector's prior scale), in the offset of its own year's anchor and every later anchor. The 2013 shift moves the anchors 2013–2025, and the 2025 shift moves the 2025 anchor. Other choice: later anchors only, as the known-size offsets work; then the 2025 event moves nothing and adds no site. Task 2.
2. **Pinned sector constants.** Default: each sector's weight (its share of total nonfarm NSA employment, 2015–19), its April 2003 level and its 2002–2003 trend are constants tied to the vintage `cesvinall:2026-01`, and a test recomputes them from that vintage. A BLS refresh then cannot move the priors without a failing test. The starting-state spreads keep the pilot's proportions to the level (5.6% for the level). Task 1.
3. **Factor-news priors.** Default: the seasonal-factor news has zero mean, and its log-scale spread widens by the sector spread like every other log-normal scale (0.7 becomes 0.92). The noise spreads are not widened, because each noise scale is centered on the sector's own news scale, which is already widened. Task 4.
4. **Rounding shared by an NSA row and its adjustment row.** Default: modeled. An NSA change and the adjustment change of the same release share the two NSA levels, so their rounding covariance is 2/12. The rounding shared by adjacent months of one release stays out, as in the pilot. Task 4.
5. **Prior predictive pass bars.** Default: the pilot's monthly bars scaled by the sector's prior scale (the median absolute F→T revision in 20–100 thousand for at least 80% of draws, and 0.1%–5% of months above 250 thousand). The annual bar: at least 80% of draws put the median absolute annual T→B revision at or below 0.5% of the 2015–19 total nonfarm level, scaled the same way. The base prior gates the stage; the doubled run is reported only, as in Stage 2, where it failed. A sector-10 failure is reported with the rounding floor beside it, and you rule. Task 6.
6. **SBC settings.** Default: the full sector-10 panel (273 months), four chains per replicate from dispersed starts, each worker process given four host devices, 1000 warmup and 250 draws per chain, and ranks from 99 evenly spaced pooled draws. The cost is near 60 fits. Task 8.
7. **CPU pinning for side-by-side fits.** Default: on Linux, the fit command pins its process to N CPUs, the K-th block of N, before JAX loads. No XLA flag is named, because none is verified. Each run records the CPUs it had. On the Mac the option is refused. The timed fit at the owner gate confirms that one fit stays on its CPUs. Task 7.
8. **The timed fit's sector.** Default: sector 10, the SBC's design, so the fit and an SBC replicate compare. Task 11.
9. **The synthetic recovery bar.** Default: a fit at fixed seeds to a sector-10 panel simulated over 2010–2019 holds each share's true value inside its central 99% interval. Task 7.
10. **The shares record.** Default: it takes exactly one run for each of the 11 sectors (a refit replaces its sector's failed run) and refuses a run of another sector or one fit to other data. A sector that fails Req 18 keeps its diagnostics and shows no share. Task 9.

## Global Constraints

- No change to `src/ces_revisions/pilot/`, `docs/runs/stage-6/`, or `specs/findings/ces-revision-drivers-stage-2-findings.md`. The new package imports from `pilot/` only.
- Req 18 (`specs/completed/ces-revisions.md`), MCMC part: four dispersed chains, rank-normalized R-hat below 1.01, bulk and tail ESS above 400 for every reported share, zero post-warmup divergences, acceptable E-BFMI, and no systematic tree-depth saturation. `src/ces_revisions/runs/diagnostics.py` computes them.
- NUTS runs at `TARGET_ACCEPT_PROB = 0.95` from `pilot/model.py`, for the fit and every SBC replicate.
- Float64 JAX: `numpyro.enable_x64()` and `numpyro.set_host_device_count` run before the first JAX operation. Pass `devices.chain_method(n)` to `MCMC`, never `"parallel"`.
- Seeds depend only on the seed argument and the sector, and for SBC on the replicate index. A share never changes with the host, the worker count or the shard split.
- Python 3.14 and the uv 0.13 series, with no new runtime dependency. No network command.
- No session connects to a billed host, rents one, or starts the SBC or a real-panel fit. The plan names no host. A session runs only the pytest tiers, the prior predictive check and the synthetic smoke runs on the Mac.
- A share from a fit that failed Req 18 is never quoted as an estimate.
- The NSA B rows never enter the likelihood, so a benchmark year never counts as 12 independent observations.
- Markdown in `specs/` follows CLAUDE.md's conventions (math in ```` ```math ```` fences and `` $`…`$ ``, real headings, `\` hard breaks). The findings prose follows the plain-technical-English rule.

## Review Focus

1. A BLS vintage refresh moves a sector's weight or starting values without notice, so a refit runs on other priors (Task 1's recompute test fails when `cesvinall:2026-01` changes or is gone).
2. Sector 55's sampled shift lands on the wrong anchors, so its benchmark news absorbs a recoding (Task 2's shift-loading test pins the exact anchor rows).
3. An NSA cell and an SA cell from different releases are differenced into an adjustment change after a data refresh (Task 2's refusal test).
4. A sector that fails Req 18 renders with numbers in the findings table (Task 9's rendering test).
5. The shares record accepts a run of another sector, a run fit to an older panel, or ten sectors instead of 11 (Task 9's refusal tests); and the SBC summary passes with a replicate missing (Task 8's test).

## Decisions

- **D1** (owner, plan review, 2026-12-16): approved the plan, the copy patch and every open-item default as written ("Approve all"). Applied in: Tasks 1-13.
- **D2** (owner, 2026-12-16): corrected Task 5's SA rounding targets to 4/12 (monthly) and 74/12 (annual), from 8/12 and 122/12, after an outside review. `J − aJ` cancels the NSA rounding draw that J and aJ share. `derived` and the model do not change. Applied in: Task 5.
- **D3** (owner, 2026-12-16): the shares test in Task 5 compares each revision's variance with its target within 4 Monte Carlo standard errors, with the simulated panel as the unit, over 1,000 panels in place of 50. It also asserts that the standard error is at most 1% of the target. The earlier `rel=0.03` was about one standard error for the annual cases (about 50 × 39 values), so a correct `derived` could fail it, and a looser fixed tolerance could pass a wrong one. Applied in: Task 5.

---

### Task 1: Pinned sector constants

**Files:**
- Create: `src/ces_revisions/sector_model/__init__.py`
- Create: `src/ces_revisions/sector_model/sectors.py`
- Test: `tests/test_sector_constants.py`

**Interfaces:**
- Consumes: `vintage_data.levels()` (tests), `operator_data.artifact("benchmark_fixtures")` (tests), `ces_revisions.operators.SECTOR_ORDER`.
- Produces, in `sector_model/sectors.py`:
  - `PIN_VINTAGE = "cesvinall:2026-01"`, `WEIGHT_YEARS = (2015, 2019)`, `PRIOR_EXPONENT = 0.7`, `SECTOR_LOG_SPREAD = 0.6`.
  - `SECTOR_SHARE: dict[str, float]` (6 decimals), `INITIAL_LEVEL: dict[str, float]` (April 2003 NSA level), `INITIAL_SLOPE_CHANGE: dict[str, int]` (December 2003 less December 2001 NSA level), `TOTAL_LEVEL: float` (sector `00`'s 2015–19 mean, 146515.9), `UNSIZED_EVENT_YEARS: dict[str, tuple[int, ...]] = {"55": (2013, 2025)}`.
  - `prior_scale(sector: str) -> float` = `SECTOR_SHARE[sector] ** PRIOR_EXPONENT`.
  - `INITIAL_SD_SHARE: dict[str, float]` = level 5000/89408, slope 300/89408, lagged value 5000/89408, seasonal 2000/89408, news and factor news 100/89408 (the pilot's `INITIAL_SD` over its 89,408 level).
  - `initial_moments(sector: str, state_names: tuple[str, ...]) -> tuple[np.ndarray, np.ndarray]`: means (level and lagged value at `INITIAL_LEVEL`, slope at `INITIAL_SLOPE_CHANGE / 24`, every other state 0) and SDs (`INITIAL_SD_SHARE` times `INITIAL_LEVEL`), in `state_names` order. A seasonal state is any name starting `seasonal_`; a news or factor state any name starting `news_` or `factor_`.
  - `pinned_values(levels: pl.DataFrame) -> dict`: recomputes `{"share": {...}, "initial_level": {...}, "slope_change": {...}, "total_level": float}` from the NSA rows of `PIN_VINTAGE`; raises `ValueError` naming `PIN_VINTAGE` when that vintage has no rows.

The values (from `cesvinall:2026-01`, checked 2026-12-16):

| Sector | Share | April 2003 level | Dec 2003 less Dec 2001 |
|---|---:|---:|---:|
| 10 | 0.004928 | 556 | −23 |
| 20 | 0.047694 | 6534 | 31 |
| 30 | 0.085277 | 14563 | −1419 |
| 40 | 0.186226 | 24993 | −394 |
| 50 | 0.019193 | 3200 | −367 |
| 55 | 0.057613 | 8053 | 147 |
| 60 | 0.140575 | 15917 | 74 |
| 65 | 0.157875 | 16938 | 929 |
| 70 | 0.108865 | 11984 | 360 |
| 80 | 0.039319 | 5394 | 65 |
| 90 | 0.152434 | 22000 | 206 |

- [ ] **Step 1: Build the offline artifacts**

Run: `uv run python scripts/vintage_sources.py build && uv run python scripts/annual_sources.py build && uv run python scripts/operator_artifacts.py build`
Expected: exit 0. Every later task reads `data/panel/`, `data/annual/panel/` and `data/operators/`.

- [ ] **Step 2: Write the failing tests**

```python
def test_pinned_constants_are_the_named_vintages_values():
    recomputed = pinned_values(vintage_data.levels())
    assert PIN_VINTAGE == "cesvinall:2026-01"
    assert set(SECTOR_SHARE) == set(INITIAL_LEVEL) == set(SECTOR_ORDER)
    for sector in SECTOR_ORDER:
        assert SECTOR_SHARE[sector] == pytest.approx(recomputed["share"][sector], abs=5e-7)
        assert INITIAL_LEVEL[sector] == recomputed["initial_level"][sector]
        assert INITIAL_SLOPE_CHANGE[sector] == recomputed["slope_change"][sector]
    assert TOTAL_LEVEL == pytest.approx(recomputed["total_level"], abs=0.05)


def test_a_missing_pin_vintage_raises():
    levels = vintage_data.levels().filter(pl.col("vintage_id") != PIN_VINTAGE)
    with pytest.raises(ValueError, match="cesvinall:2026-01"):
        pinned_values(levels)


def test_sector_10_prior_scale_and_initial_moments():
    names = ("level", "slope", "lagged_value", "seasonal_0", "news_s", "factor_b")
    mean, sd = initial_moments("10", names)
    assert prior_scale("10") == pytest.approx(0.004928**0.7, rel=1e-6)
    np.testing.assert_allclose(mean, [556.0, -23 / 24, 556.0, 0.0, 0.0, 0.0])
    np.testing.assert_allclose(
        sd, 556.0 * np.array([5000, 300, 5000, 2000, 100, 100]) / 89_408.0
    )


def test_initial_level_sd_covers_every_later_reconstruction():
    fixtures = operator_data.artifact("benchmark_fixtures")
    marches = fixtures.filter(pl.col("wedge_weight") == 1.0)
    for sector in SECTOR_ORDER:
        terms = marches.filter(pl.col("sector") == sector)["reconstruction_term_thousands"]
        _, sd = initial_moments(sector, ("level",))
        assert sd[0] > terms.abs().sum(), sector
```

- [ ] **Step 3: Run the tests to see them fail**

Run: `uv run pytest tests/test_sector_constants.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'ces_revisions.sector_model'`.

- [ ] **Step 4: Implement `sector_model/__init__.py` (docstring naming the modules, as `pilot/__init__.py` does) and `sector_model/sectors.py` with the constants and functions above**

`pinned_values` takes the 2015–19 sum of each sector's monthly NSA level over sector `00`'s, as the share.

- [ ] **Step 5: Run the tests to see them pass**

Run: `uv run pytest tests/test_sector_constants.py -v`
Expected: 4 passed.

- [ ] **Step 6: Commit**

```bash
git add src/ces_revisions/sector_model/__init__.py src/ces_revisions/sector_model/sectors.py tests/test_sector_constants.py
git commit -m "feat(sector_model): pin each supersector's weight and initial state to cesvinall:2026-01"
```

### Task 2: The supersector panel

**Files:**
- Create: `src/ces_revisions/sector_model/panel.py`
- Create: `src/ces_revisions/sector_model/assembly.py`
- Test: `tests/test_sector_assembly.py`

**Interfaces:**
- Consumes: `pilot.panel.CELL_SCHEMA`, `pilot.panel.CRISIS_MONTHS`, `pilot.panel.benchmark_year_of`, `pilot.assembly.CARRIER_PUBLICATION`, `collection_window.five_week_interval`, `sectors.UNSIZED_EVENT_YEARS`, `vintages.months.month_range`.
- Produces, in `sector_model/panel.py`:
  - `FIRST_MONTH = date(2003, 5, 1)`, `NSA_COLUMNS = ("F", "S", "T")`, `ADJUSTMENT_COLUMNS = ("aF", "aS", "aT", "aB")`, `COLUMNS = ("F", "S", "T", "anchor", "aF", "aS", "aT", "aB")`, `ANCHOR_COLUMN = 3`, `ANCHOR_YEARS = tuple(range(2004, 2026))`.
  - `NSA_ROUNDING_VARIANCE = 2/12`, `ADJUSTMENT_ROUNDING_VARIANCE = 4/12`, `SHARED_ROUNDING_COVARIANCE = 2/12`, `ANCHOR_ROUNDING_VARIANCE = 1/12`.
  - `@dataclass(frozen=True) class SectorPanel` with fields `sector: str`, `reference_months: tuple[date, ...]`, `y: np.ndarray` (T, 8) float64, `anchor_offset` (T,) float64, `shift_years: tuple[int, ...]`, `shift_loading` (T, len(shift_years)) float64, `calendar_level` (T,) float64 (1.0 for a five-week month), `calendar_change` (T,) float64 (this month's flag less last month's, the first row's lag being 2003-04), `crisis` (T,) bool, `benchmark_year` (T,) int64, `cells: pl.DataFrame` (`CELL_SCHEMA`); `__post_init__` validates shapes and dtypes as `AggregatePanel` does; `num_steps`, `observed_any()`, `window(first, last) -> SectorPanel` (keeps `shift_years`, slices `shift_loading`).
- Produces, in `sector_model/assembly.py`:
  - `ARTIFACT_PATHS` for `stage_changes`, `stage_labels` (`data/panel/`), `benchmark_fixtures` (`data/operators/`), `reconstruction_events`, `publication_calendar` (`data/annual/panel/`).
  - `build_sector_panel(sector: str, *, stage_changes, stage_labels, benchmark_fixtures, reconstruction_events, publication_calendar) -> SectorPanel`.
  - `unsized_event_years(reconstruction_events: pl.DataFrame, sector: str) -> tuple[int, ...]`: benchmark years in `ANCHOR_YEARS` of events that list the sector with a null `effect_thousands`.
  - `read_artifacts(root: Path = vintage_raw.ROOT) -> dict[str, pl.DataFrame]`.

Rules the builder follows (spec, Panel; open item 1):
- Rows run from `FIRST_MONTH` to the last month whose NSA F label is `observed` for the sector (2026-01 today). Cells come from the `cesvinall` rows of `stage_changes` and `stage_labels`.
- `F`, `S`, `T` are the NSA `change_thousands`. Each adjustment cell `aJ` is the NSA change less the SA change of stage J; both labels must be `observed` and share one `release_month`, else the builder raises `ValueError` naming the sector, month and stage.
- S and T labels whose `published_date` is a `benchmark_final` publication date are masked with `mask_reason = "benchmark_carrier"`, and so are `aS` and `aT` of those months.
- The anchor of year y in `ANCHOR_YEARS` is the sector's `wedge_anchor_thousands` at `wedge_weight == 1.0`. `anchor_offset` is the cumulative `reconstruction_term_thousands` of earlier years, as `pilot/assembly._anchor_rows` builds it.
- `shift_years` is `unsized_event_years(...)`; the builder raises `ValueError` if it differs from `UNSIZED_EVENT_YEARS.get(sector, ())`. Column k of `shift_loading` is 1.0 at every anchor month of year `shift_years[k]` or later, else 0.0.

- [ ] **Step 1: Write the failing tests** (on the built data, through `vintage_data`, `operator_data` and `annual_data`, as `tests/test_pilot_assembly.py` does)

```python
@pytest.mark.parametrize("sector", SECTOR_ORDER)
def test_each_sector_has_273_months_and_the_pinned_observed_counts(sector):
    panel = built(sector)
    assert panel.reference_months[0] == date(2003, 5, 1)
    assert panel.reference_months[-1] == date(2026, 1, 1)
    assert panel.num_steps == 273
    observed = dict(zip(COLUMNS, (~np.isnan(panel.y)).sum(axis=0).tolist(), strict=True))
    assert observed == {"F": 272, "S": 248, "T": 248, "anchor": 22,
                        "aF": 272, "aS": 248, "aT": 248, "aB": 270}


def test_anchors_are_marches_2004_to_2025_and_carriers_are_december_s_and_november_t():
    panel = built("10")
    anchored = [m for m, v in zip(panel.reference_months, panel.y[:, ANCHOR_COLUMN]) if not np.isnan(v)]
    assert anchored == [date(year, 3, 1) for year in range(2004, 2026)]
    carried = panel.cells.filter(pl.col("mask_reason") == "benchmark_carrier")
    assert set(zip(carried["reference_month"].dt.month(), carried["column"])) == {
        (12, "S"), (11, "T"), (12, "aS"), (11, "aT")}


def test_adjustment_cells_are_the_nsa_less_the_sa_change_of_one_release():
    # Hand check: sector 60, 2015-07, stages F and B, against stage_changes directly.
    ...  # assert value("60", date(2015, 7, 1), "aF") == nsa_F - sa_F, same for "aB"


def test_an_nsa_and_sa_cell_from_different_releases_raises():
    changes = inputs()["stage_changes"]  # move one SA F row of sector 10, 2010-06, to another release_month
    with pytest.raises(ValueError, match="10.*2010-06-01.*F"):
        build_sector_panel("10", **{**inputs(), "stage_changes": moved})


def test_sector_55_shifts_load_their_own_and_every_later_anchor():
    panel = built("55")
    assert panel.shift_years == (2013, 2025)
    rows = {m: panel.shift_loading[k].tolist() for k, m in enumerate(panel.reference_months)}
    assert rows[date(2012, 3, 1)] == [0.0, 0.0]
    assert rows[date(2013, 3, 1)] == [1.0, 0.0]
    assert rows[date(2024, 3, 1)] == [1.0, 0.0]
    assert rows[date(2025, 3, 1)] == [1.0, 1.0]
    assert rows[date(2013, 4, 1)] == [0.0, 0.0]  # not an anchor month
    assert all(built(s).shift_years == () for s in SECTOR_ORDER if s != "55")


def test_anchor_offsets_sum_earlier_years_reconstruction_terms():
    panel = built("65")
    offset = dict(zip(panel.reference_months, panel.anchor_offset.tolist()))
    assert offset[date(2013, 3, 1)] == 0.0
    assert offset[date(2014, 3, 1)] == 466.0
    assert offset[date(2016, 3, 1)] == 466.0 - 27.0
    assert offset[date(2019, 3, 1)] == 466.0 - 27.0 + 17.0


def test_calendar_flags_and_sector_10_2023_anchor_is_inferred():
    panel = built("10")
    k = panel.reference_months.index(date(2003, 5, 1))
    assert panel.calendar_change[k] == float(five_week_interval(date(2003, 5, 1))) - float(five_week_interval(date(2003, 4, 1)))
    assert panel.calendar_level.tolist() == [float(five_week_interval(m)) for m in panel.reference_months]
    status = cell(panel, date(2023, 3, 1), "anchor")["status"]
    assert status == "inferred_from_archive"
```

The helpers `inputs()`, `built(sector)` (cached), `cell` and `value` follow `tests/test_pilot_assembly.py`. The hand-check and the raising test fill in their two `...` lines with the rows they read; their assertions are the ones in the comments. The anchor cell's `status` is `"anchor"`, or `"inferred_from_archive"` when the fixture's `revision_status` says so.

- [ ] **Step 2: Run the tests to see them fail**

Run: `uv run pytest tests/test_sector_assembly.py -v`
Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement `sector_model/panel.py` and `sector_model/assembly.py` with the interfaces and rules above**

- [ ] **Step 4: Run the tests to see them pass**

Run: `uv run pytest tests/test_sector_assembly.py -v`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add src/ces_revisions/sector_model/panel.py src/ces_revisions/sector_model/assembly.py tests/test_sector_assembly.py
git commit -m "feat(sector_model): build the eight-cell supersector panel with anchors and recoding offsets"
```

### Task 3: The 20-state layout

**Files:**
- Create: `src/ces_revisions/sector_model/layout.py`
- Test: `tests/test_sector_layout.py`

**Interfaces:**
- Consumes: `pilot.layout.LAYOUTS["dummy"]`, `pilot.layout.transition_matrix`, `shock_loading`, `shock_names`, `observation_matrix` (the pilot's four rows), `panel.COLUMNS`.
- Produces, in `sector_model/layout.py`:
  - `BASE = LAYOUTS["dummy"]`; `FACTOR_STATES = ("factor_s", "factor_t", "factor_b")`; `STATE_NAMES = (*BASE.state_names, *FACTOR_STATES)` (20 names).
  - `FACTOR_SHOCKS = ("eps_factor_s", "eps_factor_t", "eps_factor_b")`; `SHOCK_NAMES = (*shock_names(BASE), *FACTOR_SHOCKS)` (9 names).
  - `NEWS_PAIRS = {"s": ("eps_s", "eps_factor_s"), "t": ("eps_t", "eps_factor_t"), "b": ("eps_post", "eps_factor_b")}`.
  - `transition_matrix() -> np.ndarray` (20, 20): the pilot's dummy transition in the top-left 17 × 17; the factor rows are zero.
  - `shock_loading() -> np.ndarray` (20, 9): the pilot's loading in the top-left; each factor shock loads its own factor state only.
  - `observation_matrix() -> np.ndarray` (8, 20), rows in `COLUMNS` order: F, S, T and anchor are the pilot's rows padded with zeros; with `Δγ = seasonal_0 − seasonal_1`, `aF = Δγ − factor_s − factor_t − factor_b`, `aS = Δγ − factor_t − factor_b`, `aT = Δγ − factor_b`, `aB = Δγ`.
  - `CALENDAR_CHANGE_ROWS: np.ndarray` (8,) = 1.0 at F, S, T, aF, aS, aT, aB; `CALENDAR_LEVEL_ROWS` (8,) = 1.0 at the anchor. The model's calendar offset is `delta * (CALENDAR_CHANGE_ROWS * calendar_change[t] + CALENDAR_LEVEL_ROWS * calendar_level[t])`.

- [ ] **Step 1: Write the failing tests**

```python
def test_twenty_states_nine_shocks_and_the_pilot_block_unchanged():
    assert len(STATE_NAMES) == 20 and STATE_NAMES[-3:] == FACTOR_STATES
    assert len(SHOCK_NAMES) == 9
    np.testing.assert_array_equal(transition_matrix()[:17, :17], pilot_transition(BASE))
    assert not transition_matrix()[17:].any() and not transition_matrix()[:, 17:].any()


def test_factor_news_enters_no_state_but_its_own():
    loading = shock_loading()
    for state, shock in zip(FACTOR_STATES, FACTOR_SHOCKS, strict=True):
        column = loading[:, SHOCK_NAMES.index(shock)]
        assert column.tolist() == [1.0 if n == state else 0.0 for n in STATE_NAMES]


def _state(**values):
    x = np.zeros(20)
    for name, value in values.items():
        x[STATE_NAMES.index(name)] = value
    return x


def test_each_observation_row_is_its_equation():
    x = _state(level=1000.0, lagged_value=990.0, seasonal_0=7.0, seasonal_1=3.0,
               news_s=2.0, news_t=1.0, news_post=0.5,
               factor_s=0.4, factor_t=0.2, factor_b=0.1)
    rows = dict(zip(COLUMNS, observation_matrix() @ x, strict=True))
    change = 1000.0 + 7.0 - 990.0
    assert rows["F"] == pytest.approx(change - 3.5)
    assert rows["S"] == pytest.approx(change - 1.5)
    assert rows["T"] == pytest.approx(change - 0.5)
    assert rows["anchor"] == pytest.approx(1007.0)
    assert rows["aF"] == pytest.approx(4.0 - 0.7)
    assert rows["aS"] == pytest.approx(4.0 - 0.3)
    assert rows["aT"] == pytest.approx(4.0 - 0.1)
    assert rows["aB"] == pytest.approx(4.0)


def test_calendar_rows_put_the_change_on_changes_and_the_flag_on_the_anchor():
    assert dict(zip(COLUMNS, CALENDAR_CHANGE_ROWS)) == {c: (0.0 if c == "anchor" else 1.0) for c in COLUMNS}
    assert dict(zip(COLUMNS, CALENDAR_LEVEL_ROWS)) == {c: (1.0 if c == "anchor" else 0.0) for c in COLUMNS}
```

- [ ] **Step 2: Run the tests to see them fail**

Run: `uv run pytest tests/test_sector_layout.py -v`
Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement `sector_model/layout.py` by embedding the pilot's dummy matrices**

- [ ] **Step 4: Run the tests to see them pass**

Run: `uv run pytest tests/test_sector_layout.py -v`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add src/ces_revisions/sector_model/layout.py tests/test_sector_layout.py
git commit -m "feat(sector_model): add the 20-state layout with seasonal-factor news and adjustment rows"
```

### Task 4: Priors, state-space arrays and the NumPyro model

**Files:**
- Create: `src/ces_revisions/sector_model/model.py`
- Create: `tests/sector_synthetic.py`
- Test: `tests/test_sector_model.py`

**Interfaces:**
- Consumes: Task 1 `prior_scale`, `initial_moments`, `SECTOR_LOG_SPREAD`, `UNSIZED_EVENT_YEARS`; Task 2 `SectorPanel` and the rounding constants; Task 3 layout; `pilot.model.TARGET_ACCEPT_PROB`, `NOISE_CENTER`, `NOISE_LOG_SCALE`, `MONTHS_PER_YEAR`, `draw_distributions`; `kalman.LinearGaussianSSM`, `kalman_factor`, `kalman_filter`; `tests/dense_reference.py` `dense_reference`.
- Produces, in `sector_model/model.py`:
  - `BASE_SITES` (26 names, in this order): `sigma_level, sigma_slope, sigma_seasonal, sigma_news_s, sigma_news_t, sigma_news_annual, noise_f_raw, noise_s_raw, noise_t_raw, rho_noise, mean_news_s, mean_news_t, mean_news_annual, sigma_anchor, kappa_crisis, sigma_factor_s, sigma_factor_t, sigma_factor_annual, sigma_adj_noise_f, sigma_adj_noise_s, sigma_adj_noise_t, sigma_adj_noise_b, corr_unit_s, corr_unit_t, corr_unit_b, delta_calendar`.
  - `sampled_sites(sector: str) -> tuple[str, ...]`: `BASE_SITES` plus `level_shift_<year>` for each year of `UNSIZED_EVENT_YEARS.get(sector, ())`. Every consumer (model record, init draws, SBC, shares) calls it.
  - `prior_distributions(sector: str) -> dict[str, dist.Distribution]`, in `sampled_sites` order.
  - `derived(params: dict) -> dict`: NumPy or JAX, elementwise; keys `sigma_noise_f, sigma_noise_s, sigma_noise_t, sigma_news_post, sigma_factor_post, rho_na_s, rho_na_t, rho_na_b, share_s, share_t, share_b, share_s_sa, share_t_sa, share_b_sa`.
  - `sector_ssm(params: dict[str, jax.Array], panel: SectorPanel) -> LinearGaussianSSM`.
  - `sector_model(panel: SectorPanel) -> FilterResult` (factor site `"panel"`).
  - `sample_prior(key: jax.Array, num_samples: int, sector: str) -> dict[str, jax.Array]`.
  - `step_log_likelihood(params: dict[str, jax.Array], panel: SectorPanel) -> jax.Array` (T,).
- Produces, in `tests/sector_synthetic.py`: `TRUTH: dict[str, float]` (every `BASE_SITES` value plus `level_shift_2013` and `level_shift_2025`, at sector-10 scale) and `synthetic_sector_panel(sector: str = "10", num_steps: int = 40) -> SectorPanel`, a panel with real-magnitude levels, two March anchors, one carrier month, one all-NaN month, one crisis step, both calendar values, and for sector `"55"` a two-column `shift_loading`.

The priors, with `w = prior_scale(sector)` and `widen(s) = sqrt(s**2 + 0.6**2)` (spec, Model and priors; open item 3):

| Site | Prior |
|---|---|
| `sigma_level`, `sigma_slope`, `sigma_seasonal` | HalfNormal(150w), HalfNormal(15w), HalfNormal(50w) |
| `sigma_news_s`, `sigma_news_t`, `sigma_news_annual` | LogNormal(log 40w, widen 0.40), LogNormal(log 35w, widen 0.45), LogNormal(log 300w, widen 0.60) |
| `noise_f_raw`, `noise_s_raw`, `noise_t_raw` | Normal(0, 1) each |
| `rho_noise` | TruncatedNormal(0, 0.20, −0.8, 0.8) |
| `mean_news_s`, `mean_news_t`, `mean_news_annual` | Normal(0, 15w), Normal(0, 15w), Normal(0, 100w) |
| `sigma_anchor` | HalfNormal(100w) |
| `kappa_crisis` | Normal(log 50, 0.5) |
| `sigma_factor_s`, `sigma_factor_t`, `sigma_factor_annual` | LogNormal(log 15w, widen 0.7), LogNormal(log 15w, widen 0.7), LogNormal(log 75w, widen 0.7) |
| `sigma_adj_noise_f`, `_s`, `_t`, `_b` | HalfNormal(10w) each |
| `corr_unit_s`, `corr_unit_t`, `corr_unit_b` | Beta(2, 2) each; `rho_na_k = 2 · corr_unit_k − 1` |
| `delta_calendar` | Normal(0, 50w) |
| `level_shift_<year>` | Normal(0, 500w) |

`sector_ssm` follows `pilot_ssm` except:
- Shock covariance `L Σ_t L'`, where `Σ_t = D_t R D_t`, `D_t` the shock SDs in `SHOCK_NAMES` order, and `R` the identity with `rho_na_k` at each `NEWS_PAIRS` pair. `exp(kappa_crisis)` scales `eta_level`, `eps_s` and `eps_t` in crisis months, never a factor shock. `eps_post` has SD `sigma_news_annual / sqrt(12)` and `eps_factor_b` has `sigma_factor_annual / sqrt(12)`.
- Transition offset: the NSA news means as in the pilot (no pre-2003 shift); the factor states have zero mean.
- Observation covariance (8 × 8): the NSA block is the pilot's noise recursion plus `NSA_ROUNDING_VARIANCE` on its diagonal; the adjustment block is `diag(sigma_adj_noise**2) + ADJUSTMENT_ROUNDING_VARIANCE`; the anchor is `sigma_anchor**2 + ANCHOR_ROUNDING_VARIANCE`; and `SHARED_ROUNDING_COVARIANCE` sits at (F, aF), (S, aS) and (T, aT), both ways.
- Observation offset: the calendar offset of Task 3, plus `anchor_offset + shift_loading @ shifts` at the anchor column.
- Initial moments: `initial_moments(panel.sector, STATE_NAMES)`.

`derived` computes the shares of the spec's table, with `v_f, v_s, v_t` the noise variances, `ρ = rho_noise`, `Var(e_T) = ρ⁴v_f + ρ²v_s + v_t`, `a_j = sigma_adj_noise_j**2`, `σ_ξ = sigma_anchor`, and per stage `k` the news variances `n_k` (NSA, monthly; annual for B) and `f_k` (factor):
- `share_s = n_s / (n_s + (ρ−1)²v_f + v_s)`; `share_t = n_t / (n_t + (ρ−1)²(ρ²v_f + v_s) + v_t)` (the pilot's).
- `share_b = n_b / (n_b + 12 Var(e_T) + 2σ_ξ²)`, `n_b = sigma_news_annual²`.
- `share_k_sa` for k in s, t: news `n_k + f_k − 2 rho_na_k sqrt(n_k f_k)`; noise the NSA noise of that revision plus `a_k + a_{k−1}` (F before S, S before T).
- `share_b_sa`: news `n_b + f_b − 2 rho_na_b sqrt(n_b f_b)` with `f_b = sigma_factor_annual²`; noise `12 Var(e_T) + 2σ_ξ² + 12(a_b + a_t)`.

- [ ] **Step 1: Write the failing tests**

```python
@pytest.mark.parametrize("sector", ["10", "55"])
def test_sampled_sites_and_priors_are_the_contract_table(sector):
    w = prior_scale(sector)
    priors = prior_distributions(sector)
    assert tuple(priors) == sampled_sites(sector)
    assert len(sampled_sites(sector)) == (28 if sector == "55" else 26)
    assert priors["sigma_news_s"].loc == pytest.approx(math.log(40 * w))
    assert priors["sigma_news_s"].scale == pytest.approx(math.hypot(0.40, 0.6))
    assert priors["sigma_factor_annual"].loc == pytest.approx(math.log(75 * w))
    assert priors["sigma_factor_annual"].scale == pytest.approx(math.hypot(0.7, 0.6))
    assert priors["sigma_adj_noise_b"].scale == pytest.approx(10 * w)
    assert priors["delta_calendar"].scale == pytest.approx(50 * w)
    assert isinstance(priors["corr_unit_t"], dist.Beta)


@pytest.mark.parametrize("sector", ["10", "55"])
def test_filter_and_smoother_match_the_dense_reference(sector):
    panel = synthetic_sector_panel(sector)
    for params in [TRUTH_FOR(sector), *prior_draws(sector, 3)]:
        _assert_matches_dense(engine_moments(params, panel), dense_reference(sector_ssm(params, panel), panel.y))


def test_news_and_factor_shocks_are_correlated_only_within_a_stage():
    ssm = sector_ssm({**TRUTH, "corr_unit_s": 0.9}, synthetic_sector_panel())
    cov = np.asarray(ssm.transition_cov[0])
    i, j = STATE_NAMES.index("news_s"), STATE_NAMES.index("factor_s")
    assert cov[i, j] == pytest.approx(0.8 * TRUTH["sigma_news_s"] * TRUTH["sigma_factor_s"])
    assert cov[STATE_NAMES.index("news_t"), j] == 0.0


def test_kappa_crisis_scales_no_factor_shock():
    ...  # crisis step vs a calm step: factor_s, factor_t, factor_b variances equal; news_s scaled by exp(2 kappa)


def test_calendar_and_shift_offsets_enter_the_right_rows():
    ...  # observation_offset at a five-week anchor month: anchor = anchor_offset + shift + delta; F and aB = delta * calendar_change


def test_shared_rounding_covariance_is_two_twelfths_at_each_stage_pair():
    cov = np.asarray(sector_ssm(TRUTH, synthetic_sector_panel()).observation_cov[0])
    for nsa, adj in (("F", "aF"), ("S", "aS"), ("T", "aT")):
        assert cov[COLUMNS.index(nsa), COLUMNS.index(adj)] == pytest.approx(2 / 12)
    assert cov[COLUMNS.index("F"), COLUMNS.index("aS")] == 0.0


def test_derived_works_on_floats_numpy_and_jax_arrays():
    ...  # derived(TRUTH) as floats equals derived of (3,) NumPy and JAX arrays elementwise


def test_log_density_gradient_is_finite_at_prior_draws():
    ...  # as the pilot's test of the same name, for sectors "10" and "55"
```

The helpers (`engine_moments`, `_assert_matches_dense`, `prior_draws`, `TRUTH_FOR`) and the four `...` bodies follow `tests/test_pilot_model.py`; each body asserts what its comment says.

- [ ] **Step 2: Run the tests to see them fail**

Run: `uv run pytest tests/test_sector_model.py -v`
Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement `tests/sector_synthetic.py` and `sector_model/model.py` with the interfaces above**

- [ ] **Step 4: Run the tests to see them pass**

Run: `uv run pytest tests/test_sector_model.py -v`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add src/ces_revisions/sector_model/model.py tests/sector_synthetic.py tests/test_sector_model.py
git commit -m "feat(sector_model): add the supersector priors, state-space arrays and six news shares"
```

### Task 5: The simulator, and each share's noise term against simulation

**Files:**
- Create: `src/ces_revisions/sector_model/simulate.py`
- Test: `tests/test_sector_simulate.py`

**Interfaces:**
- Consumes: Task 4 `derived`, `initial_moments`, the panel constants; `tests/dense_reference.py` `joint_moments`.
- Produces, in `sector_model/simulate.py`:
  - `simulate_complete_panels(params: dict[str, float], panel: SectorPanel, seed: int, num_panels: int) -> np.ndarray` (num_panels, T, 8): every NSA and adjustment cell, and anchors at the panel's anchor months. An explicit NumPy recursion that shares no code with `sector_ssm` beyond `derived` and `initial_moments`. Rounding enters as Gaussian noise; an NSA row and its adjustment row share one NSA rounding draw, and the adjustment row adds an independent draw of variance 2/12.
  - `simulate_panel(params, panel, seed, *, complete=False) -> np.ndarray` (T, 8): NaN where `panel.y` is NaN unless `complete`.
  - `annual_revisions(y: np.ndarray, panel: SectorPanel, *, seasonally_adjusted: bool = False) -> np.ndarray`: one value per benchmark year with both anchors observed: the anchor less last year's anchor (offsets and shifts removed) less the sum of the year's T changes; when `seasonally_adjusted`, it also subtracts the year's sum of `aB − aT`.

- [ ] **Step 1: Write the failing tests**

```python
def test_masked_panel_is_the_complete_panel_with_the_panel_gaps():
    panel = synthetic_sector_panel()
    complete = simulate_panel(TRUTH, panel, 7, complete=True)
    masked = simulate_panel(TRUTH, panel, 7)
    np.testing.assert_array_equal(np.isnan(masked), np.isnan(panel.y))
    np.testing.assert_array_equal(masked[~np.isnan(masked)], complete[~np.isnan(masked)])


def test_simulated_panels_have_the_state_space_models_moments():
    panel = synthetic_sector_panel(num_steps=24)
    draws = simulate_complete_panels(TRUTH, panel, 11, 20_000)
    mean, cov = joint_moments(sector_ssm(TRUTH, complete_mask(panel)))
    # mean and covariance of the flattened observed cells agree within 4 Monte Carlo SEs


@pytest.mark.parametrize("revision", ["s", "t", "b", "s_sa", "t_sa", "b_sa"])
def test_each_shares_news_and_noise_variance_matches_simulation(revision):
    # every month observed, an anchor every March
    panel = long_complete_panel(num_years=40)
    y = simulate_complete_panels(TRUTH, panel, 3, 1_000)
    # (num_panels,): each panel's mean squared deviation from the pooled mean
    per_panel = revision_variance(y, panel, revision)
    empirical = per_panel.mean()
    se = per_panel.std(ddof=1) / np.sqrt(per_panel.size)
    expected = (
        news_variance(TRUTH, revision)
        + noise_variance(TRUTH, revision)
        + rounding_variance(revision)
    )
    assert se <= 0.01 * expected  # the test can see an error of a few percent
    assert abs(empirical - expected) <= 4 * se  # D3


def test_adding_one_to_t_and_at_moves_only_the_nsa_annual_revision():
    panel = long_complete_panel(num_years=3)
    y = simulate_panel(TRUTH, panel, 5, complete=True)
    # a full benchmark year with both anchors
    year = panel.benchmark_year == np.unique(panel.benchmark_year)[1]
    bumped = y.copy()
    bumped[year, COLUMNS.index("T")] += 1.0
    bumped[year, COLUMNS.index("aT")] += 1.0
    nsa, nsa_bumped = annual_revisions(y, panel), annual_revisions(bumped, panel)
    sa = annual_revisions(y, panel, seasonally_adjusted=True)
    sa_bumped = annual_revisions(bumped, panel, seasonally_adjusted=True)
    np.testing.assert_allclose(sa_bumped, sa)
    # the one year with 12 bumped T months
    assert (nsa_bumped - nsa).min() == pytest.approx(-12.0)
```

`news_variance` and `noise_variance` in the test are the share's numerator and the rest of its denominator, read back from `derived(TRUTH)` and the share (`news = share × total`). `rounding_variance` is 4/12 for F→S and S→T and for their SA forms. It is 12 · 2/12 + 2/12 = 26/12 for the NSA annual form, and 2/12 + 12 · 2/12 + 12 · 4/12 = 74/12 for the SA annual form (D2). The SA forms are not larger, because `J − aJ` is the published SA change. The NSA rounding draw that J and aJ share cancels, so Var(J − aJ) = 2/12 + 4/12 − 2 · 2/12 = 2/12. The SA annual revision is the anchor difference less Σ(T − aT) less ΣaB. aB shares no rounding draw with any cell, so its whole 4/12 counts each month (the simulator draws it alone, at Task 4's 4/12). The test builds `revision_variance` from the cells: `S − F`, `T − S`, `(S − aS) − (F − aF)`, `(T − aT) − (S − aS)`, and `annual_revisions`. It returns one value for each panel: that panel's mean squared deviation from the mean over all panels. The panel is the unit of the Monte Carlo standard error (D3), because panels are independent but the revisions inside one panel are not. An anchor enters one annual revision with a plus sign and the next with a minus sign. If a share's formula disagrees with the rows, the rows win: fix `derived` and record a Deviation (spec, Model and priors). Before you touch `derived`, confirm that the miss is beyond 4 standard errors and that the rounding target matches the next paragraph.

Why the targets matter: the shares in `derived` hold no rounding term, so only these targets carry the rounding. Targets of 8/12 (SA monthly) and 122/12 (SA annual) overstate the rounding variance by 4/12 a month and 48/12 a year. Where rounding is a visible part of a revision's variance, as in a small sector such as 10, the SA cases could then fail with a correct `derived`. The rule above would then push you to break `derived` to fit wrong targets. If an SA case fails, check its rounding target against this paragraph before you touch `derived`.

- [ ] **Step 2: Run the tests to see them fail**

Run: `uv run pytest tests/test_sector_simulate.py -v`
Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement `sector_model/simulate.py`**

- [ ] **Step 4: Run the tests to see them pass**

Run: `uv run pytest tests/test_sector_simulate.py -v`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add src/ces_revisions/sector_model/simulate.py tests/test_sector_simulate.py
git commit -m "feat(sector_model): simulate supersector panels and check each share against simulation"
```

### Task 6: The prior predictive check for each supersector

**Files:**
- Modify: `src/ces_revisions/sector_model/simulate.py`
- Create: `scripts/sector_model_run.py`
- Create: `docs/runs/stage-10/prior-predictive/<sector>.json` and `<sector>-doubled.json` for each of the 11 sectors
- Test: `tests/test_sector_simulate.py`, `tests/test_sector_run.py`

**Interfaces:**
- Consumes: Task 5's simulator, `pilot.simulate.SENSITIVITY_FACTOR`, `MEDIAN_RANGE`, `MEDIAN_SHARE_MIN`, `LARGE_REVISION`, `LARGE_SHARE_RANGE`, `sectors.TOTAL_LEVEL`.
- Produces, in `sector_model/simulate.py`:
  - `ANNUAL_LEVEL_SHARE = 0.005`, `ANNUAL_DRAW_SHARE_MIN = 0.80`.
  - `revision_statistics(y: np.ndarray, panel: SectorPanel) -> dict[str, float]`: the pilot's F→T statistics, with the large-revision cut scaled by `prior_scale(panel.sector)`, plus `annual_median_abs` from `annual_revisions`.
  - `prior_predictive(panel, num_draws, seed, *, doubled=False) -> dict` (the pilot's shape; `doubled` doubles every LogNormal log-scale and the three noise raw sites' SDs).
  - `monthly_constraint(result: dict, sector: str) -> dict` and `annual_constraint(result: dict, sector: str) -> dict`, each with `passed: bool`. The annual bar is `ANNUAL_LEVEL_SHARE × TOTAL_LEVEL × prior_scale(sector)` thousand.
- Produces, in `scripts/sector_model_run.py`: the module docstring, `_configure_xla` (four host devices for `fit` and `prior-predictive`, the deterministic GPU flag on an NVIDIA host, as `scripts/pilot_run.py` does), `load_panel(sector) -> SectorPanel`, `panel_arrays(panel) -> dict[str, np.ndarray]`, `write_json`, `PRIOR_PREDICTIVE_SEED = sum(map(ord, "ces-revisions-stage-10-prior-predictive"))`, and the command `prior-predictive --sector CODE [--draws 2000] [--seed] [--doubled] --out PATH`, which prints `{"seconds", "monthly", "annual"}` and exits 0 whether or not a bar passes.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_bars_scale_with_the_sector():
    result = fake_result(median_abs=[0.5] * 10, share_above=[0.01] * 10, annual=[10.0] * 10)
    w = prior_scale("10")
    assert monthly_constraint(result, "10")["passed"] == (20 * w <= 0.5 <= 100 * w)
    assert annual_constraint(result, "10")["limit"] == pytest.approx(0.005 * TOTAL_LEVEL * w)


def test_prior_predictive_reports_one_complete_panel_per_draw():
    result = prior_predictive(synthetic_sector_panel(), 8, 5)
    assert all(values.shape == (8,) for values in result["statistics"].values())
    assert "annual_median_abs" in result["statistics"]


def test_prior_predictive_command_writes_its_record(tmp_path):
    out = tmp_path / "10.json"
    assert sector_model_run.main(["prior-predictive", "--sector", "10", "--draws", "20", "--out", str(out)]) == 0
    record = json.loads(out.read_text())
    assert record["sector"] == "10" and {"monthly", "annual"} <= set(record)
```

- [ ] **Step 2: Run the tests to see them fail**

Run: `uv run pytest tests/test_sector_simulate.py tests/test_sector_run.py -v`
Expected: the new tests FAIL with `ImportError`.

- [ ] **Step 3: Implement the statistics, the two constraints and the `prior-predictive` command**

- [ ] **Step 4: Run the tests to see them pass**

Run: `uv run pytest tests/test_sector_simulate.py tests/test_sector_run.py -v`
Expected: all pass.

- [ ] **Step 5: Run the check for every sector, base and doubled**

Run:
```bash
mkdir -p docs/runs/stage-10/prior-predictive
for sector in 10 20 30 40 50 55 60 65 70 80 90; do
  uv run python scripts/sector_model_run.py prior-predictive --sector $sector --out docs/runs/stage-10/prior-predictive/$sector.json
  uv run python scripts/sector_model_run.py prior-predictive --sector $sector --doubled --out docs/runs/stage-10/prior-predictive/$sector-doubled.json
done
```
Expected: 22 JSON lines; every base line shows `"passed": true` under both `monthly` and `annual`. If any base line fails, stop: report the sector, its statistics and, for sector 10, the rounding floor (the median of |F→T| from rounding alone, about 0.39 thousand), and wait for the owner's ruling. Do not change a prior. A doubled failure is recorded, not a stop.

- [ ] **Step 6: Commit**

```bash
git add src/ces_revisions/sector_model/simulate.py scripts/sector_model_run.py tests/test_sector_simulate.py tests/test_sector_run.py docs/runs/stage-10/prior-predictive
git commit -m "feat(sector_model): run the prior predictive check for each supersector"
```

### Task 7: The fit command, the April 2020 check and a synthetic recovery fit

**Files:**
- Create: `src/ces_revisions/sector_model/checks.py`
- Modify: `scripts/sector_model_run.py`
- Test: `tests/test_sector_checks.py`, `tests/test_sector_fit.py`, `tests/test_sector_run.py`

**Interfaces:**
- Consumes: `runs.fit.RunSettings`, `run_nuts`, `write_run`, `new_run_dir`, `RUNS_DIR`; `pilot.checks.band_check`, `APRIL_2020`, `BATCH_SIZE`; `pilot.sbc.thin`; Task 4's model.
- Produces, in `sector_model/checks.py`: `april_2020(samples: dict, panel: SectorPanel, *, num_draws: int = 200, seed: int) -> dict`, the pilot's record and pass rule, where the smoothed latent change adds `calendar_change × delta_calendar` per draw to `level + γ − lagged_value`.
- Produces, in `scripts/sector_model_run.py`:
  - `fit_seed(sector: str) -> int` = `sum(map(ord, f"ces-revisions-stage-10-fit-{sector}"))`; `INIT_DRAWS_SEED = sum(map(ord, "ces-revisions-stage-10-init-prior-draws"))`, `NUM_INIT_DRAWS = 4000`; `MODEL_NAME = "stage10-sector"`.
  - `model_record(sector: str) -> dict`: name, sector, `state_names`, `sampled_sites(sector)`, `prior_scale`, initial moments, `shift_years`, and `cpus` (the sorted CPU set the process may use, or `None` where the OS gives none).
  - `cpu_block(threads: int, slot: int, available: int) -> set[int]`: CPUs `threads·slot` to `threads·slot + threads − 1`; raises `ValueError` if that passes `available`.
  - `_configure_cpus(argv)`: for `fit` with `--threads`, calls `os.sched_setaffinity(0, cpu_block(...))` before JAX loads; where `os` has no `sched_setaffinity`, prints `--threads needs Linux` to stderr and exits 2.
  - `fit --sector CODE [--seed] [--chains 4] [--warmup 1000] [--samples 1000] [--max-tree-depth 10] [--target-accept 0.95] [--label stage10-<sector>] [--runs-dir] [--threads N --slot K]`: runs `run_nuts` with `sector_model`, writes the run directory and `april_2020.json`, and prints `run_dir`, `sampling_seconds`, `num_steps_sampling_total`, `meets_req18`, `worst`, and the April 2020 ratio and verdict.

- [ ] **Step 1: Write the failing tests**

```python
def test_cpu_block_is_the_slots_contiguous_block():
    assert cpu_block(8, 0, 64) == set(range(0, 8))
    assert cpu_block(8, 3, 64) == set(range(24, 32))
    with pytest.raises(ValueError):
        cpu_block(8, 8, 64)


@pytest.mark.skipif(hasattr(os, "sched_setaffinity"), reason="the refusal is for hosts without CPU affinity")
def test_threads_is_refused_without_cpu_affinity():
    completed = subprocess.run([sys.executable, "scripts/sector_model_run.py", "fit", "--sector", "10", "--threads", "8", "--slot", "0"], capture_output=True, text=True)
    assert completed.returncode == 2 and "--threads needs Linux" in completed.stderr


def test_april_2020_adds_the_calendar_term_to_the_smoothed_change():
    ...  # same draws with delta_calendar 0 and 5: the dx means differ by 5 * calendar_change at April 2020


@pytest.mark.slow
def test_a_fit_to_a_simulated_sector_panel_recovers_all_six_shares(tmp_path):
    panel = load_panel("10").window(date(2010, 1, 1), date(2019, 12, 1))
    simulated = dataclasses.replace(panel, y=simulate_panel(TRUTH, panel, RECOVERY_SEED))
    result = run_nuts(sector_model, (simulated,), settings=RunSettings(seed=RECOVERY_SEED, num_warmup=500, num_samples=500, target_accept_prob=TARGET_ACCEPT_PROB), ...)
    draws = {name: np.asarray(result.idata["posterior"][name]).reshape(-1) for name in sampled_sites("10")}
    shares = derived(draws)
    truth = derived(TRUTH)
    for key in ("share_s", "share_t", "share_b", "share_s_sa", "share_t_sa", "share_b_sa"):
        low, high = np.quantile(shares[key], [0.005, 0.995])
        assert low <= truth[key] <= high, key
```

`RECOVERY_SEED = sum(map(ord, "ces-revisions-stage-10-recovery"))`. The `run_nuts` call passes the arguments the `fit` command passes.

- [ ] **Step 2: Run the fast tests to see them fail**

Run: `uv run pytest tests/test_sector_checks.py tests/test_sector_run.py -v`
Expected: the new tests FAIL with `ImportError`.

- [ ] **Step 3: Implement `sector_model/checks.py`, the CPU pinning and the `fit` command**

- [ ] **Step 4: Run the fast tests, then the slow recovery fit**

Run: `uv run pytest tests/test_sector_checks.py tests/test_sector_run.py -v`
Expected: all pass.
Run: `uv run pytest tests/test_sector_fit.py -m slow -v`
Expected: PASS in a few minutes. Report its wall time. A failure of the recovery bar is a finding: stop and report the share, its interval and its true value.

- [ ] **Step 5: Commit**

```bash
git add src/ces_revisions/sector_model/checks.py scripts/sector_model_run.py tests/test_sector_checks.py tests/test_sector_fit.py tests/test_sector_run.py
git commit -m "feat(sector_model): add the fit command, CPU pinning, the April 2020 check and a recovery fit"
```

### Task 8: The four-chain SBC on sector 10's design

**Files:**
- Create: `src/ces_revisions/sector_model/sbc.py`
- Modify: `scripts/sector_model_run.py`
- Test: `tests/test_sector_sbc.py`

**Interfaces:**
- Consumes: `pilot.sbc.rank_of`, `thin`, `recovery`, `ecdf_test`, `replicate_seeds`, `NonFiniteRecovery`, `FAMILY_ALPHA`, `CONTRACTION_MIN`, `LARGE_Z`, `LARGE_Z_SHARE_MAX`, `ECDF_SIMULATIONS`, `REPLICATE_FILE`, `REPLICATE_GLOB`, `SUMMARY_FILE`; `runs.inits.dispersed_init_params`; `devices.chain_method`, `has_nvidia_device`.
- Produces, in `sector_model/sbc.py`:
  - `SBC_SECTOR = "10"`, `NUM_CHAINS = 4`, `MAX_TREE_DEPTH = 10`; `DERIVED_QUANTITIES` (the keys of `derived`), `LOG_LIKELIHOOD = "log_likelihood"`, `QUANTITIES = (*sampled_sites(SBC_SECTOR), *DERIVED_QUANTITIES, LOG_LIKELIHOOD)`, `RECOVERY_QUANTITIES = ("share_s", "share_t", "share_b", "share_s_sa", "share_t_sa", "share_b_sa")`.
  - `PRIOR_REFERENCE_SEED = sum(map(ord, "ces-revisions-stage-10-sbc-prior-reference"))`, `ECDF_SEED = sum(map(ord, "ces-revisions-stage-10-sbc-ecdf"))`.
  - `prior_reference(sector: str) -> dict` (the pilot's, plus the 4000 prior draws that place the dispersed starts).
  - `run_replicate(index, *, base_seed, sector, panel, num_warmup, num_samples, num_kept, target_accept_prob=TARGET_ACCEPT_PROB) -> dict`: four chains from `dispersed_init_params`, `chain_method(4)`; ranks from `num_kept` evenly spaced pooled draws; the pilot's record fields plus `num_chains`.
  - `run_sbc(out_dir, *, sector, panel, start, stop, workers, base_seed, num_warmup, num_samples, num_kept, target_accept_prob) -> dict`: the pilot's runner, with each spawned worker given four host devices (the worker initializer raises unless it sees four on a CPU backend) and the GPU-host refusal for more than one worker.
  - `summarize_sbc(records) -> dict` and `write_summary(out_dir) -> dict`: the pilot's pass rule over `QUANTITIES` and `RECOVERY_QUANTITIES`.
- Produces, in `scripts/sector_model_run.py`: `SBC_SEED = sum(map(ord, "ces-revisions-stage-10-sbc"))`, `SBC_REPLICATES = 100`; `sbc [--replicates 100] [--start] [--stop] [--workers 4] [--warmup 1000] [--samples 250] [--keep 99] [--seed] --out-dir DIR` on the full sector-10 panel; `sbc-summary --out-dir DIR [--replicates 100]`, which exits 1 and lists every index below `--replicates` that has no file.

- [ ] **Step 1: Write the failing tests**

```python
def test_quantities_cover_every_site_every_share_and_the_log_likelihood():
    assert set(RECOVERY_QUANTITIES) <= set(QUANTITIES)
    assert QUANTITIES[: len(sampled_sites("10"))] == sampled_sites("10")
    assert QUANTITIES[-1] == "log_likelihood"


def test_replicate_seeds_do_not_depend_on_the_shard():
    assert replicate_seeds(SBC_SEED, 17) == replicate_seeds(SBC_SEED, 17)


def test_summary_applies_the_pilots_rule_to_the_six_shares():
    records = [fake_record(i, contraction=0.5, z=0.1) for i in range(100)]
    assert summarize_sbc(records)["recovery_checks"] == dict.fromkeys(RECOVERY_QUANTITIES, True)
    records[3] = fake_record(3, contraction=0.1, z=4.0, only="share_b_sa")
    ...  # median contraction stays above 0.25, so the check holds; 6 records with |z| > 3 fail it


def test_sbc_summary_names_a_missing_replicate_and_exits_1(tmp_path, capsys):
    for index in (0, 1, 3):
        write_fake_record(tmp_path, index)
    assert sector_model_run.main(["sbc-summary", "--out-dir", str(tmp_path), "--replicates", "4"]) == 1
    assert json.loads(capsys.readouterr().out)["missing"] == [2]


@pytest.mark.slow
def test_two_short_replicates_run_with_four_chains(tmp_path):
    panel = load_panel("10").window(date(2015, 1, 1), date(2019, 12, 1))
    summary = run_sbc(tmp_path, sector="10", panel=panel, start=0, stop=2, workers=1, base_seed=SBC_SEED, num_warmup=50, num_samples=25, num_kept=9, target_accept_prob=TARGET_ACCEPT_PROB)
    assert summary["num_replicates"] == 2 and summary["failures"] == {}
    assert all(json.loads(p.read_text())["num_chains"] == 4 for p in tmp_path.glob("replicate-*.json"))
```

- [ ] **Step 2: Run the fast tests to see them fail**

Run: `uv run pytest tests/test_sector_sbc.py -m "not slow" -v`
Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement `sector_model/sbc.py` and the two commands**

- [ ] **Step 4: Run the fast tests, then the slow smoke run**

Run: `uv run pytest tests/test_sector_sbc.py -v`
Expected: all pass. The slow test is the only SBC that runs on the Mac.

- [ ] **Step 5: Commit**

```bash
git add src/ces_revisions/sector_model/sbc.py scripts/sector_model_run.py tests/test_sector_sbc.py
git commit -m "feat(sector_model): add the four-chain SBC on sector 10's design"
```

### Task 9: The shares record, its table and the instruction file

**Files:**
- Create: `src/ces_revisions/sector_model/news_shares.py`
- Modify: `scripts/sector_model_run.py`
- Modify: `CLAUDE.md` (by `specs/plans/23-copy.patch` only)
- Test: `tests/test_sector_news_shares.py`

**Interfaces:**
- Consumes: `pilot.news_shares.summarize`, `INTERVAL_PROB`; `birth_death_benchmark.SUPERSECTOR_NAMES`; `runs.provenance.array_sha256`; `vintages.raw.file_sha256`; `archive_inventory.replace_generated`; `docs/runs/stage-6/news-shares.json` (the national shares).
- Produces, in `sector_model/news_shares.py`:
  - `SHARES = {"share_s": "NSA F→S", "share_t": "NSA S→T", "share_b": "NSA T→B", "share_s_sa": "SA F→S", "share_t_sa": "SA S→T", "share_b_sa": "SA T→B"}`.
  - `share_draws(posterior: xr.Dataset, sector: str) -> dict[str, np.ndarray]` (pools chains and draws over `sampled_sites(sector)`).
  - `shares_block(record: dict) -> str`: one row per sector in `SECTOR_ORDER`, named by `SUPERSECTOR_NAMES`, each share as `median (lower–upper)` to three decimals; a sector with `meets_req18` false shows `fails Req 18` in all six cells. A last row gives the national `share_s` and `share_t` from the record's `national` entry, labeled as total nonfarm, 1979–2026, with `—` in the other cells. A second table lists each sector's sampling seconds, leapfrog steps, Req 18 status, April 2020 verdict, and host machine and CPU count.
- Produces, in `scripts/sector_model_run.py`: `FINDINGS = ROOT / "specs/findings/ces-revision-drivers-stage-10-findings.md"`, `SHARES_BLOCK_NAME = "stage-10-shares"`, `NATIONAL_SHARES = ROOT / "docs/runs/stage-6/news-shares.json"`; `shares_record(run_dirs: list[Path]) -> dict` and the commands `shares RUN_DIR... --out PATH` and `shares-report RECORD [--findings PATH]`. `shares_record` raises `ValueError` when two runs name one sector, when a sector of `SECTOR_ORDER` has no run, or when a run's `provenance["arrays"]["sha256"]` differs from `array_sha256(panel_arrays(load_panel(sector)))`. Each sector entry holds `run_dir`, `inference_data_sha256`, `panel_sha256`, `num_draws`, `sampling_seconds`, `num_steps_sampling_total`, `settings` (target acceptance, tree depth), `host` (`machine` and the CPU count from the model record), `meets_req18`, `worst`, `april_2020` (ratio and verdict), and `shares` (absent when `meets_req18` is false).

- [ ] **Step 1: Write the failing tests**

```python
def test_a_sector_that_fails_req18_shows_no_share():
    record = example_record(failing="65")
    text = shares_block(record)
    row = next(line for line in text.splitlines() if line.startswith(f"| {SUPERSECTOR_NAMES['65']}"))
    assert row.count("fails Req 18") == 6
    assert not re.search(r"\d\.\d{3}", row)


def test_the_table_has_eleven_sectors_and_the_national_row():
    text = shares_block(example_record())
    assert sum(name in text for name in (SUPERSECTOR_NAMES[s] for s in SECTOR_ORDER)) == 11
    assert "0.723 (0.553–0.853)" in text


@pytest.mark.parametrize("problem", ["duplicate_sector", "missing_sector", "other_panel"])
def test_shares_record_refuses_a_bad_run_set(problem, tmp_path):
    run_dirs = fake_run_dirs(tmp_path, problem)
    with pytest.raises(ValueError, match={"duplicate_sector": "two runs", "missing_sector": "no run", "other_panel": "other data"}[problem]):
        sector_model_run.shares_record(run_dirs)


def test_shares_report_rewrites_only_the_generated_block(tmp_path):
    ...  # as tests/test_pilot_news_shares.py: an EMPTY_FINDINGS file gets exactly shares_block(record) between the markers
```

`example_record` reads its national entry from `docs/runs/stage-6/news-shares.json`; `fake_run_dirs` writes minimal provenance and a tiny `inference_data.nc`, as `tests/test_pilot_news_shares.py` does.

- [ ] **Step 2: Run the tests to see them fail**

Run: `uv run pytest tests/test_sector_news_shares.py -v`
Expected: FAIL with `ModuleNotFoundError`.

- [ ] **Step 3: Implement `sector_model/news_shares.py` and the two commands**

- [ ] **Step 4: Run the tests to see them pass**

Run: `uv run pytest tests/test_sector_news_shares.py -v`
Expected: all pass.

- [ ] **Step 5: Apply the instruction-file copy patch**

Run: `git apply --check specs/plans/23-copy.patch && git apply specs/plans/23-copy.patch`
Expected: no output. If the check fails, stop: re-cut the patch against the current tree, and the owner approves it before this task goes on.

- [ ] **Step 6: Run the fast tier and the linters**

Run: `uv run pytest -m "not slow and not network" -q && uv run ruff check && uv run ruff format --check`
Expected: all pass (Task 1's builds give `tests/test_paper_figures.py` its input files).

- [ ] **Step 7: Commit**

```bash
git add src/ces_revisions/sector_model/news_shares.py scripts/sector_model_run.py tests/test_sector_news_shares.py CLAUDE.md
git commit -m "feat(sector_model): add the Stage 10 shares record and table; document the package"
```

### Task 10: Owner gate — the SBC on the chosen host

**Files:**
- Create: `docs/runs/stage-10/sbc-summary.json`

The owner chooses the host (D1) and runs this. No session starts it.

- [ ] **Step 1: Give the owner the commands**

On the host, after `uv sync`, with W workers of four host devices each (W = the host's CPU count / 4, at most 25):

```bash
uv run python scripts/vintage_sources.py build && uv run python scripts/annual_sources.py build && uv run python scripts/operator_artifacts.py build
mkdir -p data/runs/stage-10-sbc
nohup uv run python scripts/sector_model_run.py sbc --workers W --out-dir data/runs/stage-10-sbc > data/runs/stage-10-sbc.log 2>&1 &
```

The owner copies `data/runs/stage-10-sbc/` and the log back into `data/runs/` of this checkout, then terminates the host.

- [ ] **Step 2: Summarize the copied-back replicates**

Run: `uv run python scripts/sector_model_run.py sbc-summary --out-dir data/runs/stage-10-sbc`
Expected: exit 0, `"missing": []`. Exit 1 lists the missing replicates: give the owner a `sbc --start A --stop B` command for them and wait.

- [ ] **Step 3: Record the verdict**

Copy `data/runs/stage-10-sbc/summary.json` to `docs/runs/stage-10/sbc-summary.json`. If `"passed"` is false, stop the stage: report the failed quantities to the owner, and read no real-panel fit.

- [ ] **Step 4: Commit**

```bash
git add docs/runs/stage-10/sbc-summary.json
git commit -m "docs(runs): record the Stage 10 SBC summary"
```

### Task 11: Owner gate — one timed real-panel fit

**Files:**
- Create: `docs/runs/stage-10/timed-fit.json`

- [ ] **Step 1: Give the owner the command**

```bash
nohup uv run python scripts/sector_model_run.py fit --sector 10 --threads N --slot 0 > data/runs/stage-10-fit-10.log 2>&1 &
```

N is the CPUs each of 11 side-by-side fits would get on the chosen host (its CPU count / 11, rounded down). The owner watches that the process uses at most N CPUs, then copies the run directory back.

- [ ] **Step 2: Report the cost and the projection**

From the run's `provenance.json`, record in `docs/runs/stage-10/timed-fit.json`: `sampling_seconds`, `num_steps_sampling_total`, the host record, the CPU set, `meets_req18`, and a projection of the other ten fits run side by side (each fit has its own CPUs, so the ten run in about the sector-10 time; a sector that needs more leapfrog steps takes longer, so the projection is a rough guide). Report it to the owner, who decides how to run the other ten.

- [ ] **Step 3: Commit**

```bash
git add docs/runs/stage-10/timed-fit.json
git commit -m "docs(runs): record the Stage 10 timed fit"
```

### Task 12: Owner gate — the other ten fits and any refits

- [ ] **Step 1: Give the owner the launch loop**

```bash
mkdir -p data/runs/stage-10-logs
slot=0
for sector in 20 30 40 50 55 60 65 70 80 90; do
  nohup uv run python scripts/sector_model_run.py fit --sector $sector --threads N --slot $slot > data/runs/stage-10-logs/fit-$sector.log 2>&1 &
  slot=$((slot + 1))
done
wait
```

The owner copies every run directory and log back.

- [ ] **Step 2: Read each run's Req 18 verdict**

For each of the 11 run directories, read `diagnostics.json`. List the sectors with `meets_req18` false.

- [ ] **Step 3: Give the owner the refit command for each failing sector (the spec's failure rule)**

```bash
uv run python scripts/sector_model_run.py fit --sector CODE --target-accept 0.99 --max-tree-depth 12 --label stage10-CODE-refit --threads N --slot 0
```

The seed is the default, the same as the first fit. A sector that fails again keeps its diagnostics, and the stage exits only with the owner's ruling on it. Record the ruling in this plan's Decisions.

### Task 13: The shares record and the findings file

**Files:**
- Create: `docs/runs/stage-10/news-shares.json`
- Create: `specs/findings/ces-revision-drivers-stage-10-findings.md`
- Modify: `tests/test_sector_news_shares.py`

- [ ] **Step 1: Write the failing test**

```python
def test_the_committed_findings_table_is_the_rendering_of_the_committed_record():
    record = json.loads(RECORD_PATH.read_text())
    findings = FINDINGS.read_text()
    assert generated_block(findings, "stage-10-shares") == f"\n{shares_block(record)}\n\n"
```

- [ ] **Step 2: Run it to see it fail**

Run: `uv run pytest tests/test_sector_news_shares.py -v`
Expected: the new test FAILS with `FileNotFoundError`.

- [ ] **Step 3: Write the record and the findings**

Run: `uv run python scripts/sector_model_run.py shares <the 11 run directories, a refit in place of its failed run> --out docs/runs/stage-10/news-shares.json`

Write `specs/findings/ces-revision-drivers-stage-10-findings.md` with an empty `stage-10-shares` generated block, then run `uv run python scripts/sector_model_run.py shares-report docs/runs/stage-10/news-shares.json`. The hand-written prose (plain technical English) gives, in this order: what the six shares mean, in words at first use; the result by sector and against the national shares, stating that those cover 1979–2026, not 2003–2026; the SBC verdict; the prior predictive results, the doubled run included; the April 2020 check by sector; the measured cost of each fit and of the SBC, and the host (D1); the sessions used; and the limits: independent fits with no cross-sector factor, no M, no preliminary benchmark, Gaussian errors, the published NSA/SA pair only (channel (a) of Req 9), calibration on sector 10's design only, sector 10's 2023 revision inferred from the archive, and the 0.1 to 0.6 thousand drift that recodings leave in the monthly changes.

- [ ] **Step 4: Run the test and the fast tier**

Run: `uv run pytest tests/test_sector_news_shares.py -v && uv run pytest -m "not slow and not network" -q`
Expected: all pass. Check every hand-written figure in the prose against the JSON by hand.

- [ ] **Step 5: Commit**

```bash
git add docs/runs/stage-10/news-shares.json specs/findings/ces-revision-drivers-stage-10-findings.md tests/test_sector_news_shares.py
git commit -m "docs(findings): report the Stage 10 news shares by supersector"
```
