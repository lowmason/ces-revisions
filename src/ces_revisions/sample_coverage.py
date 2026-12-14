"""The O14 revision sample, its benchmark-year rule and its five checks.

O14 asks whether the size of a CES revision moves with the sample coverage and the relative
standard error (RSE) of Table 1 of BLS's annual benchmark article. The design is in
`specs/ces-revision-drivers-stage-6.md`. This module builds the revision sample of the 11
supersectors and total nonfarm from `stage_changes.parquet` and the `cesvinall` first-print
levels of `panel.parquet`, gives each month the benchmark year of its table, and checks the
inputs before any fit. It joins nothing to coverage or RSE.
"""

from datetime import date

import polars as pl

from ces_revisions.collection_window import (
    DROPPED_MONTHS,
    PANDEMIC_MONTHS,
    TRANSITIONS,
    five_week_interval,
)

TOTAL_NONFARM = "00"
GOVERNMENT = "90"
SUPERSECTORS = ("10", "20", "30", "40", "50", "55", "60", "65", "70", "80", "90")
SECTORS = (TOTAL_NONFARM, *SUPERSECTORS)
FIRST_TABLE_YEAR = 2003
LAST_TABLE_YEAR = 2025
MISSING_TABLE_YEAR = 2012
# The calendar months whose later estimate comes from a benchmark release.
BENCHMARK_MONTHS = {"F_S": (12,), "F_T": (11, 12)}

REVISION_COLUMNS = ("NSA_F_S", "NSA_F_T", "SA_F_S", "SA_F_T")
_APART_GROUPS = ("pandemic", "lapse")

_PRIVATE_SUPERSECTORS = tuple(s for s in SUPERSECTORS if s != GOVERNMENT)
_COVERAGE_YEARS = range(2002, LAST_TABLE_YEAR + 1)
_LEVEL_RSE_YEARS = range(2002, 2010)
_CHANGE_RSE_YEARS = range(2016, LAST_TABLE_YEAR + 1)
_GAP_RSE_YEARS = (2016, 2017)
_STATUS_KEYS = ["sector", "reference_month", "seasonal_status"]


def benchmark_year(column: str | pl.Expr) -> pl.Expr:
    """The benchmark year of a reference month: its year from April on, else the year less 1."""
    month = pl.col(column) if isinstance(column, str) else column
    return (
        pl.when(month.dt.month() >= 4)
        .then(month.dt.year())
        .otherwise(month.dt.year() - 1)
        .cast(pl.Int32)
    )


def _observed_changes(changes: pl.DataFrame) -> pl.DataFrame:
    """The kept `cesvinall` change rows, after the dropped months leave."""
    return changes.filter(
        pl.col("source") == "cesvinall",
        pl.col("status") == "observed",
        pl.col("sector").is_in(SECTORS),
        ~pl.col("reference_month").is_in(DROPPED_MONTHS),
    )


def _first_levels(panel: pl.DataFrame) -> pl.DataFrame:
    return panel.filter(
        pl.col("source") == "cesvinall",
        pl.col("measure") == "level",
        pl.col("release_stage") == "F",
        pl.col("sector").is_in(SECTORS),
        ~pl.col("reference_month").is_in(DROPPED_MONTHS),
    )


