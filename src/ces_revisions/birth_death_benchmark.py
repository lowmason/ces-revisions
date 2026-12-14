"""O13: the CES net birth-death forecast against the benchmark revision.

The design is `specs/ces-revision-drivers-stage-5.md`. This part holds the
forecast in force for each month, the April-to-March benchmark spans, the
method-change regimes, and the four source checks that run before any fit.
Everything is NSA and in thousands of jobs. Sector `00` is total private in
`birth_death.parquet` and total nonfarm in `benchmarks.parquet`, so the two
constants below name them apart.
"""

from dataclasses import dataclass
from datetime import date

import polars as pl

TOTAL_PRIVATE = "00"
TOTAL_NONFARM = "00"
GOVERNMENT = "90"
PRIVATE_SUPERSECTORS = ("10", "20", "30", "40", "50", "55", "60", "65", "70", "80")
SUPERSECTOR_NAMES = {
    "10": "Mining and logging",
    "20": "Construction",
    "30": "Manufacturing",
    "40": "Trade, transportation, and utilities",
    "50": "Information",
    "55": "Financial activities",
    "60": "Professional and business services",
    "65": "Private education and health services",
    "70": "Leisure and hospitality",
    "80": "Other services",
}

FIRST_PROXY_YEAR = 2004
FIRST_ERROR_YEAR = 2009
LAST_FIT_YEAR = 2025
MARK_YEAR = 2026
ARTICLE_MATCH_FROM = 2011
FIRST_CONTRIBUTION_YEAR = 2003

MONTHS_PER_SPAN = 12
CONTRIBUTION_ROWS = 11
SUM_TOLERANCE = 1e-6

REGIMES = (
    "annual",
    "quarterly",
    "pandemic",
    "post_benchmark_sample",
    "preliminary_sample",
)
BASE_REGIME = "annual"

POST_BENCHMARK = "post_benchmark"
PRELIMINARY = "preliminary"
# Lower rank wins: the post-benchmark table replaces the preliminary one.
SCHEDULE_RANK = {POST_BENCHMARK: 0, PRELIMINARY: 1}


@dataclass(frozen=True)
class MethodChange:
    """A date from which a forecast regime applies to some schedule tables."""

    regime: str
    effective: date
    schedules: frozenset[str]
    description: str


METHOD_CHANGES = (
    MethodChange(
        "quarterly",
        date(2011, 1, 1),
        frozenset({POST_BENCHMARK, PRELIMINARY}),
        "Forecasts are made quarterly from the January 2011 estimates.",
    ),
    MethodChange(
        "pandemic",
        date(2020, 3, 1),
        frozenset({POST_BENCHMARK, PRELIMINARY}),
        "The pandemic modification applies from the final March 2020 estimate.",
    ),
    MethodChange(
        "post_benchmark_sample",
        date(2024, 4, 1),
        frozenset({POST_BENCHMARK}),
        "Current sample information enters the post-benchmark forecasts "
        "from the 2024 benchmark, starting April 2024.",
    ),
    MethodChange(
        "preliminary_sample",
        date(2026, 1, 1),
        frozenset({PRELIMINARY}),
        "Current sample information enters the first preliminary forecasts "
        "from January 2026.",
    ),
)


def span_year(column: str | pl.Expr) -> pl.Expr:
    """The benchmark year of a month: April of b - 1 to March of b is year b."""
    month = pl.col(column) if isinstance(column, str) else column
    return (
        pl.when(month.dt.month() >= 4)
        .then(month.dt.year() + 1)
        .otherwise(month.dt.year())
        .cast(pl.Int32)
    )


def _regime_expr() -> pl.Expr:
    regime = pl.lit(BASE_REGIME)
    for change in sorted(METHOD_CHANGES, key=lambda c: c.effective):
        applies = (pl.col("reference_month") >= change.effective) & pl.col(
            "schedule_kind"
        ).is_in(sorted(change.schedules))
        regime = pl.when(applies).then(pl.lit(change.regime)).otherwise(regime)
    return regime


