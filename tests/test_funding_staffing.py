"""Tests for the O11 fiscal-year and deflator functions of `ces_revisions.funding_staffing`."""

from __future__ import annotations

from datetime import date

import polars as pl
import pytest

from ces_revisions.annual.funding_tables import FUNDING_SCHEMA
from ces_revisions.funding_staffing import (
    fiscal_year,
    fiscal_year_deflator,
    real_budget_authority,
)


def _gdpdef(values: dict[date, float]) -> pl.DataFrame:
    return pl.DataFrame(
        {"quarter_start": list(values), "gdpdef": list(values.values())},
        schema={"quarter_start": pl.Date, "gdpdef": pl.Float64},
    )


def test_fiscal_year_follows_the_reference_month():
    months = [date(2008, 10, 1), date(2009, 9, 1), date(2025, 9, 1)]
    months += [date(2025, 10, 1), date(2026, 7, 1)]
    frame = pl.DataFrame({"month": months}).select(fiscal_year("month"))
    assert frame.to_series().to_list() == [2009, 2009, 2025, 2026, 2026]
    assert frame.to_series().dtype == pl.Int32


def test_the_deflator_averages_q4_of_the_year_before_and_q1_to_q3():
    quarters = [date(2024, 7, 1), date(2024, 10, 1), date(2025, 1, 1)]
    quarters += [date(2025, 4, 1), date(2025, 7, 1)]
    deflators = fiscal_year_deflator(
        _gdpdef(dict(zip(quarters, [9, 1, 2, 3, 4], strict=True)))
    )
    fy2025 = deflators.filter(pl.col("fiscal_year") == 2025).row(0, named=True)
    assert fy2025["quarters"] == 4
    assert fy2025["deflator"] == pytest.approx(2.5)
    fy2024 = deflators.filter(pl.col("fiscal_year") == 2024).row(0, named=True)
    assert fy2024["quarters"] == 1


def test_a_year_missing_a_quarter_has_no_deflator():
    quarters = [date(2025, 10, 1), date(2026, 1, 1), date(2026, 4, 1)]
    deflators = fiscal_year_deflator(_gdpdef(dict.fromkeys(quarters, 1.0)))
    fy2026 = deflators.filter(pl.col("fiscal_year") == 2026).row(0, named=True)
    assert fy2026["quarters"] == 3
    assert fy2026["deflator"] is None


def _keyed(rows: list[tuple[int, str, int]]) -> pl.DataFrame:
    return pl.DataFrame(
        [
            {
                "fiscal_year": year,
                "series": series,
                "value": value,
                "unit": "thousands of dollars",
                "concept": "nominal",
            }
            for year, series, value in rows
        ]
    ).cast({name: FUNDING_SCHEMA[name] for name in ("fiscal_year", "value")})


def test_real_budget_authority_subtracts_one_time_and_rebases_to_fy2025():
    table = _keyed(
        [
            (2020, "budget_authority_total", 700),
            (2020, "budget_authority_one_time", 100),
            (2025, "budget_authority_total", 900),
            (2025, "budget_authority_one_time", 50),
            (2026, "budget_authority_total", 950),
            (2026, "budget_authority_one_time", 0),
        ]
    )
    deflators = pl.DataFrame(
        {"fiscal_year": [2020, 2025, 2026], "deflator": [2.0, 4.0, None]},
        schema={"fiscal_year": pl.Int32, "deflator": pl.Float64},
    )
    real = real_budget_authority(table, deflators)
    by_year = {row["fiscal_year"]: row for row in real.iter_rows(named=True)}
    assert by_year[2020]["real_budget_authority"] == pytest.approx(1200.0)
    assert by_year[2025]["real_budget_authority"] == pytest.approx(850.0)
    assert by_year[2026]["budget_authority_total"] == 950
    assert by_year[2026]["real_budget_authority"] is None
    assert real.schema["real_budget_authority"] == pl.Float64


def test_real_budget_authority_needs_the_fy2025_deflator():
    table = _keyed([(2025, "budget_authority_total", 900)])
    table = pl.concat([table, _keyed([(2025, "budget_authority_one_time", 0)])])
    deflators = pl.DataFrame(
        {"fiscal_year": [2025], "deflator": [None]},
        schema={"fiscal_year": pl.Int32, "deflator": pl.Float64},
    )
    with pytest.raises(ValueError, match="2025"):
        real_budget_authority(table, deflators)


def test_the_deflator_is_the_mean_not_a_middle_value():
    quarters = [date(2024, 10, 1), date(2025, 1, 1), date(2025, 4, 1), date(2025, 7, 1)]
    deflators = fiscal_year_deflator(
        _gdpdef(dict(zip(quarters, [1.0, 2.0, 3.0, 10.0], strict=True)))
    )
    assert deflators.row(0, named=True)["deflator"] == pytest.approx(4.0)


def test_a_year_without_a_deflator_row_keeps_its_total():
    table = _keyed(
        [
            (2008, "budget_authority_total", 500),
            (2008, "budget_authority_one_time", 0),
            (2025, "budget_authority_total", 900),
            (2025, "budget_authority_one_time", 0),
        ]
    )
    deflators = pl.DataFrame(
        {"fiscal_year": [2025], "deflator": [4.0]},
        schema={"fiscal_year": pl.Int32, "deflator": pl.Float64},
    )
    real = real_budget_authority(table, deflators)
    assert real["fiscal_year"].to_list() == [2008, 2025]
    assert real["real_budget_authority"].to_list() == [None, 900.0]
