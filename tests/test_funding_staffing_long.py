"""Tests for the O12 derivations and stop checks of `ces_revisions.funding_staffing_long`."""

from __future__ import annotations

from datetime import date

import polars as pl

from ces_revisions import funding_staffing_long as fsl
from ces_revisions.annual.funding_tables import FUNDING_SCHEMA


def _frame(rows: list[tuple[str, int, int]]) -> pl.DataFrame:
    return pl.DataFrame(
        [
            {
                "fiscal_year": year,
                "series": series,
                "value": value,
                "unit": "",
                "concept": "",
                "reference_date": date(year, 9, 30),
                "source_file": "x",
                "source_locator": "x",
                "note": "",
                "owner_ruling": "",
            }
            for series, year, value in rows
        ],
        schema=FUNDING_SCHEMA,
    )


def _budget(frame: pl.DataFrame) -> dict[int, tuple[int, str]]:
    return {
        row["fiscal_year"]: (row["budget_k"], row["construction"])
        for row in frame.iter_rows(named=True)
    }


def test_budget_k_follows_its_four_constructions():
    long = _frame(
        [
            ("budget_authority_general_funds_omb", 1980, 100),
            ("budget_authority_general_funds_omb", 1990, 200),
            ("budget_authority_trust_funds_enacted", 1990, 30),
            ("budget_authority_total_final", 2000, 400),
        ]
    )
    stage4 = _frame([("budget_authority_total", 2012, 500)])
    got = _budget(fsl.budget_k(long, stage4))
    assert got[1980] == (100, "general fund")
    assert got[1990] == (230, "general fund + trust fund")
    assert got[2000] == (400, "final appropriation")
    assert got[2012] == (500, "O11 total")


def test_budget_k_covers_the_edges_of_each_construction():
    long = _frame(
        [
            ("budget_authority_general_funds_omb", 1983, 1),
            ("budget_authority_general_funds_omb", 1984, 2),
            ("budget_authority_trust_funds_enacted", 1984, 10),
            ("budget_authority_general_funds_omb", 1997, 3),
            ("budget_authority_trust_funds_enacted", 1997, 20),
            ("budget_authority_total_final", 1998, 4),
            ("budget_authority_total_final", 2008, 5),
        ]
    )
    stage4 = _frame(
        [
            ("budget_authority_total", 2009, 6),
            ("budget_authority_total", 2026, 7),
        ]
    )
    got = _budget(fsl.budget_k(long, stage4))
    assert got[1983] == (1, "general fund")
    assert got[1984] == (12, "general fund + trust fund")
    assert got[1997] == (23, "general fund + trust fund")
    assert got[1998] == (4, "final appropriation")
    assert got[2008] == (5, "final appropriation")
    assert got[2009] == (6, "O11 total")
    assert got[2026] == (7, "O11 total")


def test_general_fund_switches_source_after_fy2015():
    long = _frame([("budget_authority_general_funds_omb", 2015, 111)])
    stage4 = _frame(
        [
            ("budget_authority_general_funds", 2015, 999),
            ("budget_authority_general_funds", 2016, 222),
        ]
    )
    got = {
        row["fiscal_year"]: (row["general_fund"], row["source"])
        for row in fsl.general_fund(long, stage4).iter_rows(named=True)
    }
    assert got[2015] == (111, "OMB")
    assert got[2016] == (222, "O11")


def test_raw_fte_derives_fy1979_from_workyears():
    long = _frame(
        [
            ("workyears_direct_total", 1979, 1959),
            ("workyears_overtime_holiday", 1979, 31),
            ("fte_direct_actual", 1980, 1900),
            ("fte_direct_actual", 2008, 2300),
        ]
    )
    stage4 = _frame([("fte_actual", 2009, 2400), ("fte_actual", 2025, 2100)])
    got = {
        row["fiscal_year"]: (row["fte"], row["source"])
        for row in fsl.raw_fte(long, stage4).iter_rows(named=True)
    }
    assert got[1979] == (1928, "derived")
    assert got[1980] == (1900, "Appendix")
    assert got[2008] == (2300, "Appendix")
    assert got[2009] == (2400, "O11")
    assert got[2025] == (2100, "O11")


