# Development history

## /deferred — 2026-11-15

Closed deferred items:
- "Review Minor: gradient checks along `A_t` and `Z_t` (whole-branch" (deferred by 1-ces-revisions): dense-oracle finite-difference checks of the gradient along `transition_matrix` and `observation_matrix` in `tests/test_kalman.py`.
- "Review Important: test the monthly live window against member dates" (deferred by 2-ces-revisions): `captures` records each copy's newest ZIP member date. Prior-adjustment and outlier copies are credited to the first release on or after it, which moves two copies to 2015-07 and 2026-02. A test caps every copy's build lead at 7 days.
- "Review recommendations: evidence tests for two planning findings" (deferred by 5-ces-revisions): tests pin plan 5's EMPLOY-versus-table cells and its B-to-M counts.

## 12-ces-revision-drivers-stage-1 — 2026-11-15
Plan: specs/plans/completed/12-ces-revision-drivers-stage-1.md · Spec: none · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 1

Differences from the design:
- Ruling (Task 1): business_days takes the holidays of start.year through end.year, not end.year + 1 — a December 31 observance before end sits in a year no later than end's, so the extra year is never read and no test could tell the two apart — if wrong, a December window would count one day too many, which the 2010-12 and 2021-12 tests would catch
- Ruling (Task 3): the findings file adds an Answer section after Question, beyond Step 5's section list — Step 8 asks for the answer in two or three sentences, and a reader looks for it first — if wrong, the section moves under Results with no other change
- Ruling (final review): flag 2025-09 too, so LAPSE_DELAYED_MONTHS holds six months and the plan test test_only_the_five_lapse_delayed_releases_are_flagged expects six — roadmap :20 reads "Lapse days count as business days, and the affected releases are flagged", and the 2025 lapse moved the September 2025 release from October 3 to November 20 (data/raw/manual/es-reschedules.csv, docs/ces-revisions-review.md:100); D1 listed the five releases that stay in the table and the regression, and the analysis drops 2025-09, so the tables and the regression do not change — if wrong, a later stage that joins collection_days reads September 2025 as lapse-delayed, and reverting is one constant and one test tuple
- Ruling (final review): test_lapse_flag_reaches_the_revisions compares against LAPSE_DELAYED_MONTHS minus DROPPED_MONTHS — it still pins the same five months in the revisions, so it is no weaker — if wrong, nothing changes, as the five months are the same
- Ruling (final review): rename test_only_the_five_lapse_delayed_releases_are_flagged to test_only_the_lapse_delayed_releases_are_flagged — under the ruling above it checks six months, and a name that says five misleads — if wrong, only the name differs from the plan
- Deviation (Task 1): the holiday span ends at `end.year`. Source: plan, Task 1.
- Deviation (Task 1): four shape tests added by the mutant step. Source: plan, Task 1.
- Deviation (Task 2): the day-count file flags six lapse-delayed months, September 2025 included; the analysis keeps five. Source: plan, Task 2.
- Deviation (Task 2): one test added, and the final review replaced one mutant and added two. Source: plan, Task 2.
- Deviation (Task 3): the lapse test compares against the six months minus the dropped months. Source: plan, Task 3.
- Deviation (Task 3): the findings file has an Answer section. Source: plan, Task 3.
- Deviation (Task 3): the run was timed with `/usr/bin/time -p`. Source: plan, Task 3.
- Deviation (Task 3): a Limits line on lapse-delayed later prints, added at the completion gate. Source: plan, Task 3.
- Deviation (Task 3): nine tests added by the mutant step. Source: plan, Task 3.
- Deferred: 1 item. Source: specs/deferred_items.md, § 12-ces-revision-drivers-stage-1.

## 11-ces-revisions — 2026-11-15
Plan: specs/plans/completed/11-ces-revisions.md · Spec: specs/completed/ces-revisions.md (retired) · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 2

