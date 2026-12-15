"""docs/ces-revisions-review.md, the Req 20 finding: structure, conventions, and evidence."""

import re
import subprocess
import sys

import pytest
from archive_inventory import (
    CAPTURES_PATH,
    FILE_TYPES,
    FIRST_REFERENCE_MONTH,
    INVENTORY_COLUMNS,
    INVENTORY_PATH,
    STATUSES,
    VINTAGES_PATH,
    capture_from_row,
    generated_block,
    inventory_rows,
    next_month,
    quoted_figures,
    read_csv,
    render_blocks,
    render_figures,
    vintages_from_rows,
)
from review_document import (
    BIBLIOGRAPHY_GROUPS,
    EVIDENCE_LABELS,
    LEDGER_OUTCOMES,
    REVIEW_PATH,
    bibliography_entries,
    blocks,
    github_anchor,
    grey_links,
    headings,
    is_primary,
    links,
    outside_fences,
    read_findings,
    read_ledger,
    read_review,
    section,
    tables,
)

SECTIONS = [
    "Evidence labels and citations",
    "Summary of findings",
    "Literature by driver",
    "Gap table",
    "Data-availability inventory",
    "Seasonal-adjustment archive inventory",
    "Draft disagreements resolved",
    "Annotated bibliography",
]
GAP_COLUMNS = [
    "Question",
    "Closest existing work",
    "Why it falls short",
    "Data needed",
    "Feasibility from public sources",
]
LITERATURE_SUBSECTIONS = [
    "Revision stages and sources",
    "Seasonality",
    "Collection interval",
    "BLS funding",
    "Sample design",
    "Staffing",
    "Birth–death model",
    "The general data-revision literature",
]
DRIVERS = LITERATURE_SUBSECTIONS[1:-1]
STAGE_TERMS = [
    "first to second print",
    "second to third print",
    "third print to benchmark",
    "wedge-back",
]
DRIVER_LEADS = ["Known.", "By revision stage.", "Open."]

# Every series Req 3 names, grouped as Req 3 groups them. Calendar-predicted and residual C1 are
# derived in roadmap Stage 12 from rows here, so they are not series of their own.
REQ3_SERIES = {
    "Collection window": [
        "collection_business_days",
        "federal_holiday",
        "nonstandard_release",
        "appropriations_lapse",
        "CEU00000000C1",
        "CEU00000000C2",
        "CEU00000000C3",
        "CEU05000000RR",
    ],
    "Seasonal": [
        "four_five_week_interval",
        "easter_labor_day",
        "outlier_flags",
        "specification_regime",
        "covid_interventions",
    ],
    "Net birth–death": ["birth_death_forecast", "birth_death_forecast_vs_realized"],
    "Sample": ["linked_coverage", "relative_standard_error"],
    "Institutional": [
        "budget_authority",
        "budget_deflator",
        "fte",
        "opm_headcount",
        "ces_workyears",
        "cr_days",
        "cr_extensions",
        "full_year_cr",
        "shutdown_bls_closed",
        "shutdown_collection_stopped",
        "shutdown_release_delayed",
        "shutdown_window_extended",
    ],
    "Party composition": ["house_majority", "senate_majority"],
    "Macro and tail controls": [
        "recession_dates",
        "ui_claims",
        "strikes",
        "severe_weather",
    ],
}

INVENTORY_TABLE_COLUMNS = [
    "Series",
    "Vintage coverage",
    "Frequency",
    "Earliest date",
    "Access route",
    "Hand-build constraint",
    "First-publication lag",
    "Evidence",
    "Citation",
]
PLACEHOLDER_CELLS = {"", "-", "—", "?", "n/a", "tbd", "todo"}

RULINGS = [
    "Collection rate versus response rate",
    "The December 2018 to January 2019 lapse in appropriations",
    "Whether the 2025 program cuts reached CES",
    "FTE concepts: authorized versus actual, and FTE versus headcount",
    "The 2024 and 2025 preliminary and final benchmark revisions",
]
RULING_PARAGRAPHS = [
    "Drafts.",
    "Primary sources.",
    "Ruling.",
    "Evidence:",
    "Consequence.",
]
_DRAFT_LOCATOR = re.compile(r"\((chatgpt|claude|gemini) §")

ARCHIVE_SUBSECTIONS = [
    "What BLS publishes",
    "Method",
    "Findings",
    "Coverage by year",
    "Per-vintage inventory",
    "Unrounded NSA inputs",
    "Consequences for later stages",
]