def forecasts_in_force(birth_death: pl.DataFrame) -> pl.DataFrame:
    """The forecast BLS used for each month and sector.

    The `post_benchmark` row wins where one exists, else the `preliminary` row.
    """
    schedule = birth_death.filter(pl.col("series_kind") == "published_schedule")
    unknown = set(schedule["schedule_kind"].unique().to_list()) - set(SCHEDULE_RANK)
    if unknown:
        raise ValueError(f"unknown schedule_kind {sorted(unknown, key=str)}")
    keys = ["reference_month", "sector", "schedule_kind"]
    duplicated = schedule.group_by(keys).len().filter(pl.col("len") > 1).sort(keys)
    if duplicated.height:
        first = duplicated.row(0, named=True)
        raise ValueError(
            f"{duplicated.height} duplicated published_schedule keys, first: "
            f"{first['reference_month']:%Y-%m} sector {first['sector']} "
            f"schedule_kind {first['schedule_kind']}"
        )
    rank = pl.col("schedule_kind").replace_strict(SCHEDULE_RANK, return_dtype=pl.Int8)
    return (
        schedule.sort(["reference_month", "sector", rank])
        .unique(subset=["reference_month", "sector"], keep="first", maintain_order=True)
        .select(
            "reference_month",
            "sector",
            "schedule_kind",
            pl.col("value_thousands").cast(pl.Float64).alias("forecast"),
            span_year("reference_month").alias("benchmark_year"),
            _regime_expr().alias("regime"),
        )
        .sort(["reference_month", "sector"])
    )


def _change_marks(span_start: date, span_end: date) -> str:
    marks = [
        f"{change.effective:%Y-%m}"
        for change in sorted(METHOD_CHANGES, key=lambda c: c.effective)
        if span_start <= change.effective <= span_end
    ]
    return ", ".join(marks)


def spans(in_force: pl.DataFrame) -> pl.DataFrame:
    """One row per benchmark year: its regime, whether it straddles a change."""
    rows = []
    months = in_force.filter(pl.col("sector") == TOTAL_PRIVATE).sort("reference_month")
    for year, group in months.group_by("benchmark_year", maintain_order=True):
        benchmark_year = year[0]
        span_start = date(benchmark_year - 1, 4, 1)
        span_end = date(benchmark_year, 3, 1)
        regimes = group["regime"]
        rows.append(
            {
                "benchmark_year": benchmark_year,
                "span_start": span_start,
                "span_end": span_end,
                "regime": regimes[0],
                "straddles": regimes.n_unique() > 1,
                "change_marks": _change_marks(span_start, span_end),
            }
        )
    return pl.DataFrame(
        rows,
        schema={
            "benchmark_year": pl.Int32,
            "span_start": pl.Date,
            "span_end": pl.Date,
            "regime": pl.String,
            "straddles": pl.Boolean,
            "change_marks": pl.String,
        },
    ).sort("benchmark_year")


def forecast_sums(in_force: pl.DataFrame) -> pl.DataFrame:
    """The forecast in force summed over each benchmark year's span."""
    return (
        in_force.group_by(["benchmark_year", "sector"])
        .agg(
            pl.col("forecast").sum().alias("forecast_sum"),
            pl.len().alias("months"),
        )
        .sort(["benchmark_year", "sector"])
    )


def supersector_sum_failures(in_force: pl.DataFrame) -> list[str]:
    """Each month's private supersector forecasts must sum to total private."""
    in_range = in_force.filter(
        pl.col("benchmark_year").is_between(FIRST_PROXY_YEAR, MARK_YEAR)
    )
    total = in_range.filter(pl.col("sector") == TOTAL_PRIVATE).select(
        "reference_month", pl.col("forecast").alias("total")
    )
    parts = (
        in_range.filter(pl.col("sector").is_in(PRIVATE_SUPERSECTORS))
        .group_by("reference_month")
        .agg(pl.col("forecast").sum().alias("parts"))
    )
    joined = total.join(parts, on="reference_month", how="full", coalesce=True)
    failures = []
    for row in joined.sort("reference_month").iter_rows(named=True):
        total_value, parts_value = row["total"], row["parts"]
        if (
            total_value is None
            or parts_value is None
            or abs(total_value - parts_value) > SUM_TOLERANCE
        ):
            failures.append(
                f"{row['reference_month']:%Y-%m} sector {TOTAL_PRIVATE}: "
                f"supersectors sum to {parts_value} against total private {total_value}"
            )
    return failures


def month_count_failures(in_force: pl.DataFrame) -> list[str]:
    """Each span from 2004 to 2026 has 12 months for total private and each supersector."""
    counts = {
        (row["benchmark_year"], row["sector"]): row["months"]
        for row in forecast_sums(in_force).iter_rows(named=True)
    }
    failures = []
    for year in range(FIRST_PROXY_YEAR, MARK_YEAR + 1):
        for sector in (TOTAL_PRIVATE, *PRIVATE_SUPERSECTORS):
            months = counts.get((year, sector), 0)
            if months != MONTHS_PER_SPAN:
                failures.append(
                    f"span {year} sector {sector}: {months} months of forecasts, "
                    f"expected {MONTHS_PER_SPAN}"
                )
    return failures


def _article_forecasts(birth_death: pl.DataFrame) -> dict[int, float]:
    rows = birth_death.filter(
        (pl.col("series_kind") == "forecast_vs_realized")
        & (pl.col("frequency") == "annual")
        & (pl.col("value_kind") == "forecast")
        & (pl.col("sector") == TOTAL_PRIVATE)
    )
    return dict(
        zip(
            rows["benchmark_year"].to_list(),
            rows["value_thousands"].to_list(),
            strict=True,
        )
    )


