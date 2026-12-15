# Stage 7 — Verified Literature Review Implementation Plan

**Status: COMPLETE (2026-12-15)** — executed via executing-plans; nothing deferred

> **For agentic workers:** REQUIRED SUB-SKILL: implement this plan task-by-task via subagent-driven-development (the default) — or executing-plans when your human partner chose inline execution at the handoff. Steps use checkbox (`- [ ]`) syntax for tracking.

> Roadmap: specs/ces-revision-drivers-roadmap.md, Stage 7 — on plan completion, tick the stage and re-validate later stages against what shipped.

**Goal:** Finish `docs/ces-revisions-review.md` with the literature by driver, the gap table and the annotated bibliography, every claim, date and citation checked against a primary source or flagged *unverified*, and record the sources checked and the sessions used in `specs/findings/ces-revision-drivers-stage-7-findings.md`.

**Architecture:** Verify first, write second. Task 1 resolves every candidate reference from the three research drafts into a sources-checked ledger in the findings file, before any prose. The bibliography is built from the verified set, the driver subsections cite only bibliography entries, and the gap table follows. New structural tests in `tests/test_review_document.py` retire the Stage 23 stub test one section at a time, so every commit stays green, and close the bibliography as the exact set of works the two prose sections cite. The 2011 birth–death row gets both figures.

**Tech Stack:** Markdown, pytest, ruff (`ruff format` also scans Markdown). Verification tools: the web-fetch agent or the built-in browser for pages, and OpenAlex `resolve_references` / `get_work` for journal metadata and abstracts. No code outside `tests/`, no new dependency, no network script under `scripts/`.

**Spec:** none as a stage spec. The plan implements the roadmap's Stage 7 entry (`specs/ces-revision-drivers-roadmap.md:146-154`) and Req 20 of `specs/completed/ces-revisions.md` (line 629 on). Executors read both. Background: the research brief and the three drafts in `specs/completed/`, which are inputs, never sources.

## Outline

1. Resolve every reference the three drafts cite into a ledger of sources checked, and settle the primary hosts  (Task 1)
   Check: each candidate reference has one outcome (read, metadata only, refused, not found) and a date, and no 2026-dated draft citation enters unchecked.
   Needs you: the host list Task 1 proposes, at its checkpoint
2. The annotated bibliography, in three labeled groups, from the verified set only  (Task 2)
   Check: every entry has a full citation, a link or an unverified flag, an access date and a one-line note, and only grey-literature entries link outside the primary hosts.
   Needs you: none
3. The literature by driver: two framing subsections and six driver subsections  (Tasks 3-5)
   Check: each driver subsection has its known, by-stage and open paragraphs, and every paragraph carries an evidence label and a citation or an unverified flag.
   Needs you: none
4. The gap table  (Task 6)
   Check: one row per open question merged from the drafts, five filled columns, feasibility rated high, medium or low, and this project's results labeled as unpublished.
   Needs you: none
5. The 2011 birth–death row states both figures and which one the data use  (Task 7)
   Check: the row quotes the article's "approximately 12,000 below" beside Exhibit 6's +10, marks the conflict, and says O13 fits the +10.
   Needs you: open item 4, keep the fix or drop the item
6. Close the review: no stub left, the bibliography is exactly the cited set, summary bullets, and the findings file  (Task 8)
   Check: the review tests and the format check pass, and the findings file lists the sources checked and the sessions used.
   Needs you: none

**Scope:** in: the three stub sections, the 2011 row, the stub-test replacement, the findings file · out: any other inventory row or ruling, the generated figures and archive tables, the parked roadmap's stage numbers outside the three stubs, `CES Revisions Methodology.pdf`, Stage 8's report, any new data or model run.

## Open for plan review

