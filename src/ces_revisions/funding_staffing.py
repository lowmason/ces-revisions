"""Revision size against BLS funding and staffing, total nonfarm (O11).

O11 (`specs/ces-revision-drivers-stage-4.md`) asks whether the absolute revision of a month's
first over-the-month change moves with BLS's real budget authority or its actual FTE. Each
reference month takes the value of its fiscal year: months from October on belong to the next
year. Real budget authority is the summary table's total less its one-time lines, rebased to
FY2025 dollars with the mean of the four quarters of `GDPDEF` in each fiscal year, all from
one ALFRED vintage. The fits regress the absolute revision on one covariate, a 5-week dummy and
calendar-month effects, with standard errors clustered by fiscal year (CR1).
"""

from __future__ import annotations

import polars as pl

BASE_YEAR = 2025


def fiscal_year(column: str | pl.Expr) -> pl.Expr:
    """The fiscal year of a date: its year, plus one from October on."""
    expr = pl.col(column) if isinstance(column, str) else column
    return (expr.dt.year() + (expr.dt.month() >= 10).cast(pl.Int32)).cast(pl.Int32)


def fiscal_year_deflator(gdpdef: pl.DataFrame) -> pl.DataFrame:
    """Each fiscal year's count of quarters, and their mean `GDPDEF` when there are four."""
    return (
        gdpdef.group_by(fiscal_year("quarter_start").alias("fiscal_year"))
        .agg(pl.len().alias("quarters"), pl.col("gdpdef").mean().alias("mean"))
        .with_columns(
            pl.when(pl.col("quarters") == 4)
            .then(pl.col("mean"))
            .otherwise(None)
            .alias("deflator")
        )
        .select("fiscal_year", pl.col("quarters").cast(pl.Int32), "deflator")
        .sort("fiscal_year")
    )


def real_budget_authority(table: pl.DataFrame, deflators: pl.DataFrame) -> pl.DataFrame:
    """Budget authority less one-time money, in FY2025 thousands of dollars."""
    base = deflators.filter(pl.col("fiscal_year") == BASE_YEAR)["deflator"]
    if base.len() != 1 or base[0] is None:
        raise ValueError(f"no FY{BASE_YEAR} deflator to rebase to")
    budget = (
        table.filter(
            pl.col("series").is_in(
                ["budget_authority_total", "budget_authority_one_time"]
            )
        )
        .pivot("series", index="fiscal_year", values="value")
        .join(deflators.select("fiscal_year", "deflator"), on="fiscal_year", how="left")
    )
    real = (
        (pl.col("budget_authority_total") - pl.col("budget_authority_one_time"))
        * base[0]
        / pl.col("deflator")
    )
    return budget.select(
        "fiscal_year",
        "budget_authority_total",
        "budget_authority_one_time",
        real.cast(pl.Float64).alias("real_budget_authority"),
    ).sort("fiscal_year")