Differences from the design:
- Deviation (Task 6): `uv.lock` moved from revision 3 to 5, the first relock under uv 0.13. Source: plan, Task 6.
- Deviation (Task 7): at the owner's word, the non-finite-recovery crash and three Minor findings were fixed, though the plan's code did neither: NaN on zero variance, `NonFiniteRecovery`, `ECDF_SIMULATIONS` of 100,000, a process ID in the summary's temporary name, and `chain_method(1)`. Source: plan, Task 7.
- Deviation (Task 8): the "infeasible" GPU gate stays manual, in Task 14 Step 1 and the Task 13 header. Both moved to O6. Source: plan, Task 8.
- Deviation (Task 13): only Step 1 ran, at `97736a3`, and the rented-GPU steps moved to O6. Source: plan, Task 13.
- Deviation (Task 14): re-scoped to the seasonal-state decision alone by roadmap Stage 2. Plan 13's Task 2 executed it, and its Step 1 and the GPU rows of the exit check moved to O6. Source: plan, Task 14.
- Decision D1 (spec amendment): every closing cell, 1979–2026, enters as a same-release over-the-month change, and the March anchors enter as levels on the latent path. Source: plan, `## Decisions`.
- Decision D2 (spec amendment): the crisis multiplier scales the non-news level shock and the S and T news shocks in March–June 2020, and not the slope, seasonal, post-T news, or noise terms. Source: plan, `## Decisions`.
- Decision D6 (spec amendment): Task 1's spec wording on the crisis multiplier, the NSA closing cells and the Rollout note line is approved. Source: plan, `## Decisions`.
- Deferred: 5 items. Source: specs/deferred_items.md, § 11-ces-revisions.

## 13-ces-revision-drivers-stage-2 — 2026-11-15
Plan: specs/plans/completed/13-ces-revision-drivers-stage-2.md · Spec: none · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 2

Differences from the design:
- Ruling (Task 2): added 3 tests beyond the plan's 4 (positive elpd gain and Req 18 failure, a non-dummy rule layout, more than one grid record) — mutants.md step 2 asks for each rule's input shapes, and mutant 1 (decision_lines names the reference layout) survives the plan's tests alone — the fast tier reads 686, not the plan's 683; a wrong expected count if the owner compares it.
- Ruling (Task 3): added 10 tests after Step 4's run (the plan lists 6, Step 4 expected 6 passed, which held) — mutants.md step 2 asks for each rule's input shapes (other interval, skewed summary, block header and note, a whole run directory, both commands with a stand-in panel, a stale findings block, the default path) — the Task 3 test file holds 16 tests, not 6, and the fast tier reads 702, not 686+6
- Deviation (Task 2): three tests added to the plan's four, and the tiers ran inside `task-done` after Step 9's commit, so the fast tier read 686, not 683. Source: plan, Task 2.
- Deviation (Task 3): ten tests added after Step 4's run, and one from the final review, so the file holds 17. Source: plan, Task 3.
- Deviation (Task 4): the final review corrected the Limits line on the crisis multiplier, and F8. Source: plan, Task 4.
- Deviation (Task 5): the Codex review was skipped at the owner's word (D4). Three commits fix the three Important findings, a fourth adds the findings-table test (D5), and `sbc` keeps exit 0 on a failed replicate. Source: plan, Task 5.
- Deviation (Task 5): the executor stopped before Step 8, the owner's merge or PR choice. Source: plan, Task 5.

Closed earlier deferred items:
- "Review recommendation: dispersed chain starts for Req 18 (whole-branch" (deferred by 1-ces-revisions).
- "Review Minor: two EMPLOY vintages map to one release (whole-branch" (deferred by 5-ces-revisions).

## 14-seasonal-adjustment-file-store — 2026-11-17
Plan: specs/plans/completed/14-seasonal-adjustment-file-store.md · Spec: specs/completed/seasonal-adjustment-file-store.md (retired)

