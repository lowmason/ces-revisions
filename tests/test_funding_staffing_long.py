"""Tests for the O12 derivations and stop checks of `ces_revisions.funding_staffing_long`."""

from __future__ import annotations

import math
from datetime import date

import polars as pl
import pytest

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


def _quarters(fiscal_year: int, value: float) -> list[tuple[date, float]]:
    """The four quarters of a fiscal year, October of the year before to July."""
    starts = [
        date(fiscal_year - 1, 10, 1),
        date(fiscal_year, 1, 1),
        date(fiscal_year, 4, 1),
        date(fiscal_year, 7, 1),
    ]
    return [(start, value) for start in starts]


def _quarterly(rows: list[tuple[date, float]], name: str) -> pl.DataFrame:
    return pl.DataFrame(
        rows,
        schema={"quarter_start": pl.Date, name: pl.Float64},
        orient="row",
    )


def _covariates(
    long_rows: list[tuple[str, int, int]],
    stage4_rows: list[tuple[str, int, int]],
    deflators: dict[int, float],
    productivity: dict[int, float],
) -> dict[int, dict]:
    gdpdef = _quarterly(
        [q for y, v in {**deflators, 2025: 1.0}.items() for q in _quarters(y, v)],
        "gdpdef",
    )
    ophnfb = _quarterly(
        [q for y, v in {2025: 100.0, **productivity}.items() for q in _quarters(y, v)],
        "ophnfb",
    )
    frame = fsl.covariates(_frame(long_rows), _frame(stage4_rows), gdpdef, ophnfb)
    return {row["fiscal_year"]: row for row in frame.iter_rows(named=True)}


def test_fiscal_year_mean_needs_four_quarters():
    quarterly = _quarterly(
        [
            (date(1978, 10, 1), 1.0),
            (date(1979, 1, 1), 2.0),
            (date(1979, 4, 1), 3.0),
            (date(1979, 7, 1), 6.0),
            (date(1979, 10, 1), 10.0),
            (date(1980, 1, 1), 20.0),
            (date(1980, 4, 1), 30.0),
        ],
        "x",
    )
    got = {
        row["fiscal_year"]: (row["quarters"], row["mean"])
        for row in fsl.fiscal_year_mean(quarterly, "x").iter_rows(named=True)
    }
    assert got[1979] == (4, 3.0)
    assert got[1980] == (3, None)


def test_real_budget_subtracts_one_time_and_rebases():
    got = _covariates(
        [],
        [
            ("budget_authority_total", 2022, 1_000_000),
            ("budget_authority_general_funds", 2022, 900_000),
            ("budget_authority_one_time", 2022, 28_470),
        ],
        {2022: 0.5},
        {2022: 100.0},
    )[2022]
    assert got["one_time"] == 28_470
    assert got["real_budget"] == (1_000_000 - 28_470) * 2
    assert got["real_general_fund"] == (900_000 - 28_470) * 2


def test_a_year_without_one_time_lines_subtracts_zero():
    got = _covariates(
        [],
        [
            ("budget_authority_total", 2023, 1_000),
            ("budget_authority_general_funds", 2023, 800),
        ],
        {2023: 0.5},
        {2023: 100.0},
    )[2023]
    assert got["one_time"] == 0
    assert got["real_budget"] == 2_000
    assert got["real_general_fund"] == 1_600


def test_fte_adjusted_scales_by_productivity():
    got = _covariates(
        [],
        [("fte_actual", 2022, 2_000)],
        {2022: 0.5},
        {2022: 50.0},
    )[2022]
    assert got["fte"] == 2_000
    assert got["fte_source"] == "O11"
    assert got["productivity"] == 50.0
    assert got["fte_adjusted"] == 1_000


def test_fte_adjusted_is_null_when_productivity_has_three_quarters():
    gdpdef = _quarterly([q for y in (2022, 2025) for q in _quarters(y, 1.0)], "gdpdef")
    ophnfb = _quarterly(
        _quarters(2025, 100.0) + _quarters(2022, 50.0)[:3],
        "ophnfb",
    )
    frame = fsl.covariates(
        _frame([]), _frame([("fte_actual", 2022, 2_000)]), gdpdef, ophnfb
    )
    row = frame.filter(pl.col("fiscal_year") == 2022).row(0, named=True)
    assert row["fte"] == 2_000
    assert row["productivity"] is None
    assert row["fte_adjusted"] is None
    assert row["log_fte_adjusted"] is None


