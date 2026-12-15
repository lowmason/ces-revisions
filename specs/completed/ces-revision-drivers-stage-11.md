# Stage 11: revision size and BLS funding and staffing, FY1979–2025 — Design Spec

> For agentic workers: REQUIRED NEXT SKILL: writing-plans. This spec is one plan.

Status: COMPLETE (2026-12-14), implemented by plan 20 (`specs/plans/completed/20-ces-revision-drivers-stage-11.md`). Approved design, 2026-12-14.\
Source: Stage 11 of `specs/ces-revision-drivers-roadmap.md` (outcome O12), brainstormed on 2026-12-14.\
Owner decisions: the ones in [Decisions](#decisions), all of 2026-12-14. Every other choice is marked "my call".

## Intent

O12 extends O11 back to FY1979. Stage 4 found no association over FY2009–FY2025 between revision size and either real budget authority or actual FTE. Its staffing intervals were narrow. Its budget intervals were wide once a trend was added, because real budget authority fell in 11 of 16 years and the trend took most of its variation. About 46 fiscal years give the budget slope variation that is not a straight line. The owner unparked O12 because a sourced funding series for FY1979–FY2026, compiled outside this repository, removed most of the keying cost.

So Stage 11 answers one question. Over FY1979–FY2025, were BLS's leaner fiscal years also its years of larger revisions? Leaner means less real budget authority, less real general-fund budget authority, fewer actual FTE, or fewer productivity-adjusted FTE. The answer is an interval for each, with each definition break marked, beside the Stage 4 answer.

## Background

### The compiled series

`specs/o12-bls-budget-fy1979/` holds the compiled series, its 63 sources, its notes and its checks. The owner's workbook "BLS budget FY1979 to present" was updated on 2026-12-14 with three FTE columns. This spec's commit refreshes the folder's three CSVs from that workbook. The handoff in the folder describes the earlier version and is not changed.

- **`budget_k`** is general fund plus the trust-fund amount, in nominal thousands. Its construction changes three times: FY1979–FY1983 general fund only (OMB actual), FY1984–FY1997 OMB actual general fund plus the trust-fund amount in the act (FY1987: actual trust-fund collections), and FY1998 on the final appropriation from the DOL justifications' Appropriation History tables. From FY2009 it equals Stage 4's keyed `budget_authority_total` in all 18 years.
- **`gf_actual_ba_omb_k`** is OMB's actual general-fund budget authority, FY1979–FY2015, from the FY2017 edition of OMB's Public Budget Database. It is net of offsetting collections, so it leaves out the trust fund.
- **`fte_direct_actual`** and **`fte_reimb_actual`** are actual direct and reimbursable FTE in BLS's Salaries and Expenses account, FY1979–FY1998, from the Personnel Summary on the BLS page of the Budget Appendix two budget years later. FY1979 is derived from total compensable workyears less overtime and holiday hours (APP1981).
- **`fte`** (FY1998–FY2027) is the FTE column of the Appropriation History tables. It is a budgeted figure, not actual FTE, and matches Stage 4's `fte_actual` in 1 of 17 years. Stage 11 does not use it.

### Staffing concept

Stage 4's `fte_actual` is the Total FTE of the CBJ summary table. The FY2011 CBJ's object-class table gives FY2009 FTE as 1,975 full-time permanent, 235 other and 14 reimbursable, total 2,224. The summary table's 2,210 is that total less the 14 reimbursable. So Stage 4's series counts direct FTE, the same concept as `fte_direct_actual`. Actual FTE is missing for FY1999–FY2008.

### Revisions and their unit

`cesnaicsrev` gives total nonfarm changes for reference months from 1979-01. First-print employment levels exist in `cesvinall` only from 2003-05. ALFRED holds first prints of `PAYEMS` (SA) back to 1955, but its `PAYNSA` (NSA) vintages start in 2008-09. Checked on 2026-12-14. The latest `cesvinall` vintage has levels back to 1939 for both statuses.

### Lapse-delayed months

`data/panel/collection_days.parquet` flags six lapse-delayed reference months: 1995-12, 2013-09, 2013-10, 2025-09, 2025-11 and 2026-01. 1995-12 falls inside the new span.

## Goals

1. Fetch and commit page extracts of the source documents that the fits and checks use, under the network gate (D4).
2. Key one long-format table of the FY1979–FY2016 values, with the source of each value. Check each value against the text of its extract before any fit.
3. Fetch one ALFRED vintage of `OPHNFB` and build a productivity-adjusted FTE series (D2).
4. Fit the association over FY1979–FY2025 for four covariates, with and without a trend, with leave-one-year-out refits.
5. Report it in `specs/ces-revision-drivers-stage-11-findings.md`, from generated tables, beside the Stage 4 answer, with each definition break marked and the years without a staffing value stated.
6. Record the sessions used, the documents keyed and the measured cost.

## Non-goals

- Any change to Stage 4's keyed table, its tests, `src/ces_revisions/funding_staffing.py`'s behavior, or the Stage 4 findings (D8). Stage 4's report must regenerate exactly as committed.
- Keying the workbook's other columns: requests, enacted amounts not used by `budget_k`, the Goldberg–Moye all-sources total, the `fte` column and the FTE estimates (my call). They stay in `specs/o12-bls-budget-fy1979/` as background.
- Page traceability beyond the extract's page numbers (O18, parked). `observable_at` for each value (O8).
- Whether the 2025 cuts made revisions larger. FY2026 is descriptive only, as in Stage 4.
- Break dummies, a fit with two covariates, a business-cycle control or a sample-redesign term (my call, following Stage 4). Each confounder goes in Limits.
- A Bayesian fit. O7's joint model covers it.
- Budget or FTE by activity.

## Anti-goals

- Reading the association as causal.
- A fit run before this spec's rules are fixed, or a rule changed after the data are seen.
- One FTE series that mixes concepts: budgeted FTE, reimbursable FTE or a headcount in the actual direct series.
- A value in the keyed table that no committed text supports without an owner ruling.
- A fetch that refreshes committed sources (`scripts/annual_sources.py fetch` downloads every `available` catalog row again).
- Committed text outside `specs/` that names this work "Stage 11" alone. Use O12 or the findings file, as plan 16's convention asks.

## Constraints

- **Network gate.** Every network run needs the owner's explicit yes, each time. The hosts are fraser.stlouisfed.org (Budget Appendix scans, Goldberg and Moye), www.govinfo.gov (statutes, later Appendix editions), www.dol.gov (CBJs not on disk), github.com (OMB's Public Budget Database, FY2017 edition), and api.stlouisfed.org (ALFRED).
- **Contact address.** Only bls.gov hosts and, by the owner's ruling of 2026-12-13, dol.gov hosts get `BLS_CONTACT_EMAIL`, through `archive_inventory.open_url` and `archive_inventory.is_dol_host`. Every other host gets the generic `User-Agent`. Never print or commit the address. `fetch-alfred` keeps `FRED_API_KEY` out of every output.
- **Rules for `data/annual/raw/` (CLAUDE.md).** Validate every payload. Stage in a gitignored cache and promote whole groups with an offline command. Give each new file a catalog row and a manifest row. `manifest` keeps the `fetched_at` of each file whose SHA-256 is unchanged. Every existing table in `data/annual/panel/` must rebuild unchanged.
- **Page extracts (D4).** For a large PDF, commit only the pages that hold the keyed values, as a PDF, with their `pdftotext -layout` text beside them. A row of the register `data/annual/raw/extracts.csv` records the full document's URL, its SHA-256, its size and the pages or rows taken, beside the extract's own manifest row (owner, plan 20, 2026-12-14). For an HTML chapter or a small PDF, commit the file whole. "Small" is the builder's threshold, stated in the plan.
- **Untrusted downloads.** Parse fetched files with plain parsing code. Run any one-off reading of a download with `python -I`.
- **No interpolation.** Each month takes its fiscal year's value as a step.
- **No model run.** OLS only, so nothing goes to Lambda.
- **Tests and style.** New tests are hermetic and unmarked. The gate is `uv run pytest -m "not slow and not network"`, `uv run ruff check` and `uv run ruff format --check`. Markdown in `specs/` follows CLAUDE.md's GitHub-renderable rules.