# CLAUDE.md's GitHub-rendering conventions, as patterns that must not occur outside code fences.
CONVENTION_BREAKS = {
    "$$ display math": re.compile(r"\$\$"),
    r"\( or \) math": re.compile(r"\\[()]"),
    r"\[ or \] math": re.compile(r"\\[\[\]]"),
    "bare dollar sign: write \\$ or $`…`$": re.compile(r"(?<![\\`])\$(?!`)"),
    "two trailing spaces: write a trailing backslash": re.compile(
        r" {2,}$", re.MULTILINE
    ),
    "bold-only line: write a heading": re.compile(r"^\*\*[^*]+\*\*$", re.MULTILINE),
    "setext underline": re.compile(
        r"^(?![ \t]*\|)[^\n]*\S[^\n]*\n[ \t]*(?:=+|-+)[ \t]*$", re.MULTILINE
    ),
}


# --- Task 1: skeleton and conventions ------------------------------------------------------


def test_top_level_sections_appear_in_order():
    assert headings(read_review(), level=2) == SECTIONS


def test_inventory_groups_are_the_req_3_groups():
    body = section(read_review(), "Data-availability inventory", level=2)
    assert headings(body, level=3) == list(REQ3_SERIES)


def test_rulings_are_the_five_named_by_req_20():
    body = section(read_review(), "Draft disagreements resolved", level=2)
    assert headings(body, level=3) == RULINGS


@pytest.mark.parametrize("name", list(CONVENTION_BREAKS))
def test_review_follows_the_github_markdown_conventions(name):
    text = outside_fences(read_review())
    found = [
        text[max(0, m.start() - 40) : m.end() + 40]
        for m in CONVENTION_BREAKS[name].finditer(text)
    ]
    assert not found, found[:3]


def test_ruff_format_accepts_the_review():
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "format", "--check", str(REVIEW_PATH)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


# --- Task 4: seasonal-adjustment archive inventory -----------------------------------------


def archive_rows() -> list[dict[str, str]]:
    return read_csv(INVENTORY_PATH)


def test_archive_section_has_its_subsections():
    body = section(read_review(), "Seasonal-adjustment archive inventory", level=2)
    assert headings(body, level=3) == ARCHIVE_SUBSECTIONS


def test_archive_inventory_has_one_row_per_reference_month_from_may_2003():
    rows = archive_rows()
    expected, month = [], FIRST_REFERENCE_MONTH
    while len(expected) < len(rows):
        expected.append(f"{month:%Y-%m}")
        month = next_month(month)
    assert [row["reference_month"] for row in rows] == expected
    assert list(rows[0]) == INVENTORY_COLUMNS
    assert {row[file_type] for row in rows for file_type in FILE_TYPES} <= set(STATUSES)
    assert {row["unrounded_nsa_inputs"] for row in rows} <= {
        "not_published",
        "no_release",
    }


def test_archive_inventory_is_derived_from_the_committed_evidence():
    vintages = vintages_from_rows(read_csv(VINTAGES_PATH))
    captures = [capture_from_row(row) for row in read_csv(CAPTURES_PATH)]
    assert inventory_rows(vintages, captures) == archive_rows()


def test_no_copy_of_a_seasonal_adjustment_zip_holds_an_unexplained_file():
    captures = read_csv(CAPTURES_PATH)
    assert [row["url"] for row in captures if row["unexpected"]] == []


@pytest.mark.parametrize(
    "name", ["archive-findings", "archive-coverage", "archive-vintages"]
)
def test_archive_tables_in_the_review_match_the_inventory(name):
    assert generated_block(read_review(), name) == render_blocks(archive_rows())[name]


def test_the_review_quotes_every_inventory_figure_and_keeps_each_current():
    figures = render_figures(archive_rows())
    quoted = quoted_figures(read_review())
    assert {name for name, _ in quoted} == set(figures)
    assert [(name, text) for name, text in quoted if text != figures[name]] == []


def test_archive_section_cites_primary_sources_only():
    urls = links(
        section(read_review(), "Seasonal-adjustment archive inventory", level=2)
    )
    assert urls
    assert [url for url in urls if not is_primary(url)] == []


# --- Tasks 5 to 7: data-availability inventory and rulings ---------------------------------


def check_inventory_group(group: str) -> None:
    inventory = section(read_review(), "Data-availability inventory", level=2)
    found = tables(section(inventory, group, level=3))
    assert len(found) == 1, f"{group}: expected one table, found {len(found)}"
    table = found[0]
    assert list(table[0]) == INVENTORY_TABLE_COLUMNS, group
    assert [row["Series"].strip("`") for row in table] == REQ3_SERIES[group]
    for row in table:
        series = row["Series"]
        placeholders = [
            column
            for column, cell in row.items()
            if cell.strip("*_ ").lower() in PLACEHOLDER_CELLS
        ]
        assert not placeholders, (series, placeholders)
        assert row["Evidence"].strip("*_ ") in EVIDENCE_LABELS, series
        cited = links(row["Citation"])
        verified = bool(cited) and all(is_primary(url) for url in cited)
        assert verified or row["Citation"] == "*unverified*", (series, row["Citation"])