def revision_sample(
    changes: pl.DataFrame, panel: pl.DataFrame, days: pl.DataFrame
) -> pl.DataFrame:
    """One row per sector, month, seasonal status and transition with all three estimates."""
    observed = _observed_changes(changes)
    first = observed.filter(pl.col("release_stage") == "F").select(
        *_STATUS_KEYS,
        first_change="change_thousands",
        first_release_month="release_month",
    )
    levels = (
        _first_levels(panel)
        .filter(pl.col("value_thousands").is_not_null())
        .select(*_STATUS_KEYS, first_level="value_thousands")
    )
    rows = pl.concat(
        first.join(
            observed.filter(pl.col("release_stage") == stage).select(
                *_STATUS_KEYS,
                later_change="change_thousands",
                later_release_month="release_month",
            ),
            on=_STATUS_KEYS,
            how="inner",
        ).with_columns(transition=pl.lit(transition))
        for transition, stage in TRANSITIONS.items()
    ).join(levels, on=_STATUS_KEYS, how="inner")
    joined = rows.join(
        days.select("reference_month", "lapse_delayed"),
        on="reference_month",
        how="left",
    )
    missing = joined.filter(pl.col("lapse_delayed").is_null())
    if missing.height:
        months = sorted({m.strftime("%Y-%m") for m in missing["reference_month"]})
        raise ValueError(f"no collection-days row for revised months {months}")
    pandemic_start, pandemic_end = PANDEMIC_MONTHS
    return joined.select(
        *_STATUS_KEYS,
        "transition",
        "first_change",
        "later_change",
        "first_level",
        "first_release_month",
        "later_release_month",
        revision=100
        * (pl.col("later_change") - pl.col("first_change")).abs()
        / pl.col("first_level"),
        benchmark_year=benchmark_year("reference_month"),
        five_week=pl.col("reference_month").map_elements(
            five_week_interval, return_dtype=pl.Boolean
        ),
        lapse_delayed="lapse_delayed",
        benchmark_month=pl.any_horizontal(
            (pl.col("transition") == transition)
            & pl.col("reference_month").dt.month().is_in(months)
            for transition, months in BENCHMARK_MONTHS.items()
        ),
        sample=pl.when(pl.col("lapse_delayed"))
        .then(pl.lit("lapse"))
        .when(pl.col("reference_month").is_between(pandemic_start, pandemic_end))
        .then(pl.lit("pandemic"))
        .otherwise(pl.lit("main")),
    ).sort(*_STATUS_KEYS, "transition")


def _label(month: date) -> str:
    return month.strftime("%Y-%m")


def key_failures(changes: pl.DataFrame, panel: pl.DataFrame) -> list[str]:
    """Check 1: one change row for each key, and one non-null F level for each F change."""
    observed = _observed_changes(changes)
    failures = []
    keys = [*_STATUS_KEYS, "release_stage"]
    duplicated = observed.group_by(keys).len().filter(pl.col("len") > 1).sort(keys)
    for sector, month, status, stage, count in duplicated.iter_rows():
        failures.append(
            f"sector {sector}, {_label(month)}, {status}, stage {stage}: {count} change rows"
        )
    level_counts = (
        _first_levels(panel)
        .filter(pl.col("value_thousands").is_not_null())
        .group_by(_STATUS_KEYS)
        .len()
    )
    first = (
        observed.filter(pl.col("release_stage") == "F")
        .select(_STATUS_KEYS)
        .unique()
        .join(level_counts, on=_STATUS_KEYS, how="left")
        .with_columns(pl.col("len").fill_null(0))
        .filter(pl.col("len") != 1)
        .sort(_STATUS_KEYS)
    )
    for sector, month, status, count in first.iter_rows():
        failures.append(
            f"sector {sector}, {_label(month)}, {status}: {count} non-null F levels"
        )
    return failures


def _by_year_sector(sample_panel: pl.DataFrame) -> dict[tuple[int, str], dict]:
    return {
        (row["benchmark_year"], row["sector"]): row
        for row in sample_panel.iter_rows(named=True)
    }


def coverage_failures(sample_panel: pl.DataFrame) -> list[str]:
    """Check 2: coverage is null for every sector in 2012 and published in every other year."""
    rows = _by_year_sector(sample_panel)
    failures = []
    for year in _COVERAGE_YEARS:
        for sector in SECTORS:
            row = rows.get((year, sector))
            if row is None:
                failures.append(f"coverage {year}, sector {sector}: no row")
                continue
            has_value = row["coverage_percent"] is not None
            if year == MISSING_TABLE_YEAR and has_value:
                failures.append(
                    f"coverage {year}, sector {sector}: a value in the missing year"
                )
            elif year != MISSING_TABLE_YEAR and not has_value:
                failures.append(f"coverage {year}, sector {sector}: null")
    return failures