## Approaches

- **1. A separate long-span table and module, Stage 4 untouched (chosen, D8).** A new keyed table beside Stage 4's, in the same long format, and a new module that imports Stage 4's fiscal-year mapping, deflator and clustered OLS. Stage 4's findings stay a fixed point that Stage 11 reports beside.
- **2. Extend Stage 4 in place.** Append rows to Stage 4's table and give `funding_staffing.py` a span parameter. Least new code, but Stage 4's constants (`FIRST_YEAR = 2009`, the FTE/100 contrast, the thousands unit), tests and report all change, which puts a ticked finding at risk. Rejected.
- **3. Import the workbook wide, then derive.** Commit the workbook's columns as one CSV and derive each series in code. Tests would check columns, not values against their source, which falls short of the `data/annual/raw/` rule. Rejected.

## Decisions

By the owner on 2026-12-14, except D1, which I proposed and the owner did not change. D9 settles a question from the builder check.

- **D1 — Staffing gap.** Fill FY1999–FY2008 with actual direct FTE from the Budget Appendix Personnel Summaries, FY2001–FY2010 editions. Also key FY2009–FY2016 from the FY2011–FY2018 editions as a cross-check against the CBJ values. The fits use the CBJ values from FY2009 on.
- **D2 — Productivity-adjusted FTE.** FTE in FY2025-equivalent terms, using a BLS productivity series. The series is nonfarm business labor productivity, output per hour (my call): it is the only BLS productivity series that covers every quarter of FY1979–FY2025. It comes from one ALFRED vintage of `OPHNFB`.
- **D3 — Raw and adjusted FTE side by side.** Both are fitted. Raw FTE stays comparable with Stage 4, and the adjusted fit shows how much the proxy changes the answer.
- **D4 — Page extracts.** As in Constraints.
- **D5 — General-fund series side by side with `budget_k`.** `budget_k` is the headline budget covariate. A general-fund-only series is fitted beside it, because the FY1984 entry of the trust fund into `budget_k` is a change in accounting, not new money.
- **D6 — One-time money.** Subtract only lines that the source labels one-time, as Stage 4 does. Pre-FY2009 CPI-revision and SIC-revision amounts stay in.
- **D7 — Revision unit.** The absolute revision in percent of the same month's employment level in the latest `cesvinall` vintage, NSA for NSA and SA for SA. The owner chose the latest vintage after the ALFRED check showed no NSA first prints before 2008.
- **D8 — Approach 1.**
- **D9 — FY1979 staffing.** FY1979 stays in the staffing fits, so every covariate covers the same 46 fiscal years. The FY1981 Appendix prints 1,959 direct total compensable workyears, of which 31 are overtime and holiday hours. Both printed numbers are keyed, and 1,928 is derived in code. FY1979 reimbursable FTE is left blank, because the workbook's 352 adds the separate Consolidated Working Fund account (my call).