def test_covariates_log_each_covariate_and_keep_the_other_columns():
    got = _covariates(
        [("fte_reimbursable_actual", 2010, 77)],
        [
            ("budget_authority_total", 2022, 1_000),
            ("budget_authority_general_funds", 2022, 900),
            ("fte_actual", 2022, 2_000),
        ],
        {2022: 0.5},
        {2022: 50.0},
    )
    assert list(got) == list(range(1979, 2027))
    row = got[2022]
    assert row["log_budget"] == math.log(2_000)
    assert row["log_general_fund"] == math.log(1_800)
    assert row["log_fte"] == math.log(2_000)
    assert row["log_fte_adjusted"] == math.log(1_000)
    assert row["deflator_quarters"] == 4
    assert got[2010]["fte_reimbursable"] == 77
    assert got[1990]["log_budget"] is None
    assert got[2026]["fte"] is None


def test_covariates_refuse_a_missing_fy2025_base():
    gdpdef = _quarterly(_quarters(2022, 1.0), "gdpdef")
    ophnfb = _quarterly(_quarters(2025, 100.0), "ophnfb")
    with pytest.raises(ValueError, match="deflator"):
        fsl.covariates(_frame([]), _frame([]), gdpdef, ophnfb)
    gdpdef = _quarterly(_quarters(2025, 1.0), "gdpdef")
    ophnfb = _quarterly(_quarters(2025, 100.0)[:3], "ophnfb")
    with pytest.raises(ValueError, match="productivity"):
        fsl.covariates(_frame([]), _frame([]), gdpdef, ophnfb)


def _panel(rows: list[tuple[str, str, int, str | None, int]]) -> pl.DataFrame:
    """Rows of (vintage_id, measure, month number, release_stage, value)."""
    return pl.DataFrame(
        [
            {
                "vintage_id": vintage,
                "sector": "00",
                "measure": measure,
                "reference_month": date(2020, month, 1),
                "seasonal_status": "NSA",
                "release_stage": stage,
                "value_thousands": value,
            }
            for vintage, measure, month, stage, value in rows
        ],
        schema={
            "vintage_id": pl.String,
            "sector": pl.String,
            "measure": pl.String,
            "reference_month": pl.Date,
            "seasonal_status": pl.String,
            "release_stage": pl.String,
            "value_thousands": pl.Int64,
        },
    )


def test_latest_levels_pick_the_vintage_by_id():
    panel = _panel(
        [
            ("cesvinall:2025-01", "level", 1, "F", 1),
            ("cesvinall:2026-01", "level", 1, "F", 100),
            ("cesvinall:2026-01", "level", 2, None, 200),
            ("cesvinall:2026-01", "level", 3, "S", 300),
            ("cesvinall:2026-01", "change", 1, "F", 5),
        ]
    )
    got = {
        row["reference_month"].month: row["level"]
        for row in fsl.latest_levels(panel).iter_rows(named=True)
    }
    assert got == {1: 100, 2: 200, 3: 300}
    twice = _panel(
        [
            ("cesvinall:2026-01", "level", 1, "F", 100),
            ("cesvinall:2026-01", "level", 1, "S", 101),
        ]
    )
    with pytest.raises(ValueError, match="repeat"):
        fsl.latest_levels(twice)


def test_latest_levels_keep_the_two_seasonal_statuses_apart():
    panel = pl.concat(
        [
            _panel([("cesvinall:2026-01", "level", 1, "F", 100)]),
            _panel([("cesvinall:2026-01", "level", 1, "F", 101)]).with_columns(
                seasonal_status=pl.lit("SA")
            ),
        ]
    )
    got = {
        row["seasonal_status"]: row["level"]
        for row in fsl.latest_levels(panel).iter_rows(named=True)
    }
    assert got == {"NSA": 100, "SA": 101}