Differences from the design:
- Ruling (Task 1): Task 1 concern 1 / review Important 1 (README.md:76-78) -> reversed the earlier Task 7 ruling; fixed now by controller hand fix (one file, prose only), counts as fix attempt 1.
- Ruling (Task 2): Task 2 finding 5 accepted — a subprocess `git check-attr` test is hermetic (no network), so the spec:202 Unreachable line does not hold — if wrong, one test depends on git being installed.
- Ruling, contradicts spec (Task 6): Task 6 finding 2 — spec:294 vs the 55 pinned URLs: the plan test governs — spec:198 says "Revisit rows (status `-`) and every repeat of a digest resolve to that one file." — the five Archive rows sharing UMPG resolve to the adopted ZIP; spec:294 is left as written (approved design text) — if wrong, the pinned list is 5 short and Task 8's update corrects it.
- Ruling (Task 7): Task 7 concern 1 (Stage 14 bullet says coverage contains the inventory "once a full captures run has stored the Internet Archive copies that the file store does not hold yet") accepted — the brief's plain claim is false until Task 8 — Task 8 drops the "once ..." clause after a clean run; if Task 8 is deferred, the clause stays true.
- Deviation (Task 1): `README.md:76-78` was fixed in Task 1 too (ce357c6). Source: plan, Task 1.
- Deviation (Task 6): the pin held 55 URLs, not every Archive `200` row (`spec:294`). Source: plan, Task 6.
- Deviation (Task 7): the Stage 14 bullet kept a "once a full `captures` run…" clause until Task 8. Source: plan, Task 7.
- Deviation (Task 8): the counts at `review:132` and `review:488` are dated to the run of 2026-11-17 (owner, completion gate). Source: plan, Task 8.
- Deviation (Task 9): the Codex seat was skipped; the final review's two fixes are 3edf644 and 232b91b. Source: plan, Task 9.
- Decision D3 (spec amendment): split the store's `.gitattributes` rule into `-text` for every file and `-diff` for the ZIPs. Source: plan, `## Decisions`.
- Deferred: 4 items. Source: specs/deferred_items.md, § 14-seasonal-adjustment-file-store.

Closed earlier deferred items:
- "Keep each `bls_current` copy as evidence across `captures` runs" (deferred by claude/deferred-063daa Step 4b review).

## /deferred — 2026-11-17

Closed deferred items:
- "Drop the contact address when a BLS request is redirected off bls.gov" (deferred by 14-seasonal-adjustment-file-store): `ContactRedirectHandler` and `open_url` in `scripts/archive_inventory.py` set the User-Agent of each hop, and all three fetchers open their URLs through them.
- "Keep the review's summary counts in step with the monthly `current`" (deferred by 14-seasonal-adjustment-file-store): `inventory` writes the review's counts inside figure markers (`render_figures`), so no count is hand-typed or dated.

## 15-ces-revision-drivers-stage-9 — 2026-11-18
Plan: specs/plans/completed/15-ces-revision-drivers-stage-9.md · Spec: specs/completed/ces-revision-drivers-stage-9.md (retired) · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 9