def _expected_rse(year: int, sector: str) -> str | None:
    """The RSE measure that a published value must carry, or None when it must be null."""
    if year in _LEVEL_RSE_YEARS:
        return None if sector == GOVERNMENT else "level"
    if year in _CHANGE_RSE_YEARS:
        gap = year in _GAP_RSE_YEARS and sector in _PRIVATE_SUPERSECTORS
        return None if gap else "one_month_change"
    return None


def rse_failures(sample_panel: pl.DataFrame) -> list[str]:
    """Check 3: RSE is published exactly in its two regimes, less the documented gaps."""
    rows = _by_year_sector(sample_panel)
    failures = []
    for year in _COVERAGE_YEARS:
        for sector in SECTORS:
            row = rows.get((year, sector))
            if row is None:
                failures.append(f"rse {year}, sector {sector}: no row")
                continue
            expected = _expected_rse(year, sector)
            has_value = row["rse_value"] is not None
            if expected is None and has_value:
                failures.append(f"rse {year}, sector {sector}: an unexpected value")
            elif expected is not None and not has_value:
                failures.append(f"rse {year}, sector {sector}: missing")
            elif expected is not None and row["rse_measure"] != expected:
                failures.append(
                    f"rse {year}, sector {sector}: measure {row['rse_measure']}, not {expected}"
                )
    return failures


def span_failures(sample: pl.DataFrame) -> list[str]:
    """Check 4: each month lies in April of its benchmark year to March of the next."""
    rule = benchmark_year("reference_month")
    bad = sample.filter(
        (pl.col("benchmark_year") != rule)
        | ~pl.col("benchmark_year").is_between(FIRST_TABLE_YEAR, LAST_TABLE_YEAR)
    )
    months = sorted(
        {(m, y) for m, y in bad.select("reference_month", "benchmark_year").iter_rows()}
    )
    return [
        f"month {_label(month)}: benchmark year {year} is outside the span rule or the tables"
        for month, year in months
    ]


def benchmark_month_failures(sample: pl.DataFrame) -> list[str]:
    """Check 5: `benchmark_month` is true when the later release falls in a later calendar year."""
    crosses = (
        pl.col("later_release_month").dt.year()
        > pl.col("first_release_month").dt.year()
    )
    bad = sample.filter(pl.col("benchmark_month") != crosses)
    keys = ["sector", "reference_month", "seasonal_status", "transition"]
    return [
        f"sector {sector}, {_label(month)}, {status}, {transition}: "
        f"benchmark_month disagrees with the release years"
        for sector, month, status, transition in bad.select(keys)
        .unique()
        .sort(keys)
        .iter_rows()
    ]


def run_checks(
    changes: pl.DataFrame,
    panel: pl.DataFrame,
    sample_panel: pl.DataFrame,
    sample: pl.DataFrame,
) -> list[str]:
    """The five checks, each failure prefixed by its check's name."""
    named = [
        ("keys", key_failures(changes, panel)),
        ("coverage", coverage_failures(sample_panel)),
        ("rse", rse_failures(sample_panel)),
        ("spans", span_failures(sample)),
        ("benchmark months", benchmark_month_failures(sample)),
    ]
    return [f"{name}: {message}" for name, messages in named for message in messages]


def covariates(sample_panel: pl.DataFrame) -> pl.DataFrame:
    """One row per benchmark year and sector: coverage and RSE, with RSE split by regime."""
    rse = pl.col("rse_value")
    measure = pl.col("rse_measure")
    return sample_panel.select(
        "benchmark_year",
        "sector",
        coverage=pl.col("coverage_percent").cast(pl.Float64),
        rse_level=pl.when(measure == "level").then(rse),
        rse_change=pl.when(measure == "one_month_change").then(rse),
        rse_value="rse_value",
        rse_measure="rse_measure",
        rse_definition_break="rse_definition_break",
    )


def _mean_columns() -> list[pl.Expr]:
    """The mean revision of each seasonal status and transition, named by `REVISION_COLUMNS`."""
    expressions = []
    for name in REVISION_COLUMNS:
        status, transition = name.split("_", 1)
        in_cell = (pl.col("seasonal_status") == status) & (
            pl.col("transition") == transition
        )
        expressions.append(pl.col("revision").filter(in_cell).mean().alias(name))
    return expressions