def _revisions(
    rows: list[tuple[date, str, str, float, bool, str]],
) -> pl.DataFrame:
    return pl.DataFrame(
        rows,
        schema={
            "reference_month": pl.Date,
            "seasonal_status": pl.String,
            "transition": pl.String,
            "absolute_revision": pl.Float64,
            "lapse_delayed": pl.Boolean,
            "period": pl.String,
        },
        orient="row",
    )


def _days(months: list[date]) -> pl.DataFrame:
    return pl.DataFrame(
        {"reference_month": months, "release_date": [m for m in months]},
        schema={"reference_month": pl.Date, "release_date": pl.Date},
    )


def _levels(months: list[date], level: int = 100_000) -> pl.DataFrame:
    return pl.DataFrame(
        [(m, status, level) for m in months for status in ("NSA", "SA")],
        schema={
            "reference_month": pl.Date,
            "seasonal_status": pl.String,
            "level": pl.Int64,
        },
        orient="row",
    )


def test_revision_percent_divides_by_the_level():
    month = date(2010, 5, 1)
    sample = fsl.revision_sample(
        _revisions([(month, "NSA", "F_S", 150.0, False, "main")]),
        _days([month]),
        _levels([month], 150_000),
    )
    assert sample["revision_percent"].to_list() == [pytest.approx(0.1)]
    assert sample["release_date"].to_list() == [month]
    assert sample["level"].to_list() == [150_000]


def test_revision_percent_uses_the_level_of_the_same_status():
    month = date(2010, 5, 1)
    levels = _levels([month]).with_columns(
        pl.when(pl.col("seasonal_status") == "SA")
        .then(200_000)
        .otherwise(pl.col("level"))
        .alias("level")
    )
    sample = fsl.revision_sample(
        _revisions(
            [
                (month, "NSA", "F_S", 100.0, False, "main"),
                (month, "SA", "F_S", 100.0, False, "main"),
            ]
        ),
        _days([month]),
        levels,
    ).sort("seasonal_status")
    assert sample["revision_percent"].to_list() == [
        pytest.approx(0.1),
        pytest.approx(0.05),
    ]


def test_samples_follow_the_spec():
    months = {
        date(1995, 12, 1): ("lapse", True, "main"),
        date(2020, 4, 1): ("pandemic", False, "pandemic"),
        date(2025, 12, 1): ("fy2026", False, "main"),
        date(1979, 1, 1): ("main", False, "main"),
    }
    missing = date(2026, 3, 1)
    revisions = _revisions(
        [
            (m, "NSA", "F_S", 1.0, lapse, period)
            for m, (_, lapse, period) in months.items()
        ]
        + [(missing, "NSA", "F_S", 1.0, False, "main")]
    )
    levels = _levels(list(months))
    sample = fsl.revision_sample(revisions, _days(list(months) + [missing]), levels)
    got = {
        row["reference_month"]: row["sample"] for row in sample.iter_rows(named=True)
    }
    assert got == {m: label for m, (label, _, _) in months.items()}
    assert fsl.dropped_without_level(revisions, levels) == 1


def test_a_row_without_a_level_counts_in_either_status():
    month = date(2010, 5, 1)
    revisions = _revisions(
        [
            (month, "NSA", "F_S", 1.0, False, "main"),
            (month, "SA", "F_S", 1.0, False, "main"),
        ]
    )
    levels = _levels([month]).filter(pl.col("seasonal_status") == "NSA")
    assert fsl.dropped_without_level(revisions, levels) == 1
    sample = fsl.revision_sample(revisions, _days([month]), levels)
    assert sample["seasonal_status"].to_list() == ["NSA"]


def test_a_lapse_month_of_fy2026_is_a_lapse_month():
    month = date(2025, 11, 1)
    sample = fsl.revision_sample(
        _revisions([(month, "NSA", "F_S", 1.0, True, "main")]),
        _days([month]),
        _levels([month]),
    )
    assert sample["sample"].to_list() == ["lapse"]


