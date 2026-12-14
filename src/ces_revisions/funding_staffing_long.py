"""O12's derived funding and staffing series, FY1979 to FY2026, and their stop checks.

O12 (`specs/ces-revision-drivers-stage-11.md`) joins the long keyed table of
`ces_revisions.annual.funding_tables_long` to Stage 4's keyed table, which this module
reads and never changes. It derives budget authority, the general fund and raw FTE, and
it compares the sources where they overlap. A difference past a tolerance is a stop for
an owner ruling.
"""

from __future__ import annotations

import polars as pl

from ces_revisions.first_closing import LAPSE, MAIN, PANDEMIC
from ces_revisions.funding_staffing import (
    REVISION_COLUMNS,
    fiscal_year,
    fiscal_year_deflator,
)

FIRST_YEAR = 1979
OMB_LAST_YEAR = 2015
CBJ_FIRST_YEAR = 2009
LAST_FIT_YEAR = 2025
PLAN_YEAR = 2026
OMB_TOLERANCE = 500
OMB_EXPLAINED = (2010, 2011)
OVERLAP_TOLERANCE = 50
BASE_YEAR = 2025
LATEST_VINTAGE = "cesvinall:2026-01"
TOTAL_NONFARM = "00"
COVARIATES = ("budget", "general_fund", "fte", "fte_adjusted")
FY2026 = "fy2026"

_TRUST_FIRST_YEAR = 1984
_TRUST_LAST_YEAR = 1997
_FINAL_FIRST_YEAR = 1998
_FINAL_LAST_YEAR = 2008
_FTE_APPENDIX_FIRST_YEAR = 1980
_FTE_LAST_APPENDIX_OVERLAP_YEAR = 2016


def _values(frame: pl.DataFrame, series: str, years: range) -> dict[int, int]:
    """One series' values for those of the years that have a row.

    A year with no row is left out, not refused: the tests of the keyed table check that
    every year has its row.
    """
    return {
        row["fiscal_year"]: row["value"]
        for row in frame.filter(pl.col("series") == series).iter_rows(named=True)
        if row["fiscal_year"] in years
    }


