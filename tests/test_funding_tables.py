"""Tests for the O11 readers of BLS funding and staffing sources."""

from __future__ import annotations

import csv
import re
from datetime import date
from pathlib import Path

import polars as pl
import pytest

from ces_revisions.annual import raw
from ces_revisions.annual.funding_tables import (
    FUNDING_TABLE,
    RULING_KINDS,
    accepts,
    actual_fte_year,
    basis_markers,
    one_time_amount,
    read_funding_table,
    summary_table,
    unlisted_lines,
)


def _block(*lines: str) -> str:
    return "\n".join(lines)


def _committed(name: str) -> str:
    return (raw.RAW_DIR / "dol" / name).read_text()


def test_reads_the_fy2024_cbj_first_column():
    table = summary_table(_committed("cbj-2024-v3-01.txt"))
    assert table.years == (2022, 2023, 2024)
    assert table.cell("Total") == (1951, 687952)
    assert table.cell("General Funds", parent="Total") == (1951, 619952)
    assert table.cell("Unemployment Trust Funds", parent="Total") == (0, 68000)
    assert table.cell("Headquarters Relocation") == (0, 28470)
    assert "NOTE: FY 2022 reflects actual FTE." in table.notes


def test_reads_dollar_amounts_and_a_later_column():
    table = summary_table(_committed("cbj-2027-v3-01.txt"))
    assert table.years[:2] == (2025, 2026)
    assert table.cell("Total") == (2019, 703952)
    assert table.cell("Total", column=1) == (1773, 708500)
    assert table.cell("General Funds", parent="Total") == (2019, 635952)
    assert table.cell("Labor Market Information") == (0, 68000)
    (line,) = [
        line
        for line in table.lines
        if line.label == "Employment and Unemployment Statistics"
    ]
    assert line.values[-2:] == (-6, -21603)


def _activities(name: str) -> list[str]:
    table = summary_table(_committed(name))
    return [
        line.label
        for line in table.lines
        if line.parent == line.label and line.label != "Total"
    ]


def test_activity_labels_of_the_committed_cbjs():
    assert _activities("cbj-2024-v3-01.txt") == [
        "Labor Force Statistics",
        "Prices and Cost of Living",
        "Compensation and Working Conditions",
        "Productivity and Technology",
        "Executive Direction and Staff Services",
        "Headquarters Relocation",
    ]
    assert _activities("cbj-2027-v3-01.txt") == [
        "Employment and Unemployment Statistics",
        "Labor Market Information",
        "Prices and Cost of Living",
        "Compensation and Working Conditions",
        "Productivity and Technology",
        "Executive Direction and Staff Services",
    ]


def test_a_contents_line_alone_is_no_summary_table():
    text = "Summary Budget Authority and FTE by Activity ........ 5\n"
    with pytest.raises(ValueError, match="no summary table"):
        summary_table(text)


def test_totals_of_other_tables_stay_outside_the_block():
    text = _block(
        "Total Change   2,023   +$697,952",
        "   SUMMARY BUDGET AUTHORITY AND FTE BY ACTIVITY",
        "          FY 2030 Enacted   FY 2031 Request",
        "Statistics          10   $100    11   $110",
        " General Funds      10   $100    11   $110",
        "Total               10   $100    11   $110",
        " General Funds      10   $100    11   $110",
        "                BLS - 6",
        "Total   9   9",
    )
    table = summary_table(text)
    assert table.cell("Total") == (10, 100)
    assert table.years == (2030, 2031)


def test_a_footnote_marker_is_split_from_its_label():
    text = _block(
        "SUMMARY BUDGET AUTHORITY AND FTE BY ACTIVITY",
        "      FY 2030 Enacted",
        "Total 1/     2,000    $600,000",
    )
    (line,) = summary_table(text).lines
    assert line.label == "Total"
    assert line.marker == "1/"
    assert line.values == (2000, 600000)


def test_an_ambiguous_label_is_refused():
    table = summary_table(_committed("cbj-2024-v3-01.txt"))
    with pytest.raises(KeyError, match="General Funds"):
        table.cell("General Funds")