def test_the_sample_spans_exactly_fy1979_to_fy2026():
    inside = [date(1978, 10, 1), date(2026, 9, 1)]
    outside = [date(1978, 9, 1), date(2026, 10, 1)]
    revisions = _revisions(
        [(m, "NSA", "F_S", 1.0, False, "main") for m in inside + outside]
    )
    levels = _levels(inside + outside)
    sample = fsl.revision_sample(revisions, _days(inside + outside), levels)
    assert sorted(sample["reference_month"].to_list()) == inside
    assert sorted(sample["fiscal_year"].to_list()) == [1979, 2026]
    assert fsl.dropped_without_level(revisions, levels) == 0


def _table(rows: list[tuple[date, str, str, float, str]]) -> pl.DataFrame:
    """A sample frame of (month, status, transition, percent, sample)."""
    return pl.DataFrame(
        [
            {
                "fiscal_year": m.year + (m.month >= 10),
                "reference_month": m,
                "seasonal_status": status,
                "transition": transition,
                "revision_percent": percent,
                "sample": label,
            }
            for m, status, transition, percent, label in rows
        ],
        schema={
            "fiscal_year": pl.Int32,
            "reference_month": pl.Date,
            "seasonal_status": pl.String,
            "transition": pl.String,
            "revision_percent": pl.Float64,
            "sample": pl.String,
        },
    )


def _covs() -> pl.DataFrame:
    return pl.DataFrame(
        {"fiscal_year": range(1979, 2027), "marker": range(48)},
        schema={"fiscal_year": pl.Int32, "marker": pl.Int64},
    )


def test_a_fiscal_year_without_months_has_zero_counts():
    rows = [
        (date(2021, 3, 1), "NSA", "F_S", 0.5, "pandemic"),
        (date(2021, 3, 1), "SA", "F_S", 0.5, "pandemic"),
        (date(2019, 3, 1), "NSA", "F_S", 0.5, "main"),
        (date(2019, 3, 1), "SA", "F_S", 0.5, "main"),
    ]
    table = fsl.fiscal_year_table(_table(rows), _covs())
    row = table.filter(pl.col("fiscal_year") == 2021).row(0, named=True)
    assert row["n_f_s"] == 0
    assert row["n_f_t"] == 0
    assert row["NSA_F_S"] is None


def test_the_fiscal_year_table_counts_months_and_means_percentages():
    rows = []
    for month, f_s, f_t in [
        (date(2010, 1, 1), 0.2, 1.0),
        (date(2010, 2, 1), 0.4, 3.0),
        (date(2010, 4, 1), 1.2, 8.0),
    ]:
        for status in ("NSA", "SA"):
            rows.append((month, status, "F_S", f_s, "main"))
            rows.append((month, status, "F_T", f_t, "main"))
    rows.append((date(2010, 3, 1), "NSA", "F_S", 9.0, "lapse"))
    rows.append((date(2010, 3, 1), "SA", "F_S", 9.0, "lapse"))
    rows.append((date(2026, 1, 1), "NSA", "F_S", 0.1, "fy2026"))
    rows.append((date(2026, 1, 1), "SA", "F_S", 0.1, "fy2026"))
    table = fsl.fiscal_year_table(_table(rows), _covs())
    assert table["fiscal_year"].to_list() == list(range(1979, 2027))
    row = table.filter(pl.col("fiscal_year") == 2010).row(0, named=True)
    assert (row["n_f_s"], row["n_f_t"]) == (3, 3)
    assert row["NSA_F_S"] == pytest.approx(0.6)
    assert row["SA_F_T"] == pytest.approx(4.0)
    assert row["marker"] == 31
    last = table.filter(pl.col("fiscal_year") == 2026).row(0, named=True)
    assert (last["n_f_s"], last["n_f_t"]) == (1, 0)
    assert last["NSA_F_T"] is None


def test_the_fiscal_year_table_refuses_unequal_status_counts():
    rows = [
        (date(2010, 1, 1), "NSA", "F_S", 0.2, "main"),
        (date(2010, 1, 1), "SA", "F_S", 0.2, "main"),
        (date(2010, 2, 1), "NSA", "F_S", 0.2, "main"),
    ]
    with pytest.raises(ValueError, match="FY2010"):
        fsl.fiscal_year_table(_table(rows), _covs())