1. **Which subsections.** Eight, two of them renamed to keep their anchors apart from the inventory's `Sample` and `Net birth–death` groups: a framing subsection on the four revision stages and the sources of revision, the five drivers the stub names (seasonality, collection interval, BLS funding, sample design, staffing), the birth–death model as a sixth driver because Stage 5 measured it and the inventory has its group, and a closing subsection on the general data-revision literature. Other choice: the stub's five drivers only, with birth–death folded into sample design. Tasks 3–5.
2. **This project's findings in the gap table.** A row's closest-work cell may link a `specs/findings/` file, labeled "this project's unpublished result", never as literature. The literature section cites no findings file. Stage 8 still owns the results. Other choice: no findings link anywhere, so the table lists answered questions as open. Task 6.
3. **Primary hosts.** A journal article is cited by its doi.org link. Task 1 may add a host to the primary list only from this list of agency and central-bank publishers: frbsf.org, frbatlanta.org, clevelandfed.org, richmondfed.org, fcsm.gov, and scb.se (Statistics Sweden, the publisher of the *Journal of Official Statistics*, for articles with no DOI). Each addition is named at the Task 1 checkpoint. Any other host needs your ruling. Other choice: no additions, so those sources sit in grey literature. Task 1.
4. **The 2011 row.** Fix it: the row states the article's "approximately 12,000 below" and Exhibit 6's actual 437 against forecast 427, a difference of +10 thousand, marks the 2011 figure *contested* inline (the row keeps its one label, *documented*, and the evidence-labels paragraph gains one clause allowing an inline *contested*), and says O13 fits the +10. Other choice: you drop the deferred item. Task 7.
5. **The bibliography is closed.** It holds exactly the works that the literature and gap sections cite, and every entry is cited. So the drafts' Bayesian-methods references (shrinkage, LOO, SBC and prior papers) and any uncited draft entry drop out. Other choice: keep a methods group, which no section would cite. Tasks 2 and 8.
6. **Grey literature.** A link outside the primary hosts is allowed only on a bibliography entry in the grey-literature group, and every claim that rests on it is labeled *asserted*, as the FTE ruling treats the ASA figure. Task 2.
7. **Labels by venue.** Peer-reviewed: refereed journals. Agency documentation: BLS, DOL, GAO, CRS, OMB, BEA, Census and Federal Reserve publications, the *Monthly Labor Review* and BLS research papers included. Grey literature: working papers outside those agencies (NBER included), conference volumes such as the *Brookings Papers*, professional associations, think tanks and commentary. Task 2.
8. **Two kinds of verification.** A source is *read* when its text, or its abstract for a claim the abstract states, was opened. It is *metadata only* when just its DOI or catalog record resolved. A claim about the findings of a metadata-only source is flagged *unverified*. nber.org refuses automated fetches, so an NBER paper is checked through its doi.org record or a Federal Reserve or BLS copy. Task 1.
9. **Gap-table rows.** The union of the open questions in the three drafts' gap tables, merged where two ask the same thing, each rechecked. That is about 16 to 20 rows. Feasibility opens with high, medium or low. Task 6.
10. **The ledger is a findings-file table**, tested against the bibliography: every bibliography link appears in it. Accessed dates are the real dates of execution. Tasks 1 and 8.
11. **Two new summary bullets**, one for the literature and one for the gap table, and the opening paragraph and title say the literature half is done. Task 8.

## Global Constraints

- **Paths.** Review: `docs/ces-revisions-review.md`. Findings: `specs/findings/ces-revision-drivers-stage-7-findings.md`. Tests: `tests/test_review_document.py`, helpers in `tests/review_document.py`.
- **Literature subsection headings (h3, in this order):** `Revision stages and sources`, `Seasonality`, `Collection interval`, `BLS funding`, `Sample design`, `Staffing`, `Birth–death model`, `The general data-revision literature`. The six driver subsections are the middle six. `Sample design` and `Birth–death model` are not `Sample` and `Net birth–death`: the inventory already has those h3 headings, and GitHub would give the later copy a `-1` anchor, so `#sample` and `#net-birthdeath` keep pointing at the inventory groups.
- **Revision-stage terms**, used verbatim: `first to second print`, `second to third print`, `third print to benchmark`, `wedge-back`.
- **Bibliography group headings (h3, in this order):** `Peer-reviewed`, `Agency documentation`, `Grey literature`. Never a bold-only line: the convention test rejects it.
- **Gap-table columns, in this order:** `Question`, `Closest existing work`, `Why it falls short`, `Data needed`, `Feasibility from public sources`.
- **Project-result label:** `this project's unpublished result`, beside every relative link to `specs/findings/`.
- **Evidence labels and flags** come from the review's own section: *documented*, *supported*, *asserted*, *contested*, *not found*, and *unverified*.
- **Ledger outcomes:** `read`, `metadata only`, `refused`, `not found`.
- **The first-closing rule.** Cite it only as the owner's rule, as CLAUDE.md quotes it, with "(owner, 2026-11-17)". Name or hint at no BLS or other source for it, in the review, the findings or a commit message. Do not try to verify it against BLS pages. A collection-interval paper's wording about closings is never presented as a source for it.
- **Leave alone:** every `<!-- BEGIN FIGURE … -->` span and generated archive table (`scripts/archive_inventory.py inventory` owns them), the parked roadmap's stage numbers outside the three stubs (review lines 19 and 594), every inventory row except `birth_death_forecast_vs_realized`, every ruling, and `CES Revisions Methodology.pdf`.
- **Markdown.** CLAUDE.md's GitHub conventions hold: escape literal dollars as `\$`, no bare or `$$` math, hard breaks as a trailing `\`. Percent-encode `(` and `)` inside a URL (`%28`, `%29`): the link pattern ends at the first `)`. Never write the literal `YYYY-MM-DD`: a test forbids it.
- **Network.** Reading a cited web page to verify it needs no owner yes. The network rules in CLAUDE.md cover the archive and source scripts only, and this plan runs none of them.
- **Per-paragraph bar.** No test can check that every numeric claim carries a citation. The tested bar is per paragraph and per bullet: one evidence label, and a link or *unverified*. The reviewer checks the claims against the ledger.