def test_the_heading_must_be_in_capitals():
    text = _block(
        "Summary Budget Authority and FTE by Activity",
        "      FY 2030 Enacted",
        "Total     2,000    $600,000",
    )
    with pytest.raises(ValueError, match="no summary table"):
        summary_table(text)


def test_a_block_without_a_total_line_is_refused():
    text = _block(
        "SUMMARY BUDGET AUTHORITY AND FTE BY ACTIVITY",
        "      FY 2030 Enacted",
        "Statistics     2,000    $600,000",
    )
    with pytest.raises(ValueError, match="no Total line"):
        summary_table(text)


def test_a_line_ending_in_one_number_is_a_note():
    text = _block(
        "SUMMARY BUDGET AUTHORITY AND FTE BY ACTIVITY",
        "      FY 2030 Enacted",
        "Total     2,000    $600,000",
        "   See footnote 3",
    )
    table = summary_table(text)
    assert [line.label for line in table.lines] == ["Total"]
    assert table.notes == ("See footnote 3",)


def test_an_unknown_label_is_refused():
    table = summary_table(_committed("cbj-2024-v3-01.txt"))
    with pytest.raises(KeyError, match="Working Capital Fund"):
        table.cell("Working Capital Fund")


def test_a_fund_line_belongs_to_the_activity_above_it():
    table = summary_table(_committed("cbj-2027-v3-01.txt"))
    assert table.cell(
        "Unemployment Trust Funds", parent="Labor Market Information"
    ) == (
        0,
        68000,
    )
    assert table.cell("General Funds", parent="Prices and Cost of Living") == (
        951,
        244436,
    )


def _table(*lines: str):
    return summary_table(_block("SUMMARY BUDGET AUTHORITY AND FTE BY ACTIVITY", *lines))


FY2024 = "cbj-2024-v3-01.txt"
FY2027 = "cbj-2027-v3-01.txt"


def test_unlisted_lines_name_an_unknown_activity():
    table = _table(
        "      FY 2030 Enacted",
        "Labor Force Statistics     500   $300,000",
        "  General Funds            500   $300,000",
        "Working Capital Fund        10     $5,000",
        "  General Funds             10     $5,000",
        "Total                      510   $305,000",
        "  General Funds            510   $305,000",
    )
    assert unlisted_lines(table) == ("Working Capital Fund",)
    assert unlisted_lines(summary_table(_committed(FY2024))) == ()
    assert unlisted_lines(summary_table(_committed(FY2027))) == ()


def test_actual_fte_year_reads_the_note():
    rows = ("      FY 2030 Enacted", "Total     2,000    $600,000")
    assert actual_fte_year(_table(*rows, "NOTE: FY 2021 reflects actual FTE.")) == 2021
    assert actual_fte_year(_table(*rows, "NOTE:  fy 2022 Reflects Actual FTE")) == 2022
    assert actual_fte_year(_table(*rows, "See footnote 3")) is None
    assert actual_fte_year(summary_table(_committed(FY2024))) == 2022


def test_basis_markers_find_a_marker_and_a_comparable_heading():
    assert basis_markers(
        _table("      FY 2030 Enacted", "Total 1/    2,000    $600,000")
    ) == ("1/",)
    assert basis_markers(
        _table("   FY 2022 Comparable  ", "Total    2,000    $600,000")
    ) == ("FY 2022 Comparable",)
    assert basis_markers(
        _table("   FY 2022 RESTATED", "Total    2,000    $600,000")
    ) == ("FY 2022 RESTATED",)
    assert basis_markers(summary_table(_committed(FY2024))) == ()
    assert basis_markers(summary_table(_committed(FY2027))) == ()


def test_one_time_amount_sums_the_one_time_lines():
    fy2024 = summary_table(_committed(FY2024))
    assert one_time_amount(fy2024, 0) == 28470
    assert one_time_amount(fy2024, 1) == 0
    assert one_time_amount(summary_table(_committed(FY2027)), 0) == 0


def test_a_ruling_counts_only_for_its_own_kind():
    ruling = "definition_break: keep as published (owner, 2026-11-20)"
    assert accepts(ruling, "definition_break")
    assert not accepts(ruling, "fte_concept")
    assert not accepts("definition_break: keep as published", "definition_break")
    assert not accepts("", "definition_break")
    assert not accepts(None, "definition_break")


