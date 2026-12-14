"""Tests for the O12 readers of `ces_revisions.annual.funding_tables_long`."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import polars as pl
import pytest

from ces_revisions.annual import funding_tables_long


def _write(raw_dir: Path, name: str, lines: list[str]) -> None:
    folder = raw_dir / "alfred"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text("\n".join(lines) + "\n")


def test_read_ophnfb_reads_one_vintage(tmp_path: Path):
    _write(
        tmp_path,
        "ophnfb-2026-12-14.csv",
        [
            "observation_date,OPHNFB_20261214",
            "1947-04-01,50.25",
            "1947-01-01,50",
        ],
    )
    _write(tmp_path, "gdpdef-2026-11-25.csv", ["observation_date,G", "1947-01-01,1"])
    vintage, frame = funding_tables_long.read_ophnfb(tmp_path)
    assert vintage == date(2026, 12, 14)
    assert frame.columns == ["quarter_start", "ophnfb"]
    assert frame.schema == {"quarter_start": pl.Date, "ophnfb": pl.Float64}
    assert frame["quarter_start"].to_list() == [date(1947, 1, 1), date(1947, 4, 1)]
    assert frame["ophnfb"].to_list() == [50.0, 50.25]


def test_read_ophnfb_needs_exactly_one_vintage(tmp_path: Path):
    with pytest.raises(ValueError):
        funding_tables_long.read_ophnfb(tmp_path)
    for day in ("2026-12-14", "2026-12-15"):
        _write(
            tmp_path,
            f"ophnfb-{day}.csv",
            ["observation_date,OPHNFB_x", "1947-01-01,50"],
        )
    with pytest.raises(ValueError):
        funding_tables_long.read_ophnfb(tmp_path)


def test_history_source_roles_are_the_six_new_roles():
    assert funding_tables_long.HISTORY_SOURCE_ROLES == {
        "budget_database",
        "statute",
        "budget_appendix",
        "bureau_history",
        "budget_justification_history",
        "productivity_index",
    }


_LONG_HEADER = "fiscal_year,series,value,unit,concept,reference_date,source_file,source_locator,note,owner_ruling"


def _long_table(tmp_path: Path, rows: list[str]) -> Path:
    folder = tmp_path / "manual"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "bls-funding-staffing-1979.csv").write_text(
        "\n".join([_LONG_HEADER, *rows]) + "\n"
    )
    return tmp_path


def _row(year: int, series: str, unit: str, concept: str) -> str:
    return f"{year},{series},1,{unit},{concept},{year}-09-30,f.txt,loc,,"


_FTE_ROW = ("fte_direct_actual", "FTE", "actual direct FTE")


def test_read_long_table_reads_a_good_table(tmp_path: Path):
    raw_dir = _long_table(tmp_path, [_row(1980, *_FTE_ROW), _row(1979, *_FTE_ROW)])
    frame = funding_tables_long.read_long_table(raw_dir)
    assert frame["fiscal_year"].to_list() == [1979, 1980]


@pytest.mark.parametrize(
    "rows",
    [
        [_row(1980, *_FTE_ROW), _row(1980, *_FTE_ROW)],
        [_row(1980, "fte_unknown", "FTE", "actual direct FTE")],
        [_row(1980, "fte_direct_actual", "FTE", "planned FTE")],
    ],
    ids=["repeat", "unknown", "concept"],
)
def test_read_long_table_refuses_bad_rows(tmp_path: Path, rows: list[str]):
    with pytest.raises(ValueError):
        funding_tables_long.read_long_table(_long_table(tmp_path, rows))


def test_printed_forms_of_a_statute_amount():
    forms = funding_tables_long.printed_forms(20420, "thousands of dollars", True)
    assert {"20,420", "20,420,000", "20.4 million"} <= set(forms)
    assert funding_tables_long.printed_forms(1959, "workyears", False) == (
        "1,959",
        "1959",
    )
    assert funding_tables_long.printed_forms(20420, "thousands of dollars", False) == (
        "20,420",
        "20420",
    )


def test_row_label_is_the_last_field():
    assert funding_tables_long.row_label("Table 1, column 2,  Total Budget ") == (
        "Total Budget"
    )


def test_ties_on_line_needs_the_label_and_the_value_on_one_line():
    forms = ("2,092",)
    apart = "Total Budget Authority\n   2,092\n"
    same = "TOTAL   budget\tauthority      2,092   x\n"
    assert not funding_tables_long.ties_on_line(apart, "Total Budget Authority", forms)
    assert funding_tables_long.ties_on_line(same, "total budget authority", forms)


def test_a_value_inside_a_longer_number_does_not_tie():
    assert not funding_tables_long.ties_on_line("Total 12,092", "Total", ("2,092",))
    assert not funding_tables_long.ties_on_line(
        "Total 20,420,555", "Total", ("20,420",)
    )
    assert not funding_tables_long.ties_on_line("Total 20,420.5", "Total", ("20,420",))
    assert funding_tables_long.ties_on_line("Total 20,420.", "Total", ("20,420",))
    prose = funding_tables_long.printed_forms(20420, "thousands of dollars", True)
    assert funding_tables_long.ties_anywhere("an amount of $20,420,000 for", prose)
    assert not funding_tables_long.ties_anywhere("of $20,420,555 for", prose)


def test_omb_value_reads_the_year_column():
    csv_text = 'Agency,1979,1980\n"Bureau of Labor Statistics","1,234","2,345"\n'
    assert funding_tables_long.omb_value(csv_text, 1979) == 1234
    assert funding_tables_long.omb_value(csv_text, 1980) == 2345


def _text(name: str) -> str:
    return (Path("data/annual/raw/dol") / name).read_text()


def test_footnote_reductions_of_the_cbj_2012_table():
    got = funding_tables_long.footnote_reductions(
        _text("cbj-2012-v3-01.txt"), range(2002, 2009)
    )
    assert got == {
        2002: 1941,
        2003: 3220,
        2004: 3702,
        2005: 4514,
        2006: 5425,
        2007: 0,
        2008: 9677,
    }


def test_footnote_reductions_of_the_cbj_2015_table():
    got = funding_tables_long.footnote_reductions(
        _text("cbj-2015-v3-01.txt"), range(2005, 2009)
    )
    assert got == {2005: 4514, 2006: 5425, 2007: 0, 2008: 9677}


def test_a_reduction_without_an_amount_is_refused():
    with pytest.raises(ValueError, match="2013"):
        funding_tables_long.footnote_reductions(_text("cbj-2015-v3-01.txt"), [2013])


def test_whole_number_edges():
    tie = funding_tables_long.ties_on_line
    assert not tie("Total 0.2,092", "Total", ("2,092",))
    assert not tie("Total 3,2,092", "Total", ("2,092",))
    assert tie("Total $2,092, next", "Total", ("2,092",))
    assert not tie("Total 2,092,5", "Total", ("2,092",))
    assert tie("Total 2,092", "Total", ("9", "2,092"))
    assert not funding_tables_long.ties_anywhere("2,092.5", ("2,092",))
    assert funding_tables_long.ties_anywhere("x 2092", ("2,092", "2092"))


_SYNTHETIC = """\
                                    APPROPRIATION HISTORY
         Budget
        Congress              Allowance             Allowance          Appropriation            FTE

