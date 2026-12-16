# Stage 8 Paper Implementation Plan

**Status: COMPLETE (2026-12-16)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 8

**Goal:** Write the O16 report as a technical paper, `docs/paper/ces-revisions-paper.md`, whose every number comes from code that reads committed artifacts.

**Architecture:** Approach B of the spec. `scripts/paper.py figures` runs every stage's stop checks, then calls each stage's own functions on the built panels and on the committed JSON, and writes `docs/paper/figures.json` and `docs/paper/forest.png`. `scripts/paper.py render` fills the paper's figure spans from that JSON alone. The package `src/ces_revisions/paper/` holds the pure computation (`figures.py`), the headline rows and their grading (`headline.py`), the span renderer (`render.py`) and the forest plot (`forest.py`, matplotlib imported inside the function).

**Tech Stack:** Python 3.14, Polars, NumPy, SciPy (through the stage modules), matplotlib and Pillow (dev group, forest plot only), pytest.

**Spec:** `specs/completed/ces-revision-drivers-stage-8.md`

## Outline

1. A renderer fills named spans in a Markdown file from a JSON of figures, with one number style and a true minus sign  (Task 1)
   Check: on a toy document, every span gets its figure, and a missing or unused figure stops the run.
   Needs you: none
2. Every number the paper quotes is recomputed by the stages' own code, outcome by outcome  (Tasks 2-7)
   Check: each outcome's figures match what that stage's report prints today, such as the news shares 0.723 (0.553 to 0.853) and the scale model's 0.84 (about 0.47 to 1.38).
   Needs you: none
3. The headline table puts every driver bound in percent of its own mean revision, grades it, and draws one forest plot  (Tasks 8-9)
   Check: 53 headline rows, each graded tight, bounded or uninformative, and a figure with bands at 50% and 100%.
   Needs you: the grading's edge cases (open item 4).
4. Tests that keep the paper honest: no hand-typed number, every outcome present, 90% only on the news shares, tier words only in generated text  (Task 10)
   Check: each check passes on a clean toy document and fails on a toy document that breaks it.
   Needs you: the allow-list of digits (open item 2).
5. The paper itself, with its sections, generated spans and the recompute test  (Task 11)
   Check: the paper reads as an arXiv-style paper, its abstract names every uninformative row and O12 as the exception, and the fast and slow suites pass.
   Needs you: a read of the paper's prose at the final review.
6. The project instructions name the new commands and files  (Task 12)
   Check: the instruction file lists the two commands and one bullet for the paper.
   Needs you: approve the instruction-file copy patch.

**Scope:** in: the paper, its figures JSON and plot, the subpackage, the script, the tests, one test helper and the instruction-file bullet · out: new estimation, the deferred scale-model work, a LaTeX build, changes to findings files, report commands or stage modules.

## Open for plan review

1. **Where the fit-row filters live.** The rows each fit uses come from small private filters in the stage modules. Default: the paper module repeats each filter, and a test checks that each denominator's row count and cluster count equal the fit's. Other choice: add public helpers to four stage modules. Task 2 to Task 6.
2. **Digits allowed in the paper's prose.** Default: four-digit years from 1979 to 2026 (optional FY), outcome names (O1 to O16, with a or b), "Stage" and a number, the names C1, C2, C3, CR1, HC3 and X-13, an owner-ruling date in "(owner, YYYY-MM-DD)", and a section number at the start of a heading. The References section is not scanned. Every contrast size, interval level and tier cut is a generated figure. Other choice: allow the contrast sizes as typed words. Task 10.
3. **O13's headline row.** Default: the primary fit, with supersector and benchmark-year effects. The secondary fit goes to the appendix table. Other choice: the span of both fits. Task 8.
4. **Grading edges.** Default: a bound exactly at 50% or 100% of the mean counts as inside, so it is tight or bounded. The coverage row turns the stage's "10 points more" into "10 points less" by negating and swapping the ends. Task 8.
5. **The scale model's prior.** Default: the base prior is the model's default beta prior, and the figures stop if any series' sensitivity check did not pass. Task 2.
6. **What the slow test compares.** Default: the rendered text of every figure and each headline row's grade, not raw floats or the input hashes. Other choice: floats with a relative tolerance. Task 11.
7. **Document checks live in a test helper.** Default: the digit, tier-word and label checks are functions in a test helper module, tested on toy documents. Task 10.

## Global Constraints

- Every number and table in the paper comes from code that reads committed artifacts, or the builds that rebuild offline from them. Nothing reads `data/runs/`.
- Inputs: the vintage build (`scripts/vintage_sources.py build`), the annual build (`scripts/annual_sources.py build`), the committed sources under `data/annual/raw/`, and committed JSON under `docs/runs/`.
- Each stage's stop checks run before its numbers are used (Stages 5, 6, 9 and 11).
- Graded tiers (Decision 6): *tight* when both ends of the interval lie within ±50% of the row's mean absolute revision, *bounded* within ±100%, *uninformative* beyond ±100% at either end. A tight row also counts as bounded in the abstract's N.
- A row's denominator is the mean of the absolute value of that row's own fit outcome, over exactly the rows its fit uses, in the fit's unit. Two forms of one fit share one denominator. The two RSE regimes are never spliced.
- The O5 shares are 90% intervals. Every other interval is 95%.
- No causal reading of any association. The first-closing rule is cited only as the owner's rule, "(owner, 2026-11-17)", with no source named.
- The review document's label "this project's unpublished result" and its test stay unchanged (Decision 7).
- CLAUDE.md's Markdown conventions apply to the paper: display math in ```` ```math ```` fences, inline math in `` $`…`$ ``, dollar amounts as `\$`, real headings, hard breaks as a trailing `\`. `uv run ruff format --check` passes.
- The plain-technical-English rule (about 80% of ASD-STE100) applies to the paper's prose.
- matplotlib is a dev dependency: no module of the package imports it at top level.
- The package never imports from `scripts/`. `scripts/paper.py` may import sibling scripts, as `scripts/funding_staffing_long.py` imports `archive_inventory`.

## Review Focus