HEADER = (
    "fiscal_year,series,value,unit,concept,reference_date,"
    "source_file,source_locator,note,owner_ruling"
)
GOOD = "2022,fte_actual,1951,FTE,actual FTE,,dol/cbj-2024-v3-01.pdf,x,,"


@pytest.mark.parametrize(
    "rows",
    [
        [GOOD, GOOD, GOOD.replace("2022,", "2023,", 1)],
        [GOOD.replace("fte_actual", "fte_guess")],
        [GOOD.replace(",FTE,", ",persons,")],
        [GOOD.replace(",actual FTE,", ",planned FTE,")],
    ],
    ids=["repeated", "unknown-series", "wrong-unit", "wrong-concept"],
)
def test_read_funding_table_refuses_bad_rows(tmp_path: Path, rows: list[str]):
    table = tmp_path / "manual" / "bls-funding-staffing.csv"
    table.parent.mkdir()
    table.write_text(_block(HEADER, *rows) + "\n")
    with pytest.raises(ValueError):
        read_funding_table(tmp_path)


def test_read_funding_table_types_and_sorts_its_rows(tmp_path: Path):
    table = tmp_path / "manual" / "bls-funding-staffing.csv"
    table.parent.mkdir()
    later = GOOD.replace("2022,", "2023,", 1)
    table.write_text(_block(HEADER, later, GOOD) + "\n")
    frame = read_funding_table(tmp_path)
    assert frame["fiscal_year"].to_list() == [2022, 2023]
    assert frame.schema["value"] == pl.Int64
    assert frame.schema["reference_date"] == pl.Date


@pytest.mark.parametrize(
    ("name", "label"),
    [
        ("cbj-2011-v3-01.txt", "Compensation and Working Conditions"),
        ("cbj-2013-v3-01.txt", "Executive Direction and Staff Services"),
    ],
)
def test_a_wrapped_activity_label_is_one_line(name: str, label: str):
    table = summary_table(_committed(name))
    assert unlisted_lines(table) == ()
    assert table.cell(label)[0] > 0


def test_column_years_without_fy_are_read():
    assert summary_table(_committed("cbj-2016-v3-01.txt")).years == (2014, 2015, 2016)


BUDGET = (
    "budget_authority_total",
    "budget_authority_general_funds",
    "budget_authority_trust_funds",
    "budget_authority_one_time",
)
FUND_LINE = {
    "budget_authority_general_funds": "General Funds",
    "budget_authority_trust_funds": "Unemployment Trust Funds",
}
BRIEF_YEARS = range(2009, 2017)


def _keyed() -> pl.DataFrame:
    return read_funding_table()


def _cbj(row: dict) -> tuple[str, int]:
    """The committed text of a CBJ row's source, and the row's column in it."""
    cbj_year = int(row["source_file"].removeprefix("dol/cbj-")[:4])
    return row["source_file"].removesuffix(".pdf") + ".txt", row["fiscal_year"] - (
        cbj_year - 2
    )


def _summary(row: dict):
    text, column = _cbj(row)
    return summary_table((raw.RAW_DIR / text).read_text()), column


def test_one_row_per_year_and_series():
    keyed = _keyed()
    years = {
        series: keyed.filter(pl.col("series") == series)["fiscal_year"].to_list()
        for series in keyed["series"].unique()
    }
    for series in BUDGET:
        assert years[series] == list(range(2009, 2027)), series
    assert years["fte_actual"] == list(range(2009, 2026))
    assert years["fte_plan"] == [2026]
    assert years["brief_fte_actual"] == list(BRIEF_YEARS)
    assert "opm_headcount" not in years  # OPM left out (Task 4)
    assert keyed.height == 72 + 17 + 1 + 8


