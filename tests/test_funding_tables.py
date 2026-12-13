"""Tests for the O11 readers of BLS funding and staffing sources."""

from __future__ import annotations

import pytest

from ces_revisions.annual import raw
from ces_revisions.annual.funding_tables import summary_table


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
