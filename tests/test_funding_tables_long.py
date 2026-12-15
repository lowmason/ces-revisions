"""Tests for the O12 readers of `ces_revisions.annual.funding_tables_long`."""

from __future__ import annotations

import csv
import io
from datetime import date
from pathlib import Path

import polars as pl
import pytest

from ces_revisions import funding_staffing_long as fsl
from ces_revisions.annual import funding_tables_long, raw
from ces_revisions.annual.funding_tables import accepts, read_funding_table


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


def test_a_wider_row_window_still_stops_at_the_next_label():
    tie = funding_tables_long.ties_in_row
    label = "Direct civilian full-time equivalent employment"
    text = "Direct civilian full-time equivalent employment\n1001\n2,313\n"
    assert tie(text, label, ("2,313",), 2)
    past = "Direct civilian full-time equivalent employment\nOther label\n2,313\n"
    assert not tie(past, label, ("2,313",), 2)


def test_a_pdf_source_keeps_the_same_line_rule():
    tie = funding_tables_long.ties_in_source
    label = "Direct civilian full-time equivalent employment"
    assert not tie("govinfo/app-2012.pdf", _HTML_ROW, label, ("2,313",))
    same = "1001 Direct civilian full-time equivalent employment ..... 2,341\n"
    assert tie("govinfo/app-2012.pdf", same, label, ("2,341",))
    assert tie("govinfo/app-2013.htm", same, label, ("2,341",))


_FTE = "Full-time equivalent employment"


def test_only_the_first_number_after_the_label_ties():
    first = funding_tables_long.ties_first_number
    line = "1001 Full-time equivalent employment. 1,469 1,377 1,325\n"
    assert first("x.pdf", line, _FTE, 1469)
    assert not first("x.pdf", line, _FTE, 1377)
    assert not first("x.pdf", line, _FTE, 1001)
    two_columns = (
        "Total obligations 2,500 Full-time equivalent employment 2,177 2,397\n"
    )
    assert first("x.pdf", two_columns, _FTE, 2177)
    assert not first("x.pdf", two_columns, _FTE, 2500)
    assert first("x.htm", line, _FTE, 1469)
    assert not first("x.htm", line, _FTE, 1377)


def test_another_labels_line_does_not_tie_by_its_first_number():
    first = funding_tables_long.ties_first_number
    text = "Full-time equivalent of overtime and holiday hours 31 30\n"
    assert not first("x.pdf", text, _FTE, 31)
    assert first("x.pdf", text, "overtime and holiday hours", 31)


def test_a_first_number_ties_only_in_the_bls_account_block():
    first = funding_tables_long.ties_first_number
    text = (
        "Identification code 16-0172-0-1-504\n"
        "Full-time equivalent employment 59 60\n"
        "Identification code 16–0200–0–1–505\n"
        "Full-time equivalent employment 2,296 2,300\n"
        "Identification code 016-0165-0-1-505\n"
        "Full-time equivalent employment 81 90\n"
    )
    assert first("x.pdf", text, _FTE, 2296)
    assert not first("x.pdf", text, _FTE, 59)
    assert not first("x.pdf", text, _FTE, 81)
    later = "Full-time equivalent employment 59 60\n16-0165-0-1-505\n"
    assert first("x.pdf", later, _FTE, 59)
    padded = "Identification code 016–0200–0–1–505\n" + later
    assert first("x.pdf", padded, _FTE, 59)


def test_an_html_cell_after_the_label_is_its_first_number():
    first = funding_tables_long.ties_first_number
    label = "Direct civilian full-time equivalent employment"
    cells = f"{label}\n2,313\n2,400\n"
    assert first("x.htm", cells, label, 2313)
    assert not first("x.htm", cells, label, 2400)
    assert not first("x.pdf", cells, label, 2313)
    worded = f"{label}\nReimbursable civilian\n2,313\n"
    assert not first("x.htm", worded, label, 2313)


def test_an_html_cell_is_not_read_from_the_next_labels_line():
    first = funding_tables_long.ties_first_number
    label = "Direct civilian full-time equivalent employment"
    text = f"{label}\nReimbursable civilian full-time equivalent employment 14\n"
    assert not first("x.htm", text, label, 14)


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


