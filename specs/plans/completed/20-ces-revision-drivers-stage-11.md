# Stage 11 — Revision Size and BLS Funding and Staffing, FY1979–2025 Implementation Plan

**Status: COMPLETE (2026-12-14)** — executed via subagent-driven-development; deferred items in specs/deferred_items.md, or specs/completed/deferred_items.md once archived

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 11 — on plan completion, tick the stage and re-validate later stages against what shipped.

**Goal:** Report, in `specs/ces-revision-drivers-stage-11-findings.md`, whether BLS's leaner fiscal years over FY1979–FY2025 were also its years of larger total nonfarm revisions, for real `budget_k`, the real general fund, actual direct FTE and productivity-adjusted FTE, with every table generated, every keyed value tied to committed source text, and Stage 4 (O11) left unchanged.

**Architecture:** A new fetch script stages five source groups (OMB's database row, the acts, Budget Appendix pages, two earlier CBJs and Goldberg–Moye) under `data/annual/cache/o12/` and promotes whole groups, committing page extracts of large documents with a register of the full documents. `fetch-alfred` gains a series argument for one `OPHNFB` vintage. A new keyed table, `bls-funding-staffing-1979.csv`, has its own reader and tie checks in `ces_revisions.annual.funding_tables_long`. A new module, `ces_revisions.funding_staffing_long`, derives `budget_k` and the four covariates, the revision in percent of the latest-vintage level, and the 32 fits, 16 bridge fits and leave-one-year-out refits, importing Stage 4's `fiscal_year`, `fiscal_year_deflator` and `ols_clustered`. A new script, `scripts/funding_staffing_long.py report`, runs the stop checks and rewrites nine generated blocks.

**Tech Stack:** Python 3.14, Polars, NumPy, SciPy (t quantiles), poppler (`pdftotext`, `pdfseparate`, `pdfunite`), stdlib `html.parser`, pytest, ruff. No new dependency. `statsmodels` appears only in `/tmp` cross-checks through `uv run --with statsmodels`.

**Spec:** `specs/ces-revision-drivers-stage-11.md`, approved 2026-12-14, as of commit 40a52e6. Executors read the spec beside this plan.

## Outline

1. The ALFRED fetch takes a series, for one vintage of output per hour  (Task 1)
   Check: the deflator fetch behaves as before, and a productivity series missing a quarter is refused.
   Needs you: none
2. A recon of the unknown addresses, then fetch and promote commands for five source groups, with page extracts and a register  (Task 2)
   Check: a made-up 6 MB PDF is committed as its pages only, a 1 MB one whole, each extract with a register row.
   Needs you: a network yes for the recon, and open items 1 and 2
3. The network runs and the committed sources  (Task 3)
   Check: every existing annual table rebuilds unchanged, and Stage 4's tests pass untouched.
   Needs you: a network yes for each of the six runs
4. The keyed table: its reader, its ties to the source text and the workbook, and the stop checks  (Tasks 4-5)
   Check: about 149 values each tie to their text or carry your ruling, and derived `budget_k` equals the workbook in all 48 years.
   Needs you: open items 3 and 4, and one batched ruling on the stops
5. The covariates, the revision in percent of the level, and the samples  (Task 6)
   Check: the main sample has 46 fiscal years, with 534 months for F→S and 533 for F→T in each status.
   Needs you: open items 5 and 6
6. The 32 fits, the 16 bridge fits, the leave-one-year-out refits and the breaks table  (Task 7)
   Check: on a made-up sample each contrast and interval equals a statistics package's to six decimals.
   Needs you: none
7. The report command, the findings skeleton and the project-guide lines  (Task 8)
   Check: one command fills nine tables, and Stage 4's report then leaves its findings unchanged.
   Needs you: the copy patch adding O12 to the project guide
8. The hand-written findings and the measured cost  (Task 9)
   Check: the Answer gives each ruled-out span beside Stage 4's, and Limits lists nine points.
   Needs you: none

**Scope:** in: the sources, the keyed table and its checks, four covariates, 32 fits and refits, 16 bridge fits, nine tables, the findings · out: any change to Stage 4, the workbook's other columns, break terms, two-covariate fits, cycle controls, a Bayesian fit, O18, O8.

## Open for plan review

1. **Spec amendment: where the full document is recorded.** The spec puts the full document's URL, hash, size and pages in the extract's manifest row. The manifest has a fixed four-column schema that `annual_sources.py manifest` rebuilds from disk, so extra columns would be lost. Default: a committed register beside the manifest, one row per extract, and an amendment to the two spec sentences (Task 2 Step 1). Other choice: widen the manifest schema, which changes code shared with every annual source. Task 2.
2. **Two listed documents back no value, and a threshold.** CBJ2010 backs no keyed FY1998–FY2008 total (the workbook cites CBJ2008, CBJ2009, CBJ2012 and CBJ2015), so by the spec's own rule it is not fetched. BUD1990 is kept: it supports the FY1989 note. A document is committed whole when it is 5 MB or less, and otherwise as the pages (or, for the OMB file, the row) that hold the keyed values. Task 2.
3. **Spec amendment: the enacted total.** The CBJ Appropriation History prints no enacted total. Its footnotes state each reduction and rescission in dollars. Default: key only the reductions, as the sum of the footnoted amounts, and check that the final total plus the reductions equals the workbook's enacted total. CBJ2015 words one rescission as a percentage with no amount, and FY2000 and FY2001 had such cuts. For a year whose footnote gives no amount, key instead the general-fund and trust-fund amounts in brackets in the Appendix edition the workbook names for that year (APP2000 to APP2002, already fetched), and check their sum. Other choice: key every enacted total from the acts and Appendix editions, which adds two statutes. Task 4 Step 1 holds the amendment.
4. **How a value ties to its text.** An OMB value must equal its year's column of the committed row. A table value (Appendix, CBJ) must be on a text line that also holds the row label, the last field of its locator. A value from an act or Goldberg–Moye may be anywhere in the text, printed in thousands, in whole dollars or in millions with one decimal. A value that fails passes only with an image-keyed owner ruling. Tasks 4 and 5.
5. The thousands-of-jobs translation uses the mean level of FY2025's twelve months in the latest vintage, for each seasonal status. Task 7.
6. The FY2026 table shows the one main month with a level (December 2025) and says that the months from February 2026 have no level in the latest vintage. Task 6.
7. Stage 4's pandemic and lapse-delayed tables are reused through a frame whose revision column holds the percent revision. Every other table and fit lives in the new module. Tasks 6 and 7.
8. The source fetch is a new script that imports Stage 4's fetch helpers, rather than new commands inside Stage 4's script, so Stage 4's payload list and groups stay untouched. Task 2.

## Global Constraints

- **Stage 4 is a fixed point (spec D8, Non-goals).** Never edit `data/annual/raw/manual/bls-funding-staffing.csv`, `src/ces_revisions/funding_staffing.py`, `tests/test_funding_tables.py`, `tests/test_funding_staffing.py`, `specs/ces-revision-drivers-stage-4-findings.md`, `CBJ_YEARS`, `dol_payloads()`, `SOURCE_ROLES` or the `price_deflator` and `budget_justification` roles. `tests/test_annual_sources.py::test_o11_sources_are_catalogued_and_archived` pins exactly 15 `budget_justification` rows and one `price_deflator` row: new documents take new roles. Task 1's changes to `scripts/funding_sources.py` keep every existing test passing unchanged.
- **New roles.** `budget_database` (OMB), `statute`, `budget_appendix`, `bureau_history` (GM85), `budget_justification_history` (CBJ2008, CBJ2009), `productivity_index` (`OPHNFB`). `HISTORY_SOURCE_ROLES` in `funding_tables_long.py` holds them, and `annual_sources.py fetch` skips them as it skips `SOURCE_ROLES`.
- **Network gate (spec).** Every network run needs the owner's explicit yes, each time: the Task 2 recon, each of the five group fetches and the `OPHNFB` fetch. Hosts: fraser.stlouisfed.org, www.govinfo.gov, github.com and raw.githubusercontent.com, www.dol.gov, api.stlouisfed.org. A rerun after a failure needs its own yes.
- **Contact address (spec).** Only dol.gov requests carry `BLS_CONTACT_EMAIL`, through `retrying_download(url, contact, hosts=archive_inventory.is_dol_host)`. Every other request passes `""`. Never print or commit the address. `FRED_API_KEY` stays out of every output, file and recorded URL.
- **`data/annual/raw/` (CLAUDE.md).** Validate every payload. Stage in `data/annual/cache/o12/` (ALFRED: Stage 4's `data/annual/cache/o11/`). Promote whole groups offline. Each new file gets a catalog row and a manifest row, and each extract a register row. `annual_sources.py manifest` keeps the stamp of every unchanged file. After each promote, every existing table in `data/annual/panel/` rebuilds unchanged.
- **Untrusted downloads (spec).** Parse fetched files with plain code. Any one-off reading of a download runs under `uv run python -I` from a `/tmp` script.
- **Whole or extract.** `WHOLE_LIMIT_BYTES = 5_000_000`. At or below it, the file is committed whole. Above it, a PDF is cut to its listed pages with `pdfseparate` and `pdfunite`, and the OMB CSV to its header and its one BLS row. An HTML file above it stops the run for the owner.
- **Keyed values (spec).** No value without committed text that supports it, unless `owner_ruling` reads `image_keyed: <ruling> (owner, YYYY-MM-DD)` (Stage 4's `accepts`). No interpolation: each month takes its fiscal year's value.
- **Revision unit (spec D7).** `revision_percent = 100 * absolute_revision / level`, where `level` is the same month and seasonal status in `cesvinall` vintage `cesvinall:2026-01`, sector `00`, `measure == "level"`. Select the vintage by `vintage_id`, never by `release_stage`: that vintage's rows carry mixed stage labels.
- **Rules fixed before data (spec Anti-goals).** No fit on the real data before Task 8 Step 6, and only after every Task 5 stop is ruled. The counts in this plan come from month counts alone.
- **Naming (spec Anti-goals).** Committed text outside `specs/` names this work O12 or by its findings file. No module, script, function, block marker or directory name contains `stage11` or `stage_11`. Block markers are `o12-…`.
- **No model run (spec).** OLS only. Nothing goes to Lambda.
- **Tests and style (spec).** New tests are hermetic and unmarked, except a report test on the real builds as Stage 4's. The gate is `uv run pytest -m "not slow and not network"`, `uv run ruff check` and `uv run ruff format --check`. Markdown in `specs/` follows CLAUDE.md's GitHub-renderable rules.

## Review Focus

1. A later Appendix row keyed from the reimbursable line instead of the direct line, FY1999–FY2008, where no workbook value and no CBJ overlap catches it: direct FTE exceeds reimbursable FTE in every year, so a swap fails (Task 5, `test_direct_exceeds_reimbursable_in_every_year`).
2. A source fetched twice, or a promote rerun after a partial copy: the second promote refuses, names the file, and leaves `data/annual/raw/` byte for byte unchanged (Task 2).
3. A fiscal year with a covariate but no revision month (FY2021), or a revision month whose year has no covariate: FY2021 never enters a fit or its G, and a main month with a null covariate fails the report by name rather than dropping silently (Tasks 6 and 8).
4. An `OPHNFB` vintage whose latest quarter is 2025 Q2: the fetch refuses it, and the report never builds adjusted FTE for FY2025 from three quarters (Tasks 1 and 6).
5. The report run with either build missing or a stop check failing: it exits 1 naming the cause and leaves the findings file unchanged (Task 8).

## Decisions

The owner's design decisions of 2026-12-14 are D1–D9 in the spec.

- Plan review (owner, 2026-12-14): approved the plan with the defaults of all 8 open items, and the copy patch. Open items 1 and 3 amend the spec in Task 2 Step 1 and Task 4 Step 1. Open item 2 leaves CBJ2010 unfetched. Applies to Tasks 2–8.

---

### Task 1: The ALFRED series argument and the productivity reader

**Files:**
- Modify: `scripts/funding_sources.py` (`alfred_url`, `alfred_source`, `alfred_csv`, `fetch_alfred`, `main`)
- Create: `src/ces_revisions/annual/funding_tables_long.py` (`HISTORY_SOURCE_ROLES`, `read_ophnfb`)
- Modify: `scripts/annual_sources.py` (`fetch_sources` also skips `HISTORY_SOURCE_ROLES`)
- Test: `tests/test_funding_sources.py`, `tests/test_annual_sources.py`, `tests/test_funding_tables_long.py`

**Interfaces:**
- Produces, in `scripts/funding_sources.py`:
  - `AlfredSeries`, a frozen dataclass: `series_id: str`, `role: str`, `first: date`, `last_at_least: date`. `ALFRED_SERIES = {"GDPDEF": AlfredSeries("GDPDEF", "price_deflator", date(1947, 1, 1), date(2026, 4, 1)), "OPHNFB": AlfredSeries("OPHNFB", "productivity_index", date(1947, 1, 1), date(2025, 7, 1))}`. `GDPDEF_FIRST` and `GDPDEF_LAST_AT_LEAST` stay as names.
  - `alfred_url(vintage: date, series: str = "GDPDEF") -> str`, `alfred_source(vintage: date, series: str = "GDPDEF") -> Payload` (source id and file `<series lower>-<day>`, locator `<series>, ALFRED vintage <day>`, the series' role), `alfred_csv(body: bytes, vintage: date, series: str = "GDPDEF") -> str` (header `observation_date,<series>_<YYYYMMDD>`, the series' bounds), `fetch_alfred(vintage: date, now: datetime, staging: Path = STAGING_DIR, series: str = "GDPDEF") -> int`. Every default call behaves exactly as before.
  - `fetch-alfred --series {GDPDEF,OPHNFB}`, default `GDPDEF`. `promote alfred` is unchanged: it promotes whatever the `alfred` group staged.
- Produces, in `funding_tables_long.py`: `HISTORY_SOURCE_ROLES = frozenset({"budget_database", "statute", "budget_appendix", "bureau_history", "budget_justification_history", "productivity_index"})`. `read_ophnfb(raw_dir: Path = raw.RAW_DIR) -> tuple[date, pl.DataFrame]`: the vintage and columns `quarter_start` (`pl.Date`) and `ophnfb` (`pl.Float64`), sorted, from the one `alfred/ophnfb-*.csv`. `ValueError` unless exactly one such file.

- [x] **Step 1: Write the failing tests.**

  In `tests/test_funding_sources.py`:
  - `test_alfred_url_names_the_series`: `alfred_url(date(2026, 12, 14), "OPHNFB")` holds `series_id=OPHNFB` and both realtime bounds `2026-12-14`, and `alfred_url(date(2026, 11, 25))` equals its value before this task (copy the literal from the committed catalog's `gdpdef-2026-11-25` URL)
  - `test_alfred_csv_reads_ophnfb_through_2025_q3`: a synthetic FRED response of `OPHNFB` from 1947-01-01 to 2025-07-01 gives a CSV whose header is `observation_date,OPHNFB_20261214` and whose last line starts `2025-07-01,`
  - `test_alfred_csv_refuses_ophnfb_ending_in_2025_q2`: the same response ending at 2025-04-01 raises `ValueError` naming 2025-07-01 (Review Focus 4)
  - `test_fetch_alfred_stages_ophnfb_with_its_own_role`: with `retrying_download` patched and a `tmp_path` staging folder, the provenance row has source id `ophnfb-2026-12-14`, role `productivity_index` and file `alfred/ophnfb-2026-12-14.json`, and the contact passed is `""`

  In `tests/test_annual_sources.py`:
  - `test_fetch_skips_the_o12_sources`: as `test_fetch_skips_the_o11_sources`, with a `statute` row and a `technical_notes` row: the patched `download` sees the second URL only

  In `tests/test_funding_tables_long.py`:
  - `test_read_ophnfb_reads_one_vintage`: a `tmp_path` `alfred/ophnfb-2026-12-14.csv` with two quarters out of order returns `date(2026, 12, 14)` and the two quarters sorted, as floats
  - `test_read_ophnfb_needs_exactly_one_vintage`: none and two files each raise `ValueError`
- [x] **Step 2: Run the tests to verify they fail.** Run: `uv run pytest tests/test_funding_sources.py tests/test_annual_sources.py tests/test_funding_tables_long.py -q`. Expected: the new tests fail (`TypeError` on the `series` argument, `ModuleNotFoundError` for `funding_tables_long`), and every existing test passes.
- [x] **Step 3: Implement** as the Interfaces state.
- [x] **Step 4: Run the tests to verify they pass.** Run: the Step 2 command, then `uv run pytest -m "not slow and not network" -q`. Expected: all pass, every Stage 4 test unchanged.
- [x] **Step 5: Commit.** `git add scripts/funding_sources.py scripts/annual_sources.py src/ces_revisions/annual/funding_tables_long.py tests/test_funding_sources.py tests/test_annual_sources.py tests/test_funding_tables_long.py`, then `git commit -m "Let the ALFRED fetch take a series, and read one OPHNFB vintage (O12)"`.
- [x] **Step 6: Review.** Dispatch one task-reviewer with this task's brief, the Step 4 output and the diff. It checks that every default call of the ALFRED functions is unchanged. Fix each finding test first, or rule it in the ledger.
- [x] **Step 7: Prove the tests.** Run executing-plans' mutant gate on this task's diff. Expected: every mutant killed, or each survivor ruled in the ledger.

### Task 2: The recon, the document list, and the fetch and promote commands

**Files:**
- Modify: `specs/ces-revision-drivers-stage-11.md` (Step 1 amendment only)
- Create: `scripts/funding_sources_long.py`
- Test: `tests/test_funding_sources_long.py`

**Interfaces:**
- Consumes: from `funding_sources`: `Payload`'s fields, `stamp`, `pdf_to_text`, `staged_rows`, `record`, `refuse`, `committed_sources`, `PROVENANCE`. From `annual_sources`: `retrying_download`, `validate_payload`, `read_manifest`, `load_contact_email`. `raw.RAW_DIR`, `CACHE_DIR`, `MANIFEST`, `SOURCE_CATALOG`, `manifest_frame`. `HISTORY_SOURCE_ROLES` (Task 1).
- Produces, in `scripts/funding_sources_long.py`:
  - `STAGING_DIR = raw.CACHE_DIR / "o12"`, laid out as Stage 4's (`raw/`, `provenance.csv`, `unvouched/`). `EXTRACTS = "extracts.csv"` in `raw.RAW_DIR`, columns `file, source_url, source_sha256, source_bytes, taken`. `WHOLE_LIMIT_BYTES = 5_000_000`. `GROUPS = ("omb", "statutes", "early-appendix", "later-appendix", "cbj")`.
  - `Document`, a frozen dataclass: `source_id, group, role, url, file, source_locator` (as `Payload`), plus `pages: tuple[int, ...]` (1-based PDF pages, required for every PDF, empty for HTML and CSV).
  - `documents(group: str) -> list[Document]`, in fetch order:
    - `omb`: `OMB17`, role `budget_database`, the `budauth.csv` of commit b97742c's full SHA (Step 2), file `omb/budauth-fy2017.csv`.
    - `statutes`: PL98-139, PL98-396, PL98-619, PL99-178, PL100-202, PL100-436, PL101-166, PL101-517, PL102-170, PL102-394, PL103-112, PL103-333, PL104-134, role `statute`, the URLs of `specs/o12-bls-budget-fy1979/sources.csv`, files `govinfo/<id lower>.pdf` (`.htm` for PL104-134). `pages` is the BLS paragraph's page and the next: Statutes-at-Large page less the PDF's first page plus 1 (Step 2 confirms PL100-202's `1329-262`).
    - `early-appendix`: APP1981–APP1988, APP1989, APP1990, BUD1990–BUD1994, APP1995–APP2000, role `budget_appendix`, files `fraser/app-<year>.pdf`, `fraser/bud-<year>.pdf` or `govinfo/app-<year>.htm`, with the PDF pages of `sources.csv` (APP1981 659, APP1982 666, APP1983 609, APP1984 577, APP1985 550, APP1986 577, APP1987 689, APP1988 563, APP1989 554–555, APP1990 593, BUD1990 491 and 493, BUD1991 890, BUD1992 838, BUD1993 694–695, BUD1994 803, APP1995 631, APP1996 19). Then GM85, role `bureau_history`, file `fraser/gm85.pdf`, Table 7 and its footnote page (Step 2).
    - `later-appendix`: APP2001–APP2018, role `budget_appendix`, the DOL chapter of each edition: the `sources.csv` URLs for APP2001–APP2006, Step 2's for the rest, files `govinfo/app-<year>.<htm|pdf>`, with the pages of the BLS Salaries and Expenses schedule for each PDF.
    - `cbj`: CBJ2008 and CBJ2009, role `budget_justification_history`, `https://www.dol.gov/sites/dolgov/files/general/budget/<year>/CBJ-<year>-V3-01.pdf`, files `dol/cbj-<year>-v3-01.pdf`.
  - `derived(file: str) -> str | None`: `.pdf` and `.htm` give `.txt`, `.csv` gives `None`.
  - `html_to_text(body: bytes) -> str`: the text content of an HTML page by `html.parser`, scripts and styles dropped, one line per block element.
  - `extract_pages(pdf: Path, pages: tuple[int, ...], out: Path) -> None`: `pdfseparate` each page to a temporary folder, then `pdfunite` them in order into `out`. Tests patch it.
  - `omb_row(body: bytes) -> bytes`: the header line and the one data row whose agency, bureau, account and Treasury agency codes are BLS Salaries and Expenses (012, 20, 0200, 16), written as Step 2 found them in the file. `ValueError` unless exactly one row matches.
  - `check_text(document: Document, text: str) -> None`: `ValueError` unless the text holds "labor statistics" in any case, and, for `budget_justification_history`, a line `APPROPRIATION HISTORY`.
  - `fetch(group: str, now: datetime, staging: Path = STAGING_DIR) -> int`: exits 1 naming poppler when `pdftotext`, `pdfseparate` or `pdfunite` is missing, and when the `cbj` group has no contact address. For each document not yet staged or committed, in order: `retrying_download(url, contact if cbj else "", hosts=archive_inventory.is_dol_host)`, `validate_payload`, then: a payload at or below `WHOLE_LIMIT_BYTES` is staged whole; a larger PDF is cut to `pages`; the OMB CSV is cut by `omb_row`; a larger HTML file fails. The derived text is written and `check_text` run. The provenance row adds `source_sha256`, `source_bytes` and `taken` (`whole`, `pages 659`, `pages 491,493`, `row 012-20-0200-16`). The first failure moves the payload to `unvouched/`, prints the URL and the reason, and exits 1.
  - `promote(groups: list[str], now: datetime, staging: Path = STAGING_DIR, raw_dir: Path = raw.RAW_DIR) -> int`: refuses with exit 1, writing nothing, on a document of a named group not staged, a missing derived file, a target already in `raw_dir`, or a source id or file already catalogued. Otherwise it copies each file and its derived file, appends one catalog row per document (`status` `available`, `source_id`, `role`, `url`, `file`, `source_locator`), appends one `extracts.csv` row per document whose `taken` is not `whole` (creating the file with its header on first use), and rewrites the manifest as Stage 4's `promote` does.
  - `main(argv: list[str] | None = None) -> int` with `fetch GROUP` (network) and `promote GROUP...` (offline), `GROUP` one of `GROUPS`.

- [x] **Step 1: Amend the spec (open item 1).** In `specs/ces-revision-drivers-stage-11.md`, replace in § Constraints, **Page extracts (D4)**:

  ```
  The manifest row records the full document's URL, its SHA-256, its size and the page numbers taken.
  ```
  with
  ```
  A row of the register `data/annual/raw/extracts.csv` records the full document's URL, its SHA-256, its size and the pages or rows taken, beside the extract's own manifest row (owner, plan 20, 2026-12-14).
  ```
  and in § Keyed table replace `and the manifest row of the extract holds the page numbers.` with `and the extracts register holds the page numbers (owner, plan 20, 2026-12-14).` Leave the status line. Commit: `git add specs/ces-revision-drivers-stage-11.md && git commit -m "docs(specs): record O12 extracts in a register beside the manifest"`.
- [x] **Step 2: Run the recon.** Ask the owner for one yes that covers these lookups, named in the ask: GitHub's commit page for `WhiteHouse/budgetdata` b97742c, the FRASER pages for APP1989, BUD1990 and GM85, and govinfo's package pages `BUDGET-<year>-APP` for 2007–2018. On the yes only, find with the built-in browser, or a `/tmp` script under `uv run python -I` with the bare User-Agent: the full commit SHA and the path of `budauth.csv`, and that file's header and its BLS Salaries and Expenses row exactly as printed (code fields with any zero padding, and the year columns' names), read from the same GitHub host; the file URLs of the FY1989 Appendix scan, the FY1990 Budget scan and the GM85 PDF, with GM85's Table 7 and footnote pages; for each edition 2007–2018, the URL of the Department of Labor chapter, its format, its size, and the PDF pages of the BLS Salaries and Expenses schedule with its Employment Summary; and the size of each early document. Download nothing else. Record every finding and the wall time in the ledger. A document that cannot be found stops the task for the owner; never guess an address.
> Deviation: the recon's wall time was not recorded in the ledger. The findings' Measured cost says so.
- [x] **Step 3: Write the failing tests** in `tests/test_funding_sources_long.py`, with `retrying_download`, `pdf_to_text` and `extract_pages` patched and `tmp_path` staging and raw folders:
  - `test_documents_cover_every_group`: the counts by group are 1, 13, 22 (21 Appendix and Budget editions and GM85), 18 and 2; every source id is unique; no file collides with a committed file; every role is in `HISTORY_SOURCE_ROLES`; every PDF lists pages, used only when its payload is over the limit
  - `test_only_dol_requests_carry_the_contact`: with `BLS_CONTACT_EMAIL` set, `fetch("cbj")` passes the address with `is_dol_host`, and `fetch("statutes")` passes `""`
  - `test_a_large_pdf_is_committed_as_its_pages`: a 6,000,001-byte PDF body stages only the output of `extract_pages` with its listed pages, and the provenance row records the full body's SHA-256, its size and `pages 659`
  - `test_a_small_pdf_is_committed_whole`: a 1,000,000-byte PDF body is staged byte for byte, with `taken` `whole`
  - `test_a_large_html_file_stops_the_run`: a 6,000,001-byte HTML body exits 1 and stages nothing
  - `test_omb_row_keeps_the_header_and_the_bls_row`: a three-row synthetic `budauth.csv` keeps its header and the 012-20-0200-16 row, and a file with two matching rows or none raises `ValueError`
  - `test_html_to_text_drops_markup`: `<html><style>x</style><p>Bureau of <b>Labor</b> Statistics</p><p>1,975</p></html>` gives the lines `Bureau of Labor Statistics` and `1,975`
  - `test_a_text_without_the_bureau_stages_nothing`: exit 1, the URL printed, the body in `unvouched/`, no provenance row
  - `test_a_rerun_fetches_only_unstaged_documents`
  - `test_promote_adds_catalog_register_and_manifest_rows`: promoting a staged group with one extract and one whole file appends two catalog rows, one register row and the manifest rows, leaving every earlier row unchanged (Review Focus 2)
  - `test_promote_refuses_an_incomplete_group_or_an_overwrite`: each case exits 1 and leaves the raw folder byte for byte unchanged
- [x] **Step 4: Run the tests to verify they fail.** Run: `uv run pytest tests/test_funding_sources_long.py -q`. Expected: `ModuleNotFoundError: No module named 'funding_sources_long'`.
- [x] **Step 5: Implement** the script as the Interfaces state, with Step 2's URLs and pages.
> Deviation: `check_text` also accepts the BLS account code `16-0200-0-1-505`, and the APP1984 pages are 576 and 577 (controller rulings, 2026-12-14). CBJ2008 and CBJ2009 got their page lists from a one-time read the owner approved.
- [x] **Step 6: Run the tests to verify they pass.** Run: the Step 4 command, then `uv run pytest -m "not slow and not network" -q`. Expected: all pass.
- [x] **Step 7: Commit.** `git add scripts/funding_sources_long.py tests/test_funding_sources_long.py`, then `git commit -m "Add the O12 source fetch with page extracts, and its promote"`.
- [x] **Step 8: Review.** Dispatch one task-reviewer with this task's brief, the ledger's recon record, the Step 6 output and the diff. It checks the contact rule, the whole-or-extract rule and the refusals. Fix each finding test first, or rule it in the ledger.
- [x] **Step 9: Prove the tests.** Run executing-plans' mutant gate on this task's diff.

### Task 3: The network runs and the committed sources

This task writes `data/annual/raw/`.

**Files:**
- Create, by `promote` only: the files of the five groups under `data/annual/raw/omb/`, `govinfo/`, `fraser/`, `dol/`, `data/annual/raw/alfred/ophnfb-<vintage>.json` and `.csv`, and `data/annual/raw/extracts.csv`
- Modify, by `promote` only: `data/annual/raw/source-catalog.csv`, `data/annual/raw/manifest.csv`
- Test: `tests/test_annual_sources.py`

- [x] **Step 1: Baseline.** Run: `uv run python scripts/annual_sources.py build`, then `cp data/annual/panel/manifest.json /tmp/o12-annual-before.json`. Check that `data/annual/cache/o11/provenance.csv` has no `alfred` row: if it has one, `promote alfred` will refuse, so report it to the owner before Step 3.
- [x] **Step 2: Fetch each group.** For each group in `GROUPS` order, ask the owner for a yes naming the group and its host. On the yes only, run `/usr/bin/time -p uv run python scripts/funding_sources_long.py fetch <group>` (for `cbj`: `uv run --env-file <main checkout>/.project.env python …`). Expected: exit 0. On exit 1, stop and report the URL and reason. Fix code only test first. A rerun needs its own yes. Record each run's wall time in the ledger.
- [x] **Step 3: Fetch `OPHNFB`.** Ask the owner for a yes. On it, run `/usr/bin/time -p uv run --env-file <main checkout>/.project.env python scripts/funding_sources.py fetch-alfred --series OPHNFB --vintage <today>`. Expected: exit 0. Record the wall time.
- [x] **Step 4: Promote.** Run: `uv run python scripts/funding_sources_long.py promote omb statutes early-appendix later-appendix cbj`, `uv run python scripts/funding_sources.py promote alfred`, then `uv run python scripts/annual_sources.py manifest`. Expected: the last command changes nothing more, and `git diff data/annual/raw/manifest.csv` adds lines only.
- [x] **Step 5: Check the existing tables.** Run `uv run python scripts/annual_sources.py build`, then compare `data/annual/panel/manifest.json` with `/tmp/o12-annual-before.json` in a `/tmp` script. Expected: the `artifacts` objects are equal, and only `annual_source_manifest_sha256` differs.
- [x] **Step 6: Pin the sources.** In `tests/test_annual_sources.py`, add `test_o12_sources_are_catalogued_and_archived`: the catalog has the Task 2 source ids by role (1 `budget_database`, 13 `statute`, 39 `budget_appendix`, 1 `bureau_history`, 2 `budget_justification_history`, 1 `productivity_index`); each file and its derived text exist; each text passes `check_text`; each register row names a catalogued file, a 64-hex SHA-256 and a size above `WHOLE_LIMIT_BYTES`; `read_ophnfb` returns every quarter from 1978-10-01 to 2025-07-01 with no gap (spec § Productivity span); and every manifest row of a file that existed before Step 4 keeps its stamp.
- [x] **Step 7: Verify.** Run: `uv run pytest -m "not slow and not network" -q`. Expected: all pass, Stage 4's tests unchanged.
- [x] **Step 8: Commit.** `git add data/annual/raw tests/test_annual_sources.py`, then `git commit -m "Commit the O12 sources: OMB's row, 13 acts, 39 Appendix and Budget editions, Goldberg-Moye, two CBJs and one OPHNFB vintage"`.

### Task 4: The long-table reader and the tie helpers

**Files:**
- Modify: `specs/ces-revision-drivers-stage-11.md` (Step 1 amendment only)
- Modify: `src/ces_revisions/annual/funding_tables_long.py`
- Test: `tests/test_funding_tables_long.py`

**Interfaces:**
- Consumes: `FUNDING_SCHEMA` and `accepts` from `funding_tables`.
- Produces, in `funding_tables_long.py`:
  - `LONG_TABLE = "manual/bls-funding-staffing-1979.csv"`, with `FUNDING_SCHEMA`.
  - `LONG_SERIES: dict[str, tuple[str, str]]`: `budget_authority_general_funds_omb`, `budget_authority_trust_funds_enacted`, `budget_authority_total_final` and `budget_authority_reductions` as `("thousands of dollars", "nominal")`; `fte_direct_actual` as `("FTE", "actual direct FTE")`; `fte_reimbursable_actual` as `("FTE", "actual reimbursable FTE")`; `workyears_direct_total` as `("workyears", "direct total compensable workyears")`; `workyears_overtime_holiday` as `("workyears", "overtime and holiday hours")`; `appendix_general_funds_enacted` and `appendix_trust_funds_enacted` as `("thousands of dollars", "enacted")`, check-only, only in the fallback years of open item 3.
  - `LONG_RULING_KINDS = ("image_keyed", "definition_break")`.
  - `read_long_table(raw_dir: Path = raw.RAW_DIR) -> pl.DataFrame`: as Stage 4's `read_funding_table`, against `LONG_SERIES`.
  - `printed_forms(value: int, unit: str, prose: bool) -> tuple[str, ...]`: `f"{value:,}"` and `str(value)`; for thousands of dollars in prose, also `f"{value * 1000:,}"` and `f"{value / 1000:.1f} million"`.
  - `row_label(locator: str) -> str`: the locator's last comma-separated field, stripped.
  - `ties_on_line(text: str, label: str, forms: tuple[str, ...]) -> bool`: some line holds the label (case-insensitive, whitespace runs collapsed) and one form as a whole number: not preceded by a digit, comma or period, and not followed by a digit or by `,` or `.` and a digit.
  - `ties_anywhere(text: str, forms: tuple[str, ...]) -> bool`: one form appears as a whole number, by the same rule, after whitespace runs collapse.
  - `omb_value(csv_text: str, fiscal_year: int) -> int`: the BLS row's value in the column named by the year.
  - `APPROPRIATION_HEADING`: a line that is `APPROPRIATION HISTORY` in capitals alone, as Stage 4's `SUMMARY_HEADING` (a contents line in mixed case never matches).
  - `footnote_reductions(text: str, years: Iterable[int]) -> dict[int, int]`: from the table under `APPROPRIATION_HEADING`, for each asked year, the sum of the dollar amounts of the footnotes on its Appropriation cell (the markers after the Appropriation amount, not those after the estimate or allowances) that read "Reflects a reduction of $N" or "Reflects a rescission of $N"; 0 when it has none. `ValueError` naming the year when an asked year cites a reduction or rescission footnote with no dollar amount. Years not asked are never read.

- [x] **Step 1: Amend the spec (open item 3).** In `specs/ces-revision-drivers-stage-11.md` § Keyed table, replace the row
  ```
  | `budget_authority_total_enacted`, `budget_authority_reductions` | FY1998–FY2008 | Appropriation History of the same CBJs | check-only, nominal \$ thousands |
  ```
  with
  ```
  | `budget_authority_reductions` | FY1998–FY2008 | footnotes of the Appropriation History of the same CBJs | check-only, the sum of the footnoted reductions and rescissions, nominal \$ thousands (owner, plan 20, 2026-12-14) |
  ```
  and in § Checks before any fit, **Identities (my call)**, replace
  ```
  FY1998–FY2008: the Appropriation History's enacted total less its rescissions and reductions equals the final total. The enacted totals and the reductions are keyed as check-only series (`budget_authority_total_enacted`, `budget_authority_reductions`) from the same tables.
  ```
  with
  ```
  FY1998–FY2008: the final total plus its footnoted reductions and rescissions equals the workbook's `total_enacted_k`. The Appropriation History prints no enacted total, so only the reductions are keyed, as a check-only series (`budget_authority_reductions`) from the footnotes of the same tables. For a year whose footnote states a cut with no dollar amount, the general-fund and trust-fund amounts in brackets in the Appendix edition that the workbook's `src_enacted` names are keyed instead, as check-only series (`appendix_general_funds_enacted`, `appendix_trust_funds_enacted`), and their sum equals the workbook's `total_enacted_k` (owner, plan 20, 2026-12-14).
  ```
  Commit: `git add specs/ces-revision-drivers-stage-11.md && git commit -m "docs(specs): key the O12 reductions from the Appropriation History footnotes"`.
- [x] **Step 2: Write the failing tests** in `tests/test_funding_tables_long.py`:
  - `test_read_long_table_refuses_bad_rows`: a repeated year and series, an unknown series and a wrong concept each raise `ValueError`
  - `test_printed_forms_of_a_statute_amount`: `printed_forms(20420, "thousands of dollars", True)` holds `"20,420"`, `"20,420,000"` and `"20.4 million"`; `printed_forms(1959, "workyears", False) == ("1,959", "1959")`
  - `test_ties_on_line_needs_the_label_and_the_value_on_one_line`: a two-line text with the label on one line and the value on the other fails, and the same on one line passes, with the label's case and spacing changed
  - `test_a_value_inside_a_longer_number_does_not_tie`: `2,092` does not tie in a line holding `12,092`, and `20,420` does not tie in `20,420,555`, while 20,420 in prose ties in a text holding `20,420,000`
  - `test_omb_value_reads_the_year_column`: a synthetic header-plus-row with columns `1979` and `1980` returns each year's value with its commas and quotes removed
  - `test_footnote_reductions_of_the_cbj_2012_table`: on the committed `dol/cbj-2012-v3-01.txt`, years 2002–2008 give 1941, 3220, 3702, 4514, 5425, 0 and 9677 (2007's `12/` sits on the estimate, not the Appropriation)
  - `test_footnote_reductions_of_the_cbj_2015_table`: on the committed `dol/cbj-2015-v3-01.txt`, years 2005–2008 give 4514, 5425, 0 and 9677 with no error, though 2013 cites a percentage rescission
  - `test_a_reduction_without_an_amount_is_refused`: asking the CBJ2015 text for 2013 raises `ValueError` naming 2013
- [x] **Step 3: Run the tests to verify they fail.** Run: `uv run pytest tests/test_funding_tables_long.py -q`. Expected: `ImportError` for `read_long_table`.
- [x] **Step 4: Implement** as the Interfaces state.
- [x] **Step 5: Run the tests to verify they pass.** Run: the Step 3 command. Expected: all pass.
- [x] **Step 6: Commit.** `git add src/ces_revisions/annual/funding_tables_long.py tests/test_funding_tables_long.py`, then `git commit -m "Add the O12 keyed-table reader and its tie helpers"`.
- [x] **Step 7: Prove the tests.** Run executing-plans' mutant gate on this commit's diff.

### Task 5: Key the table and run the checks before any fit

**Files:**
- Create: `data/annual/raw/manual/bls-funding-staffing-1979.csv`
- Create: `src/ces_revisions/funding_staffing_long.py` (the derivations and stop checks)
- Modify: `data/annual/raw/manifest.csv` (by `annual_sources.py manifest` only)
- Test: `tests/test_funding_tables_long.py`, `tests/test_funding_staffing_long.py`

**Interfaces:**
- Consumes: Task 4's reader and helpers. Stage 4's `read_funding_table` (Stage 4's keyed table, read only).
- Produces, in `funding_staffing_long.py`:
  - `FIRST_YEAR = 1979`, `OMB_LAST_YEAR = 2015`, `CBJ_FIRST_YEAR = 2009`, `LAST_FIT_YEAR = 2025`, `PLAN_YEAR = 2026`, `OMB_TOLERANCE = 500`, `OMB_EXPLAINED = (2010, 2011)`, `OVERLAP_TOLERANCE = 50`.
  - `budget_k(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame`: `fiscal_year, budget_k, construction` for FY1979–FY2026, built as the spec's **`budget_k` (derived, not keyed)** states; `construction` is one of `general fund`, `general fund + trust fund`, `final appropriation`, `O11 total`.
  - `general_fund(long, stage4) -> pl.DataFrame`: `fiscal_year, general_fund, source` (`OMB` to FY2015, `O11` after), FY1979–FY2026.
  - `raw_fte(long, stage4) -> pl.DataFrame`: `fiscal_year, fte, source` for FY1979–FY2025: FY1979 `workyears_direct_total − workyears_overtime_holiday` (`derived`), FY1980–FY2008 `fte_direct_actual` (`Appendix`), FY2009–FY2025 Stage 4's `fte_actual` (`O11`).
  - `omb_overlap(long, stage4) -> pl.DataFrame`: `fiscal_year, omb, o11, difference, explained` for FY2009–FY2015. `omb_stops(overlap) -> list[str]`: one message per year with `abs(difference) > OMB_TOLERANCE` and not explained.
  - `fte_overlap(long, stage4) -> pl.DataFrame`: `fiscal_year, appendix, o11, difference` for FY2009–FY2016. `fte_stops(overlap) -> list[str]`: one message per year with `abs(difference) > OVERLAP_TOLERANCE`.
- The rows (149, plus one for each fallback year of open item 3): `budget_authority_general_funds_omb` FY1979–FY2015 (37); `budget_authority_trust_funds_enacted` FY1984–FY1997 (14), from GM85 (FY1984), APP1989 (FY1987), APP1998 (FY1997) and the act of each other year; `budget_authority_total_final` FY1998–FY2008 (11), from CBJ2008 (FY1998), CBJ2009 (FY1999–FY2001), CBJ2012 (FY2002–FY2004) and CBJ2015 (FY2005–FY2008); `budget_authority_reductions` from the same CBJ for each of those years whose footnotes give amounts, and for each other year `appendix_general_funds_enacted` and `appendix_trust_funds_enacted` from the bracketed language of the Appendix edition in the workbook's `src_enacted` (11 years in all, open item 3); `fte_direct_actual` and `fte_reimbursable_actual` FY1980–FY2016 (37 each), year `f` from the Appendix or Budget edition `f + 2`; `workyears_direct_total` (1,959) and `workyears_overtime_holiday` (31) for FY1979 from APP1981. A locator names the table, the column and the row label as its last field, for example `Personnel Summary, 1980 actual, Full-time equivalent employment` for a table row; where an edition prints a line code or `Direct` on the value's line, the label includes it, or `97 Stat. 877, Salaries and expenses` for an act. Notes carry each break of the spec's breaks table that touches a row, and FY1989's probable 556 overstatement and FY1994's unexplained 9,083.

- [x] **Step 1: Write the failing tests of the derivations** in `tests/test_funding_staffing_long.py`, on synthetic long and Stage 4 frames:
  - `test_budget_k_follows_its_four_constructions`: one year in each construction gives the spec's sum, and the construction label
  - `test_general_fund_switches_source_after_fy2015`
  - `test_raw_fte_derives_fy1979_from_workyears`: 1,959 less 31 gives 1,928 with source `derived`
  - `test_omb_stops_skip_the_explained_years`: a 3,200 difference in FY2010 and a 400 difference in FY2012 give no stop, and 600 in FY2013 gives one naming FY2013
  - `test_fte_stops_fire_above_fifty`: differences of 50 and −51 give one stop, naming the second year
- [x] **Step 2: Run them to verify they fail,** then **implement** the Interfaces, then **run them to verify they pass.** Run: `uv run pytest tests/test_funding_staffing_long.py -q`. Commit: `git add src/ces_revisions/funding_staffing_long.py tests/test_funding_staffing_long.py && git commit -m "Derive budget_k, the general fund and raw FTE for O12, with the stop checks"`. Run the mutant gate on that diff.
- [x] **Step 3: Write the tests on the keyed table** in `tests/test_funding_tables_long.py`. They fail until Step 4 keys the table:
  - `test_one_row_per_year_and_series`: the counts and spans above, and each year FY1998–FY2008 has either a reductions row or both Appendix enacted rows, never both
  - `test_every_value_ties_to_its_text`: for each row, by its source's role: `budget_database` rows equal `omb_value` of the committed row; `budget_appendix` and `budget_justification_history` rows tie on the line of their row label; `statute` and `bureau_history` rows and the two `appendix_*_enacted` series tie anywhere, in prose forms; `budget_authority_reductions` equals `footnote_reductions(<its CBJ text>, [its year])`. A row that fails passes only when `accepts(owner_ruling, "image_keyed")`. The failure message lists every failing row with its file and locator.
  - `test_every_value_agrees_with_the_workbook`: against `specs/o12-bls-budget-fy1979/bls-budget-fy1979-2027.csv`: OMB rows with `gf_actual_ba_omb_k`; trust-fund rows with `utf_enacted_k`, except FY1987 with `budget_k − gf_actual_ba_omb_k`; `budget_authority_total_final` with `total_final_k`; `budget_authority_reductions` with `total_enacted_k − total_final_k`; `appendix_general_funds_enacted` and `appendix_trust_funds_enacted` with `gf_enacted_k` and `utf_enacted_k`, and their sum with `total_enacted_k`; FTE rows FY1980–FY1998 with `fte_direct_actual` and `fte_reimb_actual`
  - `test_derived_values_agree_with_the_workbook`: `budget_k` equals the workbook's in all 48 years FY1979–FY2026, and FY1979's derived FTE equals 1,928
  - `test_direct_exceeds_reimbursable_in_every_year`: for FY1980–FY2016, `fte_direct_actual` is greater than `fte_reimbursable_actual` (Review Focus 1)
  - `test_the_fy1979_reimbursable_fte_is_blank`: no `fte_reimbursable_actual` row for FY1979 (D9)
  - `test_every_ruling_is_of_a_known_kind`: every non-empty `owner_ruling` `accepts` as one of `LONG_RULING_KINDS`
  - `test_no_stop_rule_fires`: `omb_stops` and `fte_stops` on the committed tables are empty
- [x] **Step 4: Key the table.** Read each value from its extract's text, and its page image where the text is unclear, and type it. Record the keying time in the ledger.
> Deviation: an FTE or workyears value ties as the first number after its row label, with a one-line row window for HTML-derived text (controller rulings). Two values are image-keyed on the owner's ruling: FY1984 trust fund 20,400 and FY1979 overtime workyears 31.
- [x] **Step 5: Run the tests.** Run: `uv run pytest tests/test_funding_tables_long.py -q`. List every failure as a stop. Fix only typing errors that the source text shows.
- [x] **Step 6: Ask the batched questions.** For the stops left, ask the owner once, one question per kind: values read from a page image (each row, its locator and what the text layer shows), an OMB difference, an FTE overlap above 50, and any workbook disagreement. Each gives a recommended default. Record each ruling in `owner_ruling`. Task 6 may run while the answer is pending. Task 7 may not start before every stop is ruled.
- [x] **Step 7: Rehash and check.** Run `uv run python scripts/annual_sources.py manifest`, then repeat Task 3 Step 5. Expected: the manifest adds the table's row only, and the same result.
- [x] **Step 8: Verify and commit.** Run: `uv run pytest -m "not slow and not network" -q`. Expected: all pass. `git add data/annual/raw src/ces_revisions/annual/funding_tables_long.py tests/test_funding_tables_long.py`, then `git commit -m "Key BLS funding and staffing for FY1979-2016 and check it against the sources (O12)"`.

### Task 6: The covariates, the revision unit and the samples

**Files:**
- Modify: `src/ces_revisions/funding_staffing_long.py`
- Test: `tests/test_funding_staffing_long.py`

**Interfaces:**
- Consumes: Task 5's derivations. `fiscal_year` and `fiscal_year_deflator` from `ces_revisions.funding_staffing`. `read_gdpdef`, `read_ophnfb`.
- Produces:
  - `LATEST_VINTAGE = "cesvinall:2026-01"`, `COVARIATES = ("budget", "general_fund", "fte", "fte_adjusted")`.
  - `fiscal_year_mean(quarterly: pl.DataFrame, column: str) -> pl.DataFrame`: `fiscal_year, quarters, mean`, with `mean` null unless four quarters.
  - `covariates(long, stage4, gdpdef, ophnfb) -> pl.DataFrame`: one row per FY1979–FY2026 with `budget_k`, `construction`, `one_time` (Stage 4's `budget_authority_one_time`, else 0), `real_budget`, `general_fund`, `real_general_fund`, `fte`, `fte_source`, `fte_reimbursable`, `productivity`, `fte_adjusted`, `deflator_quarters`, and `log_budget`, `log_general_fund`, `log_fte`, `log_fte_adjusted`, as the spec's § Covariates states.
  - `latest_levels(panel: pl.DataFrame) -> pl.DataFrame`: `reference_month, seasonal_status, level` from `LATEST_VINTAGE`, sector `00`, `measure == "level"`. `ValueError` on two rows for one month and status.
  - `revision_sample(revisions, days, levels) -> pl.DataFrame`: Stage 1's `absolute_revisions` rows for FY1979–FY2026 joined to `level` and `release_date`, with `fiscal_year`, `revision_percent`, and `sample`: `lapse` for a lapse-delayed month, `pandemic` for period `pandemic`, `fy2026` for FY2026, else `main`. Rows without a level leave, and `dropped_without_level(revisions, levels) -> int` counts them.
  - `fiscal_year_table(sample, covs) -> pl.DataFrame`: FY1979–FY2026, `n_f_s`, `n_f_t`, the four mean revisions in percent, and every covariate column.

- [x] **Step 1: Write the failing tests** on synthetic frames:
  - `test_fiscal_year_mean_needs_four_quarters`: Q4 1978 to Q3 1979 give FY1979's mean, and FY1980 with three quarters gives null
  - `test_real_budget_subtracts_one_time_and_rebases`: FY2022 with 28,470 one-time and deflators 0.5 and 1.0 gives `(budget_k − 28,470) × 2`, and the general fund subtracts the same amount
  - `test_fte_adjusted_scales_by_productivity`: FTE 2,000 with productivity 50 against 100 in FY2025 gives 1,000
  - `test_latest_levels_pick_the_vintage_by_id`: rows of two vintages, the latest with mixed `release_stage` values including null, give the latest's levels only, and a duplicated month raises `ValueError`
  - `test_revision_percent_divides_by_the_level`: 150 thousand over a level of 150,000 thousand gives 0.1
  - `test_samples_follow_the_spec`: 1995-12 is `lapse`, 2020-04 `pandemic`, 2025-12 `fy2026`, 1979-01 `main`, and a 2026-03 month with no level leaves and is counted
  - `test_a_fiscal_year_without_months_has_zero_counts`: FY2021 has `n_f_s == 0` (Review Focus 3)
- [x] **Step 2: Run them to verify they fail.** Run: `uv run pytest tests/test_funding_staffing_long.py -q`. Expected: `ImportError`.
- [x] **Step 3: Implement** as the Interfaces state.
- [x] **Step 4: Run them to verify they pass,** then `uv run pytest -m "not slow and not network" -q`.
- [x] **Step 5: Commit.** `git add src/ces_revisions/funding_staffing_long.py tests/test_funding_staffing_long.py`, then `git commit -m "Add the O12 covariates, revision unit and samples"`. Run the mutant gate on that diff.

### Task 7: The fits, the bridge fits, the refits and the breaks table

**Files:**
- Modify: `src/ces_revisions/funding_staffing_long.py`
- Test: `tests/test_funding_staffing_long.py`

**Interfaces:**
- Consumes: Task 6's sample and covariates. `ols_clustered` and `CONFIDENCE` from `ces_revisions.collection_window`. Stage 4's `REVISION_COLUMNS`, `FORMS` and `funding_fits` (bridge comparison only).
- Produces:
  - `FIT_KEYS = ["seasonal_status", "transition", "covariate", "form"]`. `CONTRAST_FACTOR = math.log(0.9)`.
  - `fits(sample, covs, first_year: int = FIRST_YEAR, covariates: tuple[str, ...] = COVARIATES) -> pl.DataFrame`: one row per status, transition, covariate and form over the main sample from `first_year` to FY2025, columns as Stage 4's `funding_fits`, with `y = revision_percent`, `x = log_<covariate>`, the 5-week dummy, calendar-month dummies from the months present, and the fiscal year in the trend form. `ValueError` naming the year when a main month's covariate is null (Review Focus 3).
  - `with_thousands(fits, levels) -> pl.DataFrame`: adds `contrast_thousands = contrast × mean FY2025 level / 100` for the fit's status.
  - `bridge(sample, covs, o11_fits) -> pl.DataFrame`: `fits(sample, covs, 2009, ("budget", "fte"))` beside Stage 4's contrast, interval and contrast label for the same status, transition, covariate and form.
  - `leave_one_year_out(sample, covs) -> pl.DataFrame`: as Stage 4's, over the 32 fits.
  - `ruled_out(fits) -> pl.DataFrame`: as Stage 4's.
  - `DEFINITION_BREAKS`: the 12 rows of the spec's breaks table, each `(fiscal_years: str, series: str, change: str, treatment: str)`, the treatment `kept, no break term`, or for FY1984 on the general fund `absent from the general-fund series`. `breaks_table(long) -> pl.DataFrame` adds, on the FY1993 row, the direct and reimbursable actual FTE of FY1992 and FY1993.

- [x] **Step 1: Write the failing tests** on a synthetic sample of six fiscal years and two statuses:
  - `test_fits_match_statsmodels`: each contrast, its CR1 standard error and its interval equal the values of a `/tmp` statsmodels cross-check (`uv run --with statsmodels`), pinned as literals to six decimals
  - `test_there_are_32_fits`: the full keys give 4 × 4 × 2 rows with one `n` and `G` per series
  - `test_a_null_covariate_in_the_main_sample_is_refused`
  - `test_contrast_in_thousands_uses_the_fy2025_mean_level`
  - `test_bridge_pairs_each_fit_with_o11`: 16 rows, each with Stage 4's contrast for its keys
  - `test_leave_one_year_out_names_the_most_influential_year`
  - `test_breaks_table_has_twelve_rows_and_the_fy1993_values`
- [x] **Step 2: Run them to verify they fail.** Run: `uv run pytest tests/test_funding_staffing_long.py -q`. Expected: `ImportError`.
- [x] **Step 3: Implement** as the Interfaces state.
> Deviation: the FY1984 breaks row's treatment is `kept, no break term`, as spec line 177 says (controller ruling). The plan wording gave it a general-fund treatment.
- [x] **Step 4: Run them to verify they pass,** then the gate.
- [x] **Step 5: Commit.** `git add src/ces_revisions/funding_staffing_long.py tests/test_funding_staffing_long.py`, then `git commit -m "Add the O12 fits, bridge fits, refits and breaks table"`. Run the mutant gate on that diff.

### Task 8: The report command, the findings skeleton and the project guide

**Files:**
- Create: `scripts/funding_staffing_long.py`
- Create: `specs/ces-revision-drivers-stage-11-findings.md` (skeleton)
- Modify: `CLAUDE.md` (by `specs/plans/20-copy.patch` only)
- Test: `tests/test_funding_staffing_long_report.py`

**Interfaces:**
- Consumes: Tasks 5–7. Stage 4's `absolute_revisions` path as in `scripts/funding_staffing.py`, its `revision_sample`, `covariates`, `fiscal_year_deflator` and `funding_fits` for the bridge, `pandemic_table` and `lapse_table` on a frame whose `absolute_revision` holds `revision_percent`. `replace_generated` from `archive_inventory`.
- Produces: `report() -> int` and `main`. Blocks `o12-by-year`, `o12-sources`, `o12-fte-overlap`, `o12-breaks`, `o12-fits`, `o12-bridge`, `o12-leave-one-out`, `o12-pandemic`, `o12-lapse`, in the spec's table order. It exits 1 naming the build command when `panel.parquet` or `collection_days.parquet` is missing, and exits 1 listing each message when `omb_stops` or `fte_stops` is not empty, in both cases writing nothing. The by-year table marks FY1999–FY2008 FTE as `Appendix`, FTE source changes, and each missing value with `–`. It prints the revision count, the months dropped without a level, and the wall time.

- [x] **Step 1: Apply the copy patch.** Run: `git apply --check specs/plans/20-copy.patch`, then `git apply specs/plans/20-copy.patch`. If the check fails, stop: re-cut the patch against the current tree and get the owner's approval first.
- [x] **Step 2: Write the skeleton** with Stage 4's sections (Question, Answer, Data and sources, Results, Limits, Measured cost), each block's empty `<!-- BEGIN GENERATED o12-… -->` and `<!-- END GENERATED o12-… -->` markers in the order above, and `TODO` in each prose section.
- [x] **Step 3: Write the failing tests** in `tests/test_funding_staffing_long_report.py`, on the real builds cached once per session as Stage 4's report test does:
  - `test_report_fills_every_block`: after `report()` on a copy of the skeleton, each of the nine blocks holds a table
  - `test_main_fits_have_46_years`: every fit has `G == 46`, `n == 534` for F→S and `533` for F→T
  - `test_report_refuses_without_the_builds`: with `PANEL_DIR` patched to an empty folder, exit 1, and the findings copy byte for byte unchanged (Review Focus 5)
  - `test_report_refuses_on_a_stop`: with `fte_stops` patched to return one message, exit 1 and the copy unchanged
- [x] **Step 4: Run them to verify they fail.** Run: `uv run pytest tests/test_funding_staffing_long_report.py -q`. Expected: `ModuleNotFoundError`.
- [x] **Step 5: Implement** the script.
> Deviation: the `o12-fits` table also carries each interval in thousands of jobs (final review), and the contrast headers name the 10% shift. The report tests build their skeleton from the live file with prose reset to TODO.
- [x] **Step 6: Run the report.** Run: `uv run python scripts/vintage_sources.py build` if `data/panel/` is missing, then `/usr/bin/time -p uv run python scripts/funding_staffing_long.py report`. Expected: exit 0, and the wall time recorded in the ledger.
- [x] **Step 7: Check Stage 4.** Run: `uv run python scripts/funding_staffing.py report && git diff --exit-code specs/ces-revision-drivers-stage-4-findings.md`. Expected: exit 0, no diff.
- [x] **Step 8: Verify.** Run the Step 4 command and the gate. Expected: all pass.
- [x] **Step 9: Commit.** `git add scripts/funding_staffing_long.py tests/test_funding_staffing_long_report.py specs/ces-revision-drivers-stage-11-findings.md CLAUDE.md`, then `git commit -m "Add the O12 report command and the findings tables"`. Run the mutant gate on the script's diff.

### Task 9: The findings prose and the measured cost

**Files:**
- Modify: `specs/ces-revision-drivers-stage-11-findings.md` (prose only)

- [x] **Step 1: Write the prose** from the generated tables. The Answer gives, for each covariate and series, the ruled-out span of the two forms' intervals in percentage points and in thousands at the FY2025 level, beside Stage 4's, and says what the bridge fits show about span against unit and form. Data and sources names each source group, the extracts register, the `OPHNFB` and `GDPDEF` vintages, and every owner ruling. Limits states the nine points of the spec's § Findings file and report command. Measured cost gives the report's wall time, each network run's time, the keying time and the sessions used, from the ledger.
> Deviation: Sessions are recorded as one session with at least one context compaction. The recon and the CBJ read were not timed.
- [x] **Step 2: Check the figures by hand.** Every figure in the prose appears in a generated table or the ledger. Then `uv run ruff format --check` and the gate.
- [x] **Step 3: Commit.** `git add specs/ces-revision-drivers-stage-11-findings.md`, then `git commit -m "docs(specs): write the O12 findings"`.
- [x] **Step 4: Final review.** Dispatch the code-reviewer (Opus) over the whole branch against the spec and this plan. Resolve each finding test first, or rule it in the ledger.

## Handoff to later stages

- **Stage 8 (report, O16).**
  - **What it consumes.** `specs/ces-revision-drivers-stage-11-findings.md` and the command that regenerates its nine tables: `uv run python scripts/funding_staffing_long.py report`. Run `uv run python scripts/vintage_sources.py build` and `uv run python scripts/annual_sources.py build` first. The tables rebuild from the committed `data/raw/` and `data/annual/raw/`, so they meet Stage 8's rule for generated numbers. The report refuses with exit 1 when a build is missing or a stop check fails.
  - **Hand-written figures.** The Answer, Data and sources, Limits and Measured cost prose are hand-written. No test guards them, as with Stages 1, 4, 5, 6 and 9. The report test builds its skeleton from the live file and checks that the report leaves the prose byte for byte.
  - **The result.** Over FY1979–FY2025 all 32 contrasts are positive and 31 of the 32 intervals exclude zero: leaner years went with larger revisions. Within FY2009–FY2025 alone, all 16 bridge intervals include zero, as in Stage 4. So the longer span, not the unit or the log form, changes the answer. The findings call no association causal.
  - **What this changes from the roadmap's Produces.** The long history is a separate keyed table, `data/annual/raw/manual/bls-funding-staffing-1979.csv` with `read_long_table`, not Stage 4's table extended. Stage 4's table, code, tests and findings are unchanged (spec approach 3). The 56 new source documents carry the new roles `budget_database`, `statute`, `budget_appendix`, `bureau_history`, `budget_justification_history` and `productivity_index`, and `annual_sources.py fetch` skips them. Page extracts of documents over 5 MB are registered in `data/annual/raw/extracts.csv`.
  - **Traps.** `funding_sources.py promote alfred` refuses while the O11 cache holds an already promoted ALFRED row, so a new ALFRED series needs that cache moved aside (the O12 `OPHNFB` fetch did this with the owner's yes). Adjusted FTE needs four `OPHNFB` quarters for each fiscal year, and the fetch refuses a vintage that ends before 2025 Q3. Two keyed values come from page images on the owner's ruling. Items deferred into Stage 8: none.
- **Stage 7 (review).** None: shipped as the roadmap's Produces states, with no review row changed.