def _total_private_sums(sums: pl.DataFrame) -> dict[int, float]:
    rows = sums.filter(pl.col("sector") == TOTAL_PRIVATE)
    return dict(
        zip(
            rows["benchmark_year"].to_list(),
            rows["forecast_sum"].to_list(),
            strict=True,
        )
    )


def article_forecast_failures(
    sums: pl.DataFrame, birth_death: pl.DataFrame
) -> list[str]:
    """From 2011 to 2025 the total private sum equals the article's annual forecast."""
    used = _total_private_sums(sums)
    article = _article_forecasts(birth_death)
    failures = []
    for year in range(ARTICLE_MATCH_FROM, LAST_FIT_YEAR + 1):
        used_value, article_value = used.get(year), article.get(year)
        if (
            used_value is None
            or article_value is None
            or abs(used_value - article_value) > SUM_TOLERANCE
        ):
            failures.append(
                f"{year} sector {TOTAL_PRIVATE}: forecast sum {used_value} "
                f"against article forecast {article_value}"
            )
    return failures


def contribution_failures(benchmarks: pl.DataFrame) -> list[str]:
    """The 11 final contributions sum to the article's total, never Table 5's."""
    final = benchmarks.filter(pl.col("benchmark_status") == "final")
    contributions = (
        final.filter(pl.col("row_kind") == "sector_contribution")
        .group_by("benchmark_year")
        .agg(
            pl.col("revision_thousands").sum().alias("total"),
            pl.len().alias("rows"),
        )
    )
    contributed = {
        row["benchmark_year"]: row for row in contributions.iter_rows(named=True)
    }
    anchors = final.filter(pl.col("row_kind") == "anchor")
    article = dict(
        zip(
            anchors["benchmark_year"].to_list(),
            anchors["article_revision_thousands"].to_list(),
            strict=True,
        )
    )
    failures = []
    for year in range(FIRST_CONTRIBUTION_YEAR, LAST_FIT_YEAR + 1):
        row = contributed.get(year)
        total = article.get(year)
        count = row["rows"] if row else 0
        summed = row["total"] if row else None
        if (
            count != CONTRIBUTION_ROWS
            or total is None
            or summed is None
            or abs(summed - total) > SUM_TOLERANCE
        ):
            failures.append(
                f"{year} sector {TOTAL_NONFARM}: {count} contributions sum to {summed} "
                f"against article total {total}"
            )
    return failures


def run_checks(birth_death: pl.DataFrame, benchmarks: pl.DataFrame) -> list[str]:
    """Every failure message of the four checks, each prefixed by its check's name."""
    in_force = forecasts_in_force(birth_death)
    sums = forecast_sums(in_force)
    checks = (
        ("supersector_sum", supersector_sum_failures(in_force)),
        ("month_count", month_count_failures(in_force)),
        ("article_forecast", article_forecast_failures(sums, birth_death)),
        ("contribution", contribution_failures(benchmarks)),
    )
    return [f"{name}: {message}" for name, messages in checks for message in messages]


def forecast_reconciliation(
    sums: pl.DataFrame, birth_death: pl.DataFrame
) -> pl.DataFrame:
    """The forecast used against the article's, for each year 2009 to 2025."""
    used = _total_private_sums(sums)
    article = _article_forecasts(birth_death)
    rows = [
        {
            "benchmark_year": year,
            "used_forecast": used.get(year),
            "article_forecast": article.get(year),
        }
        for year in range(FIRST_ERROR_YEAR, LAST_FIT_YEAR + 1)
    ]
    return pl.DataFrame(
        rows,
        schema={
            "benchmark_year": pl.Int32,
            "used_forecast": pl.Float64,
            "article_forecast": pl.Float64,
        },
    ).with_columns(
        (pl.col("used_forecast") - pl.col("article_forecast")).alias("difference")
    )


def anchor_differences(benchmarks: pl.DataFrame) -> pl.DataFrame:
    """The final anchor years where the article's total differs from Table 5's."""
    return (
        benchmarks.filter(
            (pl.col("benchmark_status") == "final")
            & (pl.col("row_kind") == "anchor")
            & pl.col("article_revision_thousands").is_not_null()
            & (pl.col("article_revision_thousands") != pl.col("revision_thousands"))
        )
        .select(
            "benchmark_year",
            pl.col("article_revision_thousands").alias("article_total"),
            pl.col("revision_thousands").alias("table_5_total"),
            (pl.col("article_revision_thousands") - pl.col("revision_thousands")).alias(
                "difference"
            ),
            "discrepancy_status",
        )
        .sort("benchmark_year")
    )
