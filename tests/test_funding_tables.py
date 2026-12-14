"""Tests for the O11 readers of BLS funding and staffing sources."""

from __future__ import annotations

from pathlib import Path

import polars as pl
import pytest

from ces_revisions.annual import raw
from ces_revisions.annual.funding_tables import (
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