## Design

### Sources

Each group is one fetch run, one staging folder under the gitignored `data/annual/cache/` and one offline promote. Only the documents behind a fitted value or a check are fetched (my call). The source ids are those of `specs/o12-bls-budget-fy1979/sources.csv`.

| Group | Documents | Used for |
|---|---|---|
| OMB | The FY2017 Public Budget Database `budauth` file: one row, account 016-0200 | general fund, FY1979–FY2015 |
| Statutes | PL98-139, PL98-396, PL98-619, PL99-178, PL100-202, PL100-436, PL101-166, PL101-517, PL102-170, PL102-394, PL103-112, PL103-333, PL104-134 | trust-fund amount as enacted, FY1984–FY1996 |
| Early Appendix | APP1981–APP1988, APP1989, APP1990, BUD1990–BUD1994, APP1995–APP2000, and GM85 | actual direct FTE FY1979–FY1998; FY1987 actuals; FY1997 trust fund (APP1998); FY1984 trust-fund supplement (GM85) |
| Later Appendix | the FY2001–FY2018 Budget Appendix editions, Department of Labor chapter | actual direct FTE FY1999–FY2016 (D1) |
| CBJ | CBJ2008, CBJ2009, CBJ2010, through `fetch-dol` | `budget_k` FY1998–FY2008 (Appropriation History) |
| ALFRED | one vintage of `OPHNFB` | productivity |