def budget_k(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """Budget authority in thousands of dollars, FY1979 to FY2026, and how each year is built."""
    omb_years = range(FIRST_YEAR, _FINAL_FIRST_YEAR)
    omb = _values(long, "budget_authority_general_funds_omb", omb_years)
    trust = _values(
        long,
        "budget_authority_trust_funds_enacted",
        range(_TRUST_FIRST_YEAR, _TRUST_LAST_YEAR + 1),
    )
    final = _values(
        long,
        "budget_authority_total_final",
        range(_FINAL_FIRST_YEAR, _FINAL_LAST_YEAR + 1),
    )
    total = _values(
        stage4, "budget_authority_total", range(CBJ_FIRST_YEAR, PLAN_YEAR + 1)
    )
    rows: list[tuple[int, int, str]] = []
    rows += [(y, v, "general fund") for y, v in omb.items() if y < _TRUST_FIRST_YEAR]
    rows += [
        (y, omb[y] + t, "general fund + trust fund")
        for y, t in trust.items()
        if y in omb
    ]
    rows += [(y, v, "final appropriation") for y, v in final.items()]
    rows += [(y, v, "O11 total") for y, v in total.items()]
    rows.sort()
    return pl.DataFrame(
        rows,
        schema={
            "fiscal_year": pl.Int32,
            "budget_k": pl.Int64,
            "construction": pl.String,
        },
        orient="row",
    )


def general_fund(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """The general fund in thousands of dollars: OMB's to FY2015, Stage 4's after."""
    omb = _values(
        long,
        "budget_authority_general_funds_omb",
        range(FIRST_YEAR, OMB_LAST_YEAR + 1),
    )
    o11 = _values(
        stage4,
        "budget_authority_general_funds",
        range(OMB_LAST_YEAR + 1, PLAN_YEAR + 1),
    )
    rows = [(year, value, "OMB") for year, value in omb.items()]
    rows += [(year, value, "O11") for year, value in o11.items()]
    return pl.DataFrame(
        rows,
        schema={
            "fiscal_year": pl.Int32,
            "general_fund": pl.Int64,
            "source": pl.String,
        },
        orient="row",
    )


def raw_fte(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """Raw FTE, FY1979 to FY2025: derived for FY1979, then the Appendix, then Stage 4's."""
    direct = _values(long, "workyears_direct_total", range(FIRST_YEAR, FIRST_YEAR + 1))
    overtime = _values(
        long, "workyears_overtime_holiday", range(FIRST_YEAR, FIRST_YEAR + 1)
    )
    appendix = _values(
        long,
        "fte_direct_actual",
        range(_FTE_APPENDIX_FIRST_YEAR, CBJ_FIRST_YEAR),
    )
    o11 = _values(stage4, "fte_actual", range(CBJ_FIRST_YEAR, LAST_FIT_YEAR + 1))
    rows = [
        (year, direct[year] - overtime[year], "derived")
        for year in direct
        if year in overtime
    ]
    rows += [(year, value, "Appendix") for year, value in appendix.items()]
    rows += [(year, value, "O11") for year, value in o11.items()]
    return pl.DataFrame(
        rows,
        schema={"fiscal_year": pl.Int32, "fte": pl.Int64, "source": pl.String},
        orient="row",
    )


def omb_overlap(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """OMB's general fund against Stage 4's, FY2009 to FY2015; `difference` is OMB less O11."""
    years = range(CBJ_FIRST_YEAR, OMB_LAST_YEAR + 1)
    omb = _values(long, "budget_authority_general_funds_omb", years)
    o11 = _values(stage4, "budget_authority_general_funds", years)
    return pl.DataFrame(
        [
            (year, omb[year], o11[year], omb[year] - o11[year], year in OMB_EXPLAINED)
            for year in years
            if year in omb and year in o11
        ],
        schema={
            "fiscal_year": pl.Int32,
            "omb": pl.Int64,
            "o11": pl.Int64,
            "difference": pl.Int64,
            "explained": pl.Boolean,
        },
        orient="row",
    )


def omb_stops(overlap: pl.DataFrame) -> list[str]:
    """One message for each unexplained year whose OMB difference passes the tolerance."""
    return [
        f"FY{row['fiscal_year']}: OMB general fund differs from O11's by "
        f"{row['difference']:,} thousand dollars (limit {OMB_TOLERANCE})"
        for row in overlap.iter_rows(named=True)
        if not row["explained"] and abs(row["difference"]) > OMB_TOLERANCE
    ]


def fte_overlap(long: pl.DataFrame, stage4: pl.DataFrame) -> pl.DataFrame:
    """The Appendix's direct FTE against Stage 4's, FY2009 to FY2016; `difference` is Appendix less O11."""
    years = range(CBJ_FIRST_YEAR, _FTE_LAST_APPENDIX_OVERLAP_YEAR + 1)
    appendix = _values(long, "fte_direct_actual", years)
    o11 = _values(stage4, "fte_actual", years)
    return pl.DataFrame(
        [
            (year, appendix[year], o11[year], appendix[year] - o11[year])
            for year in years
            if year in appendix and year in o11
        ],
        schema={
            "fiscal_year": pl.Int32,
            "appendix": pl.Int64,
            "o11": pl.Int64,
            "difference": pl.Int64,
        },
        orient="row",
    )


def fte_stops(overlap: pl.DataFrame) -> list[str]:
    """One message for each year whose FTE difference passes the tolerance."""
    return [
        f"FY{row['fiscal_year']}: Appendix FTE differs from O11's by "
        f"{row['difference']:,} (limit {OVERLAP_TOLERANCE})"
        for row in overlap.iter_rows(named=True)
        if abs(row["difference"]) > OVERLAP_TOLERANCE
    ]


def fiscal_year_mean(quarterly: pl.DataFrame, column: str) -> pl.DataFrame:
    """Each fiscal year's count of quarters, and the mean of `column` when there are four.

    `quarterly` has a `quarter_start` date. October's quarter belongs to the next fiscal year.
    """
    return (
        quarterly.group_by(fiscal_year("quarter_start").alias("fiscal_year"))
        .agg(pl.len().alias("quarters"), pl.col(column).mean().alias("mean"))
        .with_columns(
            pl.when(pl.col("quarters") == 4).then(pl.col("mean")).alias("mean"),
            pl.col("quarters").cast(pl.Int32),
        )
        .select("fiscal_year", "quarters", "mean")
        .sort("fiscal_year")
    )


def _years() -> pl.DataFrame:
    return pl.DataFrame(
        {"fiscal_year": range(FIRST_YEAR, PLAN_YEAR + 1)},
        schema={"fiscal_year": pl.Int32},
    )


def _series(frame: pl.DataFrame, series: str, name: str) -> pl.DataFrame:
    return frame.filter(pl.col("series") == series).select(
        pl.col("fiscal_year").cast(pl.Int32),
        pl.col("value").cast(pl.Int64).alias(name),
    )


def _base_value(table: pl.DataFrame, column: str, what: str) -> float:
    base = table.filter(pl.col("fiscal_year") == BASE_YEAR)[column]
    if base.len() != 1 or base[0] is None:
        raise ValueError(f"no FY{BASE_YEAR} {what} to rebase to")
    return base[0]


def covariates(
    long: pl.DataFrame,
    stage4: pl.DataFrame,
    gdpdef: pl.DataFrame,
    ophnfb: pl.DataFrame,
) -> pl.DataFrame:
    """One row per fiscal year, FY1979 to FY2026: the four covariates and their logs.

    Budget authority and the general fund lose Stage 4's one-time lines and take FY2025
    dollars. Raw FTE scales by productivity to FY2025's. A year without every input is null.
    """
    deflators = fiscal_year_deflator(gdpdef)
    productivity = fiscal_year_mean(ophnfb, "ophnfb")
    deflator_base = _base_value(deflators, "deflator", "deflator")
    productivity_base = _base_value(productivity, "mean", "productivity")
    construction = budget_k(long, stage4)
    fte = raw_fte(long, stage4).rename({"source": "fte_source"})
    funds = general_fund(long, stage4).select("fiscal_year", "general_fund")
    rebase = deflator_base / pl.col("deflator")
    one_time = pl.col("one_time")
    frame = (
        _years()
        .join(construction, on="fiscal_year", how="left")
        .join(
            _series(stage4, "budget_authority_one_time", "one_time"),
            on="fiscal_year",
            how="left",
        )
        .join(funds, on="fiscal_year", how="left")
        .join(fte, on="fiscal_year", how="left")
        .join(
            _series(long, "fte_reimbursable_actual", "fte_reimbursable"),
            on="fiscal_year",
            how="left",
        )
        .join(
            productivity.select("fiscal_year", pl.col("mean").alias("productivity")),
            on="fiscal_year",
            how="left",
        )
        .join(
            deflators.select(
                "fiscal_year",
                "deflator",
                pl.col("quarters").alias("deflator_quarters"),
            ),
            on="fiscal_year",
            how="left",
        )
        .with_columns(one_time.fill_null(0))
        .with_columns(
            ((pl.col("budget_k") - one_time) * rebase).alias("real_budget"),
            ((pl.col("general_fund") - one_time) * rebase).alias("real_general_fund"),
            (pl.col("fte") * pl.col("productivity") / productivity_base).alias(
                "fte_adjusted"
            ),
        )
    )
    return frame.select(
        "fiscal_year",
        "budget_k",
        "construction",
        "one_time",
        "real_budget",
        "general_fund",
        "real_general_fund",
        "fte",
        "fte_source",
        "fte_reimbursable",
        "productivity",
        "fte_adjusted",
        "deflator_quarters",
        pl.col("real_budget").log().alias("log_budget"),
        pl.col("real_general_fund").log().alias("log_general_fund"),
        pl.col("fte").log().alias("log_fte"),
        pl.col("fte_adjusted").log().alias("log_fte_adjusted"),
    ).sort("fiscal_year")


def latest_levels(panel: pl.DataFrame) -> pl.DataFrame:
    """Total nonfarm employment levels of the latest `cesvinall` vintage, in thousands."""
    levels = panel.filter(
        pl.col("vintage_id") == LATEST_VINTAGE,
        pl.col("sector") == TOTAL_NONFARM,
        pl.col("measure") == "level",
    ).select("reference_month", "seasonal_status", level="value_thousands")
    repeated = levels.filter(
        pl.struct("reference_month", "seasonal_status").is_duplicated()
    )
    if repeated.height:
        raise ValueError(
            f"{repeated.height} level rows repeat a month and seasonal status "
            f"in {LATEST_VINTAGE}"
        )
    return levels


def _in_span(revisions: pl.DataFrame) -> pl.DataFrame:
    return revisions.with_columns(
        fiscal_year("reference_month").alias("fiscal_year")
    ).filter(pl.col("fiscal_year").is_between(FIRST_YEAR, PLAN_YEAR))


def _with_levels(revisions: pl.DataFrame, levels: pl.DataFrame) -> pl.DataFrame:
    return _in_span(revisions).join(
        levels, on=["reference_month", "seasonal_status"], how="left"
    )


def dropped_without_level(revisions: pl.DataFrame, levels: pl.DataFrame) -> int:
    """How many revision rows of FY1979 to FY2026 have no level, so `revision_sample` drops them."""
    return _with_levels(revisions, levels)["level"].null_count()


def revision_sample(
    revisions: pl.DataFrame, days: pl.DataFrame, levels: pl.DataFrame
) -> pl.DataFrame:
    """The revisions of FY1979 to FY2026 in percent of the month's level, each with its sample."""
    return (
        _with_levels(revisions, levels)
        .filter(pl.col("level").is_not_null())
        .join(
            days.select("reference_month", "release_date"),
            on="reference_month",
            how="left",
        )
        .with_columns(
            revision_percent=100 * pl.col("absolute_revision") / pl.col("level"),
            sample=pl.when(pl.col("lapse_delayed"))
            .then(pl.lit(LAPSE))
            .when(pl.col("period") == PANDEMIC)
            .then(pl.lit(PANDEMIC))
            .when(pl.col("fiscal_year") == PLAN_YEAR)
            .then(pl.lit(FY2026))
            .otherwise(pl.lit(MAIN)),
        )
    )


def _month_counts(rows: pl.DataFrame) -> pl.DataFrame:
    """Months in the sample for each fiscal year, F to S and F to T, equal across statuses."""
    counts = rows.group_by("fiscal_year", "seasonal_status", "transition").agg(
        pl.col("reference_month").n_unique().alias("months")
    )
    by_status = counts.pivot(
        "seasonal_status", index=["fiscal_year", "transition"], values="months"
    )
    by_status = by_status.with_columns(
        pl.lit(None, dtype=pl.UInt32).alias(status)
        for status in ("NSA", "SA")
        if status not in by_status.columns
    )
    unequal = by_status.filter(pl.col("NSA").fill_null(0) != pl.col("SA").fill_null(0))
    if unequal.height:
        years = ", ".join(str(y) for y in sorted(set(unequal["fiscal_year"])))
        raise ValueError(f"NSA and SA month counts differ in FY{years}")
    return (
        counts.filter(pl.col("seasonal_status") == "NSA")
        .with_columns(("n_" + pl.col("transition").str.to_lowercase()).alias("column"))
        .pivot("column", index="fiscal_year", values="months")
    )


def fiscal_year_table(sample: pl.DataFrame, covs: pl.DataFrame) -> pl.DataFrame:
    """FY1979 to FY2026: month counts, mean revisions in percent, and the covariates."""
    rows = sample.filter(pl.col("sample").is_in([MAIN, FY2026]))
    counts = _month_counts(rows)
    means = (
        rows.with_columns(column=pl.col("seasonal_status") + "_" + pl.col("transition"))
        .group_by("fiscal_year", "column")
        .agg(pl.col("revision_percent").mean())
        .pivot("column", index="fiscal_year", values="revision_percent")
    )
    table = _years().join(counts, on="fiscal_year", how="left")
    table = table.with_columns(
        pl.col(c).fill_null(0).cast(pl.Int64)
        if c in table.columns
        else pl.lit(0, dtype=pl.Int64).alias(c)
        for c in ("n_f_s", "n_f_t")
    )
    means = means.with_columns(
        pl.lit(None, dtype=pl.Float64).alias(c)
        for c in REVISION_COLUMNS
        if c not in means.columns
    )
    return (
        table.select("fiscal_year", "n_f_s", "n_f_t")
        .join(
            means.select("fiscal_year", *REVISION_COLUMNS), on="fiscal_year", how="left"
        )
        .join(covs, on="fiscal_year", how="left")
        .sort("fiscal_year")
    )