## Review Focus

1. **A citation the drafts invented.** A plausible author, title or DOI that does not resolve, most likely among the 2026-dated items (Decker's NBER w34924, Pinheiro and Quinlan, Lubik and Titcomb, the ASA mid-year update) and the claude draft's volume and issue for Goto et al. Expected: the ledger records `not found` and no section cites it. Test: Task 1's `test_every_ledger_outcome_is_known` and Task 8's `test_every_bibliography_link_is_in_the_ledger`.
2. **A finding claimed from metadata alone.** A paywalled article whose DOI resolves, cited for what it finds. Expected: the claim carries *unverified*. Test: Task 8's `test_metadata_only_sources_back_only_unverified_claims`.
3. **Grey literature passing as primary.** A think-tank or commentary link inside a driver paragraph. Expected: it resolves to a grey-literature entry, and its claim is *asserted*. Test: Task 2's `test_only_grey_literature_links_outside_the_primary_hosts`, Task 3's `test_every_literature_block_is_labeled_and_cited` and Task 6's `test_gap_links_are_primary_or_grey`.
4. **This project's result read as literature.** A findings link with no label, or in the literature section. Expected: only in the gap table, always labeled. Test: Task 6's `test_project_findings_are_labeled_and_only_in_the_gap_table`.
5. **A source hinted for the first-closing rule.** Expected: the rule appears only as the owner's, dated 2026-11-17. Test: Task 4's `test_first_closing_rule_is_cited_only_as_the_owners`.

## Decisions

- **D1** (owner, plan review, 2026-12-15): approve open items 1–11 as written ("Approve all"), the brief's four flagged defaults included. Applied in: Tasks 1–8.
- **D2** (owner, 2026-12-15): "Inline", answering whether to execute plan 21 inline or subagent-driven. The plan runs with executing-plans in one session, as its header allows when the owner chooses inline execution. Applied in: Tasks 1–8.

---

### Task 1: Resolve the candidate references into a ledger

**Files:**
- Create: `specs/findings/ces-revision-drivers-stage-7-findings.md`
- Modify: `tests/review_document.py:15-35` (`PRIMARY_HOSTS`, only from open item 3's list)
- Test: `tests/test_review_document.py`

**Interfaces:**
- Produces: `FINDINGS_PATH: Path`, `read_findings() -> str` and `read_ledger() -> list[dict[str, str]]` in `tests/review_document.py`, the one table under `## Sources checked` in the findings file, with columns `Source`, `Link`, `Accessed`, `Outcome`, `Used in`. `LEDGER_OUTCOMES = ("read", "metadata only", "refused", "not found")`.

- [x] **Step 1: Write the failing tests**

```python
def test_findings_file_has_its_sections():
    assert headings(read_findings(), level=2) == [
        "Question",
        "Answer",
        "Sources checked",
        "Limits",
        "Measured cost",
    ]


def test_every_ledger_outcome_is_known():
    rows = read_ledger()
    assert rows
    assert list(rows[0]) == ["Source", "Link", "Accessed", "Outcome", "Used in"]
    for row in rows:
        assert row["Outcome"] in LEDGER_OUTCOMES, row["Source"]
        assert re.fullmatch(r"20\d\d-\d\d-\d\d", row["Accessed"]), row["Source"]
        if row["Outcome"] in {"read", "metadata only"}:
            assert len(links(row["Link"])) == 1, row["Source"]
```

- [x] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_review_document.py -k "findings_file or ledger" -v`
Expected: FAIL with an import error for `read_ledger`.

- [x] **Step 3: Add `FINDINGS_PATH`, `read_findings() -> str`, `read_ledger() -> list[dict[str, str]]` and `LEDGER_OUTCOMES` to `tests/review_document.py`**

`read_ledger` returns `tables(section(read_findings(), "Sources checked", level=2))[0]`.

- [x] **Step 4: Build the candidate list and resolve it**

Candidates: every work in the chatgpt draft's §5.1–5.6, the claude draft's §5, the gemini draft's §5, and every work named in the drafts' gap tables and literature-by-driver sections, deduplicated. Leave out the chatgpt draft's §5.7 and the other drafts' Bayesian-methods entries (Bitto and Frühwirth-Schnatter, Piironen and Vehtari), per open item 5. For each candidate: resolve journal metadata with OpenAlex `resolve_references` (batch) and open the doi.org record or the agency page. Record `read` only where the text or abstract was opened, else `metadata only`, by open item 8. Task 1 does not read every candidate in full: Tasks 3–6 upgrade a row to `read` when a paragraph cites one of its findings, and Task 8's metadata-only test enforces the rule. Treat every 2026-dated item as unresolved until its record opens. Fill `Used in` with `pending`. Task 8 fills it.

- [x] **Step 5: Write the findings skeleton**

Title `# Stage 7 findings: verified literature review`. `## Question` states O15 in one paragraph. `## Answer`, `## Limits` and `## Measured cost` hold `Written in Task 8.` `## Sources checked` holds one line on the outcomes, then the ledger table.

- [x] **Step 6: Settle the hosts — checkpoint**

From the ledger, list each `read` or `metadata only` source whose link is not primary and whose publisher is on open item 3's list. Add only those hosts to `PRIMARY_HOSTS`, each named in the comment above the tuple. Stop and report the additions and the count of each outcome to the owner before Task 2.

- [x] **Step 7: Run the tests and the format check**

Run: `uv run pytest tests/test_review_document.py -v && uv run ruff format --check`
Expected: all pass.

- [x] **Step 8: Commit**

```bash
git add specs/findings/ces-revision-drivers-stage-7-findings.md tests/review_document.py tests/test_review_document.py
git commit -m "Resolve the research drafts' references into the Stage 7 ledger"
```

### Task 2: The annotated bibliography

**Files:**
- Modify: `docs/ces-revisions-review.md:691-693`
- Test: `tests/test_review_document.py`

**Interfaces:**
- Consumes: `read_ledger()` (Task 1).
- Produces: `BIBLIOGRAPHY_GROUPS = ["Peer-reviewed", "Agency documentation", "Grey literature"]` and `bibliography_entries() -> dict[str, list[str]]` (group to bullet lines) in `tests/review_document.py`. `grey_links() -> set[str]`, the links of the grey-literature entries.

- [x] **Step 1: Write the failing tests, and drop `"Annotated bibliography"` from `STAGE_23_STUBS`**

```python
def test_bibliography_has_its_three_groups():
    body = section(read_review(), "Annotated bibliography", level=2)
    assert headings(body, level=3) == BIBLIOGRAPHY_GROUPS


def test_every_bibliography_entry_is_complete():
    for group, entries in bibliography_entries().items():
        assert entries, group
        for entry in entries:
            cited = links(entry)
            assert cited or "*unverified*" in entry, entry[:80]
            assert len(cited) <= 1, entry[:80]
            if cited:
                assert re.search(r"accessed 20\d\d-\d\d-\d\d", entry), entry[:80]


def test_only_grey_literature_links_outside_the_primary_hosts():
    for group in ["Peer-reviewed", "Agency documentation"]:
        urls = [url for entry in bibliography_entries()[group] for url in links(entry)]
        assert [url for url in urls if not is_primary(url)] == [], group
```

- [x] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_review_document.py -k bibliography -v`
Expected: FAIL: the section is a stub with no h3 headings.

- [x] **Step 3: Add the helpers, then write the section**

> Deviation: author first names, issue months and a blog name that no read source confirmed were cut from the entries. The final review added three entries (Clayton 1997, Copeland 2003 and the June 2003 *Economics Daily* article), so the bibliography lists 50.

Each entry is one bullet with one link, the same URL that the prose cites: full citation (authors, year, title, venue with volume, issue and pages where they exist), the link, `accessed <date>` from the ledger, then one sentence on its relevance to revision magnitude. Take entries only from ledger rows whose outcome is `read` or `metadata only`, grouped by open item 7. A short lead paragraph under the h2 states the three labels and the grey-literature rule of open item 6.

- [x] **Step 4: Run the review tests and the format check**

Run: `uv run pytest tests/test_review_document.py -v && uv run ruff format --check`
Expected: all pass.

- [x] **Step 5: Commit**

```bash
git add docs/ces-revisions-review.md tests/review_document.py tests/test_review_document.py
git commit -m "Write the review's annotated bibliography from the verified sources"
```

### Task 3: Literature scaffold and the two framing subsections

**Files:**
- Modify: `docs/ces-revisions-review.md:29-31`
- Test: `tests/test_review_document.py`

**Interfaces:**
- Consumes: `grey_links()` (Task 2).
- Produces: `LITERATURE_SUBSECTIONS`, `DRIVERS` (the middle six), `STAGE_TERMS`, `DRIVER_LEADS = ["Known.", "By revision stage.", "Open."]` in `tests/test_review_document.py`, and the helper `blocks(text: str) -> list[str]` (paragraphs and bullets, blank-line or bullet separated, stub lines excluded) in `tests/review_document.py`.

- [x] **Step 1: Write the failing tests, and drop `"Literature by driver"` from `STAGE_23_STUBS`**

```python
_LABEL = re.compile(r"\*(documented|supported|asserted|contested|not found)\*")


def literature() -> str:
    return section(read_review(), "Literature by driver", level=2)


def test_literature_has_its_subsections():
    assert headings(literature(), level=3) == LITERATURE_SUBSECTIONS


@pytest.mark.parametrize("title", LITERATURE_SUBSECTIONS)
def test_every_literature_block_is_labeled_and_cited(title):
    body = section(literature(), title, level=3)
    if body.strip().startswith("**Status:** stub"):
        return  # Task 8's test_no_stub_survives rejects any stub left at the end
    for block in blocks(body):
        assert _LABEL.search(block), (title, block[:80])
        assert links(block) or "*unverified*" in block, (title, block[:80])
        if set(links(block)) & grey_links():
            assert "*asserted*" in block, (title, block[:80])


@pytest.mark.parametrize("title", DRIVERS)
def test_every_driver_has_its_three_leads(title):
    body = section(literature(), title, level=3)
    if body.strip().startswith("**Status:** stub"):
        return
    leads = [b.split("**")[1] for b in body.split("\n\n") if b.strip().startswith("**")]
    assert leads == DRIVER_LEADS, (title, leads)
    by_stage = next(
        b for b in body.split("\n\n") if b.startswith("**By revision stage.**")
    )
    assert any(term in by_stage for term in STAGE_TERMS), title
    assert "](#gap-table)" in next(
        b for b in body.split("\n\n") if b.startswith("**Open.**")
    )


def test_literature_links_are_primary_or_grey():
    urls = links(literature())
    assert [u for u in urls if not is_primary(u) and u not in grey_links()] == []
    assert not re.search(r"\]\(\.\./specs/findings/", literature())
```

- [x] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_review_document.py -k literature -v`
Expected: FAIL: no h3 headings under the section.

- [x] **Step 3: Write the scaffold and the two framing subsections**

Replace the stub with a lead paragraph and the eight h3 headings. Under each of the six drivers put `**Status:** stub — Task <n> of plan 21 writes this subsection.` with n = 4 for Seasonality and Collection interval, 5 for BLS funding, Staffing, Sample design and Birth–death model. Write `Revision stages and sources`: define the four stages with the exact `STAGE_TERMS`, and the decomposition of a revision into sample (late reports, sample changes), seasonal (re-estimated factors), benchmark (QCEW level, birth–death) and reconstruction sources, which each driver subsection then refers to. Write `The general data-revision literature`: news and noise, rationality and real-time data sets, and where CES sits in that literature. Cite only bibliography entries.

- [x] **Step 4: Run the review tests and the format check**

Run: `uv run pytest tests/test_review_document.py -v && uv run ruff format --check`
Expected: all pass.

- [x] **Step 5: Commit**

```bash
git add docs/ces-revisions-review.md tests/review_document.py tests/test_review_document.py
git commit -m "Scaffold the literature by driver with its two framing subsections"
```

### Task 4: Seasonality and collection interval

**Files:**
- Modify: `docs/ces-revisions-review.md` (the two stub subsections)
- Test: `tests/test_review_document.py`

**Interfaces:**
- Consumes: `LITERATURE_SUBSECTIONS`, `blocks()` (Task 3).

- [x] **Step 1: Write the failing test**

```python
def test_first_closing_rule_is_cited_only_as_the_owners():
    body = section(literature(), "Collection interval", level=3)
    mentions = [b for b in blocks(body) if "first closing" in b and "week before" in b]
    assert mentions
    for block in mentions:
        assert "(owner, 2026-11-17)" in block, block[:80]
```

- [x] **Step 2: Run it to verify it fails**

Run: `uv run pytest tests/test_review_document.py -k first_closing_rule -v`
Expected: FAIL: the subsection is a stub, so `mentions` is empty.

- [x] **Step 3: Write `Seasonality` and `Collection interval`**

Each has its three lead paragraphs. Seasonality covers concurrent adjustment from 2003, the calendar regressors, the COVID-era treatment and the NSA/factor split of a seasonally adjusted revision. Collection interval covers the three closings, late reporting, collection versus response rates (pointing to the existing ruling by its anchor) and the window length. The owner's first-closing rule appears once, quoted as CLAUDE.md has it, with "(owner, 2026-11-17)" and labeled *not found* as a published source, consistent with the `collection_business_days` row. Add any newly cited source to the ledger and the bibliography first.

- [x] **Step 4: Run the review tests and the format check**

Run: `uv run pytest tests/test_review_document.py -v && uv run ruff format --check`
Expected: all pass.

- [x] **Step 5: Commit**

```bash
git add docs/ces-revisions-review.md tests/test_review_document.py specs/findings/ces-revision-drivers-stage-7-findings.md
git commit -m "Write the seasonality and collection-interval literature"
```

### Task 5: BLS funding, staffing, sample and net birth–death

**Files:**
- Modify: `docs/ces-revisions-review.md` (the four stub subsections)

**Interfaces:**
- Consumes: Task 3's tests, which now apply to these four subsections.

- [x] **Step 1: Write the four subsections**

> Deviation: Staffing cites the ASA 2025 report, a metadata-only grey source, as *asserted* and *unverified*, and the report joined the bibliography's grey group, because no read grey source makes a staffing claim.

Each has its three lead paragraphs. Link the inventory groups as `#sample` and `#net-birthdeath`, which stay the inventory's anchors. BLS funding: appropriations, sequestration, lapses (pointing to the 2018–19 and 2025 rulings), and the absence of any published study of funding and revision size, labeled *not found*. Staffing: the FTE concepts (pointing to the FTE ruling), grey-literature staffing claims as *asserted*. Sample design: the probability-sample redesign, coverage and RSE, the 2003 bundled break. Birth–death model: the model, its forecast error and the benchmark, quarterly forecasts from 2011, the 2024 and 2026 changes. Add any newly cited source to the ledger and the bibliography first.

- [x] **Step 2: Run the review tests and the format check**

Run: `uv run pytest tests/test_review_document.py -v && uv run ruff format --check`
Expected: all pass, with the per-block and lead tests now checking the four subsections.

- [x] **Step 3: Commit**

```bash
git add docs/ces-revisions-review.md specs/findings/ces-revision-drivers-stage-7-findings.md
git commit -m "Write the funding, staffing, sample and birth-death literature"
```

### Task 6: The gap table

**Files:**
- Modify: `docs/ces-revisions-review.md:33-35`
- Test: `tests/test_review_document.py`

**Interfaces:**
- Consumes: `grey_links()` (Task 2), `PLACEHOLDER_CELLS`.
- Produces: `GAP_COLUMNS` in `tests/test_review_document.py`. `STAGE_23_STUBS` and its test are deleted here, the last section's task.

- [x] **Step 1: Write the failing tests, and delete `STAGE_23_STUBS` and `test_literature_sections_are_stubs_that_stage_23_writes`**

```python
def gap_rows() -> list[dict[str, str]]:
    found = tables(section(read_review(), "Gap table", level=2))
    assert len(found) == 1
    return found[0]


def test_gap_table_has_its_columns_and_no_placeholder():
    rows = gap_rows()
    assert len(rows) >= 12
    assert list(rows[0]) == GAP_COLUMNS
    for row in rows:
        assert not [
            c for c, v in row.items() if v.strip("*_ ").lower() in PLACEHOLDER_CELLS
        ]
        assert re.match(r"(High|Medium|Low)\b", row["Feasibility from public sources"])
        closest = row["Closest existing work"]
        assert (
            links(closest)
            or re.search(r"\]\(\.\./specs/findings/", closest)
            or "*not found*" in closest
        )


def test_project_findings_are_labeled_and_only_in_the_gap_table():
    for row in gap_rows():
        for cell in row.values():
            if "../specs/findings/" in cell:
                assert "this project's unpublished result" in cell, cell[:80]
    text = read_review()
    outside = text.replace(section(text, "Gap table", level=2), "")
    assert "../specs/findings/" not in outside


def test_gap_links_are_primary_or_grey():
    urls = links(section(read_review(), "Gap table", level=2))
    assert [u for u in urls if not is_primary(u) and u not in grey_links()] == []
    for row in gap_rows():
        for cell in row.values():
            if set(links(cell)) & grey_links():
                assert "*asserted*" in cell, cell[:80]
```

- [x] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_review_document.py -k gap -v`
Expected: FAIL: the section holds no table.

- [x] **Step 3: Write the table**

One lead paragraph on where the rows come from (open item 9). One row per merged open question. The closest-work cell cites bibliography entries, adds a labeled findings link where this project has measured the question (Stages 1–6, 9, 11 and `specs/findings/exploratory-interactions.md`), or says *not found*. Feasibility opens with High, Medium or Low, then one clause on why.

- [x] **Step 4: Run the review tests and the format check**

Run: `uv run pytest tests/test_review_document.py -v && uv run ruff format --check`
Expected: all pass.

- [x] **Step 5: Commit**

```bash
git add docs/ces-revisions-review.md tests/test_review_document.py specs/findings/ces-revision-drivers-stage-7-findings.md
git commit -m "Write the review's gap table and retire the Stage 23 stub test"
```

### Task 7: The 2011 birth–death row

**Files:**
- Modify: `docs/ces-revisions-review.md:7` (one clause in the evidence-labels paragraph), `:77` (the `birth_death_forecast_vs_realized` row's Hand-build constraint cell only)
- Test: `tests/test_review_document.py`

**Interfaces:**
- Consumes: `section`, `tables` (existing).

- [x] **Step 1: Write the failing test**

```python
def test_2011_birth_death_row_states_both_figures():
    inventory = section(read_review(), "Data-availability inventory", level=2)
    (table,) = tables(section(inventory, "Net birth–death", level=3))
    row = next(r for r in table if r["Series"] == "`birth_death_forecast_vs_realized`")
    cell = row["Hand-build constraint"]
    for text in ["12,000 below", "437", "427", "*contested*", "O13"]:
        assert text in cell, text
    assert row["Evidence"] == "*documented*"
```

- [x] **Step 2: Run it to verify it fails**

Run: `uv run pytest tests/test_review_document.py -k 2011_birth_death -v`
Expected: FAIL on `437`.

- [x] **Step 3: Edit the cell**

After "12,000 below for 2011", add that the same article's Exhibit 6 gives actual 437 against forecast 427, 10,000 above, so the 2011 figure is *contested*, and that O13's data (`data/annual/raw/manual/birth-death-annual-cells.csv`) fit Exhibit 6's +10. Keep the cell free of unescaped `|`. In the evidence-labels paragraph, after "is marked *not found* where it appears", add that a value two parts of one primary source state differently is marked *contested* where it appears. Leave the "Unverified rows" summary bullet unchanged: it counts *not found* values only.

- [x] **Step 4: Run the review tests and the format check**

Run: `uv run pytest tests/test_review_document.py -v && uv run ruff format --check`
Expected: all pass, `test_birth_death_sample_and_macro_inventory` included.

- [x] **Step 5: Commit**

```bash
git add docs/ces-revisions-review.md tests/test_review_document.py
git commit -m "State both 2011 birth-death figures in the review row"
```

### Task 8: Close the review and write the findings

**Files:**
- Modify: `docs/ces-revisions-review.md:1-3` (title and opening paragraph), `:15-27` (two summary bullets)
- Modify: `specs/findings/ces-revision-drivers-stage-7-findings.md`
- Test: `tests/test_review_document.py`

**Interfaces:**
- Consumes: `bibliography_entries()`, `read_ledger()`, `literature()`, `gap_rows()`.

- [x] **Step 1: Write the failing tests**

```python
def test_no_stub_survives():
    assert "**Status:** stub" not in read_review()


def test_bibliography_is_exactly_the_cited_set():
    cited = set(links(literature())) | set(
        links(section(read_review(), "Gap table", level=2))
    )
    listed = {
        url
        for entries in bibliography_entries().values()
        for e in entries
        for url in links(e)
    }
    assert cited - listed == set()
    assert listed - cited == set()


def test_every_bibliography_link_is_in_the_ledger():
    ledger = {
        url
        for row in read_ledger()
        if row["Outcome"] in {"read", "metadata only"}
        for url in links(row["Link"])
    }
    listed = {
        url
        for entries in bibliography_entries().values()
        for e in entries
        for url in links(e)
    }
    assert listed - ledger == set()
    assert all(row["Used in"] != "pending" for row in read_ledger())


def test_metadata_only_sources_back_only_unverified_claims():
    thin = {
        url
        for row in read_ledger()
        if row["Outcome"] == "metadata only"
        for url in links(row["Link"])
    }
    prose = blocks(literature()) + [r["Closest existing work"] for r in gap_rows()]
    for block in prose:
        if thin & set(links(block)):
            assert "*unverified*" in block, block[:80]
```

- [x] **Step 2: Run them to verify they fail**

Run: `uv run pytest tests/test_review_document.py -k "stub_survives or cited_set or ledger or metadata_only" -v`
Expected: FAIL wherever the earlier tasks left an uncited entry or a `pending` cell. If all pass already, note that in the commit.

- [x] **Step 3: Close the review**

> Deviation: each `Used in` cell names every review section that cites the source, the inventory and rulings included, so 8 metadata-only rows read as cited by those earlier sections. The final review added the TED 2003 and NAICS rows and found the Copeland 2003 companion paper at BLS, so the ledger holds 111 rows.

Drop uncited bibliography entries. Fill each ledger row's `Used in` with the sections that cite it, or `not cited` with the reason. Rename the title to cover the literature review, change the opening paragraph's "completes" to say Stage 7 completed the three sections, and add two summary bullets, each linking its section (`#literature-by-driver`, `#gap-table`).

- [x] **Step 4: Write the findings prose**

`## Answer`: what the literature establishes per driver in one line each, and which gaps no published work answers. `## Limits`: the per-paragraph test bar, the metadata-only sources, refused hosts, and the closed bibliography's exclusions. `## Measured cost`: sessions used (this plan's execution session and the planning session) and the count of sources by outcome.

- [x] **Step 5: Run the full review tests and the format check**

Run: `uv run pytest tests/test_review_document.py -v && uv run ruff format --check && uv run pytest -m "not slow and not network"`
Expected: all pass.

- [x] **Step 6: Commit**

```bash
git add docs/ces-revisions-review.md tests/test_review_document.py specs/findings/ces-revision-drivers-stage-7-findings.md
git commit -m "Close the literature review and record the Stage 7 findings"
```

## Handoff to later stages

- **Stage 8 (Report)** consumes the finished `docs/ces-revisions-review.md`: the literature by driver (eight h3 subsections), the gap table (17 rows), and the annotated bibliography (50 entries in three groups), beside `specs/findings/ces-revision-drivers-stage-7-findings.md` (Answer, the 111-row sources-checked ledger, Limits, Measured cost). It is shipped as the roadmap's Produces states. Traps:
  - The ledger table is hand-maintained from here on. The script that generated it lived in the git-ignored plan workspace, which is deleted at completion. `tests/test_review_document.py` holds the review to it: the bibliography must equal the links that the literature and gap table cite, every bibliography link must be a `read` or `metadata only` ledger row, and no `Used in` cell may read `pending`. A new citation therefore needs a bibliography entry, a ledger row and a `Used in` update together.
  - The gap table links this project's findings files only beside the label "this project's unpublished result", and the literature section may link none (`test_project_findings_are_labeled_and_only_in_the_gap_table`). If the report publishes those results, that label and test are the report's to change.
  - The summary bullets' counts (17 gap rows, 8 with project findings) and every figure in the literature prose are hand-written. No generator or test checks them, so recheck them by hand after any edit.
  - The window to first closing is cited only as the owner's rule (owner, 2026-11-17), and no source is named for it (`test_first_closing_rule_is_cited_only_as_the_owners`).