def test_cbj_values_tie_to_their_summary_table():
    for row in (
        _keyed()
        .filter(pl.col("source_file").str.starts_with("dol/cbj-"))
        .iter_rows(named=True)
    ):
        table, column = _summary(row)
        where = f"{row['series']} {row['fiscal_year']}"
        assert table.years[column] == row["fiscal_year"], where
        fte, amount = table.cell("Total", column=column)
        if row["series"] in ("fte_actual", "fte_plan"):
            assert row["value"] == fte, where
        elif row["series"] == "budget_authority_total":
            assert row["value"] == amount, where
        elif row["series"] in FUND_LINE:
            line = FUND_LINE[row["series"]]
            assert row["value"] == table.cell(line, parent="Total", column=column)[1]
        else:
            assert row["value"] == one_time_amount(table, column), where


def test_general_and_trust_funds_add_to_the_total():
    keyed = _keyed()
    for year in range(2009, 2027):
        values = {
            row["series"]: row["value"]
            for row in keyed.filter(pl.col("fiscal_year") == year).iter_rows(named=True)
        }
        assert (
            values["budget_authority_general_funds"]
            + values["budget_authority_trust_funds"]
            == values["budget_authority_total"]
        ), year


def test_every_activity_line_is_listed():
    sources = _keyed().filter(pl.col("source_file").str.starts_with("dol/cbj-"))
    for source in sorted(set(sources["source_file"])):
        text = source.removesuffix(".pdf") + ".txt"
        lines = unlisted_lines(summary_table((raw.RAW_DIR / text).read_text()))
        assert lines == (), f"{text}: {lines}"


def test_fte_actual_is_the_actual_concept():
    keyed = _keyed()
    brief = {
        row["fiscal_year"]: row["value"]
        for row in keyed.filter(pl.col("series") == "brief_fte_actual").iter_rows(
            named=True
        )
    }
    for row in keyed.filter(pl.col("series") == "fte_actual").iter_rows(named=True):
        year = row["fiscal_year"]
        table, _ = _summary(row)
        noted = actual_fte_year(table)
        agrees = year not in BRIEF_YEARS or brief[year] == row["value"]
        passes = (noted == year and agrees) or (
            noted is None and year in BRIEF_YEARS and brief[year] == row["value"]
        )
        assert passes or accepts(row["owner_ruling"], "fte_concept"), year


def test_brief_values_appear_in_the_brief():
    text = (raw.RAW_DIR / "dol" / "bls-transition-brief.txt").read_text()
    for row in (
        _keyed().filter(pl.col("series") == "brief_fte_actual").iter_rows(named=True)
    ):
        value = row["value"]
        assert str(value) in text or f"{value:,}" in text, row["fiscal_year"]


# Spec § Checks before any fit: a footnote that changes the basis of a first-column value stops
# the work until the owner rules. These are the three the owner ruled on (2026-12-13).
NOTED_BASIS = {
    (2010, "budget_authority_total"),
    (2018, "budget_authority_total"),
    (2019, "fte_actual"),
}


def _basis_footnotes(table, year: int) -> list[str]:
    """The note sentences that name the first-column year, or all years, other than the
    actual-FTE note and the authorized-FTE level."""
    sentences = re.split(r"(?<=\.)\s+", " ".join(" ".join(table.notes).split()))
    return [
        sentence
        for sentence in sentences
        if (re.search(rf"\bFY {year}\b", sentence) or "all years" in sentence)
        and not re.search(r"reflects actual FTE\.$", sentence)
        and not sentence.startswith("Authorized FTE for")
    ]


def test_every_basis_footnote_is_keyed_with_a_ruling():
    keyed = _keyed()
    found = set()
    for row in keyed.filter(
        pl.col("series") == "budget_authority_total",
        pl.col("source_file").str.starts_with("dol/cbj-"),
    ).iter_rows(named=True):
        table, _ = _summary(row)
        if _basis_footnotes(table, row["fiscal_year"]):
            found.add(row["fiscal_year"])
    noted = keyed.filter(pl.col("note").is_not_null())
    assert {(r["fiscal_year"], r["series"]) for r in noted.iter_rows(named=True)} == (
        NOTED_BASIS
    )
    assert found == {year for year, _ in NOTED_BASIS}
    for row in noted.iter_rows(named=True):
        text = (raw.RAW_DIR / _cbj(row)[0]).read_text(encoding="utf-8")
        assert row["note"][:40] in " ".join(text.split()), row["fiscal_year"]
        assert accepts(row["owner_ruling"], "definition_break"), row["fiscal_year"]