WORKBOOK = (
    raw.ROOT
    / "specs"
    / "completed"
    / "o12-bls-budget-fy1979"
    / "bls-budget-fy1979-2027.csv"
)
OMB_ROW = ("012", "20", "0200", "16")
REDUCTION_YEARS = range(1998, 2009)
FTE_YEARS = range(1980, 2017)
SPANS = {
    "budget_authority_general_funds_omb": range(1979, 2016),
    "budget_authority_trust_funds_enacted": range(1984, 1998),
    "budget_authority_total_final": range(1998, 2009),
    "fte_direct_actual": FTE_YEARS,
    "fte_reimbursable_actual": FTE_YEARS,
    "workyears_direct_total": range(1979, 1980),
    "workyears_overtime_holiday": range(1979, 1980),
}
ENACTED = ("appendix_general_funds_enacted", "appendix_trust_funds_enacted")
ON_LINE_ROLES = {
    "budget_appendix",
    "budget_justification_history",
    "budget_justification",
}
PROSE_ROLES = {"statute", "bureau_history"}
FIRST_COLUMN = {
    "fte_direct_actual",
    "fte_reimbursable_actual",
    "workyears_direct_total",
    "workyears_overtime_holiday",
}


def _long() -> pl.DataFrame:
    return funding_tables_long.read_long_table()


def _stage4() -> pl.DataFrame:
    return read_funding_table()


def _workbook() -> dict[int, dict[str, int | None]]:
    rows = pl.read_csv(WORKBOOK, infer_schema_length=0).iter_rows(named=True)
    return {
        int(row["fiscal_year"]): {
            key: int(value) if value and value.lstrip("-").isdigit() else None
            for key, value in row.items()
        }
        for row in rows
    }


def _years(long: pl.DataFrame, series: str) -> list[int]:
    return long.filter(pl.col("series") == series)["fiscal_year"].to_list()


def _source_text(source_file: str) -> str:
    path = raw.RAW_DIR / source_file
    if path.suffix in {".pdf", ".htm"}:
        path = path.with_suffix(".txt")
    return path.read_text(encoding="utf-8")


def _omb_text(source_file: str) -> str:
    rows = list(csv.reader(io.StringIO(_source_text(source_file))))
    header, body = rows[0], rows[1:]
    codes = [header.index(name) for name in ("Agency Code", "Bureau Code")]
    codes += [header.index(name) for name in ("Account Code", "Treasury Agency Code")]
    kept = [row for row in body if tuple(row[i] for i in codes) == OMB_ROW]
    out = io.StringIO()
    csv.writer(out).writerows([header, *kept])
    return out.getvalue()


def _roles() -> dict[str, str]:
    catalog = raw.read_source_catalog()
    return dict(zip(catalog["file"], catalog["role"], strict=True))


def _ties(row: dict, role: str) -> bool:
    value, series = row["value"], row["series"]
    if role == "budget_database":
        return (
            funding_tables_long.omb_value(
                _omb_text(row["source_file"]), row["fiscal_year"]
            )
            == value
        )
    text = _source_text(row["source_file"])
    if series == "budget_authority_reductions":
        got = funding_tables_long.footnote_reductions(text, [row["fiscal_year"]])
        return got[row["fiscal_year"]] == value
    if series in ENACTED or role in PROSE_ROLES:
        forms = funding_tables_long.printed_forms(value, row["unit"], True)
        return funding_tables_long.ties_anywhere(text, forms)
    if series in FIRST_COLUMN:
        label = funding_tables_long.row_label(row["source_locator"])
        return funding_tables_long.ties_first_number(
            row["source_file"], text, label, value
        )
    if role in ON_LINE_ROLES:
        forms = funding_tables_long.printed_forms(value, row["unit"], True)
        label = funding_tables_long.row_label(row["source_locator"])
        return funding_tables_long.ties_in_source(
            row["source_file"], text, label, forms
        )
    return False


def test_one_row_per_year_and_series():
    long = _long()
    for series, span in SPANS.items():
        assert _years(long, series) == list(span), series
    reductions = set(_years(long, "budget_authority_reductions"))
    general, trust = (set(_years(long, series)) for series in ENACTED)
    assert general == trust
    assert reductions.isdisjoint(general)
    assert reductions | general == set(REDUCTION_YEARS)
    assert long.height == 149 + len(general)


