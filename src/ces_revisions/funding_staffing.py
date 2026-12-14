"""Revision size against BLS funding and staffing, total nonfarm (O11).

O11 (`specs/completed/ces-revision-drivers-stage-4.md`) asks whether the absolute revision of a month's
first over-the-month change moves with BLS's real budget authority or its actual FTE. Each
reference month takes the value of its fiscal year: months from October on belong to the next
year. Real budget authority is the summary table's total less its one-time lines, rebased to
FY2025 dollars with the mean of the four quarters of `GDPDEF` in each fiscal year, all from
one ALFRED vintage. The fits regress the absolute revision on one covariate, a 5-week dummy and
calendar-month effects, with standard errors clustered by fiscal year (CR1).
"""

from __future__ import annotations

import math

import numpy as np
import polars as pl
from scipy import stats

from ces_revisions.collection_window import CONFIDENCE, ols_clustered

BASE_YEAR = 2025
FIRST_YEAR = 2009
LAST_FIT_YEAR = 2025
PLAN_YEAR = 2026
SAMPLES = ("main", "fy2026", "pandemic", "lapse")
COVARIATES = ("budget", "fte")
FORMS = ("no_trend", "trend")
REVISION_COLUMNS = ("NSA_F_S", "NSA_F_T", "SA_F_S", "SA_F_T")
FIT_KEYS = ["seasonal_status", "transition", "covariate", "form"]
_COLUMN = {"budget": "log_real_budget", "fte": "fte_hundreds"}
_FACTOR = {"budget": math.log(0.9), "fte": -1.0}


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


def _years() -> pl.DataFrame:
    return pl.DataFrame(
        {"fiscal_year": range(FIRST_YEAR, PLAN_YEAR + 1)},
        schema={"fiscal_year": pl.Int32},
    )


def revision_sample(revisions: pl.DataFrame, days: pl.DataFrame) -> pl.DataFrame:
    """The revisions of FY2009–FY2026, each labelled with its sample."""
    return (
        revisions.with_columns(fiscal_year("reference_month").alias("fiscal_year"))
        .filter(pl.col("fiscal_year").is_between(FIRST_YEAR, PLAN_YEAR))
        .join(
            days.select("reference_month", "release_date"),
            on="reference_month",
            how="left",
        )
        .with_columns(
            sample=pl.when(pl.col("lapse_delayed"))
            .then(pl.lit("lapse"))
            .when(pl.col("period") == "pandemic")
            .then(pl.lit("pandemic"))
            .when(pl.col("fiscal_year") == PLAN_YEAR)
            .then(pl.lit("fy2026"))
            .otherwise(pl.lit("main"))
        )
    )


def _series(table: pl.DataFrame, series: str, name: str) -> pl.DataFrame:
    return table.filter(pl.col("series") == series).select(
        "fiscal_year", pl.col("value").alias(name)
    )


def covariates(table: pl.DataFrame, deflators: pl.DataFrame) -> pl.DataFrame:
    """One row per fiscal year 2009–2026: budget, deflator, FTE and their fit forms."""
    fte = pl.concat(
        [
            _series(table, "fte_actual", "fte").with_columns(fte_is_plan=pl.lit(False)),
            _series(table, "fte_plan", "fte").with_columns(fte_is_plan=pl.lit(True)),
        ]
    )
    opm = table.filter(pl.col("series") == "opm_headcount").select(
        "fiscal_year",
        pl.col("value").alias("opm_headcount"),
        pl.col("reference_date").alias("opm_date"),
    )
    frame = (
        _years()
        .join(real_budget_authority(table, deflators), on="fiscal_year", how="left")
        .join(fte, on="fiscal_year", how="left")
        .join(opm, on="fiscal_year", how="left")
        .join(
            deflators.select(
                "fiscal_year", pl.col("quarters").alias("deflator_quarters")
            ),
            on="fiscal_year",
            how="left",
        )
    )
    return frame.with_columns(
        opm_headcount=pl.col("opm_headcount").cast(pl.Int64),
        opm_date=pl.col("opm_date").cast(pl.Date),
        log_real_budget=pl.col("real_budget_authority").log(),
        fte_hundreds=pl.col("fte") / 100,
    ).sort("fiscal_year")


def _wide(frame: pl.DataFrame, index: list[str]) -> pl.DataFrame:
    """Mean absolute revision by `index`, one column per REVISION_COLUMNS entry."""
    means = (
        frame.with_columns(
            column=pl.col("seasonal_status") + "_" + pl.col("transition")
        )
        .group_by(*index, "column")
        .agg(pl.col("absolute_revision").mean())
        .pivot("column", index=index, values="absolute_revision")
    )
    missing = [c for c in REVISION_COLUMNS if c not in means.columns]
    means = means.with_columns(pl.lit(None, dtype=pl.Float64).alias(c) for c in missing)
    return means.select(*index, *REVISION_COLUMNS)