- **OMB edition (my call).** The FY2017 edition (OMB17), the one the workbook used, through FY2015, from the White House `budgetdata` repository at commit b97742c. Stage 4's keyed `budget_authority_general_funds` follows from FY2016, and FY2016 is marked as a source break. A later edition could restate history and would then fail the workbook-agreement check, so none is fetched. The OMB values are checked against Stage 4's keyed general funds over FY2009–FY2015. A difference above 500 thousand dollars in any year other than FY2010 and FY2011, whose causes the workbook names, stops the work for an owner ruling.
- **CBJs on disk.** CBJ2011–CBJ2027 are already committed. The Appropriation History tables in CBJ2012 and CBJ2015 are read from those files.
- **ALFRED.** `scripts/funding_sources.py fetch-alfred` is extended to take a series id. `OPHNFB` uses the latest vintage at fetch time, which must hold every quarter from 1978 Q4 to 2025 Q3.

### Keyed table

`data/annual/raw/manual/bls-funding-staffing-1979.csv`, in Stage 4's columns: `fiscal_year, series, value, unit, concept, reference_date, source_file, source_locator, note, owner_ruling`. The locator names the table, column and row, as Stage 4's does, and the extracts register holds the page numbers (owner, plan 20, 2026-12-14).

| Series | Fiscal years | Source | Concept |
|---|---|---|---|
| `budget_authority_general_funds_omb` | FY1979–FY2015 | OMB extract | actual general-fund budget authority, nominal \$ thousands |
| `budget_authority_trust_funds_enacted` | FY1984–FY1997 | the act; GM85 for FY1984; APP1989 for FY1987 (actual collections); APP1998 for FY1997 | nominal \$ thousands |
| `budget_authority_total_final` | FY1998–FY2008 | Appropriation History of the CBJ named in `src_budget` | final appropriation, nominal \$ thousands |
| `fte_direct_actual` | FY1980–FY2016 | Personnel Summary of the Appendix two editions later | actual direct FTE |
| `fte_reimbursable_actual` | FY1980–FY2016 | the same table | actual reimbursable FTE |
| `workyears_direct_total`, `workyears_overtime_holiday` | FY1979 | Personnel Summary of APP1981 | direct total compensable workyears, and the overtime and holiday hours within them (D9) |
| `budget_authority_reductions` | FY1998–FY2008 | footnotes of the Appropriation History of the same CBJs | check-only, the sum of the footnoted reductions and rescissions, nominal \$ thousands (owner, plan 20, 2026-12-14) |