def _omb_overlap(differences: dict[int, int]) -> pl.DataFrame:
    omb = [
        ("budget_authority_general_funds_omb", year, 10_000 + diff)
        for year, diff in differences.items()
    ]
    o11 = [("budget_authority_general_funds", year, 10_000) for year in differences]
    return fsl.omb_overlap(_frame(omb), _frame(o11))


def test_omb_stops_skip_the_explained_years():
    overlap = _omb_overlap({2010: 3200, 2012: 400, 2013: 600})
    stops = fsl.omb_stops(overlap)
    assert len(stops) == 1
    assert "FY2013" in stops[0]


def test_omb_stops_fire_on_a_negative_difference_and_not_at_the_tolerance():
    overlap = _omb_overlap({2012: 500, 2013: -501, 2014: -500})
    stops = fsl.omb_stops(overlap)
    assert len(stops) == 1
    assert "FY2013" in stops[0]


def test_omb_overlap_spans_fy2009_to_fy2015_and_flags_the_explained_years():
    years = range(2009, 2016)
    overlap = _omb_overlap(dict.fromkeys(years, 1))
    assert overlap["fiscal_year"].to_list() == list(years)
    assert overlap["explained"].to_list() == [
        year in fsl.OMB_EXPLAINED for year in years
    ]
    assert overlap["difference"].to_list() == [1] * 7
    assert overlap["omb"].to_list() == [10_001] * 7
    assert overlap["o11"].to_list() == [10_000] * 7


def _fte_overlap(differences: dict[int, int]) -> pl.DataFrame:
    appendix = [
        ("fte_direct_actual", year, 2000 + diff) for year, diff in differences.items()
    ]
    o11 = [("fte_actual", year, 2000) for year in differences]
    return fsl.fte_overlap(_frame(appendix), _frame(o11))


def test_fte_stops_fire_above_fifty():
    stops = fsl.fte_stops(_fte_overlap({2012: 50, 2013: -51}))
    assert len(stops) == 1
    assert "FY2013" in stops[0]


def test_fte_overlap_spans_fy2009_to_fy2016():
    years = range(2009, 2017)
    overlap = _fte_overlap(dict.fromkeys(years, 7))
    assert overlap["fiscal_year"].to_list() == list(years)
    assert overlap["appendix"].to_list() == [2007] * 8
    assert overlap["o11"].to_list() == [2000] * 8
    assert overlap["difference"].to_list() == [7] * 8


def test_constants_follow_the_plan():
    assert (fsl.FIRST_YEAR, fsl.OMB_LAST_YEAR, fsl.CBJ_FIRST_YEAR) == (
        1979,
        2015,
        2009,
    )
    assert (fsl.LAST_FIT_YEAR, fsl.PLAN_YEAR) == (2025, 2026)
    assert fsl.OMB_TOLERANCE == 500
    assert fsl.OMB_EXPLAINED == (2010, 2011)
    assert fsl.OVERLAP_TOLERANCE == 50


def test_budget_k_gives_each_year_one_row_where_the_constructions_meet():
    long = _frame(
        [
            ("budget_authority_general_funds_omb", 1983, 1),
            ("budget_authority_general_funds_omb", 1984, 2),
            ("budget_authority_trust_funds_enacted", 1984, 10),
        ]
    )
    frame = fsl.budget_k(long, _frame([]))
    assert frame["fiscal_year"].to_list() == [1983, 1984]
    assert frame["budget_k"].to_list() == [1, 12]


def test_raw_fte_takes_fy2009_from_o11_where_the_appendix_overlaps():
    long = _frame(
        [
            ("fte_direct_actual", 2008, 2300),
            ("fte_direct_actual", 2009, 2399),
            ("fte_direct_actual", 2016, 2000),
        ]
    )
    stage4 = _frame([("fte_actual", 2009, 2400), ("fte_actual", 2016, 2001)])
    got = fsl.raw_fte(long, stage4)
    assert got["fiscal_year"].to_list() == [2008, 2009, 2016]
    assert got["fte"].to_list() == [2300, 2400, 2001]
    assert got["source"].to_list() == ["Appendix", "O11", "O11"]


def test_general_fund_reaches_the_plan_year():
    stage4 = _frame(
        [
            ("budget_authority_general_funds", 2025, 5),
            ("budget_authority_general_funds", 2026, 6),
            ("budget_authority_general_funds", 2027, 7),
        ]
    )
    got = fsl.general_fund(_frame([]), stage4)
    assert got["fiscal_year"].to_list() == [2025, 2026]