def _month_count(status: str, transition: str) -> pl.Expr:
    in_cell = (pl.col("seasonal_status") == status) & (
        pl.col("transition") == transition
    )
    return in_cell.sum().cast(pl.Int64)


def sector_year_table(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame:
    """One row per sector and benchmark year of 2003-2025, from the main sample's months."""
    years = range(FIRST_TABLE_YEAR, LAST_TABLE_YEAR + 1)
    main = sample.filter(
        pl.col("sample") == "main", pl.col("benchmark_year").is_in(years)
    )
    cells = main.group_by("sector", "benchmark_year").agg(
        *_mean_columns(),
        nsa_f_s=_month_count("NSA", "F_S"),
        sa_f_s=_month_count("SA", "F_S"),
        nsa_f_t=_month_count("NSA", "F_T"),
        sa_f_t=_month_count("SA", "F_T"),
    )
    uneven = cells.filter(
        (pl.col("nsa_f_s") != pl.col("sa_f_s"))
        | (pl.col("nsa_f_t") != pl.col("sa_f_t"))
    ).sort("benchmark_year", "sector")
    if uneven.height:
        listed = sorted(
            {
                f"{y} (sector {s})"
                for s, y in uneven.select("sector", "benchmark_year").iter_rows()
            }
        )
        raise ValueError(f"NSA and SA month counts differ in {', '.join(listed)}")
    grid = pl.DataFrame({"sector": list(SECTORS)}).join(
        pl.DataFrame(
            {"benchmark_year": list(years)}, schema={"benchmark_year": pl.Int32}
        ),
        how="cross",
    )
    marks = pl.concat_str(
        pl.when(pl.col("benchmark_year") == MISSING_TABLE_YEAR).then(
            pl.lit("no table")
        ),
        pl.when(pl.col("rse_definition_break").fill_null(False)).then(
            pl.lit("RSE break")
        ),
        pl.when(pl.col("rse_value").is_null()).then(pl.lit("no RSE")),
        separator=", ",
        ignore_nulls=True,
    )
    return (
        grid.join(cells, on=["sector", "benchmark_year"], how="left")
        .join(covariates, on=["sector", "benchmark_year"], how="left")
        .select(
            "sector",
            "benchmark_year",
            months_f_s=pl.col("nsa_f_s").fill_null(0),
            months_f_t=pl.col("nsa_f_t").fill_null(0),
            **{name: pl.col(name) for name in REVISION_COLUMNS},
            coverage="coverage",
            rse_value="rse_value",
            rse_measure="rse_measure",
            marks=marks,
        )
        .sort("sector", "benchmark_year")
    )


def apart_table(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame:
    """One row per sector and group of the months kept apart from the main sample.

    `coverage` is the mean over the group's months of each month's benchmark-year coverage,
    skipping the months whose year has no table.
    """
    apart = sample.filter(pl.col("sample").is_in(_APART_GROUPS))
    means = apart.group_by("sector", "sample").agg(*_mean_columns())
    months = (
        apart.select("sector", "sample", "reference_month", "benchmark_year")
        .unique()
        .join(
            covariates.select("sector", "benchmark_year", "coverage"),
            on=["sector", "benchmark_year"],
            how="left",
        )
        .group_by("sector", "sample")
        .agg(months=pl.len(), coverage=pl.col("coverage").mean())
    )
    grid = pl.DataFrame({"sector": list(SECTORS)}).join(
        pl.DataFrame({"sample": list(_APART_GROUPS)}), how="cross"
    )
    return (
        grid.join(means, on=["sector", "sample"], how="left")
        .join(months, on=["sector", "sample"], how="left")
        .select(
            "sector",
            group="sample",
            months=pl.col("months").fill_null(0).cast(pl.Int64),
            **{name: pl.col(name) for name in REVISION_COLUMNS},
            coverage="coverage",
        )
        .sort("sector", "group", descending=[False, True])
    )