1. A build refresh that moves a headline row to another tier must change the paper, not leave stale tier words in prose (Task 10's tier-word test and Task 11's rendering test).
2. A headline denominator computed over other rows than its fit (a lapse month or FY2026 included by mistake) gives a wrong grade silently (Task 8's row-count and cluster guard).
3. A stop check that fails must leave `figures.json` and `forest.png` untouched (Task 9's refusal test).
4. A hand-typed number inside a sentence, a table cell or a heading outside a span must fail the suite (Task 10's toy tests and Task 11's real-paper test).
5. A refreshed `figures.json` without a redrawn plot must fail, because the plot would show old bounds (Task 9's provenance test, Task 11's committed-plot test).

## Decisions

- **D1** (owner, plan review, 2026-12-15): approved the plan and every open-item default as written ("Approve all"). Applied in: Tasks 2-11.

---

## Shared shapes

The tasks share these names. Each task's Interfaces block repeats what it uses.

`src/ces_revisions/paper/figures.py`:

```python
@dataclass(frozen=True)
class PaperInputs:
    panel: pl.DataFrame  # data/panel/panel.parquet
    collection_days: pl.DataFrame  # data/panel/collection_days.parquet
    collection_rates: pl.DataFrame  # data/panel/collection_rates.parquet
    stage_changes: pl.DataFrame  # data/panel/stage_changes.parquet
    accounting_decomposition: (
        pl.DataFrame
    )  # data/panel/accounting_decomposition.parquet
    birth_death: pl.DataFrame  # data/annual/panel/birth_death.parquet
    benchmarks: pl.DataFrame  # data/annual/panel/benchmarks.parquet
    sample_panel: pl.DataFrame  # data/annual/panel/sample_panel.parquet
    annual_raw_dir: Path  # data/annual/raw/ (keyed tables, GDPDEF, OPHNFB)
    news_shares: dict  # docs/runs/stage-6/news-shares.json
    scale_model_dir: Path  # docs/runs/stage-1-scale-model/
    review_text: str  # docs/ces-revisions-review.md


@dataclass(frozen=True)
class Contrast:
    outcome: str  # "O1", "O1 scale model", "O3b", "O4", "O11", "O12", "O13", "O14"
    driver: str  # words for the paper, e.g. "Collection window"
    contrast: str  # words, e.g. "12 → 19 business days"; built from the stage constants
    series: str  # "NSA F→S", "NSA F→T", "SA F→S", "SA F→T" or "Supersectors"
    sample: str  # words, e.g. "1979–2026, main period"
    low: float  # interval ends in the fit's unit (ratio for the scale model)
    high: float
    unit: str  # "thousands", "percentage points", "ratio"
    mean_abs: float | None  # None only for the scale model
    mean_n: int | None  # rows behind mean_abs
    fit_n: int | None  # the fit's n (largest n of the spanned fits)
    mean_clusters: int | None
    fit_clusters: int | None


@dataclass(frozen=True)
class OutcomeFigures:
    entries: dict[str, dict]  # figure name -> entry (schema below)
    contrasts: list[Contrast]  # empty for outcomes with no headline row
```

Figure entries (the `figures` object of `figures.json`). Names are lowercase with hyphens and start with the outcome, such as `o1-nsa-f-s-interval` or `o5-share-s`. Kinds:

| kind | keys | rendered as |
|---|---|---|
| `number` | `value`, `digits` | `format_number(value, digits)` |
| `count` | `value` (int) | `format_number(value, 0)` |
| `percent` | `value` (a fraction or a percent, as `scale` says), `digits`, `scale` (1 or 100) | number then `%` |
| `interval` | `low`, `high`, `digits`, `level` (0.9 or 0.95) | `"<low> to <high>"` |
| `text` | `value` | as is |
| `table` | `header` (list of str), `align` (str of `l`, `r`), `rows` (list of lists of str or non-table entries) | a GitHub table |

`figures.json` top level: `{"inputs": {relative path: sha256}, "figures": {...}, "headline": [row dicts]}`. Only `figures` is rendered. `inputs` and `headline` are not figures.

---

### Task 1: The span renderer

**Files:**
- Create: `src/ces_revisions/paper/__init__.py` (docstring only), `src/ces_revisions/paper/render.py`
- Test: `tests/test_paper_render.py`

**Interfaces:**
- Produces:
  - `FIGURE: re.Pattern` — `<!-- BEGIN FIGURE (?P<name>[\w-]+) -->(?P<text>.*?)<!-- END FIGURE (?P=name) -->` compiled with `re.DOTALL`, so a span may hold a whole table. (The `archive_inventory` pattern lacks `DOTALL`.)
  - `MINUS = "−"`
  - `format_number(value: float, digits: int) -> str` — thousands separator `,`, `MINUS` for negatives, and `-0.0` printed as `0` at its digits.
  - `render_entry(entry: dict) -> str` — every non-table kind in the table above; `ValueError` on an unknown kind.
  - `render_table(entry: dict) -> str` — header line, alignment line (`---` for `l`, `---:` for `r`), one line per row; cells that are entries go through `render_entry`. The text starts and ends with a newline so the table is its own block beside the markers.
  - `render_texts(figures: dict[str, dict]) -> dict[str, str]` — name to rendered text, tables included.
  - `quoted_names(document: str) -> list[str]`
  - `replace_figures(document: str, texts: dict[str, str]) -> str` — `ValueError` naming the span if a `BEGIN FIGURE` has no matching `END`, or a span's name is not in `texts`.
  - `unused_figures(document: str, texts: dict[str, str]) -> list[str]` — sorted names in `texts` that no span quotes.

- [x] **Step 1: Write the failing tests**

```python
def test_format_number_uses_true_minus_and_separators():
    assert format_number(-23.14, 1) == "−23.1"
    assert format_number(1234567, 0) == "1,234,567"
    assert format_number(-0.04, 1) == "0.0"


def test_render_entry_kinds():
    assert (
        render_entry(
            {"kind": "interval", "low": -0.47, "high": 1.38, "digits": 2, "level": 0.95}
        )
        == "−0.47 to 1.38"
    )
    assert (
        render_entry({"kind": "percent", "value": 0.9, "digits": 0, "scale": 100})
        == "90%"
    )
    assert render_entry({"kind": "count", "value": 53}) == "53"
    with pytest.raises(ValueError):
        render_entry({"kind": "nope"})


def test_render_table():
    table = {
        "kind": "table",
        "header": ["Series", "Mean"],
        "align": "lr",
        "rows": [["NSA F→S", {"kind": "number", "value": 40.26, "digits": 1}]],
    }
    assert (
        render_table(table) == "\n| Series | Mean |\n|---|---:|\n| NSA F→S | 40.3 |\n"
    )


def test_replace_fills_every_span_across_lines():
    doc = "A <!-- BEGIN FIGURE a -->old<!-- END FIGURE a --> B\n<!-- BEGIN FIGURE t -->\nx\n<!-- END FIGURE t -->\n"
    out = replace_figures(doc, {"a": "1", "t": "\n| x |\n"})
    assert (
        out
        == "A <!-- BEGIN FIGURE a -->1<!-- END FIGURE a --> B\n<!-- BEGIN FIGURE t -->\n| x |\n<!-- END FIGURE t -->\n"
    )


def test_replace_refuses_unknown_and_unclosed_spans():
    with pytest.raises(ValueError, match="b"):
        replace_figures("<!-- BEGIN FIGURE b -->x<!-- END FIGURE b -->", {})
    with pytest.raises(ValueError):
        replace_figures("<!-- BEGIN FIGURE a -->x", {"a": "1"})


def test_unused_figures():
    assert unused_figures(
        "<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->", {"a": "1", "z": "2"}
    ) == ["z"]
```

`format_number` rounds with Python's `format` (`f"{value:,.{digits}f}"`) for every entry.

- [x] **Step 2: Run to verify they fail**

Run: `uv run pytest tests/test_paper_render.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'ces_revisions.paper'`

- [x] **Step 3: Implement the functions in `src/ces_revisions/paper/render.py`**

- [x] **Step 4: Run to verify they pass**

Run: `uv run pytest tests/test_paper_render.py -v && uv run ruff check src/ces_revisions/paper tests/test_paper_render.py`
Expected: all PASS, `All checks passed!`

- [x] **Step 5: Commit**

```bash
git add src/ces_revisions/paper tests/test_paper_render.py
git commit -m "feat(paper): add the figure-span renderer"
```

---

### Task 2: Inputs, O1 and the scale model

**Files:**
- Create: `src/ces_revisions/paper/figures.py`, `tests/paper_data.py`
- Modify: `tests/vintage_data.py` (add `accounting_decomposition()`)
- Test: `tests/test_paper_figures.py`

**Interfaces:**
- Consumes: `absolute_revisions`, `days_regression`, `CONTRAST_DAYS`, `CONFIDENCE` from `ces_revisions.collection_window`; `DEFAULT_PRIORS` from `ces_revisions.scale_model.model`.
- Produces:
  - `PaperInputs`, `Contrast`, `OutcomeFigures` (Shared shapes).
  - `load_inputs(root: Path) -> PaperInputs` — reads the files listed in `PaperInputs` under `root`; raises `FileNotFoundError` naming the missing file and the build command (`scripts/vintage_sources.py build` or `scripts/annual_sources.py build`).
  - `input_paths(root: Path) -> list[Path]` — every file `load_inputs` reads, including the scale model's `summary.csv`, `fit-beta<sd>.json` and `sensitivity.json` files. `scripts/paper.py` hashes these.
  - `o1_figures(inputs: PaperInputs) -> OutcomeFigures` — for each of the four series: mean absolute revision over the main period, the 12 → 19 day interval with the 5-week control (`interval_control=True`) and without it, n and clusters. Contrasts: four rows, outcome `"O1"`, unit thousands, denominator = mean `absolute_revision` over the rows with `period == "main"` for that series. Entries also carry the contrast size `CONTRAST_DAYS` and the interval level `CONFIDENCE` as figures.
  - `scale_model_figures(inputs: PaperInputs) -> OutcomeFigures` — for each series directory (`nsa-f_s`, `nsa-f_t`, `sa-f_s`, `sa-f_t`): the point is the mean of `scale_ratio` in `summary.csv`, the interval is `exp(7 × eti95)` of `estimates.beta` in `fit-beta<sd>.json`, where `<sd>` is `DEFAULT_PRIORS.beta_sd` written as in the file name (`0.1`). Raise `ValueError` naming the series if its `sensitivity.json` entry has `passed` false. Contrasts: four rows, outcome `"O1 scale model"`, unit ratio, `mean_abs` None, sample 2003 on (from `first_month` in the fit JSON).
  - `tests/paper_data.py`: `paper_inputs() -> PaperInputs`, cached, built from `tests/vintage_data.py` and `tests/annual_data.py` frames and the committed files. The sample-coverage path needs `panel` unfiltered here (Task 6 filters it).

- [x] **Step 1: Add `accounting_decomposition()` to `tests/vintage_data.py`**

`@cache` function returning `accounting.decomposition(identity_terms())`, as `VintageBuild.accounting_decomposition` is built.

- [x] **Step 2: Write the failing tests**

```python
def test_scale_model_matches_the_committed_report():
    figures = scale_model_figures(committed_inputs_without_panels())
    nsa_fs = next(c for c in figures.contrasts if c.series == "NSA F→S")
    assert nsa_fs.unit == "ratio" and nsa_fs.mean_abs is None
    assert nsa_fs.low == pytest.approx(math.exp(7 * -0.10671667407961806))  # ≈ 0.47
    assert nsa_fs.high == pytest.approx(math.exp(7 * 0.04616405663154868))  # ≈ 1.38
    point = next(
        e for n, e in figures.entries.items() if n.startswith("o1-scale-nsa-f-s-point")
    )
    assert point["value"] == pytest.approx(0.8363266069674269)


def test_scale_model_refuses_a_failed_sensitivity(tmp_path):
    # copy docs/runs/stage-1-scale-model to tmp_path, set "SA:F_T" passed to false
    with pytest.raises(ValueError, match="SA"):
        scale_model_figures(
            replace(committed_inputs_without_panels(), scale_model_dir=tmp_path)
        )


@pytest.mark.slow
def test_o1_matches_days_regression():
    inputs = paper_inputs()
    revisions = absolute_revisions(inputs.panel, inputs.collection_days)
    fits = days_regression(revisions, interval_control=True)
    figures = o1_figures(inputs)
    for row in fits.iter_rows(named=True):
        contrast = matching(
            figures.contrasts, row["seasonal_status"], row["transition"]
        )
        assert (contrast.low, contrast.high) == (
            row["contrast_low"],
            row["contrast_high"],
        )
        assert contrast.mean_n == contrast.fit_n == row["n"]
        assert contrast.mean_clusters == contrast.fit_clusters == row["clusters"]
```

`committed_inputs_without_panels()` is a test helper in `tests/test_paper_figures.py` that builds `PaperInputs` with empty frames and the committed JSON paths, so the scale-model and news-share tests stay fast. `matching` picks the contrast whose `series` is `f"{status} {arrow}"`.

- [x] **Step 3: Run to verify they fail**

Run: `uv run pytest tests/test_paper_figures.py -v -m "slow or not slow"`
Expected: FAIL with `ImportError` on `ces_revisions.paper.figures`

- [x] **Step 4: Implement `load_inputs`, `input_paths`, `o1_figures`, `scale_model_figures` and `tests/paper_data.py`**

- [x] **Step 5: Run to verify they pass**

Run: `uv run pytest tests/test_paper_figures.py -v -m "slow or not slow"`
Expected: all PASS

- [x] **Step 6: Commit**

```bash
git add src/ces_revisions/paper/figures.py tests/paper_data.py tests/vintage_data.py tests/test_paper_figures.py
git commit -m "feat(paper): compute the O1 and scale-model figures"
```

---

### Task 3: The collection chain, O3a, O3b and O4

**Files:**
- Modify: `src/ces_revisions/paper/figures.py`
- Test: `tests/test_paper_figures.py`

**Interfaces:**
- Consumes: `month_sample`, `revision_sample`, `rate_regression`, `revision_regression`, `window_regressions`, `rates_by_window`, `MAIN`, `WINDOW_CONTRAST_DAYS`, `RATE_CONTRAST_POINTS` from `ces_revisions.first_closing`; `absolute_revisions` from `ces_revisions.collection_window`.
- Produces: `collection_chain_figures(inputs: PaperInputs) -> OutcomeFigures`.
  - O3a: C1's slope per business day with its SE, the 7-day interval (8 → 15 days), and the mean C1 over the main-period months. No contrast row (it measures C1, not revision size).
  - O3b: the 10-point C1 interval for each series. Four contrasts, outcome `"O3b"`, unit thousands.
  - O4: the 7-day intervals with `first_closing_days` (`W_t`) and with `collection_days` (`D_t`) for each series. Four contrasts for `W_t` only, outcome `"O4"`. The `D_t` intervals are entries for the appendix.
  - Denominator for O3b and O4: mean `absolute_revision` over `revision_sample(...)` rows with `period == MAIN` for the series.
  - The contrast sizes (`WINDOW_CONTRAST_DAYS`, `RATE_CONTRAST_POINTS`) are figures.

- [x] **Step 1: Write the failing test**

```python
@pytest.mark.slow
def test_collection_chain_matches_first_closing():
    inputs = paper_inputs()
    months = month_sample(inputs.collection_days, inputs.collection_rates)
    revisions = revision_sample(
        absolute_revisions(inputs.panel, inputs.collection_days), months
    )
    figures = collection_chain_figures(inputs)
    rate = rate_regression(months).row(0, named=True)
    assert entry_interval(figures, "o3a") == (
        rate["contrast_low"],
        rate["contrast_high"],
    )
    for outcome, fits in (
        ("O3b", revision_regression(revisions)),
        (
            "O4",
            window_regressions(revisions).filter(
                pl.col("window") == "first_closing_days"
            ),
        ),
    ):
        for row in fits.iter_rows(named=True):
            c = matching(
                [c for c in figures.contrasts if c.outcome == outcome],
                row["seasonal_status"],
                row["transition"],
            )
            assert (c.low, c.high) == (row["contrast_low"], row["contrast_high"])
            assert (
                c.mean_n == c.fit_n == row["n"]
                and c.mean_clusters == c.fit_clusters == row["clusters"]
            )
```

`entry_interval(figures, prefix)` returns `(low, high)` of the one interval entry whose name starts with the prefix and ends with `-interval`.

- [x] **Step 2: Run to verify it fails**

Run: `uv run pytest tests/test_paper_figures.py::test_collection_chain_matches_first_closing -v`
Expected: FAIL with `ImportError` on `collection_chain_figures`

- [x] **Step 3: Implement `collection_chain_figures`**

- [x] **Step 4: Run to verify it passes**

Run: `uv run pytest tests/test_paper_figures.py::test_collection_chain_matches_first_closing -v`
Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/ces_revisions/paper/figures.py tests/test_paper_figures.py
git commit -m "feat(paper): compute the collection-chain figures (O3, O4)"
```

---

### Task 4: The decompositions, O5 and O9

**Files:**
- Modify: `src/ces_revisions/paper/figures.py`
- Test: `tests/test_paper_figures.py`

**Interfaces:**
- Consumes: `seasonal_shares`, `REGIME_LABELS` from `ces_revisions.seasonal_share`.
- Produces:
  - `news_share_figures(inputs: PaperInputs) -> OutcomeFigures` — `share_s` and `share_t`: median as `number`, interval as `interval` with `level` = `news_shares["interval_prob"]`, plus that level as a `percent` figure. No contrasts.
  - `seasonal_share_figures(inputs: PaperInputs) -> OutcomeFigures` — the median `share_adjustment` of the supersector rows (sector not `"00"`) for each transition and regime, and for each share column the count of rows below 0 and above 1. Values are never clipped. No contrasts.

- [x] **Step 1: Write the failing tests**

```python
def test_news_shares_are_90_percent_intervals():
    figures = news_share_figures(committed_inputs_without_panels())
    share_s = figures.entries["o5-share-s-interval"]
    assert share_s["level"] == 0.9
    assert (share_s["low"], share_s["high"]) == (0.553243842310219, 0.852585811794601)
    assert figures.entries["o5-share-s-median"]["value"] == 0.7231535087430649
    assert figures.contrasts == []


@pytest.mark.slow
def test_seasonal_shares_match_the_stage_and_are_not_clipped():
    inputs = paper_inputs()
    shares = seasonal_shares(inputs.accounting_decomposition)
    figures = seasonal_share_figures(inputs)
    below = sum(
        e["value"]
        for n, e in figures.entries.items()
        if n.startswith("o9-share-adjustment-below-0")
    )
    assert below == (shares["share_adjustment"] < 0).sum()
    assert figures.contrasts == []
```

The O5 entry names in the test are the names this task fixes. Pick the O9 names in the same style, and make the test read the total count the entry names expose.

- [x] **Step 2: Run to verify they fail**

Run: `uv run pytest tests/test_paper_figures.py -k "news_shares or seasonal_shares" -v -m "slow or not slow"`
Expected: FAIL with `ImportError`

- [x] **Step 3: Implement both functions**

- [x] **Step 4: Run to verify they pass**

Run: same command
Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/ces_revisions/paper/figures.py tests/test_paper_figures.py
git commit -m "feat(paper): compute the news-share and seasonal-share figures"
```

---

### Task 5: Funding and staffing, O11 and O12

**Files:**
- Modify: `src/ces_revisions/paper/figures.py`
- Test: `tests/test_paper_figures.py`

**Interfaces:**
- Consumes: from `ces_revisions.funding_staffing` (`stage4`): `revision_sample`, `covariates`, `fiscal_year_deflator`, `funding_fits`, `ruled_out`; from `ces_revisions.funding_staffing_long`: `latest_levels`, `revision_sample`, `covariates`, `fits`, `bridge`, `ruled_out`, `FIRST_YEAR`, `LAST_FIT_YEAR`, `COVARIATES`; `read_funding_table`, `read_gdpdef` from `ces_revisions.annual.funding_tables`; `read_long_table`, `read_ophnfb` from `ces_revisions.annual.funding_tables_long`. The call order is the one in `report()` of `scripts/funding_staffing_long.py`. Stop checks are not run here (Task 9 runs them).
- Produces: `funding_figures(inputs: PaperInputs) -> OutcomeFigures`.
  - O11: the 16 fits as an appendix table and the `ruled_out` spans. Eight contrasts (budget and FTE, four series), outcome `"O11"`, unit thousands, `low`/`high` = the span. Denominator: mean `absolute_revision` over the Stage 4 sample rows with `sample == "main"` for the series. `fit_n` and `fit_clusters` are the spanned fits' n and clusters, which must agree across the two forms.
  - O12: the 32 fits, the spans, the 16 bridge fits, and the count of the 32 intervals that exclude zero. Sixteen contrasts (four covariates, four series), outcome `"O12"`, unit percentage points. Denominator: mean `revision_percent` over rows with `sample == "main"` and fiscal year from `FIRST_YEAR` to `LAST_FIT_YEAR`.
  - The contrast sizes are figures: 10% less (from the factor `log(0.9)`) and 100 fewer FTE.

- [x] **Step 1: Write the failing test**

```python
@pytest.mark.slow
def test_funding_figures_match_both_stages():
    figures = funding_figures(paper_inputs())
    o11 = [c for c in figures.contrasts if c.outcome == "O11"]
    o12 = [c for c in figures.contrasts if c.outcome == "O12"]
    assert len(o11) == 8 and len(o12) == 16
    # recompute stage4.ruled_out(stage4.funding_fits(...)) and long ruled_out(fits(...)) as report() does,
    # then for each span row: (c.low, c.high) == (row["low"], row["high"])
    for c in o11 + o12:
        assert c.mean_n == c.fit_n and c.mean_clusters == c.fit_clusters
    assert (
        figures.entries["o12-excluding-zero-count"]["value"] == expected_excluding_zero
    )
```

`expected_excluding_zero` is counted in the test from the recomputed long fits as rows with `contrast_low > 0 or contrast_high < 0`.

- [x] **Step 2: Run to verify it fails**

Run: `uv run pytest tests/test_paper_figures.py::test_funding_figures_match_both_stages -v`
Expected: FAIL with `ImportError`

- [x] **Step 3: Implement `funding_figures`**

- [x] **Step 4: Run to verify it passes**

Run: same command
Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/ces_revisions/paper/figures.py tests/test_paper_figures.py
git commit -m "feat(paper): compute the funding and staffing figures (O11, O12)"
```

---

### Task 6: Birth–death and sample coverage, O13 and O14

**Files:**
- Modify: `src/ces_revisions/paper/figures.py`
- Test: `tests/test_paper_figures.py`

**Interfaces:**
- Consumes: from `ces_revisions.birth_death_benchmark`: `forecasts_in_force`, `total_private_sample`, `fit_total_private`, `variance_decomposition`, `proxy_sample`, `fit_proxy`, `FORECAST_UNIT`; from `ces_revisions.sample_coverage`: `revision_sample`, `covariates`, `association_fits`, `ruled_out`, `fit_frame`, `COVARIATES`, `CONTRAST_UNIT`, `COVARIATE_YEARS`.
- Produces:
  - `birth_death_figures(inputs: PaperInputs) -> OutcomeFigures` — the total-private slope with its HC3 interval and the variance decomposition (entries only, no contrast: the slope near 1 is built in). The proxy θ for both fits (`year_effects=True` primary, `False` secondary). One contrast, outcome `"O13"`, series `"Supersectors"`, unit thousands, from the primary fit. Denominator: mean `abs(revision)` over all rows of `proxy_sample`, with `mean_clusters` its distinct benchmark years.
  - `sample_coverage_figures(inputs: PaperInputs) -> OutcomeFigures` — filter `inputs.panel` as `scripts/sample_coverage.py` `report()` does (`source == "cesvinall"`, `measure == "level"`, `release_stage == "F"`) before `revision_sample`. The within fits, their spans, and the across fits (appendix only). Twelve contrasts (coverage, RSE level, RSE change, four series each), outcome `"O14"`, unit percentage points, from `ruled_out` (within only). The coverage contrast is written for 10 points *less* coverage: `low = −span.high`, `high = −span.low`. The RSE contrasts keep their direction (0.1 point more RSE). Denominator: mean `abs(revision)` over `fit_frame(sample, covariates, covariate)` for the series.
  - The contrast units (`FORECAST_UNIT`, `CONTRAST_UNIT`) are figures.

- [x] **Step 1: Write the failing tests**

```python
@pytest.mark.slow
def test_birth_death_figures_match_the_stage():
    inputs = paper_inputs()
    in_force = forecasts_in_force(inputs.birth_death)
    primary = fit_proxy(proxy_sample(in_force, inputs.benchmarks), year_effects=True)
    (c,) = birth_death_figures(inputs).contrasts
    assert (c.low, c.high, c.fit_n) == (primary.low, primary.high, primary.n)
    assert c.mean_n == c.fit_n and c.mean_clusters == c.fit_clusters == primary.clusters


@pytest.mark.slow
def test_coverage_contrast_is_turned_to_less_coverage():
    figures = sample_coverage_figures(paper_inputs())
    # recompute sc.ruled_out(sc.association_fits(...)) as report() does
    for row in spans.filter(pl.col("covariate") == "coverage").iter_rows(named=True):
        c = matching_o14(figures.contrasts, "coverage", row)
        assert (c.low, c.high) == (-row["high"], -row["low"])
    for c in figures.contrasts:
        assert c.mean_n == c.fit_n and c.mean_clusters == c.fit_clusters
```

- [x] **Step 2: Run to verify they fail**

Run: `uv run pytest tests/test_paper_figures.py -k "birth_death or coverage" -v`
Expected: FAIL with `ImportError`

- [x] **Step 3: Implement both functions**

- [x] **Step 4: Run to verify they pass**

Run: same command
Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/ces_revisions/paper/figures.py tests/test_paper_figures.py
git commit -m "feat(paper): compute the birth-death and sample-coverage figures (O13, O14)"
```

---

### Task 7: The literature counts, O15

**Files:**
- Modify: `src/ces_revisions/paper/figures.py`
- Test: `tests/test_paper_figures.py`

**Interfaces:**
- Produces: `review_figures(inputs: PaperInputs) -> OutcomeFigures` — counts from `inputs.review_text`, outside code fences: the gap-table rows (the one table under `## Gap table`), the rows whose text holds `../specs/findings/`, and the bibliography entries (lines starting `- ` under the three h3 groups of `## Annotated bibliography`). No contrasts. The parser is the package's own; it does not import `tests/review_document.py`.

- [x] **Step 1: Write the failing test**

```python
def test_review_counts_agree_with_the_review_tests():
    from review_document import bibliography_entries  # tests/ helper
    from test_review_document import gap_rows

    figures = review_figures(committed_inputs_without_panels())
    assert figures.entries["o15-gap-rows"]["value"] == len(gap_rows())
    assert figures.entries["o15-gap-rows-with-findings"]["value"] == sum(
        "../specs/findings/" in " ".join(r.values()) for r in gap_rows()
    )
    assert figures.entries["o15-bibliography-entries"]["value"] == sum(
        map(len, bibliography_entries().values())
    )
```

On the review of 2026-12-15 these are 17, 8 and 50.

- [x] **Step 2: Run to verify it fails**

Run: `uv run pytest tests/test_paper_figures.py::test_review_counts_agree_with_the_review_tests -v`
Expected: FAIL with `ImportError`

- [x] **Step 3: Implement `review_figures`**

- [x] **Step 4: Run to verify it passes**

Run: same command
Expected: PASS

- [x] **Step 5: Commit**

```bash
git add src/ces_revisions/paper/figures.py tests/test_paper_figures.py
git commit -m "feat(paper): count the review's gap rows and bibliography (O15)"
```

---

### Task 8: Headline rows and their grades

**Files:**
- Create: `src/ces_revisions/paper/headline.py`
- Modify: `src/ces_revisions/paper/figures.py` (add `compute_figures`)
- Test: `tests/test_paper_headline.py`, `tests/test_paper_figures.py`

**Interfaces:**
- Consumes: `Contrast`, `OutcomeFigures` and the seven outcome functions of Tasks 2–7.
- Produces in `headline.py`:
  - `TIGHT_PERCENT = 50.0`, `BOUNDED_PERCENT = 100.0`
  - `TIERS = ("tight", "bounded", "uninformative")`
  - `relative_interval(contrast: Contrast) -> tuple[float, float]` — `(low/mean_abs × 100, high/mean_abs × 100)`, or `((low − 1) × 100, (high − 1) × 100)` when `unit == "ratio"`.
  - `grade(low_percent: float, high_percent: float) -> str` — `"tight"` when both `abs` values ≤ `TIGHT_PERCENT`, `"bounded"` when both ≤ `BOUNDED_PERCENT`, else `"uninformative"` (open item 4).
  - `@dataclass(frozen=True) class HeadlineRow` — the `Contrast` fields, plus `low_percent`, `high_percent`, `tier: str`, `excludes_zero: bool`.
  - `headline_rows(contrasts: list[Contrast]) -> list[HeadlineRow]` — `ValueError` naming the row when a non-ratio row has `mean_n != fit_n` or `mean_clusters != fit_clusters`.
  - `headline_entries(rows: list[HeadlineRow]) -> dict[str, dict]` — the headline table (a `table` entry, `headline-table`), the counts M (rows), N (tight + bounded), K (tight) and the count that exclude zero, the text lists of the drivers with an uninformative row and of the rows that exclude zero, one tier summary text for each outcome (`<outcome>-tiers`, such as "two tight and two bounded rows"), the tier definitions text (`tier-definitions`, built from the two constants), and the two cuts as `percent` figures. Tier words appear in no other entry.
  - The table note lists the rows left out and why: O3a measures C1, O13's total-private slope is built in by accounting, O5 and O9 are decompositions.
- Produces in `figures.py`: `compute_figures(inputs: PaperInputs) -> dict` — `{"figures": {...}, "headline": [asdict(row) ...]}`, all outcome entries merged (a duplicate name raises), plus `headline_entries`. No `inputs` key: the script adds it.

- [x] **Step 1: Write the failing tests (fast, synthetic contrasts)**

```python
def contrast(low, high, mean=10.0, unit="thousands", n=(5, 5), clusters=(3, 3)):
    return Contrast(
        "O1",
        "Window",
        "x",
        "NSA F→S",
        "s",
        low,
        high,
        unit,
        mean,
        n[0],
        n[1],
        clusters[0],
        clusters[1],
    )


@pytest.mark.parametrize(
    "low, high, tier",
    [
        (-5.0, 5.0, "tight"),
        (-5.0, 5.0001, "bounded"),
        (-10.0, 10.0, "bounded"),
        (-10.0, 10.01, "uninformative"),
        (-12.0, 1.0, "uninformative"),
    ],
)
def test_grade_edges(low, high, tier):
    (row,) = headline_rows([contrast(low, high)])
    assert row.tier == tier


def test_ratio_rows_are_relative_to_one():
    (row,) = headline_rows(
        [
            contrast(
                0.47,
                1.38,
                mean=None,
                unit="ratio",
                n=(None, None),
                clusters=(None, None),
            )
        ]
    )
    assert (row.low_percent, row.high_percent) == pytest.approx((-53.0, 38.0))
    assert row.tier == "bounded" and not row.excludes_zero


def test_mismatched_denominator_rows_refuse():
    with pytest.raises(ValueError, match="NSA F→S"):
        headline_rows([contrast(-1, 1, n=(5, 6))])


def test_counts_and_lists():
    rows = headline_rows([contrast(-1, 1), contrast(2, 30)])
    entries = headline_entries(rows)
    assert entries["headline-row-count"]["value"] == 2
    assert entries["headline-bounded-count"]["value"] == 1
    assert entries["headline-tight-count"]["value"] == 1
    assert entries["headline-excluding-zero-count"]["value"] == 1
```

And one slow test in `tests/test_paper_figures.py`: `compute_figures(paper_inputs())` has 53 headline rows (4 O1, 4 scale model, 4 O3b, 4 O4, 8 O11, 16 O12, 1 O13, 12 O14), and every tier is in `TIERS`.

- [x] **Step 2: Run to verify they fail**

Run: `uv run pytest tests/test_paper_headline.py -v`
Expected: FAIL with `ModuleNotFoundError` on `ces_revisions.paper.headline`

- [x] **Step 3: Implement `headline.py` and `compute_figures`**

- [x] **Step 4: Run to verify they pass**

Run: `uv run pytest tests/test_paper_headline.py -v && uv run pytest tests/test_paper_figures.py -v -m slow`
Expected: all PASS

- [x] **Step 5: Commit**

```bash
git add src/ces_revisions/paper/headline.py src/ces_revisions/paper/figures.py tests/test_paper_headline.py tests/test_paper_figures.py
git commit -m "feat(paper): grade the headline rows against their own mean revision"
```

---

### Task 9: The forest plot and `scripts/paper.py`

**Files:**
- Create: `src/ces_revisions/paper/forest.py`, `scripts/paper.py`
- Test: `tests/test_paper_script.py`

**Interfaces:**
- Consumes: `compute_figures`, `load_inputs`, `input_paths` (Task 2, 8); `render_texts`, `replace_figures`, `unused_figures`, `quoted_names` (Task 1); `HeadlineRow` fields as dicts.
- Produces:
  - `forest.py`: `FIGURES_HASH_KEY = "figures_sha256"`; `draw_forest(rows: list[dict], out: Path, figures_sha256: str) -> None` — matplotlib imported inside the function. One panel: each headline row a horizontal interval in percent of its mean, grouped by outcome, shaded bands at ±`TIGHT_PERCENT` and ±`BOUNDED_PERCENT`, rows that exclude zero marked. Saved with `metadata={FIGURES_HASH_KEY: figures_sha256}`. `read_figures_hash(png: Path) -> str` reads it back with Pillow (`Image.open(png).text`).
  - `scripts/paper.py`, with `ROOT`, `PAPER = ROOT / "docs/paper/ces-revisions-paper.md"`, `FIGURES = ROOT / "docs/paper/figures.json"`, `FOREST = ROOT / "docs/paper/forest.png"`:
    - `stop_messages(inputs: PaperInputs) -> list[str]` — every stage's stop checks: `first_closing.check_rates(inputs.collection_rates)` (from `scripts/first_closing.py`, nonzero is a stop), `omb_stops` and `fte_stops` and `null_covariates` (from `scripts/funding_staffing_long.py`) as that `report()` calls them, `birth_death_benchmark.run_checks`, and `sample_coverage.run_checks` on the filtered panel.
    - `figures(root: Path = ROOT) -> int` — loads inputs (missing input: exit 1 naming the build), runs `stop_messages` and on any message prints each to stderr and returns 1 with nothing written. Else writes `FIGURES` (sorted keys, indent 2, trailing newline) with an `inputs` section of the SHA-256 of each `input_paths` file and of each built parquet read (paths relative to `ROOT`), then draws `FOREST` with the SHA-256 of the written JSON bytes. Prints `figures: <M> headline rows, <n> figures`.
    - `render(paper: Path = PAPER, figures_path: Path = FIGURES) -> int` — reads the JSON, renders, exits 1 naming any span the JSON lacks or any unused figure, else rewrites the paper. Prints `render: <n> spans`.
    - `main(argv: list[str] | None = None) -> int` with subcommands `figures` and `render`.

- [x] **Step 1: Write the failing tests**

```python
def test_render_refuses_a_missing_and_an_unused_figure(tmp_path):
    paper = tmp_path / "p.md"; data = tmp_path / "f.json"
    paper.write_text("<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->\n")
    data.write_text(json.dumps({"inputs": {}, "headline": [], "figures": {"b": {"kind": "count", "value": 1}}}))
    assert paper_script.render(paper, data) == 1
    assert paper.read_text() == "<!-- BEGIN FIGURE a -->x<!-- END FIGURE a -->\n"

def test_render_rewrites_spans(tmp_path):
    # same as above with figure "a": count 7 -> span text "7", return 0

def test_figures_writes_nothing_when_a_stop_check_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(paper_script, "load_inputs", lambda root: object())
    monkeypatch.setattr(paper_script, "stop_messages", lambda inputs: ["FY1990: log_budget is null"])
    monkeypatch.setattr(paper_script, "FIGURES", tmp_path / "f.json")
    monkeypatch.setattr(paper_script, "FOREST", tmp_path / "f.png")
    assert paper_script.figures(tmp_path) == 1
    assert not (tmp_path / "f.json").exists() and not (tmp_path / "f.png").exists()

def test_forest_carries_the_figures_hash(tmp_path):
    rows = [synthetic headline row dicts: one tight, one uninformative that excludes zero]
    draw_forest(rows, tmp_path / "f.png", "abc123")
    assert read_figures_hash(tmp_path / "f.png") == "abc123"
```

Import the script as `import paper as paper_script` (`pythonpath = ["scripts"]`).

- [x] **Step 2: Run to verify they fail**

Run: `uv run pytest tests/test_paper_script.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'paper'`

- [x] **Step 3: Implement `forest.py` and `scripts/paper.py`**

> Deviation: the forest plot's axis label is wrapped to three lines (commit e5368aa), found at the final review.

- [x] **Step 4: Run to verify they pass**

Run: `uv run pytest tests/test_paper_script.py -v && uv run ruff check scripts/paper.py src/ces_revisions/paper`
Expected: all PASS, `All checks passed!`

- [x] **Step 5: Run the real computation**

Run: `uv run python scripts/vintage_sources.py build && uv run python scripts/annual_sources.py build && uv run python scripts/paper.py figures`
Expected: `figures: 53 headline rows, <n> figures`, and `docs/paper/figures.json` and `docs/paper/forest.png` exist. Look at the PNG: 53 intervals, two bands.

- [x] **Step 6: Commit**

```bash
git add src/ces_revisions/paper/forest.py scripts/paper.py tests/test_paper_script.py docs/paper/figures.json docs/paper/forest.png
git commit -m "feat(paper): add the figures and render commands and the forest plot"
```

---

### Task 10: The document checks

**Files:**
- Create: `tests/paper_document.py`
- Test: `tests/test_paper_document.py`

**Interfaces:**
- Produces in `tests/paper_document.py`:
  - `strip_generated(text: str) -> str` — removes, in order: figure spans (Task 1's `FIGURE`), fenced code and ```` ```math ```` blocks, `` $`…`$ `` math, code spans, HTML comments, link and image targets `](...)` (the link text stays), and the `## References` section to the next h2.
  - `stray_numbers(text: str) -> list[str]` — each digit run left in `strip_generated(text)` that the allow-list (open item 2) does not cover, with its line: years `(?:FY)?(19[7-9]\d|20[0-2]\d)` checked to lie in 1979–2026; `\bO\d{1,2}[ab]?\b`; `\bStage \d{1,2}\b`; `\bC[123]\b`, `\bCR1\b`, `\bHC3\b`, `\bX-13\b`; `\(owner, \d{4}-\d{2}-\d{2}\)`; and a heading's leading `^#{2,4} \d+(\.\d+)*\.? `.
  - `tier_word_misuse(text: str) -> list[str]` — lines of `strip_generated(text)` that hold `tight` or `uninformative` (any case, whole word), or `bounded` outside the phrase `bounded null`.
  - `outcome_comments(text: str) -> set[str]` — the names in `<!-- outcome O1 -->` comments.
  - `owner_rule_blocks(text: str) -> list[str]` — paragraphs that mention both "first closing" and "week before".

- [x] **Step 1: Write the failing tests on toy documents**

```python
CLEAN = """## 2. Introduction
<!-- outcome O1 -->
Over FY1979–FY2025 (O12, Stage 11) the C1 rate and CR1 errors (owner, 2026-11-17) gave
<!-- BEGIN FIGURE o1-interval -->−23.1 to 20.4<!-- END FIGURE o1-interval --> with `exp(7β)` and $`\\beta_1`$,
a bounded null, see [the review](../ces-revisions-review.md#gap-table-2).

## References
- Kropf et al. 2002. Journal 41(3), 1–20.
"""


def test_clean_document_has_no_stray_numbers():
    assert stray_numbers(CLEAN) == []
    assert tier_word_misuse(CLEAN) == []
    assert outcome_comments(CLEAN) == {"O1"}


@pytest.mark.parametrize(
    "line",
    [
        "a mean of 40 thousand",
        "for 10 points more C1",
        "a 95% interval",
        "in 1975",
        "| NSA F→S | 3.2 |",
        "### Results 7",
    ],
)
def test_typed_numbers_are_caught(line):
    assert stray_numbers(CLEAN + "\n## Notes\n" + line + "\n")


@pytest.mark.parametrize(
    "line", ["the O1 rows are tight", "an uninformative bound", "O12 is bounded"]
)
def test_tier_words_outside_spans_are_caught(line):
    assert tier_word_misuse(line + "\n")
```

- [x] **Step 2: Run to verify they fail**

Run: `uv run pytest tests/test_paper_document.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'paper_document'`

- [x] **Step 3: Implement `tests/paper_document.py`**

- [x] **Step 4: Run to verify they pass**

Run: `uv run pytest tests/test_paper_document.py -v`
Expected: all PASS

- [x] **Step 5: Commit**

```bash
git add tests/paper_document.py tests/test_paper_document.py
git commit -m "test(paper): add the paper's document checks on toy documents"
```

---

### Task 11: The paper

**Files:**
- Create: `docs/paper/ces-revisions-paper.md`, `tests/test_paper.py`
- Modify: `docs/paper/figures.json`, `docs/paper/forest.png` (only through `scripts/paper.py figures`, if Task 9's output is stale)

**Interfaces:**
- Consumes: `docs/paper/figures.json` names (Task 9), `render_texts`, `replace_figures`, `quoted_names` (Task 1), `read_figures_hash` (Task 9), the checks of Task 10, `paper_inputs()` (Task 2), `compute_figures` (Task 8).

The prose is the builder's, under the spec's anti-goals and the plain-technical-English rule. Sections, in order, each outcome section with its `<!-- outcome On -->` comment:

1. Title and Abstract: the bounded-null claim through `headline-bounded-count`, `headline-row-count` and `headline-tight-count` spans, the generated list of drivers with an uninformative row, the generated list of rows that exclude zero, and O12 named as the exception in words.
2. Introduction: the question, the claim, the headline table span, the figure (`![…](forest.png)`), and a "Grading the bounds" subsection whose definitions are the `tier-definitions` span.
3. Related work (`<!-- outcome O15 -->`): condensed from the review's literature by driver, the O15 count spans, a link to the review for the full bibliography. The first-closing rule appears only as "(owner, 2026-11-17)".
4. Data: the vintage panel, the release calendar, the annual sources, the samples, the pandemic and lapse handling.
5. What a revision is made of (`O5`, `O9`): the O5 spans labeled by the generated 90% level; O9 stated as descriptive, not clipped, not read as probabilities.
6. The collection chain (`O1`, `O3`, `O4`): O3a, then O1 with the scale model beside the OLS as a second estimator, then O4 and O3b, each with its `<outcome>-tiers` span.
7. Funding and staffing (`O11`, `O12`): O11, then O12 with its span dependence (the bridge fits) and Stage 11's limits. Any reason beyond those limits is labeled conjecture.
8. Birth–death (`O13`): the proxy is the forecast's size, never its error; the total-private slope's closeness to 1 is built in by accounting.
9. Sample coverage (`O14`): within-sector fits; across-sector fits only in the appendix, called confounded.
10. Limits: the shared limits, and one sentence pointing to `specs/findings/exploratory-interactions.md` that says no robust interaction was found, with no number.
11. Appendix: the full tables as spans.
12. References.

Every result is called an association in OLS fits or a posterior under one model where it is stated.

- [x] **Step 1: Write the failing tests in `tests/test_paper.py`**

```python
OUTCOMES = {"O1", "O3", "O4", "O5", "O9", "O11", "O12", "O13", "O14", "O15"}


def test_paper_equals_its_rendering():
    figures = json.loads(FIGURES.read_text())["figures"]
    text = PAPER.read_text()
    assert replace_figures(text, render_texts(figures)) == text
    assert unused_figures(text, render_texts(figures)) == []


def test_paper_has_no_hand_typed_number():
    assert stray_numbers(PAPER.read_text()) == []


def test_tier_words_are_only_generated():
    assert tier_word_misuse(PAPER.read_text()) == []


def test_every_ticked_outcome_has_its_section():
    assert outcome_comments(PAPER.read_text()) >= OUTCOMES


def test_only_the_news_shares_are_90_percent():
    figures = json.loads(FIGURES.read_text())["figures"]
    for name, entry in figures.items():
        if entry["kind"] == "interval":
            assert entry["level"] == (0.9 if name.startswith("o5-") else 0.95), name


def test_forest_plot_matches_the_figures():
    assert read_figures_hash(FOREST) == hashlib.sha256(FIGURES.read_bytes()).hexdigest()


def test_first_closing_rule_is_cited_only_as_the_owners():
    for block in owner_rule_blocks(PAPER.read_text()):
        assert "(owner, 2026-11-17)" in block


@pytest.mark.slow
def test_figures_recompute_from_fresh_builds():
    fresh = compute_figures(paper_inputs())
    committed = json.loads(FIGURES.read_text())
    assert render_texts(fresh["figures"]) == render_texts(committed["figures"])
    assert [r["tier"] for r in fresh["headline"]] == [
        r["tier"] for r in committed["headline"]
    ]
```

- [x] **Step 2: Run to verify they fail**

Run: `uv run pytest tests/test_paper.py -v -m "slow or not slow"`
Expected: FAIL: the paper file does not exist

- [x] **Step 3: Write `docs/paper/ces-revisions-paper.md`**

> Deviation: the abstract lists the uninformative rows through the generated `headline-uninformative-rows` figure, added in the final review (053e1aa), where the plan's abstract named drivers only.

Write the sections above with empty spans (`<!-- BEGIN FIGURE name --><!-- END FIGURE name -->`) for every figure in `figures.json`.

- [x] **Step 4: Fill the spans**

Run: `uv run python scripts/paper.py render`
Expected: `render: <n> spans`, exit 0. If it names an unused figure, either quote it or drop it from `compute_figures` (and rerun `figures`).

- [x] **Step 5: Run the paper's tests and the format check**

Run: `uv run pytest tests/test_paper.py -v -m "slow or not slow" && uv run ruff format --check docs/paper/ces-revisions-paper.md`
Expected: all PASS, `1 file already formatted`

- [x] **Step 6: Read the paper against the spec's anti-goals**

Check by reading: no sentence claims more than its row's tier; no causal reading; each section's tier words are inside its `<outcome>-tiers` span; O12 is named the exception in the abstract.

- [x] **Step 7: Run the whole suite**

Run: `uv run pytest -m "not network" && uv run ruff check && uv run ruff format --check`
Expected: all PASS

- [x] **Step 8: Commit**

```bash
git add docs/paper tests/test_paper.py
git commit -m "docs(paper): write the Stage 8 report as a technical paper"
```

---

### Task 12: Project instructions

**Files:**
- Modify: `CLAUDE.md` (through `specs/plans/22-copy.patch`)

- [x] **Step 1: Check and apply the copy patch**

Run: `git apply --check specs/plans/22-copy.patch && git apply specs/plans/22-copy.patch`
Expected: no output. If the check fails, stop: the patch is re-cut against the current tree and approved before going on.

- [x] **Step 2: Check the format**

Run: `uv run ruff format --check CLAUDE.md`
Expected: `1 file already formatted`

- [x] **Step 3: Commit**

```bash
git add CLAUDE.md
git commit -m "docs(claude-md): name the Stage 8 paper's commands and files"
```

## Handoff to later stages

None: last stage.
