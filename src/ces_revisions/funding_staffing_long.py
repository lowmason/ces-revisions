"""O12's derived funding and staffing series, FY1979 to FY2026, and their stop checks.

O12 (`specs/completed/ces-revision-drivers-stage-11.md`) joins the long keyed table of
`ces_revisions.annual.funding_tables_long` to Stage 4's keyed table, which this module
reads and never changes. It derives budget authority, the general fund and raw FTE, and
it compares the sources where they overlap. A difference past a tolerance is a stop for
an owner ruling.
"""

from __future__ import annotations

import math
from collections.abc import Iterator

import numpy as np
import polars as pl
from scipy import stats

from ces_revisions.collection_window import CONFIDENCE, ols_clustered
from ces_revisions.first_closing import LAPSE, MAIN, PANDEMIC
from ces_revisions.funding_staffing import (
    FORMS,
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
FIT_KEYS = ["seasonal_status", "transition", "covariate", "form"]
CONTRAST_FACTOR = math.log(0.9)
BRIDGE_COVARIATES = ("budget", "fte")
BRIDGE_FIRST_YEAR = 2009
O11_CONTRAST_LABELS = {"budget": "Real budget −10%", "fte": "100 fewer FTE"}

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


def _main_fit_rows(
    sample: pl.DataFrame,
    covs: pl.DataFrame,
    first_year: int,
    covariates: tuple[str, ...],
) -> pl.DataFrame:
    """The main sample's months of `first_year` to FY2025 with their log covariates."""
    columns = [f"log_{covariate}" for covariate in covariates]
    rows = sample.filter(
        pl.col("sample") == MAIN,
        pl.col("fiscal_year").is_between(first_year, LAST_FIT_YEAR),
    ).join(covs.select("fiscal_year", *columns), on="fiscal_year", how="left")
    for column in columns:
        missing = rows.filter(pl.col(column).is_null())
        if missing.height:
            years = ", ".join(f"FY{y}" for y in sorted(set(missing["fiscal_year"])))
            raise ValueError(f"{column} is null in the main sample for {years}")
    return rows


def _ols_slope(group: pl.DataFrame, column: str, form: str) -> tuple[float, float]:
    """The coefficient of `column` and its CR1 standard error, clustered by fiscal year."""
    month = group["reference_month"].dt.month().to_numpy()
    year = group["fiscal_year"].to_numpy()
    columns = [
        np.ones(group.height),
        group[column].to_numpy(),
        group["five_week"].to_numpy(),
        *(month == later for later in sorted(set(month))[1:]),
    ]
    if form == "trend":
        columns.append(year)
    x = np.column_stack(columns).astype(float)
    beta, se = ols_clustered(group["revision_percent"].to_numpy(), x, year)
    return float(beta[1]), float(se[1])


def _fit_groups(
    rows: pl.DataFrame, covariates: tuple[str, ...]
) -> Iterator[tuple[tuple[str, str, str, str], pl.DataFrame]]:
    for (status, transition), group in rows.sort("reference_month").group_by(
        "seasonal_status", "transition", maintain_order=True
    ):
        for covariate in covariates:
            for form in FORMS:
                yield (status, transition, covariate, form), group


def fits(
    sample: pl.DataFrame,
    covs: pl.DataFrame,
    first_year: int = FIRST_YEAR,
    covariates: tuple[str, ...] = COVARIATES,
) -> pl.DataFrame:
    """The fits of the main sample: one row per status, transition, covariate and form.

    Each regresses the revision in percent of the level on one log covariate, the 5-week
    dummy and the calendar months present, with the fiscal year in the trend form.
    `contrast` is 10% less of the covariate, in percentage points, with a t interval on
    G - 1 degrees of freedom.
    """
    rows = []
    for key, group in _fit_groups(
        _main_fit_rows(sample, covs, first_year, covariates), covariates
    ):
        status, transition, covariate, form = key
        coefficient, se = _ols_slope(group, f"log_{covariate}", form)
        clusters = group["fiscal_year"].n_unique()
        contrast, contrast_se = CONTRAST_FACTOR * coefficient, abs(CONTRAST_FACTOR) * se
        half = stats.t.ppf((1 + CONFIDENCE) / 2, clusters - 1) * contrast_se
        rows.append(
            {
                "seasonal_status": status,
                "transition": transition,
                "covariate": covariate,
                "form": form,
                "n": group.height,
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


def with_thousands(fits: pl.DataFrame, levels: pl.DataFrame) -> pl.DataFrame:
    """Adds the contrast and its interval at the status' mean FY2025 level, in thousands.

    The new columns are `contrast_thousands`, `contrast_low_thousands` and
    `contrast_high_thousands`.
    """
    means = (
        levels.filter(fiscal_year("reference_month") == BASE_YEAR)
        .group_by("seasonal_status")
        .agg(pl.col("level").mean().alias("mean_level"))
    )
    missing = set(fits["seasonal_status"]) - set(means["seasonal_status"])
    if missing:
        raise ValueError(f"no FY{BASE_YEAR} level for {', '.join(sorted(missing))}")
    return (
        fits.join(means, on="seasonal_status", how="left", maintain_order="left")
        .with_columns(
            contrast_thousands=pl.col("contrast") * pl.col("mean_level") / 100,
            contrast_low_thousands=pl.col("contrast_low") * pl.col("mean_level") / 100,
            contrast_high_thousands=pl.col("contrast_high")
            * pl.col("mean_level")
            / 100,
        )
        .drop("mean_level")
    )


def bridge(
    sample: pl.DataFrame, covs: pl.DataFrame, o11_fits: pl.DataFrame
) -> pl.DataFrame:
    """The 16 fits of real budget and raw FTE over FY2009 to FY2025, beside Stage 4's."""
    own = fits(sample, covs, BRIDGE_FIRST_YEAR, BRIDGE_COVARIATES)
    o11 = o11_fits.select(
        *FIT_KEYS,
        pl.col("contrast").alias("o11_contrast"),
        pl.col("contrast_low").alias("o11_contrast_low"),
        pl.col("contrast_high").alias("o11_contrast_high"),
    ).with_columns(
        pl.col("covariate").replace_strict(O11_CONTRAST_LABELS).alias("o11_label")
    )
    joined = own.join(o11, on=FIT_KEYS, how="left", maintain_order="left")
    unpaired = joined.filter(pl.col("o11_contrast").is_null())
    if unpaired.height:
        keys = "; ".join(" ".join(row) for row in unpaired.select(FIT_KEYS).rows())
        raise ValueError(f"no Stage 4 fit for {keys}")
    return joined


def leave_one_year_out(sample: pl.DataFrame, covs: pl.DataFrame) -> pl.DataFrame:
    """For each fit, its contrast over refits that each drop one fiscal year."""
    rows = []
    for key, group in _fit_groups(
        _main_fit_rows(sample, covs, FIRST_YEAR, COVARIATES), COVARIATES
    ):
        status, transition, covariate, form = key
        column = f"log_{covariate}"
        full = CONTRAST_FACTOR * _ols_slope(group, column, form)[0]
        refits = {
            year: CONTRAST_FACTOR
            * _ols_slope(group.filter(pl.col("fiscal_year") != year), column, form)[0]
            for year in sorted(set(group["fiscal_year"]))
        }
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
                "refit_clusters": group["fiscal_year"].n_unique() - 1,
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


_KEPT = "kept, no break term"
DEFINITION_BREAKS = [
    (
        "FY1984",
        "budget_k",
        "trust-fund amount enters; absent from the general-fund series",
        _KEPT,
    ),
    ("FY1987", "budget_k", "actual collections, not the enacted amount", _KEPT),
    ("FY1989", "budget_k", "probably 556 high", _KEPT),
    (
        "FY1993",
        "general fund, FTE",
        "OSHA activities and about 150 FTE move from reimbursable to direct",
        _KEPT,
    ),
    (
        "FY1994",
        "general fund",
        "OMB actual 9,083 above the act, cause unknown",
        _KEPT,
    ),
    (
        "FY1998",
        "budget_k",
        "construction changes to the final appropriation",
        _KEPT,
    ),
    (
        "FY2001",
        "budget_k",
        "trust-fund amount rises 11.6 million (ETA transfer)",
        _KEPT,
    ),
    (
        "FY2003–FY2004",
        "budget_k",
        "OES financing moves to a fiscal-year basis",
        _KEPT,
    ),
    (
        "FY2009",
        "budget_k, FTE",
        "source changes to Stage 4's CBJ summary table",
        _KEPT,
    ),
    (
        "FY2011",
        "general fund",
        "10.8 million moves from trust funds to the general fund",
        _KEPT,
    ),
    (
        "FY2016",
        "general fund",
        "source changes from OMB to Stage 4's CBJ summary table",
        _KEPT,
    ),
    ("FY2019", "FTE", "Shared Services Realignment (Stage 4 Limits)", _KEPT),
]
_OSHA_YEARS = (1992, 1993)


def breaks_table(long: pl.DataFrame) -> pl.DataFrame:
    """The definition breaks, with the FY1992 and FY1993 actual FTE on the FY1993 row."""
    values = {
        series: _values(long, series, range(_OSHA_YEARS[0], _OSHA_YEARS[1] + 1))
        for series in ("fte_direct_actual", "fte_reimbursable_actual")
    }
    for series, by_year in values.items():
        if set(by_year) != set(_OSHA_YEARS):
            raise ValueError(f"{series} lacks FY1992 or FY1993")
    detail = "actual FTE, direct and reimbursable: " + "; ".join(
        f"FY{year} {values['fte_direct_actual'][year]:,} and "
        f"{values['fte_reimbursable_actual'][year]:,}"
        for year in _OSHA_YEARS
    )
    return pl.DataFrame(
        [(*row, detail if row[0] == "FY1993" else None) for row in DEFINITION_BREAKS],
        schema={
            "fiscal_years": pl.String,
            "series": pl.String,
            "change": pl.String,
            "treatment": pl.String,
            "detail": pl.String,
        },
        orient="row",
    )