2001      $100   1/            $100   2/             $100    2/                  $90   3/ 4/    10
2002      $100                 $100                  $100                       $90            10

1/  Reflects a reduction of $999 pursuant to P.L. 1.
2/  Does not reflect a reduction of $5.
3/  Reflects a rescission of $1,200 pursuant to
    P.L. 2 and a reduction of $30.
4/  Includes a transfer of $7.

                                         BLS - 1
2003      $100                 $100                  $100                       $90   9/       10
"""


def test_footnotes_count_only_the_appropriation_cell_and_its_reflects_notes():
    got = funding_tables_long.footnote_reductions(_SYNTHETIC, [2002, 2001])
    assert got == {2002: 0, 2001: 1230}
    assert funding_tables_long.footnote_reductions(_SYNTHETIC, []) == {}


def test_a_missing_row_or_table_is_refused():
    with pytest.raises(ValueError, match="1999"):
        funding_tables_long.footnote_reductions(_SYNTHETIC, [1999])
    with pytest.raises(ValueError):
        funding_tables_long.footnote_reductions("nothing here", [2001])
    with pytest.raises(ValueError, match="2003"):
        funding_tables_long.footnote_reductions(_SYNTHETIC, [2003])


_SYNTHETIC_TWO = """\
                                    APPROPRIATION HISTORY
         Budget
        Congress              Allowance             Allowance          Appropriation            FTE