def check_ruling(title: str) -> None:
    rulings = section(read_review(), "Draft disagreements resolved", level=2)
    body = section(rulings, title, level=3)
    blocks = [block.strip() for block in body.split("\n\n") if block.strip()]
    paragraphs = {
        block.split("**")[1]: block for block in blocks if block.startswith("**")
    }
    assert list(paragraphs) == RULING_PARAGRAPHS, (title, list(paragraphs))
    assert set(_DRAFT_LOCATOR.findall(paragraphs["Drafts."])) == {
        "chatgpt",
        "claude",
        "gemini",
    }
    _, *bullets = paragraphs["Primary sources."].splitlines()
    assert bullets, title
    assert [bullet for bullet in bullets if not links(bullet)] == [], title
    sources = links(paragraphs["Primary sources."])
    assert [url for url in sources if not is_primary(url)] == [], title
    label = paragraphs["Evidence:"].removeprefix("**Evidence:**").strip(" .*_")
    assert label in EVIDENCE_LABELS, (title, label)


def test_collection_window_and_seasonal_inventory():
    check_inventory_group("Collection window")
    check_inventory_group("Seasonal")


def test_ruling_on_collection_rate_versus_response_rate():
    check_ruling("Collection rate versus response rate")


def test_birth_death_sample_and_macro_inventory():
    check_inventory_group("Net birth–death")
    check_inventory_group("Sample")
    check_inventory_group("Macro and tail controls")


def test_ruling_on_the_2025_program_cuts():
    check_ruling("Whether the 2025 program cuts reached CES")


def test_ruling_on_the_2024_and_2025_benchmark_revisions():
    check_ruling("The 2024 and 2025 preliminary and final benchmark revisions")


def test_institutional_and_party_inventory():
    check_inventory_group("Institutional")
    check_inventory_group("Party composition")


def test_ruling_on_the_2018_to_2019_lapse():
    check_ruling("The December 2018 to January 2019 lapse in appropriations")


def test_ruling_on_fte_concepts():
    check_ruling("FTE concepts: authorized versus actual, and FTE versus headcount")


# --- Task 8: summary and completion --------------------------------------------------------


def test_no_section_is_left_in_progress():
    assert "**Status:** in progress" not in read_review()


def test_every_summary_finding_links_its_evidence():
    body = section(read_review(), "Summary of findings", level=2)
    bullets = [line for line in body.splitlines() if line.startswith("- ")]
    assert len(bullets) >= 9
    for bullet in bullets:
        assert re.search(r"\]\((?:#[\w-]+|https?://[^)\s]+)\)", bullet), bullet


def test_internal_links_resolve_to_headings():
    text = read_review()
    anchors = {
        github_anchor(title)
        for level in range(1, 7)
        for title in headings(text, level=level)
    }
    targets = set(re.findall(r"\]\(#([\w-]+)\)", text))
    assert targets <= anchors, sorted(targets - anchors)


def test_relative_links_resolve_to_files():
    targets = set(re.findall(r"\]\((?!https?://|#)([^)\s]+)\)", read_review()))
    assert targets
    missing = [
        target for target in targets if not (REVIEW_PATH.parent / target).exists()
    ]
    assert missing == [], missing


@pytest.mark.parametrize(
    "marker", ["YYYY-MM-DD", "PRECISION", "CHANNEL-B", r"\bSteps? \d"]
)
def test_no_parameterized_marker_survives(marker):
    text = read_review()
    found = [
        text[max(0, m.start() - 40) : m.end() + 40] for m in re.finditer(marker, text)
    ]
    assert not found, found[:3]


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


def test_first_closing_rule_is_cited_only_as_the_owners():
    body = section(literature(), "Collection interval", level=3)
    mentions = [b for b in blocks(body) if "first closing" in b and "week before" in b]
    assert mentions
    for block in mentions:
        assert "(owner, 2026-11-17)" in block, block[:80]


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


def test_2011_birth_death_row_states_both_figures():
    inventory = section(read_review(), "Data-availability inventory", level=2)
    (table,) = tables(section(inventory, "Net birth–death", level=3))
    row = next(r for r in table if r["Series"] == "`birth_death_forecast_vs_realized`")
    cell = row["Hand-build constraint"]
    for text in ["12,000 below", "437", "427", "*contested*", "O13"]:
        assert text in cell, text
    assert row["Evidence"] == "*documented*"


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