Differences from the design:
- Ruling (Task 3): a replay that neither parses nor hashes to its CDX digest is a failed attempt (retried); a page that parses is accepted whatever its digest — the digest check stops a throttled answer from being staged as an invalid copy, and the parse escape keeps a systematic HTML digest mismatch from blocking the gated run — if wrong, a real invalid copy whose digest never matches stays unstaged and its year pending, which status shows.
- Ruling (Task 3): list_page saves the received text to cdx/<n>.received before parsing and replaces cdx/<n>.txt only when the listing holds captures; an empty listing raises ValueError — the brief's save-before-parse order would let an empty 200 answer clobber a good listing and make status pass with years missing — if wrong, only the diagnostic file name differs.
- Ruling (Task 3): read_listing needs both addresses' listings; fetch_copy returns None when every attempt fails, the walk stops there, and fetch_archive exits 1 — the spec walks down only when a copy is not valid, not when a fetch fails — if wrong, a rerun with the owner's yes retries the same capture.
- Ruling (Task 4): before the first fetch-archive run, a replay that neither parses nor matches its CDX digest is written to staging/unvouched/<timestamp>.htm on each failed attempt, and status lists it; it stays unstaged — Step 3 must be able to read a real layout the parser misses even if HTML replays never match their digest (advisor) — if wrong, only an extra gitignored folder.
- Ruling (Task 4): F3's "checked against Content-Length" becomes "checked against Content-Length or chunked framing" (body_length, both stream_download and download); a body with neither raises FramingError, not retried, naming HTTP version, status, Transfer-Encoding, Content-Encoding and Connection — Python 3.14 http/client.py:357-358 sets chunked on Transfer-Encoding == "chunked", and a chunked body cut off mid-chunk (:644 via :609) or before its zero-length last chunk (:581) raises IncompleteRead, which stream_download already turns into ValueError, so completeness is still proven; the spec does not name Content-Length — if wrong (the answer is close-delimited), the rerun refuses once with the headers and the owner rules on a content check.
- Ruling (Task 4): page_prose drops only innermost tables (scripts and styles first) — the 2008-2019 copies hold their introduction inside the layout table, which the old non-greedy table pattern removed from the outer <table> to the inner </table>, so Step 4's reading would have missed it — if wrong, prose prints extra navigation text.
- Ruling (Task 5): check (and Task 7's report, which runs it) exits 1 only on a difference not in first_closing.ACCEPTED_DIFFERENCES, keyed by (series, month, copy, copy value, LABSTAT value) at one decimal; its one entry is the owner-accepted June 2012 C1 — spec § Check that C1 never changed: "Any value differs: stop before any fit, and report the differences to the owner. ... the owner decides how to proceed", and the owner ruled "LABSTAT's 72.9" — if wrong, a refusal on every later run, which the owner would see at once.
- Ruling (Task 5): Step 5's test_no_archived_value_differs_from_labstat becomes test_the_only_archived_difference_is_the_one_the_owner_accepted (the differences equal ACCEPTED_DIFFERENCES; the copies and their compared counts as printed; only_in_copy 0), and test_check_accepts_only_the_differences_the_owner_ruled_on is added — the plan's test assumed check exits 0 with no difference — if wrong, nothing beyond the test name.
- Ruling (Task 6): three tests beyond the plan's 11 — test_revisions_by_quintile_counts_months_and_revisions, test_pandemic_by_window_averages_each_window and test_rates_by_window_counts_main_months_and_averages_c1 — for the three Interface functions the plan gave no test; each watched fail first (module missing for the first two; rates_by_window removed, ImportError, restored) — Step 4 Expected "11 passed" becomes 14 — if wrong, three extra tests.
- Ruling (Task 7): report's D8 refusal follows Task 5's ruling (exits 1 only on a difference not in ACCEPTED_DIFFERENCES); the copies block adds an All row with the totals (18 copies, values compared), so the findings prose can cite a generated count — if wrong, one extra row.
- Deviation (Task 3): `year_status` walks each year's captures latest first, so an older valid copy waits until each newer capture is checked (final review, spec § Sources). Source: plan, Task 3.
- Deviation (Task 4): the first LABSTAT run staged nothing, because the answer had no `Content-Length`; the second ran under the chunked-framing ruling. Source: plan, Task 4.
- Deviation (Task 4): a replay that matches nothing goes to `staging/unvouched/` and is never staged; no replay needed it. Source: plan, Task 4.
- Deviation (Task 4): the parser and `page_prose` read only innermost tables, for the 2008–2019 layout. Source: plan, Task 4.
- Deviation (Task 4): the prose reading also covered each copy's full text, tables included. Source: plan, Task 4.
- Deviation (Task 5): D8 found one difference, June 2012 C1 (64.6 in the 2012-11-14 copy, 72.9 in LABSTAT), and the owner ruled LABSTAT's value. Source: plan, Task 5.
- Deviation (Task 6): three tests beyond the plan's 11, so the run passed 14. Source: plan, Task 6.
- Deviation (Task 7): the copies block adds an All row with the totals. Source: plan, Task 7.
- Deviation (Task 7): the statsmodels values are pinned in `test_fits_match_an_independent_statsmodels_fit`. Source: plan, Task 7.
- Deviation (Task 7): the O4 note counts the 45 releases of the fit sample with a final-week holiday, which contradicts spec § O4's 46; the 46th, May 2021, is a pandemic month. The sessions line counts 4, as the owner confirmed. Source: plan, Task 7.
- Deferred: 1 item. Source: specs/deferred_items.md, § stage-1-scale-model.

## 16-ces-revision-drivers-stage-3 — 2026-11-18
Plan: specs/plans/completed/16-ces-revision-drivers-stage-3.md · Spec: none · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 3

Differences from the design:
- Ruling (Task 1): the test helper `decomposition_row` sets `var_revision_nsa = var_sa − var_adj + 2·cov − gap`, not the plan's `+ gap` — accounting.py:128-133 defines `variance_identity_gap = var_revision_sa − (var_revision_nsa + var_adjustment_change − 2·cov)`, so the plan's sign would store a gap column that contradicts the variances beside it — no named test uses a non-zero gap with a share check (gap 0 is the default; Task 2's render test only prints the column), so the cost if wrong is nil.
- Ruling (Task 1): four tests beyond the plan's seven (the plan's "8 passed" becomes 12) — the mutant gate's step 2 found shapes the plan's tests did not use: a non-zero gap (the only test that separates share_nsa from 1 − share_adjustment), a negative variance among good rows (names the offending row), shuffled row order (sector key), and input columns kept — plan tests are unchanged; the cost if wrong is four extra hermetic tests.
- Ruling (Task 2): four tests beyond the plan's six (the file holds 22) — the mutant gate's step 2 found shapes the plan's tests did not use: the columns, formats and alignment of one hand-built row, the bounds table at values exactly 0 and 1 with its Min and Max, the prose around the blocks surviving a run, and a second run leaving the file unchanged — plan tests are unchanged — the cost if wrong is four extra hermetic tests and a `stage_report` helper.
- Deviation (Task 2): Limits has two bullets beyond the five named. The final review then scoped the benchmark bullet to 2004 on and added the March concentration of the 9.93 ratio (commit 9e32a74). Source: plan, Task 2.
- Deviation (Task 2): the full suite ran once, as `task-done`'s final run on the last commit, not before the Step 10 commit. Source: plan, Task 2.

## 17-ces-revision-drivers-stage-4 — 2026-12-13
Plan: specs/plans/completed/17-ces-revision-drivers-stage-4.md · Spec: specs/completed/ces-revision-drivers-stage-4.md (retired) · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 4

Differences from the design:
- Ruling (Task 1): SummaryTable.years orders the header years by the column (character offset) of their first appearance, not by line order — the FY2027 CBJ puts "Diff. FY 2027 Request / FY" on a header line above "FY 2025 Enacted  FY 2026 Enacted", so line order gives (2027, 2025, 2026) against the brief test years[:2] == (2025, 2026) and Task 5 tie tests years[column] == fiscal_year — if wrong, a CBJ whose headings are not left-to-right by column would map years to the wrong columns, which the tie tests would catch.
- Ruling (Task 2): fetch_dol also skips any payload whose source_id or file is already in the committed catalog or data/annual/raw/ (committed_sources) — task-reviewer finding: the plan's interface checked only staging, which would re-download committed sources from an empty cache, against the Global Constraint "Never replace or download again a committed source" — if wrong, a deliberate re-fetch needs the catalog rows removed first.
- Ruling, contradicts spec (Task 3): (owner, 2026-12-13) dol.gov requests carry BLS_CONTACT_EMAIL in the User-Agent — owner's answer "Try adding an email address to the user-agent" after the 403; a diagnostic GET with it returned 200 application/pdf — overrides the Global Constraint "Every O11 request carries the bare User-Agent" for dol.gov hosts only; ALFRED and OPM stay bare. The plan test test_o11_requests_never_carry_the_contact is replaced by tests of the new policy under this ruling. Cost if wrong: the address reaches dol.gov, which the owner chose.
- Ruling (Task 3): (owner, 2026-12-13) GDPDEF comes from the FRED API (api.stlouisfed.org/fred/series/observations, realtime_start = realtime_end = the vintage) with the owner's FRED_API_KEY from .project.env, not the ALFRED form. The owner's "Try the updated .project.env file" overrides F5 and Step 3's "If the download needs an API key, a sign-in or a cookie, stop and report to the owner" after the form timed out twice. The key stays only in .project.env: the recorded URL omits api_key, errors replace it, and a body that contains it is refused. The raw JSON response is committed as alfred/gdpdef-<vintage>.json with a derived .csv (observation_date, GDPDEF_<YYYYMMDD>), so Task 6's read_gdpdef interface holds. Requests keep the bare User-Agent. Cost if wrong: one more source format to read; the key leaking is guarded by a sentinel test.
- Ruling (Task 5): SummaryTable gains header: tuple[str, ...] = () (the stripped lines above the first value line) — basis_markers must read header lines, and Task 1's SummaryTable kept none — cost if wrong: one more field on a frozen dataclass.
- Ruling (Task 7): leave_one_year_out gains refit_clusters (the clusters of every refit, one value) — the plan's test checks 'every refit has clusters − 1 clusters' and the interface lists no column that holds it — cost if wrong: one extra column in the LOO table.
- Ruling (Task 8): tables take an explicit alignment string (text columns left, numbers right) — the plan's interface fixes cells, not alignment, and the first render right-aligned the sources table's text — cost if wrong: cosmetic only.
- Deviation (Task 1): `SummaryTable.years` orders the header years by their column offset, not line order, because the FY2027 CBJ puts one year label above the others (ledger ruling). Source: plan, Task 1.
- Deviation (Task 2): `fetch_dol` also skips a payload already in the committed catalog or `data/annual/raw/` (task-reviewer finding). At the final review, `annual_sources.py fetch` also skips `KEYED_EARLIER_SOURCES`, the two CBJs catalogued before O11 that the keyed table cites (Codex finding). Source: plan, Task 2.
- Deviation (Task 3): dol.gov refused the bare User-Agent with HTTP 403. On the owner's ruling (2026-12-13), dol.gov requests carry the contact address and no other O11 request does. The second run staged all 16 payloads. Source: plan, Task 3.
- Deviation (Task 3): the ALFRED form timed out twice (60 s, 120 s). On the owner's ruling (2026-12-13), `GDPDEF` comes from the FRED API with the owner's `FRED_API_KEY`, which no output, file or recorded URL holds. Source: plan, Task 3.
- Deviation (Task 3): `fetch-alfred` downloads the vintage from the FRED API (`realtime_start = realtime_end = 2026-11-25`) and writes its JSON and a derived CSV, not a ZIP. Source: plan, Task 3.
- Deviation (Task 5): `SummaryTable` gains `header` for `basis_markers`, and the reader joins wrapped activity labels (CBJ 2011, 2013) and reads bare-year headings (CBJ 2016). At the final review, `test_every_basis_footnote_is_keyed_with_a_ruling` ties the noted rows to each first-column year's footnotes. Source: plan, Task 5.
- Deviation (Task 5): the owner ruled four stops on 2026-12-13: the FY2010 and FY2018 Totals kept as published, the CBJ's 2,147 kept as FY2016 actual FTE, and the FY2019 FTE kept and flagged in Limits. Source: plan, Task 5.
- Deviation (Task 7): `leave_one_year_out` gains `refit_clusters`, which the plan's test needs (ledger ruling). Source: plan, Task 7.
- Deviation (Task 8): each table takes an explicit column alignment, text left and numbers right (ledger ruling). Source: plan, Task 8.

## 18-ces-revision-drivers-stage-5 — 2026-12-13
Plan: specs/plans/completed/18-ces-revision-drivers-stage-5.md · Spec: specs/completed/ces-revision-drivers-stage-5.md (retired) · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 5

Differences from the design:
- Ruling (Task 4): (owner, 2026-12-13) the null 2023 supersector-10 final contribution (source cell `(1)`, footnote "absolute revision is less than 0.05 percent") counts as 0 in `proxy_sample`, so the proxy n stays 220 — coded in `proxy_sample` only, through `FOOTNOTED_ZERO_CONTRIBUTIONS`, and named in the findings' Limits as a ninth item; the annual build and the keyed CSV stay unchanged and any other null still refuses — a different cell value would change one of 220 proxy rows.
- Deviation (Task 2): a public helper `slope_fit(...)` builds a `SlopeFit` from a clustered fit for Task 3, and one test, `test_moments_use_the_sample_divisor`, was added. Source: plan, Task 2.
- Deviation (Task 4): the Limits section has nine items, not the eight of the plan, and the primary proxy fit has 32 coefficients, not the spec's 31 (plan open item 9). Source: plan, Task 4.
- Deferred: 1 item. Source: specs/deferred_items.md, § 18-ces-revision-drivers-stage-5.

## 19-ces-revision-drivers-stage-6 — 2026-12-14
Plan: specs/plans/completed/19-ces-revision-drivers-stage-6.md · Spec: specs/completed/ces-revision-drivers-stage-6.md (retired) · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 6

Differences from the design:
- Decision, contradicts spec (Tasks 1–3, plan review open item 1): the benchmark-month check compares the rule with "the later release falls in a later calendar year than the first print", not with the spec's "release month is January". December's F→T estimate comes from the February release. The same months are picked out, and the spec stays unchanged (owner, 2026-12-14). Source: plan, `## Decisions`.
- Deviation (Task 1): 14 tests passed at Step 4, not 12. The implementer added a test for a month missing from `days` and a test for a null F level. Source: plan, Task 1.
- Deviation (Task 4): 16 report tests, not 5. The mutant step added 11 tests that check each table cell against the library frame. Source: plan, Task 4.
- Deviation (Task 5): the Limits list holds nine bullets, not the spec's eight. The extra one covers few clusters (G 7). A review finding changed the Answer's first sentence to "No detectable link within a sector". Source: plan, Task 5.
- Deferred: 1 item. Source: specs/deferred_items.md, § 19-ces-revision-drivers-stage-6.

## 20-ces-revision-drivers-stage-11 — 2026-12-14
Plan: specs/plans/completed/20-ces-revision-drivers-stage-11.md · Spec: specs/completed/ces-revision-drivers-stage-11.md (retired) · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 11

Differences from the design:
- Ruling (Task 2): the vouching check also accepts the BLS Salaries and Expenses account code 16-0200-0-1-505, compared with every non-digit removed — the spec's rule is that a text vouches for the document, and the account code is as specific as the agency name — a page naming another account with the same digits would pass if wrong.
- Ruling (Task 2): the APP1984 extract takes pages 576 and 577 — the keyed values are on 577 and the page that names BLS is 576 — one extra page in the extract if wrong.
- Ruling (Task 5): the 12 FTE rows on HTML-derived texts tie by a one-line row window, because an HTML row spans lines and spec line 137 says "in its locator's row" — a value near its label in another row could tie falsely if wrong.
- Ruling (Task 5): an FTE or workyears row ties as the first number printed after its row label, within BLS's account block — spec line 137 binds, and the looser rule passed estimate-column and other-account values — a few rows would need image-keyed rulings if wrong.
- Ruling, owner (Task 5): two values are keyed from the page image: the FY1984 trust-fund supplement of 20,400 (GM85) and the FY1979 overtime and holiday workyears of 31 (APP1981), as `image_keyed` rulings (owner, 2026-12-14).
- Ruling (Task 7): the FY1984 breaks row's treatment is "kept, no break term" — spec line 177 says no fit gains a break term, and the row's series is `budget_k` — one literal in the generated table if wrong. The plan wording gave it a general-fund treatment.
- Ruling, contradicts spec (final review): the owner-approved copy patch's phrase "one row of OMB's Public Budget Database" in CLAUDE.md now reads "`budauth` file, committed whole", because the committed file is whole — the owner asleep, decisions delegated to the controller — the owner may restore the patch's words.
- Deviation (Task 2): the recon's wall time was not recorded in the ledger. The findings' Measured cost says so. Source: plan, Task 2.
- Deviation (Task 8): the `o12-fits` table also carries each interval in thousands of jobs (final review finding), and the contrast headers name the 10% shift. The report tests build their skeleton from the live file with prose reset to TODO. Source: plan, Task 8.
- Deviation (Task 9): Sessions are recorded as one session with at least one context compaction. The recon and the CBJ read were not timed. Source: plan, Task 9.
- Deferred: 2 items. Source: specs/deferred_items.md, § 20-ces-revision-drivers-stage-11.

## 21-ces-revision-drivers-stage-7 — 2026-12-15
Plan: specs/plans/completed/21-ces-revision-drivers-stage-7.md · Spec: none · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 7

Differences from the design:
- Ruling (Task 1): fcsm.gov is not added to PRIMARY_HOSTS — the draft's fcsm.gov PDF now redirects to the statspolicy.gov home page, so the Copeland 2003 FCSM row is `not found` and no ledger row is on fcsm.gov — cost if wrong: the paper sits uncited.
- Ruling (Task 1): fraser.stlouisfed.org (Haltom et al. 2005), apps.bea.gov (Fixler and Grimm) and obamawhitehouse.archives.gov (OMB 2014) are already primary by suffix, so they need no addition — cost if wrong: none, the suffix rule is the existing test helper's.
- Ruling (Task 1): canonical link per source is the doi.org form where a DOI exists, else the publisher page; parentheses in DOIs percent-encoded — cost if wrong: a later exact-string test mismatch, caught by Task 8's tests.
- Ruling (final review): the Task 1 ruling's Copeland 2003 FCSM row is superseded — the chatgpt draft's BLS copy (st030360) exists, so the row is now `metadata only` with the BLS link — cost if wrong: none, the row is not cited.
- Deviation (Task 2): author first names, issue months and a blog name that no read source confirmed were cut from the entries. The final review added three entries (Clayton 1997, Copeland 2003 and the June 2003 *Economics Daily* article), so the bibliography lists 50. Source: plan, Task 2.
- Deviation (Task 5): Staffing cites the ASA 2025 report, a metadata-only grey source, as *asserted* and *unverified*, and the report joined the bibliography's grey group, because no read grey source makes a staffing claim. Source: plan, Task 5.
- Deviation (Task 8): each `Used in` cell names every review section that cites the source, the inventory and rulings included, so 8 metadata-only rows read as cited by those earlier sections. The final review added the TED 2003 and NAICS rows and found the Copeland 2003 companion paper at BLS, so the ledger holds 111 rows. Source: plan, Task 8.
- Deferred: nothing. The gate's two owner answers kept the bibliography metadata and the feasibility ratings as written.

Closed earlier deferred items:
- "The `birth_death_forecast_vs_realized` row quotes the 2011 article's \"approximately 12,000 below\" against Exhibit 6's +10" (deferred by 18-ces-revision-drivers-stage-5).

## 22-ces-revision-drivers-stage-8 — 2026-12-16
Plan: specs/plans/completed/22-ces-revision-drivers-stage-8.md · Spec: specs/completed/ces-revision-drivers-stage-8.md (retired) · Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 8

Differences from the design:
- Ruling (Task 4): (unclear) Task 4 O9 counts of rows outside [0,1] cover ALL rows incl. sector 00 (plan test compares to all rows; spec line 125 gives no scope for the counts) — keeps the plan's reading, medians stay supersector-only per spec — the paper's O9 text (Task 11) must say the counts include the total-nonfarm rows; if wrong, counts differ by 2 of 27.
- Ruling (Task 8): spec line 157 'the abstract names O12 as the exception in words' — on real data no O12 row is uninformative, so the generated uninformative list names O1, O11, O13 drivers; the abstract names O12 as the exception because its intervals exclude zero (31 of 32), via the generated excluding-zero count/list, not as an uninformative row (spec line 85: 'O12 is reported as the exception, with its span...') — a reader could misread 'exception' as 'unbounded'; Task 11's prose must say what the exception is.
- Deviation (Task 9): the forest plot's axis label is wrapped to three lines. Source: plan, Task 9.
- Deviation (Task 11): the abstract lists the uninformative rows through the new generated `headline-uninformative-rows` figure, not drivers only. Source: plan, Task 11.
- Deferred: 6 items. Source: specs/deferred_items.md, § 22-ces-revision-drivers-stage-8.

Closed earlier deferred items:
- "Parked Stage 24, report (`specs/completed/ces-revisions-roadmap.md`," (deferred by ces-revisions-roadmap).