2004      $100                 $100                  $100                       $90   5/       10
2005      $100                 $100                  $100                       $90   3/       10

3/  Reflects a reduction of $40 pursuant to P.L. 3.
5/  Includes a reduction of $8 in error.

3/  Reflects a reduction of $77 on a stray line.

                                         BLS - 1
"""


def test_a_note_must_start_with_reflects_and_the_notes_end_at_a_blank_line():
    got = funding_tables_long.footnote_reductions(_SYNTHETIC_TWO, [2004, 2005])
    assert got == {2004: 0, 2005: 40}


def test_omb_value_wants_exactly_one_bls_row():
    with pytest.raises(ValueError):
        funding_tables_long.omb_value("Agency,1979\n", 1979)
    with pytest.raises(ValueError, match="one BLS row"):
        funding_tables_long.omb_value("Agency,1979\nA,1\nB,2\n", 1979)
    with pytest.raises(ValueError, match="1981"):
        funding_tables_long.omb_value("Agency,1979\nA,1\n", 1981)


def test_ties_anywhere_reads_across_a_line_break():
    forms = funding_tables_long.printed_forms(20420, "thousands of dollars", True)
    assert funding_tables_long.ties_anywhere("about 20.4\n   million dollars", forms)


_HTML_ROW = """\
Identification code 16-0200-0-1-505
2011 actual
1001
Direct civilian full-time equivalent employment
2,313
2,313
2001
Reimbursable civilian full-time equivalent employment
6
"""


def test_an_html_row_ties_on_the_line_after_its_label():
    tie = funding_tables_long.ties_in_source
    label = "Direct civilian full-time equivalent employment"
    assert tie("govinfo/app-2013.htm", _HTML_ROW, label, ("2,313",))
    assert tie("govinfo/app-2013.htm", _HTML_ROW, "Reimbursable civilian", ("6",))
    assert funding_tables_long.HTML_ROW_WINDOW == 1


def test_an_html_value_beyond_the_window_or_past_the_next_label_does_not_tie():
    tie = funding_tables_long.ties_in_source
    label = "Direct civilian full-time equivalent employment"
    late = "Direct civilian full-time equivalent employment\n1\n2,313\n"
    assert not tie("govinfo/app-2013.htm", late, label, ("2,313",))
    past = "Direct civilian full-time equivalent employment\nOther label\n2,313\n"
    assert not tie("govinfo/app-2013.htm", past, label, ("2,313",))
    assert not tie("govinfo/app-2013.htm", _HTML_ROW, label, ("6",))


def test_a_pdf_source_keeps_the_same_line_rule():
    tie = funding_tables_long.ties_in_source
    label = "Direct civilian full-time equivalent employment"
    assert not tie("govinfo/app-2012.pdf", _HTML_ROW, label, ("2,313",))
    same = "1001 Direct civilian full-time equivalent employment ..... 2,341\n"
    assert tie("govinfo/app-2012.pdf", same, label, ("2,341",))
    assert tie("govinfo/app-2013.htm", same, label, ("2,341",))


def test_footnote_reductions_read_a_marker_printed_above_the_row():
    got = funding_tables_long.footnote_reductions(
        _text("cbj-2009-v3-01.txt"), [1999, 2000, 2001]
    )
    assert got == {1999: 1167, 2000: 267, 2001: 697}


_MARKER_ABOVE = """\
                                    APPROPRIATION HISTORY
         Budget
        Congress              Allowance             Allowance          Appropriation            FTE

                                                                                         1/
2001      $100                 $100                  $100                       $90            10
             2/
2002      $100                 $100                  $100                       $90            10
2003      $100                 $100                  $100                       $90            10

1/  Reflects a reduction of $11 pursuant to P.L. 1.
2/  Reflects a reduction of $22 pursuant to P.L. 2.

                                         BLS - 1
"""


def test_a_marker_above_counts_only_in_the_appropriation_cell_of_its_own_row():
    got = funding_tables_long.footnote_reductions(_MARKER_ABOVE, [2001, 2002, 2003])
    assert got == {2001: 11, 2002: 0, 2003: 0}