def fiscal_year_table(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame:
    """FY2009–FY2026: month counts, mean absolute revisions and the covariates."""
    rows = sample.filter(pl.col("sample").is_in(["main", "fy2026"]))
    counts = rows.group_by("fiscal_year", "seasonal_status", "transition").agg(
        pl.col("reference_month").n_unique().alias("months")
    )
    by_status = counts.pivot(
        "seasonal_status", index=["fiscal_year", "transition"], values="months"
    )
    for status in ("NSA", "SA"):
        if status not in by_status.columns:
            by_status = by_status.with_columns(pl.lit(0, dtype=pl.UInt32).alias(status))
    unequal = by_status.filter(pl.col("NSA").fill_null(0) != pl.col("SA").fill_null(0))
    if unequal.height:
        years = ", ".join(str(y) for y in sorted(set(unequal["fiscal_year"])))
        raise ValueError(f"NSA and SA month counts differ in FY{years}")
    n = by_status.pivot("transition", index="fiscal_year", values="NSA")
    n = n.rename({t: f"n_{t.lower()}" for t in ("F_S", "F_T") if t in n.columns})
    table = _years().join(n, on="fiscal_year", how="left")
    for name in ("n_f_s", "n_f_t"):
        if name not in table.columns:
            table = table.with_columns(pl.lit(0).alias(name))
    table = table.with_columns(
        pl.col("n_f_s", "n_f_t").fill_null(0).cast(pl.Int64)
    ).select("fiscal_year", "n_f_s", "n_f_t")
    return (
        table.join(_wide(rows, ["fiscal_year"]), on="fiscal_year", how="left")
        .join(covariates, on="fiscal_year", how="left")
        .sort("fiscal_year")
    )


def _fit(group: pl.DataFrame, column: str, form: str) -> tuple[float, float, int, int]:
    """Coefficient, CR1 standard error, n and clusters of one fit of the covariate."""
    month = group["reference_month"].dt.month().to_numpy()
    year = group["fiscal_year"].to_numpy()
    columns = [
        np.ones(group.height),
        group[column].to_numpy(),
        group["five_week"].to_numpy(),
        *(month == later for later in range(2, 13)),
    ]
    if form == "trend":
        columns.append(year)
    x = np.column_stack(columns).astype(float)
    beta, se = ols_clustered(group["absolute_revision"].to_numpy(), x, year)
    return float(beta[1]), float(se[1]), group.height, len(np.unique(year))


def _main(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame:
    return sample.filter(pl.col("sample") == "main").join(
        covariates.select("fiscal_year", *_COLUMN.values()),
        on="fiscal_year",
        how="left",
    )


def _groups(main: pl.DataFrame):
    for (status, transition), group in main.sort("reference_month").group_by(
        "seasonal_status", "transition", maintain_order=True
    ):
        for covariate in COVARIATES:
            for form in FORMS:
                yield (status, transition, covariate, form), group


def funding_fits(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame:
    """The 16 fits of the main sample, with each contrast and its 95% interval."""
    rows = []
    for (status, transition, covariate, form), group in _groups(
        _main(sample, covariates)
    ):
        coefficient, se, n, clusters = _fit(group, _COLUMN[covariate], form)
        factor = _FACTOR[covariate]
        contrast, contrast_se = factor * coefficient, abs(factor) * se
        half = stats.t.ppf((1 + CONFIDENCE) / 2, clusters - 1) * contrast_se
        rows.append(
            {
                "seasonal_status": status,
                "transition": transition,
                "covariate": covariate,
                "form": form,
                "n": n,
                "clusters": clusters,
                "coefficient": coefficient,
                "se": se,
                "contrast": contrast,
                "contrast_se": contrast_se,
                "contrast_low": contrast - half,
                "contrast_high": contrast + half,
            }
        )
    return pl.DataFrame(rows).sort(FIT_KEYS)


def leave_one_year_out(sample: pl.DataFrame, covariates: pl.DataFrame) -> pl.DataFrame:
    """For each fit, its contrast over refits that each drop one fiscal year (F10)."""
    rows = []
    for (status, transition, covariate, form), group in _groups(
        _main(sample, covariates)
    ):
        column, factor = _COLUMN[covariate], _FACTOR[covariate]
        full = factor * _fit(group, column, form)[0]
        refits = {}
        clusters = set()
        for year in sorted(set(group["fiscal_year"])):
            coefficient, _, _, count = _fit(
                group.filter(pl.col("fiscal_year") != year), column, form
            )
            refits[year] = factor * coefficient
            clusters.add(count)
        influential = max(refits, key=lambda y: abs(refits[y] - full))
        rows.append(
            {
                "seasonal_status": status,
                "transition": transition,
                "covariate": covariate,
                "form": form,
                "contrast": full,
                "min_contrast": min(refits.values()),
                "max_contrast": max(refits.values()),
                "influential_year": influential,
                "influential_contrast": refits[influential],
                "refit_clusters": clusters.pop() if len(clusters) == 1 else None,
            }
        )
    return pl.DataFrame(rows).sort(FIT_KEYS)


def ruled_out(fits: pl.DataFrame) -> pl.DataFrame:
    """The span of the two forms' intervals for each fit of a covariate."""
    return (
        fits.group_by("seasonal_status", "transition", "covariate")
        .agg(low=pl.col("contrast_low").min(), high=pl.col("contrast_high").max())
        .sort("seasonal_status", "transition", "covariate")
    )


def pandemic_table(sample: pl.DataFrame) -> pl.DataFrame:
    """The pandemic months by fiscal year: their count and mean absolute revisions."""
    rows = sample.filter(pl.col("sample") == "pandemic")
    months = rows.group_by("fiscal_year").agg(
        pl.col("reference_month").n_unique().alias("months")
    )
    return months.join(_wide(rows, ["fiscal_year"]), on="fiscal_year").sort(
        "fiscal_year"
    )


def lapse_table(sample: pl.DataFrame) -> pl.DataFrame:
    """Each lapse-delayed month with its absolute revisions, null where none."""
    rows = sample.filter(pl.col("sample") == "lapse")
    return _wide(rows, ["reference_month", "fiscal_year", "release_date"]).sort(
        "reference_month"
    )