def test_every_value_ties_to_its_text():
    roles = _roles()
    failures = [
        f"{row['fiscal_year']} {row['series']} {row['value']}: "
        f"{row['source_file']}, {row['source_locator']}"
        for row in _long().iter_rows(named=True)
        if not _ties(row, roles.get(row["source_file"], ""))
        and not accepts(row["owner_ruling"], "image_keyed")
    ]
    assert not failures, "\n".join(failures)


def _expected(series: str, year: int, book: dict[str, int | None]) -> int | None:
    match series:
        case "budget_authority_general_funds_omb":
            return book["gf_actual_ba_omb_k"]
        case "budget_authority_trust_funds_enacted" if year == 1987:
            return book["budget_k"] - book["gf_actual_ba_omb_k"]
        case "budget_authority_trust_funds_enacted":
            return book["utf_enacted_k"]
        case "budget_authority_total_final":
            return book["total_final_k"]
        case "budget_authority_reductions":
            return book["total_enacted_k"] - book["total_final_k"]
        case "appendix_general_funds_enacted":
            return book["gf_enacted_k"]
        case "appendix_trust_funds_enacted":
            return book["utf_enacted_k"]
        case "fte_direct_actual" if year <= 1998:
            return book["fte_direct_actual"]
        case "fte_reimbursable_actual" if year <= 1998:
            return book["fte_reimb_actual"]
    return None


def test_every_value_agrees_with_the_workbook():
    workbook = _workbook()
    long = _long()
    failures = []
    for row in long.iter_rows(named=True):
        year = row["fiscal_year"]
        expected = _expected(row["series"], year, workbook[year])
        if expected is not None and expected != row["value"]:
            failures.append(f"{year} {row['series']}: {row['value']} != {expected}")
    enacted = long.filter(pl.col("series").is_in(ENACTED))
    for (year,), group in enacted.group_by("fiscal_year"):
        total = workbook[year]["total_enacted_k"]
        if group["value"].sum() != total:
            failures.append(f"{year} enacted sum: {group['value'].sum()} != {total}")
    checked = long.filter(
        pl.col("series").str.starts_with("fte_") & (pl.col("fiscal_year") <= 1998)
    )
    assert checked.height == 2 * 19
    assert not failures, "\n".join(failures)


def test_derived_values_agree_with_the_workbook():
    workbook = _workbook()
    long, stage4 = _long(), _stage4()
    derived = fsl.budget_k(long, stage4)
    assert derived["fiscal_year"].to_list() == list(range(1979, 2027))
    wrong = [
        f"{row['fiscal_year']}: {row['budget_k']} != "
        f"{workbook[row['fiscal_year']]['budget_k']}"
        for row in derived.iter_rows(named=True)
        if row["budget_k"] != workbook[row["fiscal_year"]]["budget_k"]
    ]
    assert not wrong, "\n".join(wrong)
    fte = fsl.raw_fte(long, stage4).filter(pl.col("fiscal_year") == 1979)
    assert fte.rows() == [(1979, 1928, "derived")]


def test_direct_exceeds_reimbursable_in_every_year():
    long = _long()
    direct, reimbursable = (
        dict(
            long.filter(pl.col("series") == series)
            .select("fiscal_year", "value")
            .rows()
        )
        for series in ("fte_direct_actual", "fte_reimbursable_actual")
    )
    assert sorted(direct) == sorted(reimbursable) == list(FTE_YEARS)
    assert [year for year in FTE_YEARS if direct[year] <= reimbursable[year]] == []


def test_the_fy1979_reimbursable_fte_is_blank():
    long = _long()
    assert 1979 not in _years(long, "fte_reimbursable_actual")
    assert 1979 not in _years(long, "fte_direct_actual")


def test_every_ruling_is_of_a_known_kind():
    rulings = [r for r in _long()["owner_ruling"].to_list() if r]
    unknown = [
        r
        for r in rulings
        if not any(accepts(r, kind) for kind in funding_tables_long.LONG_RULING_KINDS)
    ]
    assert not unknown, unknown


def test_no_stop_rule_fires():
    long, stage4 = _long(), _stage4()
    omb = fsl.omb_overlap(long, stage4)
    fte = fsl.fte_overlap(long, stage4)
    assert omb["fiscal_year"].to_list() == list(range(2009, 2016))
    assert fte["fiscal_year"].to_list() == list(range(2009, 2017))
    assert fsl.omb_stops(omb) == []
    assert fsl.fte_stops(fte) == []