def test_basis_markers_carry_a_note_and_a_ruling():
    keyed = _keyed()
    for row in keyed.filter(
        pl.col("source_file").str.starts_with("dol/cbj-")
    ).iter_rows(named=True):
        table, _ = _summary(row)
        if basis_markers(table) and row["series"] in (
            "budget_authority_total",
            "fte_actual",
            "fte_plan",
        ):
            assert row["note"], f"{row['series']} {row['fiscal_year']}"
    for row in keyed.iter_rows(named=True):
        where = f"{row['series']} {row['fiscal_year']}"
        if row["note"]:
            assert accepts(row["owner_ruling"], "definition_break") or accepts(
                row["owner_ruling"], "one_time_in_standing"
            ), where
        if row["owner_ruling"]:
            assert any(accepts(row["owner_ruling"], kind) for kind in RULING_KINDS), (
                where
            )


def test_the_review_figures():
    with (raw.RAW_DIR / FUNDING_TABLE).open(newline="", encoding="utf-8") as handle:
        values = {
            (int(row["fiscal_year"]), row["series"]): int(row["value"])
            for row in csv.DictReader(handle)
        }
    assert values[2009, "budget_authority_total"] == 597_182
    assert values[2009, "budget_authority_trust_funds"] == 78_264
    assert values[2009, "brief_fte_actual"] == 2_210
    assert values[2022, "fte_actual"] == 1_951
    assert values[2022, "budget_authority_total"] == 687_952
    assert values[2022, "budget_authority_one_time"] == 28_470
    assert values[2023, "fte_actual"] == 2_036
    assert values[2024, "fte_actual"] == 2_062
    assert values[2025, "fte_actual"] == 2_019
    assert values[2025, "budget_authority_total"] == 703_952
    assert values[2026, "fte_plan"] == 1_773
    assert values[2026, "budget_authority_total"] == 708_500


def test_read_gdpdef_reads_the_committed_vintage():
    from ces_revisions.annual.funding_tables import read_gdpdef

    vintage, gdpdef = read_gdpdef()
    catalog = pl.read_csv(raw.RAW_DIR / raw.SOURCE_CATALOG, infer_schema_length=0)
    [row] = catalog.filter(pl.col("role") == "price_deflator").rows(named=True)
    assert vintage.isoformat() in row["file"]
    assert gdpdef.schema == {"quarter_start": pl.Date, "gdpdef": pl.Float64}
    assert gdpdef["quarter_start"][0] == date(1947, 1, 1)
    assert gdpdef["quarter_start"][-1] >= date(2026, 4, 1)
    assert gdpdef["quarter_start"].is_sorted()


def test_read_gdpdef_needs_exactly_one_vintage(tmp_path: Path):
    from ces_revisions.annual.funding_tables import read_gdpdef

    alfred = tmp_path / "alfred"
    alfred.mkdir()
    with pytest.raises(ValueError):
        read_gdpdef(tmp_path)
    for day in ("2026-10-29", "2026-11-25"):
        (alfred / f"gdpdef-{day}.csv").write_text(
            f"observation_date,GDPDEF_{day.replace('-', '')}\n1947-01-01,11.1\n"
        )
    with pytest.raises(ValueError):
        read_gdpdef(tmp_path)


def test_read_gdpdef_sorts_its_quarters(tmp_path: Path):
    from ces_revisions.annual.funding_tables import read_gdpdef

    alfred = tmp_path / "alfred"
    alfred.mkdir()
    (alfred / "gdpdef-2026-11-25.csv").write_text(
        "observation_date,GDPDEF_20261125\n1947-04-01,11.3\n1947-01-01,11.1\n"
    )
    vintage, gdpdef = read_gdpdef(tmp_path)
    assert vintage == date(2026, 11, 25)
    assert gdpdef["quarter_start"].to_list() == [date(1947, 1, 1), date(1947, 4, 1)]
    assert gdpdef["gdpdef"].to_list() == [11.1, 11.3]