- **`budget_k` (derived, not keyed).** FY1979–FY1983: the OMB general fund. FY1984–FY1997: the OMB general fund plus `budget_authority_trust_funds_enacted`. FY1998–FY2008: `budget_authority_total_final`. FY2009 on: Stage 4's `budget_authority_total`. A test checks the derived series against the workbook's `budget_k` in every year.
- **Notes and rulings.** Each break of [Definition breaks](#definition-breaks) that touches a value is keyed as a note. FY1989's probable 556 overstatement and FY1994's unexplained 9,083 are notes. FY1979's direct FTE is derived as `workyears_direct_total` − `workyears_overtime_holiday` (D9), and a test checks the result against the workbook's 1,928.

### Checks before any fit

Each check is a test on the committed files. A failure stops the work, and the stop rules go to the owner.

- **Ties to the source text.** Each keyed value appears in the text of its extract, in its locator's row. Scanned pages before about 1995 have OCR text. Where the OCR text lacks the value, the row is keyed from the page image with `owner_ruling` set, and the test accepts it only then. The plan lists every such row for one owner ruling.
- **Workbook agreement.** Every keyed value equals the workbook's value in the same year. A difference stops the work.
- **Identities (my call).** FY1998–FY2008: the final total plus its footnoted reductions and rescissions equals the workbook's `total_enacted_k`. The Appropriation History prints no enacted total, so only the reductions are keyed, as a check-only series (`budget_authority_reductions`) from the footnotes of the same tables. For a year whose footnote states a cut with no dollar amount, the general-fund and trust-fund amounts in brackets in the Appendix edition that the workbook's `src_enacted` names are keyed instead, as check-only series (`appendix_general_funds_enacted`, `appendix_trust_funds_enacted`), and their sum equals the workbook's `total_enacted_k` (owner, plan 20, 2026-12-14). No FY1987 financing identity is tested: the FY1987 values are tied to their text like every other value, and the workbook's check stays as background.
- **Overlap of the FTE sources (D1).** For FY2009–FY2016, `fte_direct_actual` from the Appendix is compared with Stage 4's `fte_actual`. A difference above 50 FTE in any year stops the work (my call: about 2% of the level, and eight times the 6-FTE gap between the FY2016 CBJ and the transition brief). The table of differences goes in the findings either way.
- **Reimbursable shift (my call).** No stop rule. The identity that the workbook's note gives (a sum of 2,642 and 2,643) holds for the FY1993 Budget's estimates, not for the actuals: direct plus reimbursable actual FTE goes from 2,552 in FY1992 to 2,639 in FY1993. The breaks table gives the four actual values.
- **Productivity span.** The `OPHNFB` vintage has every quarter from 1978 Q4 to 2025 Q3.

### Covariates

All are fiscal-year values, deflated or scaled to FY2025.

- **Real `budget_k`.** (`budget_k` − labeled one-time lines) × `d_2025` / `d_f`, with Stage 4's `GDPDEF` deflator from its committed vintage, which runs from 1947. Labeled one-time lines exist only in FY2020–FY2022 (D6).
- **Real general fund.** The OMB general fund through FY2015, then Stage 4's keyed general funds, × `d_2025` / `d_f`. Stage 4's one-time lines come from both funds' totals, so the general-fund series subtracts the same labeled amounts in FY2020–FY2022 (my call: relocation was general-fund money).
- **Raw FTE.** FY1979's derived value (D9), `fte_direct_actual` for FY1980–FY2008, Stage 4's `fte_actual` for FY2009–FY2025.
- **Adjusted FTE (D2).** Raw FTE × `p_f` / `p_2025`, where `p_f` is the mean of `OPHNFB` over Q4 of `f − 1` and Q1–Q3 of `f`.
- **Form (my call).** Each covariate enters as its natural log. Over 46 years a fixed 100 FTE means less as the level changes, so the FTE contrast becomes "10% fewer FTE", like the budget contrast.

### Samples

- **Revisions.** Stage 1's `absolute_revisions` (total nonfarm, NSA and SA, F→S and F→T), divided by the month's level in the latest `cesvinall` vintage and multiplied by 100 (D7).
- **Main sample.** Reference months 1979-01 to 2025-09 in Stage 1's period `main`, less every lapse-delayed month (1995-12, 2013-09, 2013-10). FY1979 has 9 months, from 1979-01. FY2021 has none.
- **FY2026, March 2020 to December 2021, and the lapse-delayed months.** Tables only, as in Stage 4. The latest committed `cesvinall` vintage ends at reference month 2026-01, so the FY2026 table shows only the months that have a level, and says so (my call).

### Fit

```math
100\,|r_t| / L_t = \alpha + \theta\, \ln x_{f(t)} + \delta F_t + \nu_{m(t)} + \varepsilon_t
```

- `L_t` is the month's level in the latest `cesvinall` vintage. `x` is one of the four covariates, in separate fits. `F_t` is the 5-week dummy and `ν` a calendar-month effect, as in Stage 4.
- Standard errors cluster by fiscal year (CR1, `ols_clustered`). 95% intervals use a t quantile on G − 1 degrees of freedom, with G the number of fiscal years in the fit.
- **Contrast.** 10% less of the covariate, $`\theta \ln 0.9`$, in percentage points of the level. A positive value means leaner years had larger revisions. The findings translate each contrast into thousands of jobs at the FY2025 mean level, for reading beside Stage 4.
- **Forms.** Without and with a linear trend in the fiscal year.
- **Count.** Four series × four covariates × two forms gives 32 fits.
- **Leave one year out.** Each fit is refit once without each fiscal year. The table gives the smallest and largest contrast and the year whose removal moves the contrast most.
- **Bridge fits (my call).** Real `budget_k` and raw FTE, both forms, over FY2009–FY2025 only, in the new unit and log form: 16 fits. They separate a change from the longer span from a change from the new unit and form.
- **What the Answer says is ruled out.** As in Stage 4: the span of the no-trend and trend 95% intervals together.

### Definition breaks

One generated table lists each break, the series it touches and how the fits treat it. No fit gains a break term.

| Fiscal year | Series | Break |
|---|---|---|
| FY1984 | `budget_k` | trust-fund amount enters; absent from the general-fund series |
| FY1987 | `budget_k` | actual collections, not the enacted amount |
| FY1989 | `budget_k` | probably 556 high |
| FY1993 | general fund, FTE | OSHA activities and about 150 FTE move from reimbursable to direct |
| FY1994 | general fund | OMB actual 9,083 above the act, cause unknown |
| FY1998 | `budget_k` | construction changes to the final appropriation |
| FY2001 | `budget_k` | trust-fund amount rises 11.6 million (ETA transfer) |
| FY2003–FY2004 | `budget_k` | OES financing moves to a fiscal-year basis |
| FY2009 | `budget_k`, FTE | source changes to Stage 4's CBJ summary table |
| FY2011 | general fund | 10.8 million moves from trust funds to the general fund |
| FY2016 | general fund | source changes from OMB to Stage 4's CBJ summary table |
| FY2019 | FTE | Shared Services Realignment (Stage 4 Limits) |

### Tables

All generated.

1. **By fiscal year, FY1979–FY2026.** Months in the sample and the mean revision in percent for the four series, beside nominal and real `budget_k`, the general fund, raw and adjusted FTE, the productivity index and the reimbursable FTE. FY1999–FY2008 FTE and any year without a value are marked.
2. **Sources.** Each keyed value with its source file and locator.
3. **FTE overlap, FY2009–FY2016.**
4. **Definition breaks.**
5. **Fits.** The 32 fits: n, G, contrast, standard error, 95% interval, and the contrast in thousands at the FY2025 level.
6. **Bridge fits.** The 16 fits, beside Stage 4's contrasts as its findings report them.
7. **Leave one year out.**
8. **March 2020 to December 2021, by fiscal year.**
9. **Lapse-delayed months.**

### Findings file and report command

`specs/ces-revision-drivers-stage-11-findings.md` follows Stage 4's layout: Question, Answer, Data and sources, Results, Limits, Measured cost. A new offline command writes every table into `<!-- BEGIN GENERATED … -->` blocks with `archive_inventory.replace_generated`. The prose is written by hand from the tables.

The Limits section states at least these:

- The association is not causal. Over 46 years, funding and staffing moved with the 2003 sample redesign, the NAICS conversion, the birth–death model, falling collection rates and four recessions.
- Each covariate is constant within a fiscal year, so the fit has about 46 clusters, not 500 months.
- Each break of the breaks table, with no break term in any fit.
- Nonfarm business output per hour stands in for BLS's own productivity, which nobody measures.
- Actual FTE counts all of BLS, of which CES is a small part.
- FY1979 FTE is derived from workyears.
- The revision's denominator is today's level, not the level known at the time.
- `GDPDEF` measures general prices, not BLS's costs.
- Stage 4's limits that carry over.

Measured cost: the wall time of the report run, each network run timed apart, the keying time, and the sessions used.

## Sequence

1. Fetch commands for the new groups, then each network run on the owner's yes, then promote with catalog and manifest rows.
2. The keyed table and the checks of [Checks before any fit](#checks-before-any-fit). Every stop rule is settled before step 4.
3. The covariates, the revision unit and the samples, test first.
4. The fit and table functions, with tests on small synthetic frames.
5. The report command and the findings file.
6. The measured cost and the whole-branch review.

## Left to the builder

- Module, script and command names, within Approach 1, for example `src/ces_revisions/funding_staffing_long.py` and `scripts/funding_staffing_long.py report`.
- Whether the new fetches extend `scripts/funding_sources.py` or go in their own script, within Constraints.
- The size threshold for committing a whole document, and the extract tool.
- The catalog role names.
- The plan's process: how many reviewers, and whether to dispatch subagents.

## Rollout

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 11 — on plan completion, tick the stage and
> re-validate later stages against what shipped.
