"""The O14 revision sample, its benchmark-year rule and its five checks.

O14 asks whether the size of a CES revision moves with the sample coverage and the relative
standard error (RSE) of Table 1 of BLS's annual benchmark article. The design is in
`specs/completed/ces-revision-drivers-stage-6.md`. This module builds the revision sample of the 11
supersectors and total nonfarm from `stage_changes.parquet` and the `cesvinall` first-print
levels of `panel.parquet`, gives each month the benchmark year of its table, and checks the
inputs before any fit. `fit_frame` joins one covariate to the main sample's supersector
rows, and the fits regress the revision on it by ordinary least squares with CR1 errors.
"""

from dataclasses import dataclass
from datetime import date

import numpy as np
import polars as pl
from scipy import stats

from ces_revisions.collection_window import (
    CONFIDENCE,
    DROPPED_MONTHS,
    PANDEMIC_MONTHS,
    TRANSITIONS,
    five_week_interval,
    ols_clustered,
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

COVARIATES = ("coverage", "rse_level", "rse_change")
COVARIATE_YEARS = {
    "coverage": (2003, 2025),
    "rse_level": (2003, 2009),
    "rse_change": (2018, 2025),
}
# Coverage per 10 points; RSE per 0.1 percentage point, the rounding unit of the table.
CONTRAST_UNIT = {"coverage": 10.0, "rse_level": 0.1, "rse_change": 0.1}
READINGS = ("within", "across")
FORMS = ("trend", "year")
FIT_KEYS = ["covariate", "seasonal_status", "transition", "reading", "form"]
_SEASONAL_STATUSES = ("NSA", "SA")
_LEAVE_OUT = {"benchmark_year": "benchmark_year", "supersector": "sector"}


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


def fit_frame(
    sample: pl.DataFrame, covariates: pl.DataFrame, covariate: str
) -> pl.DataFrame:
    """The main supersector rows in the covariate's years, with the covariate as `x`."""
    first, last = COVARIATE_YEARS[covariate]
    return (
        sample.filter(
            pl.col("sample") == "main",
            pl.col("sector").is_in(SUPERSECTORS),
            pl.col("benchmark_year").is_between(first, last),
        )
        .join(
            covariates.select("sector", "benchmark_year", x=pl.col(covariate)),
            on=["sector", "benchmark_year"],
            how="inner",
        )
        .filter(pl.col("x").is_not_null())
    )


@dataclass(frozen=True)
class ContrastFit:
    """One fit's contrast, its CR1 standard error and its t interval on `clusters - 1`."""

    n: int
    clusters: int
    contrast: float
    se: float
    low: float
    high: float


def _dummies(values: np.ndarray) -> list[np.ndarray]:
    """A dummy for each level present after the first."""
    return [values == level for level in np.unique(values)[1:]]


def _design(frame: pl.DataFrame, *, reading: str, form: str) -> np.ndarray:
    """Intercept, `x`, supersector dummies (within), month dummies, 5-week, year terms.

    `x` is column 1. Every dummy set is built from the rows present.
    """
    sector = frame["sector"].to_numpy()
    month = frame["reference_month"].dt.month().to_numpy()
    year = frame["benchmark_year"].to_numpy()
    columns = [np.ones(frame.height), frame["x"].to_numpy()]
    if reading == "within":
        columns += _dummies(sector)
    columns += [*_dummies(month), frame["five_week"].to_numpy()]
    if form == "trend":
        columns.append(year - year.min())
    else:
        columns += _dummies(year)
    return np.column_stack(columns).astype(float)


def _clusters(frame: pl.DataFrame, cluster: str) -> np.ndarray:
    year = frame["benchmark_year"].to_numpy().astype(np.int64)
    if cluster == "year":
        return year
    if cluster == "sector_year":
        return year * 100 + frame["sector"].cast(pl.Int64).to_numpy()
    raise ValueError(f"unknown cluster {cluster!r}")


def fit_contrast(
    frame: pl.DataFrame,
    covariate: str,
    *,
    reading: str,
    form: str,
    cluster: str = "year",
) -> ContrastFit:
    """The contrast of one OLS fit of `revision`, with CR1 errors clustered by `cluster`.

    `se`, `low` and `high` are on the contrast's scale, `CONTRAST_UNIT[covariate]` times `x`.
    """
    x = _design(frame, reading=reading, form=form)
    groups = _clusters(frame, cluster)
    beta, se = ols_clustered(frame["revision"].to_numpy().astype(float), x, groups)
    unit = CONTRAST_UNIT[covariate]
    clusters = len(np.unique(groups))
    contrast, contrast_se = unit * float(beta[1]), unit * float(se[1])
    half = float(stats.t.ppf((1 + CONFIDENCE) / 2, clusters - 1)) * contrast_se
    return ContrastFit(
        n=frame.height,
        clusters=clusters,
        contrast=contrast,
        se=contrast_se,
        low=contrast - half,
        high=contrast + half,
    )


def _groups(sample: pl.DataFrame, covariates: pl.DataFrame, readings=READINGS):
    """Each fit's keys and its frame, in `FIT_KEYS` order."""
    for covariate in COVARIATES:
        frame = fit_frame(sample, covariates, covariate)
        for status in _SEASONAL_STATUSES:
            for transition in TRANSITIONS:
                group = frame.filter(
                    pl.col("seasonal_status") == status,
                    pl.col("transition") == transition,
                )
                for reading in readings:
                    for form in FORMS:
                        keys = {
                            "covariate": covariate,
                            "seasonal_status": status,
                            "transition": transition,
                            "reading": reading,
                            "form": form,
                        }
                        yield keys, group


def association_fits(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame:
    """The 48 fits, each with its year-clustered and its sector-year-clustered interval."""
    rows = []
    for keys, group in _groups(sample, covariates):
        options = {"reading": keys["reading"], "form": keys["form"]}
        fit = fit_contrast(group, keys["covariate"], **options)
        wide = fit_contrast(group, keys["covariate"], cluster="sector_year", **options)
        rows.append(
            {
                **keys,
                "n": fit.n,
                "clusters": fit.clusters,
                "contrast": fit.contrast,
                "se": fit.se,
                "low": fit.low,
                "high": fit.high,
                "sector_year_clusters": wide.clusters,
                "sector_year_low": wide.low,
                "sector_year_high": wide.high,
            }
        )
    return pl.DataFrame(rows).sort(FIT_KEYS)


def ruled_out(fits: pl.DataFrame) -> pl.DataFrame:
    """For each covariate, status and transition, the span of both forms' within intervals."""
    keys = ["covariate", "seasonal_status", "transition"]
    return (
        fits.filter(pl.col("reading") == "within")
        .group_by(keys)
        .agg(low=pl.col("low").min(), high=pl.col("high").max())
        .sort(keys)
    )


def benchmark_month_refits(
    sample: pl.DataFrame, covariates: pl.DataFrame
) -> pl.DataFrame:
    """The 24 within fits, each beside its refit without the benchmark-affected months."""
    rows = []
    for keys, group in _groups(sample, covariates, readings=("within",)):
        options = {"reading": "within", "form": keys["form"]}
        fit = fit_contrast(group, keys["covariate"], **options)
        refit = fit_contrast(
            group.filter(~pl.col("benchmark_month")), keys["covariate"], **options
        )
        rows.append(
            {
                **keys,
                "n": fit.n,
                "contrast": fit.contrast,
                "low": fit.low,
                "high": fit.high,
                "refit_n": refit.n,
                "refit_contrast": refit.contrast,
                "refit_low": refit.low,
                "refit_high": refit.high,
            }
        )
    return pl.DataFrame(rows).sort(FIT_KEYS)


def leave_one_out(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame:
    """Each within fit refit without each benchmark year, then without each supersector.

    `influential` names the year or supersector whose removal moves the contrast furthest
    from the full fit's.
    """
    rows = []
    for keys, group in _groups(sample, covariates, readings=("within",)):
        options = {"reading": "within", "form": keys["form"]}
        full = fit_contrast(group, keys["covariate"], **options).contrast
        for dropped, column in _LEAVE_OUT.items():
            refits = {
                str(unit): fit_contrast(
                    group.filter(pl.col(column) != unit), keys["covariate"], **options
                ).contrast
                for unit in group[column].unique().sort()
            }
            influential = max(refits, key=lambda unit: abs(refits[unit] - full))
            rows.append(
                {
                    **keys,
                    "dropped": dropped,
                    "refits": len(refits),
                    "contrast": full,
                    "min_contrast": min(refits.values()),
                    "max_contrast": max(refits.values()),
                    "influential": influential,
                    "influential_contrast": refits[influential],
                }
            )
    return pl.DataFrame(rows).sort([*FIT_KEYS, "dropped"])
